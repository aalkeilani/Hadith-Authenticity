#!/usr/bin/env python3
"""Item 5 Step 5A: graph_v49g — biographical list rebuild on the canonical stack.

Root cause of the v49f defects (graph_rebuild5 lineage): teachers zone cap
6,000 chars; a header-block guard that returned None (EMPTY list) when the
list marker sat past 12,000 chars and past the first verdict (hub entries);
single-best binding at score >= 0.6 on unsanitized dates; list items dropped
when > 60 chars / > 7 words.

This rebuild: assembly-(c) spans, no marker kill, raised caps, candidate-set
binding with Tier A reciprocal confirmation / Tier B strict era+margin
unilateral binding, kin-token resolution, surgical-patch preservation for
rows 9823-9830, strict bidirectional symmetry, per-edge provenance.
"""
import json, re, unicodedata, bisect, collections
import numpy as np

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def core(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    return re.split(r'[،(]', h)[0].strip()

rows = [json.loads(l) for l in open('tahdhib_merged_v49js.jsonl', encoding='utf-8')]
N = len(rows)
cores = [core(r.get('header') or '') for r in rows]
ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165, 9: 180, 10: 200, 11: 225, 12: 250}
def era_of(r):
    if r.get('med_death'): return r['med_death']
    t = (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed')
    return ERA_MU.get(t)
ERAS = [era_of(r) for r in rows]
def med(r):
    return r.get('med_death')

# ---------- spans (assembly c) ----------
asm = open('asm_c.txt', encoding='utf-8').read()
spans_raw = json.load(open('spans_c.json', encoding='utf-8'))['spans']
span_starts = sorted(int(s[1]) for s in spans_raw)
core2rows = collections.defaultdict(list)
for i, c in enumerate(cores): core2rows[c].append(i)
row_span = {}
for key, start, snip in spans_raw:
    c = core(snip)
    cand = core2rows.get(c, [])
    if len(cand) == 1:
        row_span[cand[0]] = int(start)
starts_sorted = sorted(row_span.values())
def span_of(i):
    p = row_span.get(i)
    if p is None: return None
    j = bisect.bisect_right(starts_sorted, p)
    end = starts_sorted[j] if j < len(starts_sorted) else len(asm)
    return asm[p:end]
print(f'spans assigned: {len(row_span)}/{N}')

# ---------- zone extraction v2 ----------
TEACH = ('روى عن', 'روي عن')
STUD = ('روى عنه', 'روي عنه')
ENDM = ('روي له', 'روى له', 'أخرج له', 'اخرج له')
VERDICT = ('وقال', 'قال أبو حاتم', 'قال ابو حاتم', 'قال عبد الرحمن')
def find_first(s, markers, start=0):
    best = None
    for m in markers:
        p = s.find(m, start)
        if p >= 0 and (best is None or p < best[0]): best = (p, p + len(m))
    return best
def zone(span, markers, cap, hard_end=()):
    b = find_first(span, markers)
    if b is None: return None
    seg = span[b[1]:b[1] + cap]
    cut = len(seg)
    for e in ENDM + tuple(hard_end):
        q = seg.find(e)
        if 0 <= q < cut: cut = q
    for e in VERDICT:
        q = seg.find(e, 1500)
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
        if 3 <= len(raw) <= 80 and not any(w in raw for w in ('قال', 'حديث', 'سمعت', 'حرف')):
            items.append(' '.join(raw.split()[:9]))
    return items

raw_lists = {}   # row -> {'t': [names], 's': [names]}
for i in range(N):
    sp = span_of(i)
    if sp is None: continue
    tseg = zone(sp, TEACH, 20000)
    s_from = 0
    tb = find_first(sp, TEACH)
    if tb: s_from = tb[1]
    sseg = None
    sb = find_first(sp, STUD, s_from) or find_first(sp, STUD)
    if sb is not None:
        seg = sp[sb[1]:sb[1] + 40000]
        cut = len(seg)
        for e in ENDM:
            q = seg.find(e)
            if 0 <= q < cut: cut = q
        for e in VERDICT:
            q = seg.find(e, 1500)
            if 0 <= q < cut: cut = q
        sseg = seg[:cut]
    raw_lists[i] = {'t': parse_list(tseg), 's': parse_list(sseg)}
print(f'rows with extracted lists: {len(raw_lists)} | teacher items: {sum(len(v["t"]) for v in raw_lists.values())} | student items: {sum(len(v["s"]) for v in raw_lists.values())}')
json.dump({str(k): v for k, v in raw_lists.items()}, open('graph_g_raw_lists.json', 'w', encoding='utf-8'), ensure_ascii=False)

# ---------- candidate generation ----------
STOP = {'بن', 'ابن', 'ابو', 'ام', 'ال'}
core_toks = []
tok2rows = collections.defaultdict(set)
for i, c in enumerate(cores):
    ct = set(c.split())
    core_toks.append(ct)
    for t in ct: tok2rows[t].add(i)
    for t in ct:
        if t.startswith('ال') and len(t) > 3: tok2rows[t[2:]].add(i)

def candidates(name, owner_i, role):
    """Ranked [(row, score)] for a raw list name, era-soft-scored (rebuild5-style)."""
    toks = {t for t in norm(name).split() if t not in STOP}
    if not toks: return []
    cand = set()
    for t in toks:
        cand |= tok2rows.get(t, set())
        if t.startswith('ال'): cand |= tok2rows.get(t[2:], set())
    if len(toks) == 1:
        x = next(iter(toks))
        cand = {ci for ci in cand if not (lambda ct: len(ct) >= 2 and ct[0] in ('ابو', 'ام', 'ابن') and ct[1] == x)(cores[ci].split())}
    oe = ERAS[owner_i]
    out = []
    for ci in cand:
        if ci == owner_i: continue
        ct = core_toks[ci] - STOP
        inter = len(toks & ct)
        if inter < min(2, len(toks)): continue
        score = inter / max(len(toks), 1)
        if toks <= core_toks[ci] or ct <= toks: score += 0.5
        ce = ERAS[ci]
        if oe and ce:
            gap = (oe - ce) if role == 'teacher' else (ce - oe)
            if -25 <= gap <= 75: score += 0.4
            elif gap < -60 or gap > 110: score -= 0.8
        out.append((ci, score))
    out.sort(key=lambda x: -x[1])
    return [(ci, s) for ci, s in out if s >= 0.6]

def era_strict(owner_i, ci, role):
    """Tier B strict gate on sanitized dates / tabaqa."""
    do, dc = med(rows[owner_i]), med(rows[ci])
    if do and dc:
        gap = (do - dc) if role == 'teacher' else (dc - do)
        return -5 <= gap <= 60
    eo, ec = ERAS[owner_i], ERAS[ci]
    if eo and ec:
        gap = (eo - ec) if role == 'teacher' else (ec - eo)
        return -10 <= gap <= 55
    return None   # unverifiable

# ---------- kin-token resolution ----------
KIN_RE = re.compile(r'^(أبيه|ابيه|أباه|أبي|جده|جد|عمه|خاله|أخيه|اخيه|أمه|امه|ابنه|ابن أخيه|ابن اخيه)\s*(.*)$')
def nasab_chain(owner_i):
    """Owner's core as [ism, father, grandfather, ...] ism tokens."""
    toks = cores[owner_i].split()
    chain = []
    expect_name = True
    for t in toks:
        if t in ('بن', 'ابن'):
            expect_name = True
            continue
        if expect_name:
            chain.append(t)
            expect_name = False
    return chain
def kin_bind(item, owner_i, role):
    m = KIN_RE.match(norm(item))
    if not m: return None
    kind, rest = m.group(1), m.group(2).strip()
    if rest:
        cs = candidates(rest, owner_i, role)
        return cs[0][0] if cs and era_strict(owner_i, cs[0][0], role) is not False else None
    chain = nasab_chain(owner_i)
    target = None
    if kind in ('أبيه', 'ابيه', 'أباه', 'أبي') and len(chain) >= 2: target = 1
    elif kind in ('جده', 'جد') and len(chain) >= 3: target = 2
    if target is None: return None
    want_ism, want_father = chain[target], chain[target + 1] if len(chain) > target + 1 else None
    best = None
    for ci, ctoks in enumerate(core_toks):
        if ci == owner_i: continue
        ct = cores[ci].split()
        if not ct or ct[0] != want_ism: continue
        if want_father:
            pos = [k for k, t in enumerate(ct) if t in ('بن', 'ابن')]
            if not pos or pos[0] + 1 >= len(ct) or ct[pos[0] + 1] != want_father: continue
        if era_strict(owner_i, ci, role) is False: continue
        best = ci; break
    return best

# ---------- Tier A / Tier B binding ----------
cand_cache = {}
def cand_set(i, role, idx):
    key = (i, role, idx)
    if key not in cand_cache:
        name = raw_lists[i]['t' if role == 'teacher' else 's'][idx]
        cand_cache[key] = candidates(name, i, role)
    return cand_cache[key]

edges = {}   # (student, teacher) -> provenance
def add_edge(s, t, prov):
    if s == t: return
    cur = edges.get((s, t))
    prio = {'reciprocal': 0, 'kin_resolved': 1, 'teachers_only': 2, 'students_only': 2, 'surgical_patch': 3, 'legacy_carry': 4}
    if cur is None or prio[prov] < prio[cur]: edges[(s, t)] = prov

stats = collections.Counter()
for i, lists in raw_lists.items():
    for role, key in (('teacher', 't'), ('student', 's')):
        for idx, name in enumerate(lists[key]):
            kb = kin_bind(name, i, role)
            if kb is not None:
                s, t = (i, kb) if role == 'teacher' else (kb, i)
                add_edge(s, t, 'kin_resolved'); stats['kin'] += 1
                continue
            cs = cand_set(i, role, idx)
            if not cs: stats['unbound'] += 1; continue
            # Tier A: reciprocal — some candidate v whose opposite list names i among ITS candidates
            locked = None
            for v, sc in cs:
                opp_role = 'student' if role == 'teacher' else 'teacher'
                opp_key = 's' if role == 'teacher' else 't'
                if v not in raw_lists: continue
                for jdx in range(len(raw_lists[v][opp_key])):
                    if any(ci == i for ci, _ in cand_set(v, opp_role, jdx)):
                        locked = v; break
                if locked is not None: break
            if locked is not None:
                s, t = (i, locked) if role == 'teacher' else (locked, i)
                add_edge(s, t, 'reciprocal'); stats['tierA'] += 1
                continue
            # Tier B: unique margin + strict era
            top, tops = cs[0]
            second = cs[1][1] if len(cs) > 1 else 0.0
            gate = era_strict(i, top, role)
            if (tops - second >= 0.25 and gate is True) or (gate is None and tops >= 1.4 and tops - second >= 0.25):
                s, t = (i, top) if role == 'teacher' else (top, i)
                add_edge(s, t, 'teachers_only' if role == 'teacher' else 'students_only')
                stats['tierB'] += 1
            else:
                stats['rejected'] += 1
print('binding stats:', dict(stats), '| edges so far:', len(edges))

# ---------- surgical patches + legacy carry for span-less rows ----------
g_old = {}
for l in open('graph_v49f.jsonl', encoding='utf-8'):
    o = json.loads(l); g_old[o['row']] = o
SURGICAL = set(range(9823, 9831))
for i in range(N):
    if i in raw_lists and i not in SURGICAL: continue
    prov = 'surgical_patch' if i in SURGICAL else 'legacy_carry'
    o = g_old.get(i, {})
    for t in o.get('teachers', []): add_edge(i, t, prov)
    for s in o.get('students', []): add_edge(s, i, prov)
print('edges after carry:', len(edges))

# ---------- write graph_v49g ----------
teach = collections.defaultdict(list); stud = collections.defaultdict(list)
for (s, t) in edges: teach[s].append(t); stud[t].append(s)
with open('graph_v49g.jsonl', 'w', encoding='utf-8') as f:
    for i in range(N):
        f.write(json.dumps({'row': i, 'teachers': sorted(teach.get(i, [])), 'students': sorted(stud.get(i, []))}, ensure_ascii=False) + '\n')
with open('graph_v49g_edges.jsonl', 'w', encoding='utf-8') as f:
    for (s, t), p in sorted(edges.items()):
        f.write(json.dumps({'student': s, 'teacher': t, 'prov': p}, ensure_ascii=False) + '\n')
prov_count = collections.Counter(edges.values())
print('provenance:', dict(prov_count))
empty_s = sum(1 for i in range(N) if not stud.get(i) and (rows[i].get('students_n') or 0) > 0)
empty_t = sum(1 for i in range(N) if not teach.get(i) and (rows[i].get('teachers_n') or 0) > 0)
print(f'empty students (students_n>0): {empty_s} (was 1668) | empty teachers (teachers_n>0): {empty_t} (was 1230)')
def plaus(pairs):
    ok = bad = 0
    for s, t in pairs:
        ds, dt = med(rows[s]), med(rows[t])
        if ds and dt:
            if -5 <= ds - dt <= 80: ok += 1
            else: bad += 1
    return ok, bad
ok, bad = plaus(list(edges.keys()))
print(f'era plausibility (dated edges): {ok}/{ok + bad} = {ok / max(ok + bad, 1):.3f} (legacy union ~0.85, target >0.95)')
for pair, label in (((9459, 9437), 'Malik -> al-Zuhri'), ((9596, 9148), "Hisham -> 'Urwah"), ((8883, 9437), "Ibn 'Uyayna -> al-Zuhri"), ((2432, 2398), "Shu'ba -> Qatada")):
    print('canary', label, ':', edges.get(pair, 'MISSING'))
print('al-Zuhri students in v49g:', len(stud.get(9437, [])))
json.dump({'edges': len(edges), 'provenance': dict(prov_count), 'empty_students': empty_s, 'empty_teachers': empty_t,
           'era_ok': ok, 'era_bad': bad}, open('graph_v49g_diagnostics.json', 'w'))
