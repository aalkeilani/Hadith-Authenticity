#!/usr/bin/env python3
# fit_pass2_delta.py — Hadith Authenticity Engine
# Role: Pass 2: pair-specific edge penalties (Delta_pair) fitted against the FROZEN Pass-1 posteriors. Includes the round-49 relational-qualifier guard (a scope naming 'X, brother of Y' can never bind to Y).
# Inputs: tahdhib_merged_v35e.jsonl; entity_map_v3.json; graph_e2.jsonl; fit_pass1_ent2_params/posteriors.
# Outputs: pass2_delta_pair_ent2.jsonl (222 pair records). Regression case: Sufyan ibn Husayn -> al-Zuhri Delta_mem ~ -0.64.
# Prototype origin: ~/workspace/hadith-library/prototype/fit_pass2_ent2.py
#
"""Pass 2: (a) Delta_pair residuals against the FROZEN Pass-1 v4 posterior;
(b) baseline-anchored Bradley-Terry on the cleanly-typed comparative subset.
"""
import json, time
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

t0 = time.time()
rows = [json.loads(l) for l in open('tahdhib_merged_v35e.jsonl', encoding='utf-8')]
_emap = {int(k): v for k, v in json.load(open('entity_map_v3.json', encoding='utf-8'))['row_to_entity'].items()}
_entry2ent = {}
for _i, _r in enumerate(rows):
    for _e in _r.get('entries', []):
        _entry2ent[str(_e)] = _i
def teacher_entity(tkey):
    t = str(tkey)
    if t.isdigit() and int(t) in _emap:
        return _emap[int(t)]
    return _entry2ent.get(t)
# scope teachers are NAMES in the groups: resolve via alias index over
# entity rows, preferring the student's graph_e teachers.
import re as _re, unicodedata as _ud
def _norm(s):
    s = _ud.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not _ud.combining(c))
    for a, b in {'إ':'ا','أ':'ا','آ':'ا','ة':'ه','ى':'ي','ؤ':'و','ئ':'ي'}.items(): s = s.replace(a, b)
    return _re.sub(r'\s+', ' ', _re.sub(r'[^\w\s]', ' ', s)).strip()
_tok2ent = {}
for _i, _r in enumerate(rows):
    for _t in set(_norm(_r.get('header') or '').split()):
        if len(_t) >= 3 and _t not in ('بن', 'ابن', 'ابو'):
            _tok2ent.setdefault(_t, set()).add(_i)
_graph_e = [json.loads(l) for l in open('graph_e2.jsonl', encoding='utf-8')]
_teachers_of = {g['row']: set(g['teachers']) for g in _graph_e}
def teacher_by_name(name, student_ent):
    toks = [t for t in _norm(name).split() if len(t) >= 3 and t not in ('بن', 'ابن', 'ابو', 'خاله', 'عمه')]
    if not toks:
        return None
    cand = None
    for t in toks:
        s = _tok2ent.get(t, set())
        cand = set(s) if cand is None else (cand & s or cand)
    if not cand:
        return None
    teach = _teachers_of.get(student_ent, set())
    def sc(u):
        return (3.0 if u in teach else 0.0) + len(set(_norm(rows[u].get('header') or '').split()) & set(toks))
    # round-49 (Ma'mar audit): relational-qualifier guard + head-sequence
    # bonus. A scope like 'Abd Allah b. Muslim b. Shihab, brother of
    # al-Zuhri' must bind the brother (entity exists), never the famous
    # relative named in the qualifier.
    name_toks = _norm(name).split()
    if 'اخي' in name_toks or 'اخو' in name_toks:
        first2 = [t for t in toks if len(t) >= 3][:2]
        cand = {u for u in cand
                if [t for t in _norm(rows[u].get('header') or '').split() if len(t) >= 3 and t not in ('بن', 'ابن', 'ابو')][:2] == first2}
        if not cand:
            return None
    def sc2(u):
        head = [t for t in _norm(rows[u].get('header') or '').split() if len(t) >= 3 and t not in ('بن', 'ابن', 'ابو')]
        seq = 2.0 if head[:3] == [t for t in toks if len(t) >= 3][:3] else 0.0
        return sc(u) + seq
    return max(cand, key=sc2)
par = json.load(open('fit_pass1_ent2_params.json', encoding='utf-8'))
post = json.load(open('fit_pass1_ent2_posteriors.json', encoding='utf-8'))
post_by_key = {o['entry'] + '|' + o['header'][:20]: o for o in post}
_cur_ent = [0]
EPS = 0.05
DG = np.arange(-4.0, 4.01, 0.1)

def delta_axis(axis, name):
    P = par[name]
    cut = P['cutpoints']
    crits = P['critics']
    n_levels = len(cut) + 1
    cuts_ext = np.concatenate([[-np.inf], cut, [np.inf]])
    results = []
    skipped = 0
    for _ei, r in enumerate(rows):
        _cur_ent[0] = _ei
        key = str(r.get('entry')) + '|' + (r.get('header') or '')[:20]
        o = post_by_key.get(key)
        if o is None or f'{name}_mean' not in o:
            continue
        mu, sd = o[f'{name}_mean'], max(o[f'{name}_sd'], 0.15)
        eta_grid = np.arange(mu - 3 * sd, mu + 3 * sd + 1e-9, 0.1)
        eta_w = np.exp(-0.5 * ((eta_grid - mu) / sd) ** 2)
        eta_w /= eta_w.sum()
        by_teacher = {}
        for g in r.get('groups', []):
            if g.get('scope_kind') != 'PAIR' or not g.get('grm_eligible'):
                continue
            y = g.get('obs_2d', [None, None])[axis]
            if y is None or g['critic'] not in crits:
                continue
            tkey = g.get('scope_teacher_id') or g.get('scope_teacher')
            te = teacher_entity(tkey) if tkey and str(tkey).isdigit() else None
            if te is None and tkey:
                te = teacher_by_name(str(tkey), rows.index(r) if False else _cur_ent[0])
            if te is None:
                skipped += 1
                continue
            by_teacher.setdefault(str(te), []).append((g['critic'], int(y), float(g.get('fit_weight', 1.0))))
        for tkey, obs in by_teacher.items():
            # posterior over Delta: eta_eff = eta + Delta ; integrate eta by its grid weights
            loglik = np.zeros(len(DG))
            for ck, y, w in obs:
                cp = crits[ck]
                a, b = cp['alpha'], cp['beta']
                eff = eta_grid[None, :] + DG[:, None]          # D x E
                A = cuts_ext[y + 1] - b - a * eff
                Bm = cuts_ext[y] - b - a * eff
                P = np.clip(expit(A) - expit(Bm), 0.0, 1.0)
                Prob = (1 - EPS) * P + EPS / n_levels
                loglik += w * (np.log(Prob) * eta_w[None, :]).sum(axis=1)
            logpost = loglik - 0.5 * DG ** 2                    # Delta ~ N(0, 1)
            pw = np.exp(logpost - logpost.max())
            pw /= pw.sum()
            dmean = float((pw * DG).sum())
            dsd = float(np.sqrt((pw * (DG - dmean) ** 2).sum()))
            results.append({'entry': str(r.get('entry')), 'header': r.get('header'),
                            'student_uid': _cur_ent[0], 'teacher_uid': int(tkey),
                            'teacher': tkey, 'axis': name, 'n_obs': len(obs),
                            'delta_mean': round(dmean, 3), 'delta_sd': round(dsd, 3)})
    return results, skipped

dres = []
for axis, name in ((0, 'hon'), (1, 'mem')):
    rr, sk = delta_axis(axis, name)
    dres += rr
    print(f'[delta {name}] pairs fitted: {len(rr)} (skipped unbound: {sk})')
with open('pass2_delta_pair_ent2.jsonl', 'w', encoding='utf-8') as f:
    for d in dres:
        f.write(json.dumps(d, ensure_ascii=False) + '\n')
suf = [d for d in dres if d['entry'] == '2399']
print('SUFYAN 2399 delta records:', json.dumps(suf, ensure_ascii=False)[:400])
neg = sorted(dres, key=lambda d: d['delta_mean'])[:5]
print('most negative deltas:', [(d['header'][:24], d['teacher'][:18], d['axis'], d['delta_mean']) for d in neg])

