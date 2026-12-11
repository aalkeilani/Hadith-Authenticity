"""Step 3: recover unbound sama' records against corrected spans.

For each sama_uid record without student_uid: candidate student rows
by entry number; the record's raw fragment must survive in exactly
one candidate's span. Teacher: the record's teacher_name if present,
else names from the student's graph teacher list appearing in the
fragment window, else the 'min X' phrase after the hearing verb.
Binding uses graph_rebuild5's bind() rules (rebuilt over v34 rows).
Output: sama_bound_new.jsonl (row space).
"""
import json, re, bisect, sys, unicodedata
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

pages = [json.loads(l) for l in open('tahdhib_pages.jsonl', encoding='utf-8')]
pages.sort(key=lambda p: p.get('sequence_num', 0))
book = norm(' '.join(p.get('body', '') for p in pages))
pos_of = {int(k): v for k, v in json.load(open('spans.json', encoding='utf-8')).items()}
for fn in ('spans_repaired.json', 'spans_repaired2.json'):
    for k, v in json.load(open(fn, encoding='utf-8')).items():
        if v is not None:
            pos_of[int(k)] = v
starts = sorted(pos_of.values())
def span_of(i):
    p = pos_of.get(i)
    if p is None: return None
    j = bisect.bisect_right(starts, p)
    return book[p:starts[j] if j < len(starts) else len(book)]

rows = [json.loads(l) for l in open('tahdhib_merged_v34.jsonl', encoding='utf-8')]
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def header_core(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    return re.split(r'[،(]', h)[0].strip()
cores = [header_core(r.get('header') or '') for r in rows]
tok2rows = defaultdict(set)
core_toks = []
for i, c in enumerate(cores):
    ct = set(c.split())
    core_toks.append(ct)
    for t in ct:
        tok2rows[t].add(i)
ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165, 9: 180, 10: 200, 11: 225, 12: 250}
def era_of(r):
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)]
    if d: return sorted(d)[len(d) // 2]
    t = (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed')
    return ERA_MU.get(t)
ERAS = [era_of(r) for r in rows]
STOP = {'بن', 'ابن', 'ابو', 'ام', 'ال'}
def bind(name, owner_i, role):
    toks = {t for t in norm(name).split() if t not in STOP}
    if not toks: return None
    cand = set()
    for t in toks:
        cand |= tok2rows.get(t, set())
    if len(toks) == 1:
        x = next(iter(toks))
        cand = {ci for ci in cand if not (lambda ct: len(ct) >= 2 and ct[0] in ('ابو', 'ام', 'ابن') and ct[1] == x)(cores[ci].split())}
    oe = ERAS[owner_i]
    best, bs = None, 0.0
    for ci in cand:
        if ci == owner_i: continue
        ct = core_toks[ci] - STOP
        inter = len(toks & ct)
        if inter < min(2, len(toks)): continue
        score = inter / max(len(toks), 1)
        if toks <= core_toks[ci] or (core_toks[ci] - STOP) <= toks: score += 0.5
        ce = ERAS[ci]
        if oe and ce:
            gap = (oe - ce) if role == 'teacher' else (ce - oe)
            if -25 <= gap <= 75: score += 0.4
            elif gap < -60 or gap > 110: score -= 0.8
        if score > bs: best, bs = ci, score
    return best if bs >= 0.6 else None

graph = {g['row']: g for g in (json.loads(l) for l in open('graph_uid4.jsonl', encoding='utf-8'))}
by_entry = defaultdict(list)
for i, r in enumerate(rows):
    if r.get('entry'):
        by_entry[str(r['entry'])].append(i)
recs = [json.loads(l) for l in open('sama_uid.jsonl', encoding='utf-8')]
unbound = [r for r in recs if r.get('student_uid') is None]
out, stats = [], defaultdict(int)
for r in unbound:
    cands = by_entry.get(str(r.get('entry') or ''), [])
    frag = norm(r.get('raw') or '')[:40]
    if not cands or not frag:
        stats['no_candidates'] += 1; continue
    hits = []
    for ci in cands:
        sp = span_of(ci)
        if sp and frag in sp:
            hits.append((ci, sp, sp.find(frag)))
    if len(hits) != 1:
        stats['frag_not_unique'] += 1; continue
    stu, sp, at = hits[0]
    window = sp[max(0, at - 350):at + len(frag) + 350]
    teacher = None
    if (r.get('teacher_name') or '').strip():
        teacher = bind(r['teacher_name'], stu, 'teacher')
    if teacher is None:
        g = graph.get(stu, {})
        for t in g.get('teachers', []):
            tc = cores[t]
            if tc and tc.split()[0] in window and all(w in window for w in tc.split()[:2]):
                teacher = t; break
    if teacher is None:
        m = re.search(r'(?:سمع|يسمع|يدرك|يلق)\s+(?:من\s+)?([^\s،.]{2,}(?:\s+(?:بن|ابن)\s+[^\s،.]{2,})?)', window)
        if m:
            teacher = bind(m.group(1), stu, 'teacher')
    if teacher is None:
        stats['teacher_unbound'] += 1; continue
    neg = ('لم يسمع' in (r.get('raw') or '') or 'لم يدرك' in (r.get('raw') or '') or 'لم يلق' in (r.get('raw') or ''))
    out.append({'student_uid': stu, 'teacher_uid': teacher, 'polarity': -1 if neg else 1,
                'critic': r.get('critic'), 'raw': r.get('raw')})
    stats['bound'] += 1
print('recovery stats:', dict(stats))
with open('sama_bound_new.jsonl', 'w', encoding='utf-8') as f:
    for o in out:
        f.write(json.dumps(o, ensure_ascii=False) + '\n')
print('new bound sama records:', len(out), '| negative:', sum(1 for o in out if o['polarity'] < 0))
