#!/usr/bin/env python3
"""Weak-prior de-shrunk eta (round 34): recompute each narrator's Pass-1 grid
log-likelihood from v33 groups + frozen v1f params (preserving critic beta_k
and alpha_k), then take the posterior mean under a weak prior precision
tau_0 = 0.15 instead of the unit prior. Output: weak_eta.json {row_idx: eta}.
"""
import json
import numpy as np
from scipy.special import log_expit

par = json.load(open('fit_pass1f_params.json', encoding='utf-8'))
rows = [json.loads(l) for l in open('tahdhib_merged_v33.jsonl', encoding='utf-8')]
GRID = np.linspace(-4, 4, 161)
out = {}
for axis_i, axis in ((1, 'mem'), (0, 'hon')):
    p = par[axis]
    tau = np.array(p['cutpoints'])
    critics = p['critics']
    beta = {k: v['beta'] for k, v in critics.items()}
    alpha = {k: v['alpha'] for k, v in critics.items()}
    abar = p['abar']
    for ri, r in enumerate(rows):
        ll = np.zeros(len(GRID))
        n = 0
        for g in r.get('groups', []):
            if not g.get('grm_eligible') or g.get('scope_kind', 'GLOBAL') != 'GLOBAL':
                continue
            y = (g.get('obs_2d') or [None, None])[axis_i]
            if y is None:
                continue
            crit = g['critic']
            b = beta.get(crit, 0.0)
            a = alpha.get(crit, abar)
            z = tau[None, :] - b - a * GRID[:, None]     # P(Y<=c) args
            lp = log_expit(z)
            lq = log_expit(-z)
            cum = np.concatenate([np.zeros((len(GRID), 1)), lp,
                                  np.zeros((len(GRID), 1))], axis=1)
            cumq = np.concatenate([np.ones((len(GRID), 1)), lq], axis=1)
            # P(Y=y) = F(y) - F(y-1) computed stably in log space via exp diff
            F = np.exp(cum)
            py = F[:, y + 1] - F[:, y]
            w = g.get('fit_weight', 1.0)
            ll += w * np.log(np.maximum(py, 1e-6))
            n += 1
        if n >= 2:
            post = ll - 0.5 * 0.15 * GRID ** 2
            post -= post.max()
            wts = np.exp(post)
            out.setdefault(ri, {})[axis] = float((wts * GRID).sum() / wts.sum())
json.dump(out, open('weak_eta.json', 'w', encoding='utf-8'))
print('narrators with weak eta (n>=2):', len(out))
