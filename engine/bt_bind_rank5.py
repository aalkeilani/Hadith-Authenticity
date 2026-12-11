"""Step 2: bind the direction-locked BT re-extraction to row_uids and fit
Bradley-Terry v6 (round 57 hub fix + bleed quarantine + swallow gate) — global pi + per-hub scoped pi.

Binding rules (round 40): subject anchoring (a missing side, or a bare
name matching the host biography's header, binds to the subject row);
hub bound preferring rows whose students include a bound winner; peers
bound preferring the hub's student list; unscoped pairs also projected
onto shared teachers at weight 0.5. Superlative expansion weight
min(1, 5/M_students) (round 34).
"""
import json, re, unicodedata
from collections import defaultdict
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = s.replace('إ', 'ا').replace('أ', 'ا').replace('آ', 'ا').replace('ة', 'ه')
    s = s.replace('ى', 'ي').replace('ؤ', 'و').replace('ئ', 'ي')
    return re.sub(r'\s+', ' ', re.sub(r'[^\w\s]', ' ', s)).strip()

def core(r):
    h = norm(r.get('header') or '')
    h = re.sub(r'^(بن |ابن )', '', h)
    return h

rows = [json.loads(l) for l in open('tahdhib_merged_v49e2_clean.jsonl', encoding='utf-8')]
N = len(rows)
graph = [json.loads(l) for l in open('graph_e3.jsonl', encoding='utf-8')]
students_of = defaultdict(set)
teachers_of = defaultdict(set)
_bleed = set(json.load(open('graph_bleed_suspects2.json', encoding='utf-8')))
for g in graph:
    if g['row'] in _bleed:
        continue  # round 57: span-bleed suspects contribute NO edges of
        # their own; inbound edges from healthy records still count.
    for s in g['students']:
        students_of[g['row']].add(s)
    for t in g['teachers']:
        teachers_of[g['row']].add(t)
        students_of[t].add(g['row'])  # 'students' field is unreliable
        # (al-Zuhri lists 0); the operative direction is teachers, inverted.

# alias index: token -> rows (headers, taqrib names, raw list strings)
tok2rows = defaultdict(set)
def add_alias(uid, text):
    toks = set(norm(text).split()) - {'بن', 'ابن', 'ابو', 'ال'}
    for t in toks:
        if len(t) >= 3:
            tok2rows[t].add(uid)
for i, r in enumerate(rows):
    add_alias(i, r.get('header') or '')
    tq = (r.get('taqrib') or {}).get('name')
    if tq:
        add_alias(i, tq)
for g in graph:
    uid = g['row']
    for nm in g.get('teacher_names', []):
        add_alias(uid, nm)
    for nm in g.get('student_names', []):
        add_alias(uid, nm)

entry_rows = defaultdict(list)
for i, r in enumerate(rows):
    if r.get('entry'):
        entry_rows[str(r['entry'])].append(i)

def bind_candidates(name, prefer=None, subject=None):
    """Return [(score, uid)] sorted desc, or []."""
    if not name:
        return []
    toks = [t for t in norm(name).split() if len(t) >= 3 and t not in ('بن', 'ابن', 'ابو', 'ال')]
    if not toks:
        return []
    cand = None
    for t in toks:
        s = tok2rows.get(t, set())
        cand = set(s) if cand is None else (cand & s if cand & s else cand)
        if not cand:
            cand = set(s)
    if not cand:
        return []
    def score(u):
        sc = len(set(norm(rows[u].get('header') or '').split()) & set(toks)) * 2.0
        if prefer and u in prefer:
            sc += 3.0
        if subject is not None and u == subject:
            sc += 4.0
        sc += 0.2 * np.log1p(len(students_of.get(u, ())))
        return sc
    return sorted(((score(u), u) for u in cand), reverse=True)

def bind_name(name, prefer=None, subject=None):
    c = bind_candidates(name, prefer, subject)
    return c[0][1] if c else None

inputs = {}
for s in range(1, 9):
    for l in open(f'bt_shard_{s}.jsonl', encoding='utf-8'):
        d = json.loads(l)
        inputs[d['idx']] = d
results = []
for s in range(1, 9):
    results += [json.loads(l) for l in open(f'bt_shard_{s}_results.jsonl', encoding='utf-8')]

pairs = []   # (winner_uid, loser_uid, weight, hub_uid|None, kind)
stats = defaultdict(int)
for rec in results:
    mode = rec['mode']
    if mode == 'NONE':
        stats['none'] += 1
        continue
    inp = inputs[rec['idx']]
    subj_rows = entry_rows.get(str(inp.get('entry') or ''), [])
    subject = subj_rows[0] if len(subj_rows) == 1 else None
    hub = None
    if rec.get('hub_name'):
        pass  # hub chosen below with eligibility gate
        # provisional side binding to choose the hub by student overlap
        prov = set()
        for nm in (rec.get('winners') or []) + (rec.get('losers') or []):
            u = bind_name(nm, subject=subject)
            if u is not None:
                prov.add(u)
        hc = bind_candidates(rec.get('hub_name'))
        # round 57: swallow gate — a tamyiiz stub carrying a giant
        # student list has absorbed a neighbour's biography (entries
        # 3933/3934 inside 3932); it may not serve as a hub.
        hc = [(sc, u) for sc, u in hc
              if not (('تمييز' in (rows[u].get('header') or '')) and (rows[u].get('students_n') or 0) >= 40)]
        if hc:
            def hub_key(item):
                sc, u = item
                return (len(students_of.get(u, set()) & prov), sc)
            hub = max(hc, key=hub_key)[1]
    prefer = students_of.get(hub, set()) if hub is not None else None
    def side(names, other_bound):
        out = []
        for nm in names:
            u = bind_name(nm, prefer=prefer, subject=subject)
            if u is None and subject is not None:
                # bare ism / pronoun-like short forms anchor to the subject
                if len(norm(nm).split()) <= 2:
                    u = subject
                    stats['subject_anchor'] += 1
            if u is not None:
                out.append(u)
        return out
    winners = side(rec.get('winners') or [], None)
    losers = side(rec.get('losers') or [], None)
    if mode in ('PAIRWISE', 'EQUAL'):
        if not winners and subject is not None and losers:
            winners = [subject]; stats['subject_imputed_winner'] += 1
        if not losers and subject is not None and winners and mode == 'PAIRWISE':
            losers = [subject]; stats['subject_imputed_loser'] += 1
        if not winners or not losers:
            stats['pair_dropped_oneside'] += 1
            continue
        for w in winners:
            for l in losers:
                if w == l:
                    continue
                if mode == 'EQUAL':
                    pairs.append((w, l, 0.5, hub, 'equal'))
                    pairs.append((l, w, 0.5, hub, 'equal'))
                else:
                    pairs.append((w, l, 1.0, hub, 'pairwise'))
                    if hub is None:
                        shared = teachers_of.get(w, set()) & teachers_of.get(l, set())
                        for u in list(shared)[:3]:
                            pairs.append((w, l, 0.5, u, 'projected'))
        stats['pair_records'] += 1
    elif mode == 'SUPERLATIVE':
        if not winners:
            if subject is not None:
                winners = [subject]; stats['subject_imputed_winner'] += 1
            else:
                stats['super_dropped'] += 1
                continue
        if hub is None:
            for w in winners:
                pairs.append((w, -1, 0.35, None, 'super_global'))  # vs baseline only
            stats['super_unscoped'] += 1
            continue
        peers = [u for u in students_of.get(hub, set()) if u not in winners]
        M = max(1, len(students_of.get(hub, set())))
        wgt = min(1.0, 5.0 / M)
        for w in winners:
            for p in peers:
                pairs.append((w, p, wgt, hub, 'superlative'))
        stats['super_records'] += 1

real = [p for p in pairs if p[1] >= 0]
json.dump(pairs, open('bt_pairs_ent8.json', 'w', encoding='utf-8'))
print('pairs by kind:', dict(Counter := __import__('collections').Counter(p[4] for p in pairs)))
print('binding stats:', dict(stats))
print('real pairs:', len(real))

def fit_bt(pair_list, prior_mu=None, prior_w=0.0):
    ids = sorted({p[0] for p in pair_list} | {p[1] for p in pair_list if p[1] >= 0})
    idx = {e: i for i, e in enumerate(ids)}
    W = np.array([idx[p[0]] for p in pair_list if p[1] >= 0])
    L = np.array([idx[p[1]] for p in pair_list if p[1] >= 0])
    WT = np.array([p[2] for p in pair_list if p[1] >= 0])
    base_wins = [(idx[p[0]], p[2]) for p in pair_list if p[1] == -1]
    ALPHA0 = 0.35
    win_ct = np.bincount(W, weights=WT, minlength=len(ids))
    lose_ct = np.bincount(L, weights=WT, minlength=len(ids))
    for i, w in base_wins:
        win_ct[i] += w / ALPHA0  # fold explicit baseline wins into pseudo-count scale
    mu = np.zeros(len(ids))
    if prior_mu:
        for e, i in idx.items():
            mu[i] = prior_mu.get(str(e), 0.0)
    def negll(pi):
        diff = pi[W] - pi[L]
        ll = -(WT * np.logaddexp(0, -diff)).sum()
        ll += (ALPHA0 * win_ct * (-np.logaddexp(0, -pi))).sum()
        ll += (ALPHA0 * lose_ct * (-np.logaddexp(0, pi))).sum()
        ll += -0.5 * ((pi - mu) ** 2).sum() * (1.0 + prior_w)
        s = WT * expit(-diff)
        g = np.zeros_like(pi)
        np.add.at(g, W, s); np.add.at(g, L, -s)
        g += ALPHA0 * win_ct * expit(-pi)
        g += -ALPHA0 * lose_ct * expit(pi)
        g += -(pi - mu) * (1.0 + prior_w)
        return -ll, -g
    res = minimize(negll, mu.copy(), jac=True, method='L-BFGS-B', options={'maxiter': 300})
    return {ids[i]: round(float(res.x[i]), 3) for i in range(len(ids))}

# round-44: dedupe cloned pairs on (hub, winner, loser), max weight wins
_best = {}
for _p in pairs:
    _k = (_p[3], _p[0], _p[1])
    if _k not in _best or _p[2] > _best[_k][2]:
        _best[_k] = _p
pairs = list(_best.values())
print('pairs after entity dedupe:', len(pairs))
pi_global = fit_bt(pairs)
print('pi_global coverage:', len(pi_global), 'narrators')
scoped_pairs = defaultdict(list)
for p in pairs:
    if p[3] is not None and p[1] >= 0:
        scoped_pairs[p[3]].append(p)
pi_scoped = {}
for hub, plist in scoped_pairs.items():
    if len(plist) >= 1:
        pi_scoped[str(hub)] = fit_bt(plist, prior_mu=pi_global, prior_w=1.0)
print('scoped hubs fitted:', len(pi_scoped))
json.dump({'pi_global': {str(k): v for k, v in pi_global.items()},
           'pi_scoped': pi_scoped,
           'n_pairs': len(real), 'stats': dict(stats)},
          open('pass2_bt_rank5.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
top = sorted(pi_global.items(), key=lambda kv: -kv[1])[:6]
print('top pi:', [(rows[k].get('header', '')[:28], v) for k, v in top])
