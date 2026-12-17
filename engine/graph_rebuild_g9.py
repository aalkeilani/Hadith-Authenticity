#!/usr/bin/env python3
"""Item E (round E1, Claude Code, for review by Antigravity): graph_v49g3 rebuild.
= graph_rebuild_g8.py (graph_v49g2) with three rule changes, nothing else:
  E1-a  input tahdhib_merged_v49ksb.jsonl = v49ks with births sanitized by
        itemE_birth_sanitize.py (10 «U عشرة ومئة» births 1001-1009 -> 111-119;
        9 births at/after death or > 400 -> None);
  E1-b  era_strict rule 3 (long-lived student, birth known) gets rule 2's bounds:
        -5 <= ds - dt and bs + 4 <= dt. Unbounded it admitted 331 role-reversed edges in g2
        (student dying decades before his teacher), and with corrected births it admitted
        teachers who died before the student's birth (found in review E1);
  E1-c  deterministic token-pool order in candidates() (ties in pool size broken by the
        token). g8 output depended on PYTHONHASHSEED through the iteration order of a set of
        strings (~90 edges churn between runs). Equal candidate scores keep the int-set order,
        which does not depend on the hash seed (sorting those by row id instead moved ~1,400
        edges for no principled gain; measured and rejected).
Outputs: graph_v49g3.jsonl, graph_v49g3_edges.jsonl, graph_v49g3_diagnostics.json,
graph_g9_raw_lists.json. Other inputs as g8 (asm_c.txt, spans_c.json, graph_v49f.jsonl,
item5_pointer_audit_ge10.jsonl, six_books_fused_v60.json, musnad_ahmad_scored_v3.json).

g8 docstring (Item 5 Step 5A v5: graph_v49g rebuild) follows.
Span architecture (each piece verified separately):
- assembly (c) raw text; spans_c's 8,180 shape-A starts are the boundary set
  (high precision, census-verified);
- spans_c starts are assigned to rows by two-pointer order alignment with
  NORMALIZED core prefix matching (snippets are ~55-char truncations of the
  header, so prefix — not equality — in a single normalized space);
- rows still span-less (B/C/D headers) get a normalized-core window search
  in (c) between their assigned neighbours' starts; accepted finds join the
  boundary set;
- zones extracted on raw spans with dual-form markers; parse_list strips
  parenthetical book codes; binding tail from g4.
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
    h = re.split(r'[،(]', h)[0].strip()
    return h.split(' ايضا')[0].strip()

rows = [json.loads(l) for l in open('tahdhib_merged_v49ksb.jsonl', encoding='utf-8')]
N = len(rows)
cores = [core(r.get('header') or '') for r in rows]
MERGED = {i: r['merged_into'] for i, r in enumerate(rows) if r.get('merged_into')}
def unmerge(i): return MERGED.get(i, i)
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

asm = open('asm_c.txt', encoding='utf-8').read()
asm_n = norm(asm)
print('assembly (c):', len(asm), '| normalized:', len(asm_n), flush=True)
spans_c = json.load(open('spans_c.json', encoding='utf-8'))['spans']
span_pts = sorted((int(st), core(snip)) for _, st, snip in spans_c)
print('spans_c boundaries:', len(span_pts), flush=True)

def prefix_match(a, b):
    m = min(len(a), len(b))
    if m < 20: return False
    return a[:m] == b[:m]

row_span = {}
si = 0
for i in range(N):
    if i in MERGED: continue
    c = cores[i]
    found = None
    for k in range(si, min(si + 16, len(span_pts))):
        if prefix_match(c, span_pts[k][1]):
            found = k; break
    if found is not None:
        row_span[i] = span_pts[found][0]
        si = found + 1
print(f'spans assigned (alignment, normalized prefix): {len(row_span)}/{N}', flush=True)

# window search in normalized (c) for the rest; positions mapped back are
# unnecessary — zones are extracted from the normalized text directly.
assigned = sorted(row_span.items())
akeys = [i for i, _ in assigned]
# NOTE: row_span values are RAW (c) offsets; for searching we need normalized
# offsets. Build a raw->norm offset map only around assigned anchors is
# complex; instead search the normalized text globally per missing row but
# bounded by the normalized positions of neighbouring rows' cores.
norm_pos = {}
for i, p in assigned:
    j = asm_n.find(cores[i][:40])
    if j >= 0: norm_pos[i] = j
nkeys = sorted(norm_pos.items())
nk = [i for i, _ in nkeys]
row_span_n = dict(norm_pos)
for i in range(N):
    if i in row_span_n or i in MERGED: continue
    c = cores[i]
    if len(c) < 12: continue
    k = bisect.bisect_left(nk, i)
    lo = nkeys[k - 1][1] if k > 0 else 0
    hi = nkeys[k][1] if k < len(nkeys) else len(asm_n)
    j = asm_n.find(c[:60], lo, hi)
    if j < 0 and len(c) > 30: j = asm_n.find(c[:30], lo, hi)
    if j >= 0: row_span_n[i] = j
print(f'spans in normalized space: {len(row_span_n)}/{N}', flush=True)
starts_sorted = sorted(row_span_n.values())
def span_of(i):
    p = row_span_n.get(i)
    if p is None: return None
    j = bisect.bisect_right(starts_sorted, p)
    end = starts_sorted[j] if j < len(starts_sorted) else len(asm_n)
    return asm_n[p:end]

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

raw_lists = {}
for i in range(N):
    p = row_span_n.get(i)
    if p is None: continue
    sp = asm_n[p:p + 60000]
    tb = find_first(sp, TEACH)
    if tb is not None and tb[0] > 3000: tb = None
    tseg = None
    if tb is not None:
        seg = sp[tb[1]:tb[1] + 20000]
        sb0 = find_first(seg, STUD)
        if sb0 is not None: seg = seg[:sb0[0]]
        tseg = cut_seg(seg)
    sseg = None
    sb = find_first(sp, STUD, tb[1] if tb else 0)
    if sb is None and tb is None:
        sb = find_first(sp, STUD)
        if sb is not None and sb[0] > 3000: sb = None
    if sb is not None:
        sseg = cut_seg(sp[sb[1]:sb[1] + 40000])
    raw_lists[i] = {'t': parse_list(tseg), 's': parse_list(sseg)}
print(f'rows with lists: {len(raw_lists)} | teacher items: {sum(len(v["t"]) for v in raw_lists.values())} | student items: {sum(len(v["s"]) for v in raw_lists.values())}', flush=True)
json.dump({str(k): v for k, v in raw_lists.items()}, open('graph_g9_raw_lists.json', 'w', encoding='utf-8'), ensure_ascii=False)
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
        pools.append((len(p), p, t))
    pools.sort(key=lambda x: (x[0], x[2]))   # Item E: deterministic tie-break (token)
    cand = set()
    for _, p, _t in pools[:2]: cand |= p
    if len(cand) > 600:
        cand = set()
        for _, p, _t in pools: cand |= p
    if len(toks) == 1:
        x = next(iter(toks))
        cand = {ci for ci in cand if not (lambda ct: len(ct) >= 2 and ct[0] in ('ابو', 'ام', 'ابن') and ct[1] == x)(cores[ci].split())}
    oe = ERAS[owner_i]
    out = []
    for ci in cand:
        if ci == owner_i or ci in MERGED: continue
        ct = core_toks[ci] - STOP
        inter = len(toks & ct)
        if inter < min(2, len(toks)): continue
        score = inter / max(len(toks), 1)
        _nseq = [t.replace('ابن', 'بن') for t in norm(name).split()]
        _cseq = [t.replace('ابن', 'بن') for t in cores[ci].split()]
        _pfx = 0
        for _a, _b in zip(_nseq, _cseq):
            if _a == _b: _pfx += 1
            else: break
        score += 0.06 * min(_pfx, 6)
        if ci <= 9830: score += 0.02
        if toks <= core_toks[ci] or ct <= toks: score += 0.5
        _ht = norm(name).split()
        if _ht and cores[ci].split() and _ht[0] == cores[ci].split()[0]: score += 0.5
        ce = ERAS[ci]
        if oe and ce:
            gap = (oe - ce) if role == 'teacher' else (ce - oe)
            if -25 <= gap <= 75: score += 0.4
            elif gap < -60 or gap > 110: score -= 0.8
        out.append((ci, score))
    out.sort(key=lambda x: -x[1])   # ties keep the (hash-seed-independent) int-set order
    return [(ci, s) for ci, s in out if s >= 0.6]

def era_strict(owner_i, ci, role, relax=False):
    """Birth-aware strict gate. True/False when decidable, None when not.
    relax (Tier A only): unknown student birth + death-gap <= 85 passes —
    the long-lived child-hearer case (Ibn Uyayna b. unknown in dataset,
    d. 198, heard al-Zuhri d. 124); reciprocal attestation is the evidence."""
    stu, tea = (owner_i, ci) if role == 'teacher' else (ci, owner_i)
    ds, dt = med(rows[stu]), med(rows[tea])
    bs = birth(rows[stu])
    if ds and dt:
        if -5 <= ds - dt <= 60: return True
        if bs and bs + 4 <= dt <= ds + 5: return True
        # E1-b: rule 3 (long-lived student, birth known) must respect the same bounds as rule 2:
        # the teacher died after the student was ~4 (bs + 4 <= dt) and not long after him
        # (-5 <= ds - dt). Unbounded, it admitted role reversals and teachers who died before
        # the student was born (al-Walid ibn Muslim b. 119 <- Sa'id ibn Yasar d. 117).
        if bs and ds - bs >= 75 and bs + 4 <= dt and -5 <= ds - dt <= 85: return True
        if relax and bs is None and -5 <= ds - dt <= 85: return True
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
        if ci == owner_i or ci in MERGED: continue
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
                if sc < cs[0][1] - 0.1: break
                if era_strict(i, v, role, relax=True) is False: continue
                opp_role = 'student' if role == 'teacher' else 'teacher'
                opp_key = 's' if role == 'teacher' else 't'
                if v not in raw_lists: continue
                hit = False
                for jdx in range(len(raw_lists[v][opp_key])):
                    oc = cand_set(v, opp_role, jdx)
                    if oc and oc[0][0] == i: hit = True; break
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
    if i in MERGED: continue
    if i in raw_lists and i not in SURGICAL: continue
    prov = 'surgical_patch' if i in SURGICAL else 'legacy_carry'
    o = g_old.get(i, {})
    def carry_ok(s, t):
        if prov == 'surgical_patch': return True
        ds, dt = med(rows[s]), med(rows[t])
        if ds and dt and not (-5 <= ds - dt <= 80): return False
        return True
    for t in o.get('teachers', []):
        t = unmerge(t)
        if t != i and carry_ok(i, t): add_edge(i, t, prov)
    for s in o.get('students', []):
        s = unmerge(s)
        if s != i and carry_ok(s, i): add_edge(s, i, prov)
print('edges after carry:', len(edges), flush=True)

# ---------- Step 5D targeted list-resolution pass (round 107) ----------
def name_matches(item, target):
    toks = set(norm(item).split()) - {'بن', 'ابن', 'ابو', 'ام', 'ال'}
    if not toks: return False
    ct = core_toks[target]
    inter = len(toks & ct)
    return (inter >= min(2, len(toks)) and inter >= 2) or (len(toks) == 1 and toks <= ct)
res_counts = collections.Counter()
for l in open('item5_pointer_audit_ge10.jsonl', encoding='utf-8'):
    o = json.loads(l)
    if o['class'] == 'C_absent_from_both_lists': continue
    s, t = unmerge(o['student']), unmerge(o['teacher'])
    if s == t or (s, t) in edges: continue
    bound = False
    if s in raw_lists:
        for item in raw_lists[s]['t']:
            if not name_matches(item, t): continue
            cs = candidates(item, s, 'teacher')
            if any(ci == t for ci, _ in cs) and era_strict(s, t, 'teacher', relax=True) is not False:
                bound = True; break
    if not bound and t in raw_lists:
        for item in raw_lists[t]['s']:
            if not name_matches(item, s): continue
            cs = candidates(item, t, 'student')
            if any(ci == s for ci, _ in cs) and era_strict(t, s, 'student', relax=True) is not False:
                bound = True; break
    if bound:
        add_edge(s, t, 'list_resolved'); res_counts[o['class']] += 1
    else: res_counts[o['class'] + '_unresolved'] += 1
print('5D resolution pass:', dict(res_counts), flush=True)

teach = collections.defaultdict(list); stud = collections.defaultdict(list)
for (s, t) in edges: teach[s].append(t); stud[t].append(s)
with open('graph_v49g3.jsonl', 'w', encoding='utf-8') as f:
    for i in range(N):
        f.write(json.dumps({'row': i, 'teachers': sorted(teach.get(i, [])), 'students': sorted(stud.get(i, []))}, ensure_ascii=False) + '\n')
with open('graph_v49g3_edges.jsonl', 'w', encoding='utf-8') as f:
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
           'era_ok': ok, 'era_bad': bad, 'worklist_ge5': work}, open('graph_v49g3_diagnostics.json', 'w'))
