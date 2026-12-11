#!/usr/bin/env python3
"""Pass 2: (a) Delta_pair residuals against the FROZEN Pass-1 v4 posterior;
(b) baseline-anchored Bradley-Terry on the cleanly-typed comparative subset.
"""
import json, time
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

t0 = time.time()
rows = [json.loads(l) for l in open('tahdhib_merged_v32f.jsonl', encoding='utf-8')]
par = json.load(open('fit_pass1d_params.json', encoding='utf-8'))
post = json.load(open('fit_pass1e_posteriors.json', encoding='utf-8'))
post_by_key = {o['entry'] + '|' + o['header'][:20]: o for o in post}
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
    for r in rows:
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
            if not tkey:
                skipped += 1
                continue
            by_teacher.setdefault(str(tkey), []).append((g['critic'], int(y), float(g.get('fit_weight', 1.0))))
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
                            'teacher': tkey, 'axis': name, 'n_obs': len(obs),
                            'delta_mean': round(dmean, 3), 'delta_sd': round(dsd, 3)})
    return results, skipped

dres = []
for axis, name in ((0, 'hon'), (1, 'mem')):
    rr, sk = delta_axis(axis, name)
    dres += rr
    print(f'[delta {name}] pairs fitted: {len(rr)} (skipped unbound: {sk})')
with open('pass2_delta_pair_v32.jsonl', 'w', encoding='utf-8') as f:
    for d in dres:
        f.write(json.dumps(d, ensure_ascii=False) + '\n')
suf = [d for d in dres if d['entry'] == '2399']
print('SUFYAN 2399 delta records:', json.dumps(suf, ensure_ascii=False)[:400])
neg = sorted(dres, key=lambda d: d['delta_mean'])[:5]
print('most negative deltas:', [(d['header'][:24], d['teacher'][:18], d['axis'], d['delta_mean']) for d in neg])

# ---------------- Bradley-Terry (baseline-anchored) ----------------
bt = [json.loads(l) for l in open('bt_merged.jsonl', encoding='utf-8')]
TYPED = {'PAIRWISE', 'SUPERLATIVE_RANK', 'COMPARATIVE_RANK', 'COMPARATIVE_RANK_QA'}
wins = []          # (winner_entry, loser_entry)
held_out = 0
superlatives = 0
for d in bt:
    if d['type'] not in TYPED or not d.get('entry') or not d.get('over_student_id'):
        held_out += 1
        continue
    if d['type'] == 'SUPERLATIVE_RANK':
        superlatives += 1
        continue  # teacher context unbound in stream; counted, not expanded
    wins.append((str(d['entry']), str(d['over_student_id'])))
print(f'BT: usable pairwise={len(wins)} superlative-unexpanded={superlatives} held-out={held_out}')
ids = sorted({a for w in wins for a in w})
idx = {e: i for i, e in enumerate(ids)}
W = np.array([idx[a] for a, b in wins])
L = np.array([idx[b] for a, b in wins])
ALPHA0 = 0.35
win_ct = np.bincount(W, minlength=len(ids))
lose_ct = np.bincount(L, minlength=len(ids))
def negll(pi):
    diff = pi[W] - pi[L]
    ll = -np.logaddexp(0, -diff).sum()
    ll += (ALPHA0 * win_ct * (-np.logaddexp(0, -pi))).sum()       # pseudo-wins over base 0
    ll += (ALPHA0 * lose_ct * (-np.logaddexp(0, pi))).sum()       # pseudo-losses vs base 0
    ll += -0.5 * (pi ** 2).sum()                                  # N(0,1) shrinkage
    # gradient of ll (we return -ll, -dll):
    s = expit(-diff)                       # 1 - sigmoid(diff)
    g = np.zeros_like(pi)
    np.add.at(g, W, s)
    np.add.at(g, L, -s)
    g += ALPHA0 * win_ct * expit(-pi)      # pseudo-win: d log sigmoid(pi) = sigmoid(-pi)
    g += -ALPHA0 * lose_ct * expit(pi)     # pseudo-loss: d log sigmoid(-pi) = -sigmoid(pi)
    g += -pi                               # N(0,1) prior
    return -ll, -g
res = minimize(negll, np.zeros(len(ids)), jac=True, method='L-BFGS-B', options={'maxiter': 300})
pi = res.x
bt_out = {ids[i]: round(float(pi[i]), 3) for i in range(len(ids))}
json.dump({'pi': bt_out, 'n_pairwise': len(wins), 'alpha0': ALPHA0,
           'superlatives_unexpanded': superlatives, 'held_out': held_out},
          open('pass2_bt.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
top = sorted(bt_out.items(), key=lambda kv: -kv[1])[:5]
print('BT fitted narrators:', len(bt_out), '| top pi:', top)
print('total time', round(time.time() - t0), 's')
