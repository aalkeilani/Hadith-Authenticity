#!/usr/bin/env python3
"""Item 6c: zone re-extraction for entities whose graph_e3 record has
ZERO extracted names but whose v33f row has a located span. Relaxes
the header-block guard on retry. Names bound in entity space with
the margin-rule binder. Output: graph_reextract_additions.json"""
import json, re, unicodedata, bisect
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

# ---- book + spans (graph_rebuild5's exact assembly) ----
pages = [json.loads(l) for l in open('tahdhib_pages.jsonl', encoding='utf-8')]
pages.sort(key=lambda p: p.get('sequence_num', 0))
book = norm(' '.join(p.get('body', '') for p in pages))
pos_of = {int(k): v for k, v in json.load(open('spans.json', encoding='utf-8')).items()}
for fn in ('spans_repaired.json', 'spans_repaired2.json'):
    try:
        for k, v in json.load(open(fn, encoding='utf-8')).items():
            if v is not None: pos_of[int(k)] = v
    except FileNotFoundError: pass
starts = sorted(pos_of.values())
def span_of(i):
    p = pos_of.get(i)
    if p is None: return None
    j = bisect.bisect_right(starts, p)
    return book[p:starts[j] if j < len(starts) else len(book)]

TEACH = ('روي عن', 'روى عن'); STUD = ('روي عنه', 'روى عنه')
def zone(span, markers, cap, end_markers, guard=True):
    best = None
    for m in markers:
        p = span.find(m)
        if p >= 0 and (best is None or p < best[0]): best = (p, p + len(m))
    if best is None: return None
    if guard:
        fv = min([q for q in (span.find(v) for v in ('وقال', 'قال أبو حاتم', 'قال عبد الرحمن')) if q >= 0] or [10**9])
        if best[0] > 12000 and best[0] > fv: return None
    seg = span[best[1]:best[1] + cap]
    cut = len(seg)
    for e in end_markers:
        q = seg.find(e)
        if 0 <= q < cut: cut = q
    for e in ('وقال', 'قال أبو حاتم', 'قال ابو حاتم', 'قال عبد الرحمن'):
        q = seg.find(e, 600)
        if 0 <= q < cut: cut = q
    return seg[:cut]
def parse_list(seg):
    if not seg: return []
    seg = seg.split('وغيرهم')[0].split('واخرين')[0].split('وآخرين')[0]
    items = []
    for raw in seg.replace('؛', '،').split('،'):
        raw = raw.strip().lstrip('و').strip()
        raw = re.sub(r'^(عن|من)\s+', '', raw)
        raw = re.sub(r'\s+', ' ', raw)
        if 3 <= len(raw) <= 60 and not any(w in raw for w in ('قال', 'حديث', 'سمعت', 'حرف')):
            items.append(' '.join(raw.split()[:7]))
    return items

# ---- entity-space binder (graph_patch2's bind2) ----
rows = [json.loads(l) for l in open('tahdhib_merged_v45e_clean.jsonl', encoding='utf-8')]
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]'); NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def hcore(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    h = re.split(r'يروي عن|روي عن|روى عن|روي حديثه|روى حديثه', h)[0]
    return re.split(r'[،(]', h)[0].strip()
def hfull(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    return re.split(r'يروي عن|روي عن|روى عن|روي حديثه|روى حديثه', h)[0]
cores = [hcore(r.get('header') or '') for r in rows]
fulls = [hfull(r.get('header') or '') for r in rows]
def tokset(x):
    return {t.strip('.,؛:') for t in x.split() if t.strip('.,؛:')}
tok2ent = defaultdict(set); core_toks = []; full_toks = []
POINTER = [i for i, r in enumerate(rows)
           if 'تقدم' in fulls[i] and 'هو' in fulls[i] and not r.get('groups')]
POINTER_SET = set(POINTER)
for i, c in enumerate(cores):
    ct = tokset(c); core_toks.append(ct)
    ft = tokset(fulls[i]); full_toks.append(ft)
    if i in POINTER_SET: continue  # index/cross-reference signposts
    for t in ft: tok2ent[t].add(i)
def era_of(r):
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)]
    if d: return sorted(d)[len(d) // 2]
    dd = r.get('death')
    if isinstance(dd, list) and dd: return dd[0]
    if isinstance(dd, int): return dd
    return None
ERAS = [era_of(r) for r in rows]
STOP = {'بن', 'ابن', 'ابو', 'ام', 'ال'}
def bind2(name, owner, role):
    toks = {t.strip('.,؛:') for t in norm(name).split() if t not in STOP and t.strip('.,؛:')}
    if not toks: return None
    cand = set()
    for t in toks: cand |= tok2ent.get(t, set())
    if len(toks) == 1:
        x = next(iter(toks))
        cand = {ci for ci in cand if not (lambda ct: len(ct) >= 2 and ct[0] in ('ابو', 'ام', 'ابن') and ct[1] == x)(cores[ci].split())}
    oe = ERAS[owner]; scored = []
    for ci in cand:
        if ci == owner: continue
        ft = full_toks[ci] - STOP
        inter = len(toks & ft)
        if inter < min(2, len(toks)): continue
        s = inter / max(len(toks), 1)
        if toks <= core_toks[ci] or (core_toks[ci] - STOP) <= toks: s += 0.5
        elif toks <= ft: s += 0.25
        ce = ERAS[ci]
        if oe and ce:
            gap = (oe - ce) if role == 'teacher' else (ce - oe)
            if -25 <= gap <= 75: s += 0.4
            elif gap < -60 or gap > 110: s -= 0.8
        scored.append((s, ci))
    if not scored: return None
    scored.sort(reverse=True)
    top = scored[0][0]; margin = top - (scored[1][0] if len(scored) > 1 else 0.0)
    if (top >= 0.9 and margin >= 0.25) or (top >= 0.75 and margin >= 0.35):
        return scored[0][1]
    return None

em = json.load(open('entity_map_v4.json', encoding='utf-8'))['row_to_entity']
G = {}
for l in open('graph_e3.jsonl', encoding='utf-8'):
    g = json.loads(l); G[g['row']] = g
targets = []
for r_str, e in em.items():
    r = int(r_str)
    if r in pos_of and not G[e].get('teacher_names') and not G[e].get('student_names'):
        targets.append((r, e))
print('target rows (zero names, span located):', len(targets), flush=True)
out = {}
n_names = n_edges = n_rows = 0
for r, e in targets:
    sp = span_of(r)
    if sp is None: continue
    tn = parse_list(zone(sp, TEACH, 6000, STUD + ('روي له', 'أخرج له', 'اخرج له')))
    sn = parse_list(zone(sp, STUD, 25000, ('روي له', 'أخرج له', 'اخرج له')))
    if not tn and not sn:
        tn = parse_list(zone(sp, TEACH, 12000, STUD + ('روي له', 'أخرج له', 'اخرج له'), guard=False))
        sn = parse_list(zone(sp, STUD, 25000, ('روي له', 'أخرج له', 'اخرج له'), guard=False))
    if not tn and not sn: continue
    n_rows += 1; n_names += len(tn) + len(sn)
    tb = sorted({b for b in (bind2(nm, e, 'teacher') for nm in tn) if b is not None})
    sb = sorted({b for b in (bind2(nm, e, 'student') for nm in sn) if b is not None})
    n_edges += len(tb) + len(sb)
    rec = out.setdefault(str(e), {'teachers': [], 'students': [], 'teacher_names': [], 'student_names': []})
    rec['teachers'] = sorted(set(rec['teachers']) | set(tb))
    rec['students'] = sorted(set(rec['students']) | set(sb))
    rec['teacher_names'] += tn; rec['student_names'] += sn
json.dump(out, open('graph_reextract_additions.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(f'rows yielding names: {n_rows} | names: {n_names} | edges bound: {n_edges} | entities touched: {len(out)}')
