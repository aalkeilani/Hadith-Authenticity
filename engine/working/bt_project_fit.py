"""Project row-space BT pairs to entities, dedupe on (hub, winner, loser),
and refit BT (global + scoped) in entity space -> pass2_bt_ent.json."""
import json
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from collections import defaultdict

emap = {int(k): v for k, v in json.load(open('entity_map_v2.json', encoding='utf-8'))['row_to_entity'].items()}
pairs = json.load(open('bt_pairs_row.json', encoding='utf-8'))
best = {}
for (w, l, wt, hub, kind) in pairs:
    we = emap.get(w)
    le = emap.get(l) if l >= 0 else -1
    he = emap.get(hub) if hub is not None else None
    if we is None or le is None or (le >= 0 and we == le):
        continue
    key = (he, we, le)
    prio = {'pairwise': 3, 'equal': 2, 'projected': 2, 'superlative': 1, 'super_global': 0}[kind]
    if key not in best or (prio, wt) > (best[key][0], best[key][1]):
        best[key] = (prio, wt, kind)
epairs = [(we, le, wt, he, kind) for (he, we, le), (prio, wt, kind) in best.items()]
print('entity pairs after dedupe:', len(epairs))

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
        win_ct[i] += w / ALPHA0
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

pi_global = fit_bt(epairs)
scoped = defaultdict(list)
for p in epairs:
    if p[3] is not None and p[1] >= 0:
        scoped[p[3]].append(p)
pi_scoped = {}
for hub, plist in scoped.items():
    if len(plist) >= 1:
        pi_scoped[str(hub)] = fit_bt(plist, prior_mu=pi_global, prior_w=1.0)
print('entity pi coverage:', len(pi_global), '| scoped hubs:', len(pi_scoped))
json.dump({'pi_global': {str(k): v for k, v in pi_global.items()}, 'pi_scoped': pi_scoped,
           'n_pairs': len(epairs)},
          open('pass2_bt_ent.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
