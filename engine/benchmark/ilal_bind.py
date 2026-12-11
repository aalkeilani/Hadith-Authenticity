#!/usr/bin/env python3
# ilal_bind.py — Hadith Authenticity Engine
# Role: Benchmark chain binder: max-sum Viterbi over candidate entity sets (name match + prominence prior; attested-edge / era-feasibility potentials), label-blind. Kinship tokens resolve from the student's own header patronymic.
# Inputs: Classified 'Ilal cases; tahdhib_merged_v35e.jsonl; graph_e2.jsonl; shuhrah_index.json.
# Outputs: ilal_bound_ent2.jsonl (269 of 337 usable cases bound; hop attestation ~25%).
# Prototype origin: ~/workspace/hadith-library/prototype/ilal_bind_ent2.py
#
"""Viterbi graph-constrained chain binder (round 37).

Binds each 'Ilal chain as a max-sum path over candidate row sets:
phi_node = name match + prominence prior; psi_edge = attestation in the
110,961-edge uid graph / raw-list match / era feasibility. Label-blind:
the critic's blamed hop is never passed in. Cross-reference stubs
(deg 0, no verdicts, no lists) are excluded from candidates.
"""
import json, re, unicodedata, math
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def header_core(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    return re.split(r'[،(]', h)[0].strip()

rows = [json.loads(l) for l in open('tahdhib_merged_v35e.jsonl', encoding='utf-8')]
cores = [header_core(r.get('header') or '') for r in rows]
core_toks = [set(c.split()) for c in cores]
by_entry = {}
for _i, _r in enumerate(rows):
    for _e in (_r.get('entries') or [_r.get('entry')]):
        if _e:
            by_entry.setdefault(str(_e), []).append(_i)
shuhrah = json.load(open('shuhrah_index.json', encoding='utf-8'))
graph = {}
for l in open('graph_e2.jsonl', encoding='utf-8'):
    o = json.loads(l)
    graph[o['row']] = o
edges = set()
deg = defaultdict(int)
for i, v in graph.items():
    for t in v['teachers']:
        edges.add((i, t))
        deg[i] += 1
        deg[t] += 1
    for s in v['students']:
        edges.add((s, i))
        deg[s] += 1
        deg[i] += 1
n_verdicts = [len(r.get('groups', [])) for r in rows]
def is_stub(i):
    if rows[i].get('is_sahabi'):
        return False
    return deg.get(i, 0) == 0 and n_verdicts[i] == 0 and not (rows[i].get('teachers_n') or rows[i].get('students_n'))
STOPW = {'بن', 'ابن', 'ابو', 'ام', 'ال'}
from collections import Counter as _Counter
_alias_votes = defaultdict(_Counter)
for _oi, _v in graph.items():
    for _raws, _bounds in ((_v['teacher_names'], _v['teachers']), (_v['student_names'], _v['students'])):
        for _raw in _raws:
            _toks = {t for t in norm(_raw).split() if t not in STOPW}
            if not _toks:
                continue
            _best, _bs = None, 0
            for _b in _bounds:
                _inter = len(_toks & (core_toks[_b] - STOPW))
                if _inter > _bs:
                    _best, _bs = _b, _inter
            if _best is not None and _bs >= min(2, len(_toks)):
                _alias_votes[norm(_raw)][_best] += 1
ALIAS = {k: [u for u, _ in c.most_common(4)] for k, c in _alias_votes.items() if c}
print('surface aliases:', len(ALIAS))
ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165, 9: 180, 10: 200, 11: 225, 12: 250}
def era(r):
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)]
    if d:
        return sorted(d)[len(d) // 2]
    t = (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed')
    return ERA_MU.get(t)
ERAS = [era(r) for r in rows]

def candidates(name):
    n = norm(name)
    toks = set(n.split())
    scored = []
    if n in shuhrah:
        for e in shuhrah[n]:
            for i in by_entry.get(str(e), []):
                if str(rows[i].get('entry')):
                    scored.append((2.0, i))
    for i in ALIAS.get(n, []):
        scored.append((1.8, i))
    for i, ct in enumerate(core_toks):
        if not ct or not str(rows[i].get('entry')):
            continue
        inter = len(toks & ct)
        if inter and (toks <= ct or ct <= toks or inter >= min(len(toks), 3)):
            scored.append((inter / max(len(toks), 1), i))
    scored.sort(reverse=True)
    seen, out = set(), []
    for _, i in scored:
        if i not in seen:
            seen.add(i)
            out.append(i)
    out = out[:8]
    # conditional stub filtering: never let it empty the candidate set
    non_stubs = [i for i in out if not is_stub(i)]
    return non_stubs if non_stubs else out

def phi(i, name):
    toks = set(norm(name).split())
    ct = core_toks[i]
    inter = len(toks & ct)
    score = 2.0 * (inter / max(len(toks), 1))
    if toks <= ct or ct <= toks:
        score += 0.5
    score += 0.4 * math.log(1 + deg.get(i, 0) + 3 * n_verdicts[i])
    return score

def era_gap(student_i, teacher_i):
    es, et = ERAS[student_i], ERAS[teacher_i]
    if es is None or et is None:
        return None
    return es - et

def psi(student_i, teacher_i):
    """Transition score for hop teacher_i -> student_i."""
    if (student_i, teacher_i) in edges:
        return 3.0
    gap = era_gap(student_i, teacher_i)
    # raw-list surface match
    g = graph.get(student_i)
    raw_match = False
    if g:
        ttoks = core_toks[teacher_i]
        for nm in g['teacher_names']:
            if len(set(norm(nm).split()) & ttoks) >= 2:
                raw_match = True
                break
    if gap is not None and not (-20 <= gap <= 65):
        return -4.0
    if raw_match and (gap is None or -10 <= gap <= 55):
        return 1.5
    if gap is None or -10 <= gap <= 55:
        return 0.0
    return -1.0

KINSHIP = {'ابيه': 'father', 'جده': 'grandfather', 'عمه': 'uncle', 'اخيه': 'brother'}
def father_name(student_core, kind):
    toks = student_core.split()
    try:
        b = toks.index('بن')
    except ValueError:
        return None
    if kind == 'father':
        return ' '.join(toks[b + 1:])
    if kind == 'grandfather':
        rest = toks[b + 1:]
        try:
            b2 = rest.index('بن')
        except ValueError:
            return None
        return ' '.join(rest[b2 + 1:])
    return None

def bind_chain(names):
    # candidate sets; kinship resolved after a first pass using position 0's best
    cand = []
    for i, n in enumerate(names):
        nn = norm(n).rstrip('ح')
        if nn in KINSHIP and i > 0:
            cand.append(('KIN', KINSHIP[nn]))
        else:
            cand.append(candidates(nn))
    # resolve kinship placeholders from the previous position's top candidate
    for i, c in enumerate(cand):
        if isinstance(c, tuple):
            prev = cand[i - 1]
            if isinstance(prev, list) and prev:
                fn = father_name(cores[prev[0]], c[1])
                cand[i] = candidates(fn) if fn else []
            else:
                cand[i] = []
    if any(not c for c in cand):
        return None, 0.0
    # Viterbi: positions 0..L (0 = latest narrator / student side)
    L = len(names)
    dp = [{u: phi(u, names[0]) for u in cand[0]}]
    back = []
    for k in range(1, L):
        cur, bk = {}, {}
        for u in cand[k]:           # u is the TEACHER of position k-1
            best, arg = -1e18, None
            for v, val in dp[k - 1].items():   # v is the student at k-1
                s = val + psi(v, u)
                if s > best:
                    best, arg = s, v
            cur[u] = best + phi(u, names[k])
            bk[u] = arg
        dp.append(cur)
        back.append(bk)
    last = max(dp[L - 1], key=dp[L - 1].get)
    path = [last]
    for k in range(L - 1, 0, -1):
        path.append(back[k - 1][path[-1]])
    path.reverse()
    return path, dp[L - 1][last]

stage1 = {json.loads(l)['case']: json.loads(l) for l in open('ilal_cases_stage1.jsonl', encoding='utf-8')}
import glob as _glob
classified = []
for fn in sorted(_glob.glob('ilal_cases_classified*.jsonl')):
    classified += [json.loads(l) for l in open(fn, encoding='utf-8')]
out = []
stats = {'cases': 0, 'fully_bound': 0, 'quote_guard_fail': 0, 'hops': 0, 'hops_attested': 0}
for c in classified:
    if not c.get('usable'):
        continue
    s1 = stage1[c['case']]
    names = s1['chain_names']
    quote = norm(c.get('quote') or '')
    qtoks = set(quote.split())
    if not any(set(norm(n).split()) & qtoks for n in names):
        stats['quote_guard_fail'] += 1
        continue
    stats['cases'] += 1
    path, _ = bind_chain(names)
    if path is not None:
        stats['fully_bound'] += 1
        for k in range(len(path) - 1):
            stats['hops'] += 1
            if (path[k], path[k + 1]) in edges:
                stats['hops_attested'] += 1
    out.append({'case': c['case'], 'mode': c['mode'], 'category': c.get('category'),
                'critic': c.get('critic'), 'blamed_student_index': c.get('blamed_student_index'),
                'chain_names': names, 'bound_rows': path, 'fully_bound': path is not None,
                'quote': c.get('quote')})
print(stats)
if stats['hops']:
    print(f"hop attestation share: {stats['hops_attested']}/{stats['hops']} = {stats['hops_attested']/stats['hops']:.0%}")
with open('ilal_bound_ent2.jsonl', 'w', encoding='utf-8') as f:
    for o in out:
        f.write(json.dumps(o, ensure_ascii=False) + '\n')
print('ilal_bound_ent2.jsonl:', len(out))
