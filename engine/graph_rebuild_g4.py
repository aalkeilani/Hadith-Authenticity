#!/usr/bin/env python3
"""Item 5 Step 5A v4: graph_v49g rebuild.
Span assignment by VERIFIED candidate positions: pos_of anchors can be
mention-anchored (Malik's pointed inside another entry's students list), so
every candidate position (pos_of members + all core-key occurrences) is
scored by teachers-zone yield vs the dataset's teachers_n, and the best
verified position wins. parse_list strips parenthetical book codes.
Binding tail: Tier A/B + kin (head-filtered) + birth-aware era (from g3,
with head-token bonus in candidate scoring).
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
def med(r): return r.get('med_death')
def birth(r):
    b = r.get('birth')
    return b if isinstance(b, (int, float)) and b else None

pages = [json.loads(l) for l in open('tahdhib_pages.jsonl', encoding='utf-8')]
pages.sort(key=lambda p: p.get('sequence_num', 0))
asm = norm(' '.join(p.get('body', '') for p in pages))
print('assembly (a) len:', len(asm), flush=True)
pos_of = {int(k): v for k, v in json.load(open('spans.json', encoding='utf-8')).items()}

TEACH = ('روي عن', 'روى عن')
STUD = ('روي عنه', 'روى عنه')
ENDM = ('روي له', 'روى له', 'اخرج له')
VERDICT = ('وقال', 'قال ابو حاتم', 'قال عبد الرحمن')
def find_first(s, markers, start=0):
    best = None
    for m in markers:
        p = s.find(m, start)
        if p >= 0 and (best is None or p < best[0]): best = (p, p + len(m))
    return best
def cut_seg(seg):
    cut = len(seg)
    for e in ENDM:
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
        raw = re.sub(r'\([^)]*\)', '', raw).strip().lstrip('و').strip(' :')
        raw = re.sub(r'^(عن|من)\s+', '', raw)
        raw = re.sub(r'\s+', ' ', raw)
        if 3 <= len(raw) <= 80 and not any(w in raw for w in ('قال', 'حديث', 'سمعت', 'حرف')):
            items.append(' '.join(raw.split()[:9]))
    return items
def zones_at(p, span_end):
    sp = asm[p:span_end]
    tb = find_first(sp, TEACH)
    tseg = None
    if tb is not None:
        seg = sp[tb[1]:tb[1] + 20000]
        sb0 = find_first(seg, STUD)
        if sb0 is not None: seg = seg[:sb0[0]]
        tseg = cut_seg(seg)
    sseg = None
    sb = find_first(sp, STUD, tb[1] if tb else 0) or find_first(sp, STUD)
    if sb is not None:
        sseg = cut_seg(sp[sb[1]:sb[1] + 40000])
    return parse_list(tseg), parse_list(sseg)

# candidate positions per row, verified by zone yield
all_pos = sorted(pos_of.values())
row_span = {}
n_verified = n_posof = 0
for i in range(N):
    tn = rows[i].get('teachers_n') or 0
    sn = rows[i].get('students_n') or 0
    cands = {pos_of[m] for m in (rows[i].get('member_rows') or []) if m in pos_of}
    key = cores[i][:30]
    if len(key) >= 10:
        start = 0
        while True:
            j = asm.find(key, start)
            if j < 0: break
            cands.add(j)
            start = j + 1
            if len(cands) > 40: break
    if not cands: continue
    best = None
    for p in cands:
        k = bisect.bisect_right(all_pos, p)
        end = all_pos[k] if k < len(all_pos) else len(asm)
        tl, sl = zones_at(p, min(end, p + 60000))
        yt = len(tl) / tn if tn >= 8 else (1.0 if tl else 0.0)
        ys = len(sl) / sn if sn >= 8 else (1.0 if sl else 0.0)
        score = min(yt, 1.0) + min(ys, 1.0)
        if best is None or score > best[0]: best = (score, p, tl, sl)
    if best and best[0] >= 0.8:
        row_span[i] = best[1]
        n_verified += 1
        if best[1] in {pos_of[m] for m in (rows[i].get('member_rows') or []) if m in pos_of}: n_posof += 1
print(f'verified spans: {len(row_span)}/{N} (of which pos_of-anchored: {n_posof})', flush=True)
starts_sorted = sorted(row_span.values())
raw_lists = {}
for i, p in row_span.items():
    j = bisect.bisect_right(starts_sorted, p)
    end = starts_sorted[j] if j < len(starts_sorted) else len(asm)
    tl, sl = zones_at(p, end)
    raw_lists[i] = {'t': tl, 's': sl}
print(f'rows with lists: {len(raw_lists)} | teacher items: {sum(len(v["t"]) for v in raw_lists.values())} | student items: {sum(len(v["s"]) for v in raw_lists.values())}', flush=True)
json.dump({str(k): v for k, v in raw_lists.items()}, open('graph_g4_raw_lists.json', 'w', encoding='utf-8'), ensure_ascii=False)
# ---------- candidates (rarest-token pools) ----------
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
    toks = {t for t in norm(name).split() if t not in STOP}
    toks.discard('')
    if not toks: return []
    pools = []
    for t in toks:
        p = set(tok2rows.get(t, set()))
        if t.startswith('ال'): p |= tok2rows.get(t[2:], set())
        pools.append((len(p), p))
    pools.sort(key=lambda x: x[0])
    cand = set()
    for _, p in pools[:2]: cand |= p
    if len(cand) > 600:
        cand = set()
        for _, p in pools: cand |= p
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
        _ht = norm(name).split()
        if _ht and cores[ci].split() and _ht[0] == cores[ci].split()[0]: score += 0.5
        ce = ERAS[ci]
        if oe and ce:
            gap = (oe - ce) if role == 'teacher' else (ce - oe)
            if -25 <= gap <= 75: score += 0.4
            elif gap < -60 or gap > 110: score -= 0.8
        out.append((ci, score))
    out.sort(key=lambda x: -x[1])
    return [(ci, s) for ci, s in out if s >= 0.6]

def era_strict(owner_i, ci, role):
    """Birth-aware strict gate. True/False when decidable, None when not."""
    stu, tea = (owner_i, ci) if role == 'teacher' else (ci, owner_i)
    ds, dt = med(rows[stu]), med(rows[tea])
    bs = birth(rows[stu])
    if ds and dt:
        if -5 <= ds - dt <= 60: return True
        if bs and bs + 4 <= dt <= ds + 5: return True
        if ds - (bs or ds) >= 75 and ds - dt <= 85: return True
        return False
    eo, ec = ERAS[stu], ERAS[tea]
    if eo and ec:
        return -10 <= eo - ec <= 55
    return None

# ---------- kin resolution (as v1) ----------
KIN_RE = re.compile(r'^(ابيه|اباه|ابي|جده|جد|عمه|خاله|اخيه|امه|ابنه|ابن اخيه)\s*(.*)$')
def nasab_chain(owner_i):
    toks = cores[owner_i].split()
    chain, expect = [], True
    for t in toks:
        if t in ('بن', 'ابن'): expect = True; continue
        if expect: chain.append(t); expect = False
    return chain
def kin_bind(item, owner_i, role):
    m = KIN_RE.match(norm(item))
    if not m: return None
    kind, rest = m.group(1), m.group(2).strip()
    if rest:
        cs = candidates(rest, owner_i, role)
        head = norm(rest).split()[0] if norm(rest).split() else None
        for ci, _s in cs:
            if head and cores[ci].split() and cores[ci].split()[0] != head: continue
            if era_strict(owner_i, ci, role) is not False: return ci
        return None
    chain = nasab_chain(owner_i)
    target = None
    if kind in ('ابيه', 'اباه', 'ابي') and len(chain) >= 2: target = 1
    elif kind in ('جده', 'جد') and len(chain) >= 3: target = 2
    if target is None: return None
    want_ism = chain[target]
    want_father = chain[target + 1] if len(chain) > target + 1 else None
    for ci in range(N):
        if ci == owner_i: continue
        ct = cores[ci].split()
        if not ct or ct[0] != want_ism: continue
        if want_father:
            pos = [k for k, t in enumerate(ct) if t in ('بن', 'ابن')]
            if not pos or pos[0] + 1 >= len(ct) or ct[pos[0] + 1] != want_father: continue
        if era_strict(owner_i, ci, role) is False: continue
        return ci
    return None

# ---------- Tier A / Tier B ----------
cand_cache = {}
def cand_set(i, role, idx):
    key = (i, role, idx)
    if key not in cand_cache:
        name = raw_lists[i]['t' if role == 'teacher' else 's'][idx]
        cand_cache[key] = candidates(name, i, role)
    return cand_cache[key]

edges = {}
def add_edge(s, t, prov):
    if s == t: return
    prio = {'reciprocal': 0, 'kin_resolved': 1, 'teachers_only': 2, 'students_only': 2, 'surgical_patch': 3, 'legacy_carry': 4}
    cur = edges.get((s, t))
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
            locked = None
            for v, sc in cs:
                opp_role = 'student' if role == 'teacher' else 'teacher'
                opp_key = 's' if role == 'teacher' else 't'
                if v not in raw_lists: continue
                hit = False
                for jdx in range(len(raw_lists[v][opp_key])):
                    if any(ci == i for ci, _ in cand_set(v, opp_role, jdx)): hit = True; break
                if hit: locked = v; break
            if locked is not None:
                s, t = (i, locked) if role == 'teacher' else (locked, i)
                add_edge(s, t, 'reciprocal'); stats['tierA'] += 1
                continue
            top, tops = cs[0]
            second = cs[1][1] if len(cs) > 1 else 0.0
            gate = era_strict(i, top, role)
            if (tops - second >= 0.25 and gate is True) or (gate is None and tops >= 1.4 and tops - second >= 0.25):
                s, t = (i, top) if role == 'teacher' else (top, i)
                add_edge(s, t, 'teachers_only' if role == 'teacher' else 'students_only')
                stats['tierB'] += 1
            else: stats['rejected'] += 1
print('binding stats:', dict(stats), '| edges so far:', len(edges), flush=True)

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
print('edges after carry:', len(edges), flush=True)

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
ok = bad = 0
for s, t in edges:
    ds, dt = med(rows[s]), med(rows[t])
    if ds and dt:
        if -5 <= ds - dt <= 80: ok += 1
        else: bad += 1
print(f'era plausibility (dated edges): {ok}/{ok + bad} = {ok / max(ok + bad, 1):.3f} (legacy union ~0.85, target >0.95)')
for pair, label in (((9459, 9437), 'Malik -> al-Zuhri'), ((9596, 9148), "Hisham -> 'Urwah"), ((8883, 9437), "Ibn 'Uyayna -> al-Zuhri"), ((2432, 2398), "Shu'ba -> Qatada")):
    print('canary', label, ':', edges.get(pair, 'MISSING'))
print('al-Zuhri students in v49g:', len(stud.get(9437, [])))
# worklist shrinkage
f60 = json.load(open('six_books_fused_v60.json', encoding='utf-8'))
fA = json.load(open('musnad_ahmad_scored_v3.json', encoding='utf-8'))
hopcount = collections.Counter()
def eat(chains):
    for ch in chains:
        bb = [x for x in ch if x is not None]
        for k in range(len(bb) - 1): hopcount[(bb[k], bb[k + 1])] += 1
for book, units in f60['units'].items():
    for u in units: eat(u.get('bound_chains') or [])
for u in fA['units']['ahmad']: eat(u.get('bound_chains') or [])
work = sum(1 for (s, t), c in hopcount.items() if c >= 5 and (s, t) not in edges)
print(f'>=5 co-transmission worklist vs v49g: {work} (was 3717 vs v49f union)')
json.dump({'edges': len(edges), 'provenance': dict(prov_count), 'empty_students': empty_s, 'empty_teachers': empty_t,
           'era_ok': ok, 'era_bad': bad, 'worklist_ge5': work}, open('graph_v49g_diagnostics.json', 'w'))
