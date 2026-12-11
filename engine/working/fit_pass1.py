#!/usr/bin/env python3
"""Pass-1 global fit: two ordinal GRMs (hon 3-level, mem 5-level), rating-scale
parameterization (shared cutpoints + per-critic shift beta_k, alpha_k for big
mem critics), tabaqa hierarchical priors, companions on locked strong priors.
Empirical Bayes: hyperparameters by marginal likelihood with per-narrator
posteriors computed EXACTLY on a grid (no Laplace) — skewed boundary
posteriors (Subset B) are preserved. Outputs posterior mean/sd per narrator.
"""
import json, sys, time
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import spearmanr

t0 = time.time()
rows = [json.loads(l) for l in open('tahdhib_merged_v31.jsonl', encoding='utf-8')]
GRID = np.arange(-6.0, 9.01, 0.2)
G = len(GRID)

def build(axis):
    """axis 0=hon (levels 0..2), 1=mem (levels 0..4). Returns obs arrays + narrator meta."""
    obs_n, obs_c, obs_y, obs_w = [], [], [], []
    narr = {}
    critics = {}
    for ri, r in enumerate(rows):
        for g in r.get('groups', []):
            if not g.get('grm_eligible'):
                continue
            if g.get('scope_kind') not in ('GLOBAL', 'GLOBAL_EXCEPT_PAIR'):
                continue
            y = g.get('obs_2d', [None, None])[axis]
            if y is None:
                continue
            if ri not in narr:
                tab = (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed') or 0
                narr[ri] = {'row': ri, 'tabaqa': int(tab), 'sahabi': bool(r.get('is_sahabi'))}
            if g['critic'] not in critics:
                critics[g['critic']] = len(critics)
            obs_n.append(ri)
            obs_c.append(critics[g['critic']])
            obs_y.append(int(y))
            obs_w.append(float(g.get('fit_weight', 1.0)))
    nidx = {ri: i for i, ri in enumerate(sorted(narr))}
    return (np.array([nidx[i] for i in obs_n]), np.array(obs_c), np.array(obs_y),
            np.array(obs_w), [narr[ri] for ri in sorted(narr)],
            {v: k for k, v in critics.items()},
            np.bincount(np.array(obs_c), minlength=len(critics)))

def fit_axis(axis, n_levels, name):
    on, oc, oy, ow, narr, crit_names, crit_n = build(axis)
    N = len(narr)
    K = len(crit_names)
    tabs = np.array([n['tabaqa'] for n in narr])
    sahabi = np.array([n['sahabi'] for n in narr])
    uniq_tabs = sorted(set(tabs.tolist()))
    return None

def run(axis, n_levels, name):
    on, oc, oy, ow, narr, crit_names, crit_n = build(axis)
    N, K = len(narr), len(crit_names)
    tabs = np.array([n['tabaqa'] for n in narr], dtype=int)
    sahabi = np.array([n['sahabi'] for n in narr], dtype=bool)
    tab_levels = sorted(set(tabs.tolist()))
    tab_pos = {t: i for i, t in enumerate(tab_levels)}
    narr_tab = np.array([tab_pos[t] for t in tabs])
    big = crit_n >= 50
    n_alpha = int(big.sum()) if axis == 1 else 0
    alpha_idx = np.where(big)[0] if axis == 1 else np.array([], dtype=int)
    # params: [cutpoints (L-1, via increments), beta (K), log_alpha (n_alpha),
    #          mu_tab (T), log_sig_tab (T), log_sig_beta]
    n_cut = n_levels - 1
    T = len(tab_levels)
    def unpack(p):
        cut = np.cumsum(np.concatenate([[p[0]], np.exp(p[1:n_cut])])) if n_cut > 1 else p[:1]
        beta = p[n_cut:n_cut + K]
        la = p[n_cut + K:n_cut + K + n_alpha]
        mu = p[n_cut + K + n_alpha:n_cut + K + n_alpha + T]
        lsig = p[n_cut + K + n_alpha + T:n_cut + K + n_alpha + 2 * T]
        lsb = p[-1]
        return cut, beta, la, mu, lsig, lsb
    def neg_mll(p):
        cut, beta, la, mu_t, lsig_t, lsb = unpack(p)
        sig_t = np.exp(lsig_t)
        sig_b = np.exp(lsb)
        alpha = np.ones(K)
        if n_alpha:
            alpha[alpha_idx] = np.exp(la)
        # prior log-density of eta grid per narrator
        mu_i = mu_t[narr_tab]
        sd_i = sig_t[narr_tab]
        if sahabi.any():
            mu_i = mu_i.copy(); sd_i = sd_i.copy()
            if axis == 0:
                mu_i[sahabi] = 3.0; sd_i[sahabi] = 0.5
            else:
                mu_i[sahabi] = 2.2; sd_i[sahabi] = 0.6
        logprior = -0.5 * ((GRID[None, :] - mu_i[:, None]) / sd_i[:, None]) ** 2 - np.log(sd_i)[:, None]
        # likelihood: for each obs, log P(y | eta) on grid
        eta = GRID[None, :]  # 1 x G
        lin = alpha[oc][:, None] * (eta - beta[oc][:, None])  # nobs x G : alpha*(eta - beta)
        # P(Y<=c) = expit(cut_c - lin) with cut extended -inf/+inf
        cuts_ext = np.concatenate([[-np.inf], cut, [np.inf]])
        upper = expit(cuts_ext[oy + 1][:, None] - lin)
        lower = expit(cuts_ext[oy][:, None] - lin)
        py = np.clip(upper - lower, 1e-12, 1.0)
        loglik = np.log(py) * ow[:, None]
        # accumulate per narrator
        L = np.zeros((N, G))
        np.add.at(L, on, loglik)
        post_unnorm = logprior + L
        mx = post_unnorm.max(axis=1, keepdims=True)
        lse = mx[:, 0] + np.log(np.exp(post_unnorm - mx).sum(axis=1))
        mll = lse.sum()
        # penalties: beta ridge (hierarchical), log_alpha prior, mu_t smoothness-free N(0,2)
        pen = -0.5 * (beta ** 2).sum() / sig_b ** 2 - K * np.log(sig_b)
        if n_alpha:
            pen += -0.5 * (la ** 2).sum() / 0.25 ** 2
        pen += -0.5 * (mu_t ** 2).sum() / 4.0
        return -(mll + pen)
    # init
    p0 = np.zeros(n_cut + K + n_alpha + 2 * T + 1)
    p0[:n_cut] = np.linspace(-1.5, 1.5, n_cut)
    if n_cut > 1:
        p0[1:n_cut] = np.log(np.diff(np.linspace(-1.5, 1.5, n_cut)))
    p0[-1] = np.log(0.5)
    print(f'[{name}] narrators={N} critics={K} obs={len(oy)} params={len(p0)}', flush=True)
    res = minimize(neg_mll, p0, method='L-BFGS-B', options={'maxiter': 120, 'disp': False})
    print(f'[{name}] fit done: negMLL={res.fun:.1f} iters={res.nit} t={time.time()-t0:.0f}s', flush=True)
    cut, beta, la, mu_t, lsig_t, lsb = unpack(res.x)
    sig_t = np.exp(lsig_t)
    alpha = np.ones(K)
    if n_alpha:
        alpha[alpha_idx] = np.exp(la)
    # posteriors per narrator
    mu_i = mu_t[narr_tab]; sd_i = sig_t[narr_tab]
    if sahabi.any():
        mu_i = mu_i.copy(); sd_i = sd_i.copy()
        if axis == 0: mu_i[sahabi] = 3.0; sd_i[sahabi] = 0.5
        else: mu_i[sahabi] = 2.2; sd_i[sahabi] = 0.6
    logprior = -0.5 * ((GRID[None, :] - mu_i[:, None]) / sd_i[:, None]) ** 2 - np.log(sd_i)[:, None]
    lin = alpha[oc][:, None] * (GRID[None, :] - beta[oc][:, None])
    cuts_ext = np.concatenate([[-np.inf], cut, [np.inf]])
    py = np.clip(expit(cuts_ext[oy + 1][:, None] - lin) - expit(cuts_ext[oy][:, None] - lin), 1e-12, 1.0)
    L = np.zeros((N, G))
    np.add.at(L, on, np.log(py) * ow[:, None])
    post = np.exp(logprior + L - (logprior + L).max(axis=1, keepdims=True))
    post /= post.sum(axis=1, keepdims=True)
    mean = (post * GRID[None, :]).sum(axis=1)
    sd = np.sqrt((post * (GRID[None, :] - mean[:, None]) ** 2).sum(axis=1))
    out = []
    for i, n in enumerate(narr):
        r = rows[n['row']]
        out.append({'entry': str(r.get('entry')), 'header': r.get('header'),
                    'taqrib_no': (r.get('taqrib') or {}).get('no'),
                    'grade_raw': (r.get('taqrib') or {}).get('grade_raw'),
                    'tabaqa': n['tabaqa'], 'sahabi': n['sahabi'],
                    f'{name}_mean': round(float(mean[i]), 3), f'{name}_sd': round(float(sd[i]), 3)})
    crit_out = {crit_names[k]: {'beta': round(float(beta[k]), 3), 'alpha': round(float(alpha[k]), 3),
                                'n': int(crit_n[k])} for k in range(K)}
    return out, {'cutpoints': [round(float(c), 3) for c in cut], 'critics': crit_out,
                 'mu_tabaqa': {str(tab_levels[i]): round(float(mu_t[i]), 3) for i in range(T)},
                 'sigma_tabaqa': {str(tab_levels[i]): round(float(sig_t[i]), 3) for i in range(T)},
                 'sigma_beta': round(float(np.exp(lsb)), 3), 'neg_mll': float(res.fun)}

hon_out, hon_par = run(0, 3, 'hon')
mem_out, mem_par = run(1, 5, 'mem')
json.dump({'hon': hon_par, 'mem': mem_par}, open('fit_pass1_params.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
merged = {}
for o in hon_out:
    merged[o['entry']] = dict(o)
for o in mem_out:
    merged.setdefault(o['entry'], dict(o)).update(o)
json.dump(list(merged.values()), open('fit_pass1_posteriors.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('posteriors written:', len(merged))

# ---- validation vs held-out Taqrib grades ----
GRADE_MAP = [('كذاب', 0), ('وضاع', 0), ('متروك', 1), ('ضعيف جدا', 1), ('ضعيف', 2),
             ('لين الحديث', 2), ('مقبول', 2.5), ('مستور', 2.5), ('صدوق يخطئ', 3),
             ('صدوق له أوهام', 3), ('صدوق', 4), ('ثقة', 5)]
def grade_rank(gr):
    if not gr: return None, False
    is_b = ('مقبول' in gr or 'مستور' in gr)
    for k, v in GRADE_MAP:
        if k in gr: return v, is_b
    return None, is_b
A_x, A_y, B_sd, A_sd = [], [], [], []
for o in merged.values():
    rk, is_b = grade_rank(o.get('grade_raw'))
    if rk is None or 'mem_mean' not in o: continue
    if is_b:
        B_sd.append(o['mem_sd'])
    else:
        A_x.append(o['mem_mean']); A_y.append(rk); A_sd.append(o['mem_sd'])
rho = spearmanr(A_x, A_y).statistic if len(A_x) > 30 else None
print(f'VALIDATION subset A: n={len(A_x)} Spearman(mem_mean, Taqrib rank) = {rho}')
print(f'VALIDATION subset B: n={len(B_sd)} mean mem_sd B = {np.mean(B_sd):.3f} vs A = {np.mean(A_sd):.3f}')
json.dump({'subsetA_n': len(A_x), 'spearman_mem': None if rho is None else round(float(rho), 3),
           'subsetB_n': len(B_sd), 'B_mean_sd': round(float(np.mean(B_sd)), 3) if B_sd else None,
           'A_mean_sd': round(float(np.mean(A_sd)), 3) if A_sd else None},
          open('fit_pass1_validation.json', 'w', encoding='utf-8'), indent=1)
print('total time', round(time.time() - t0), 's')
