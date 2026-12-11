#!/usr/bin/env python3
"""Pass-1 GRM fit v2 — same model as fit_pass1.py but with ANALYTIC gradients
(posterior expectations over the eta grid), checkpointing, and resume.
Objective: negative penalized marginal log-likelihood; per-narrator posteriors
exact on the grid (no Laplace). Gradient validated vs finite differences.
"""
import json, os, sys, time
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import spearmanr

t0 = time.time()
rows = [json.loads(l) for l in open('tahdhib_merged_v31.jsonl', encoding='utf-8')]
GRID = np.arange(-6.0, 9.01, 0.2)
G = len(GRID)

def build(axis):
    obs_n, obs_c, obs_y, obs_w = [], [], [], []
    narr, critics = {}, {}
    for ri, r in enumerate(rows):
        for g in r.get('groups', []):
            if not g.get('grm_eligible') or g.get('scope_kind') not in ('GLOBAL', 'GLOBAL_EXCEPT_PAIR'):
                continue
            y = g.get('obs_2d', [None, None])[axis]
            if y is None:
                continue
            if ri not in narr:
                tab = (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed') or 0
                narr[ri] = {'row': ri, 'tabaqa': int(tab), 'sahabi': bool(r.get('is_sahabi'))}
            if g['critic'] not in critics:
                critics[g['critic']] = len(critics)
            obs_n.append(ri); obs_c.append(critics[g['critic']])
            obs_y.append(int(y)); obs_w.append(float(g.get('fit_weight', 1.0)))
    order = sorted(narr)
    nidx = {ri: i for i, ri in enumerate(order)}
    return (np.array([nidx[i] for i in obs_n]), np.array(obs_c), np.array(obs_y),
            np.array(obs_w), [narr[ri] for ri in order],
            {v: k for k, v in critics.items()},
            np.bincount(np.array(obs_c), minlength=len(critics)))

def run_axis(axis, n_levels, name):
    on, oc, oy, ow, narr, crit_names, crit_n = build(axis)
    N, K = len(narr), len(crit_names)
    tabs = np.array([n['tabaqa'] for n in narr], dtype=int)
    sahabi = np.array([n['sahabi'] for n in narr], dtype=bool)
    tab_levels = sorted(set(tabs.tolist()))
    tab_pos = {t: i for i, t in enumerate(tab_levels)}
    narr_tab = np.array([tab_pos[t] for t in tabs])
    big = crit_n >= 50
    alpha_idx = np.where(big)[0] if axis == 1 else np.array([], dtype=int)
    n_alpha = len(alpha_idx)
    n_cut = n_levels - 1
    T = len(tab_levels)
    iB = n_cut; iA = iB + K; iM = iA + n_alpha; iS = iM + T; iSB = iS + T
    NP = iSB + 1
    def unpack(p):
        if n_cut > 1:
            cut = p[0] + np.concatenate([[0.0], np.cumsum(np.exp(p[1:n_cut]))])
        else:
            cut = p[:1].copy()
        return cut, p[iB:iB + K], p[iA:iA + n_alpha], p[iM:iM + T], p[iS:iS + T], p[iSB]
    def post_and_mll(p):
        cut, beta, la, mu_t, lsig_t, lsb = unpack(p)
        sig_t = np.exp(lsig_t); sig_b = np.exp(lsb)
        alpha = np.ones(K)
        if n_alpha: alpha[alpha_idx] = np.exp(la)
        mu_i = mu_t[narr_tab].copy(); sd_i = sig_t[narr_tab].copy()
        if sahabi.any():
            if axis == 0: mu_i[sahabi] = 3.0; sd_i[sahabi] = 0.5
            else: mu_i[sahabi] = 2.2; sd_i[sahabi] = 0.6
        logprior = -0.5 * ((GRID[None, :] - mu_i[:, None]) / sd_i[:, None]) ** 2 - np.log(sd_i)[:, None]
        s = GRID[None, :] + beta[oc][:, None]              # nobs x G
        a_k = alpha[oc][:, None]
        cuts_ext = np.concatenate([[-np.inf], cut, [np.inf]])
        A = a_k * (cuts_ext[oy + 1][:, None] - s)
        B = a_k * (cuts_ext[oy][:, None] - s)
        FA, FB = expit(A), expit(B)
        py = np.clip(FA - FB, 1e-12, 1.0)
        L = np.zeros((N, G)); np.add.at(L, on, np.log(py) * ow[:, None])
        LP = logprior + L
        mx = LP.max(axis=1, keepdims=True)
        w_ = np.exp(LP - mx)
        lse = mx[:, 0] + np.log(w_.sum(axis=1))
        post = w_ / w_.sum(axis=1, keepdims=True)
        pen = -0.5 * (beta ** 2).sum() / sig_b ** 2 - K * lsb
        if n_alpha: pen += -0.5 * (la ** 2).sum() / 0.0625
        pen += -0.5 * (mu_t ** 2).sum() / 4.0
        pen += -0.5 * (((lsig_t + 0.35) / 0.6) ** 2).sum()  # keep sigma_t off the 0 boundary
        return (lse.sum() + pen), post, (cut, beta, la, mu_t, lsig_t, lsb, alpha, FA, FB, py, mu_i, sd_i, sig_b)
    def fg(p):
        val, post, aux = post_and_mll(p)
        cut, beta, la, mu_t, lsig_t, lsb, alpha, FA, FB, py, mu_i, sd_i, sig_b = aux
        sig_t = np.exp(lsig_t)
        fA = FA * (1 - FA); fB = FB * (1 - FB)
        a_k = alpha[oc]
        post_o = post[on]                                   # nobs x G
        d_s = -a_k[:, None] * (fA - fB) / py                # d logP / d s
        E_s = (post_o * d_s).sum(axis=1) * ow
        g = np.zeros(NP)
        # beta
        gb = np.zeros(K); np.add.at(gb, oc, E_s)
        gb += -beta / sig_b ** 2
        g[iB:iB + K] = -gb
        # cutpoints: d/d tau_y += alpha fA/P ; d/d tau_{y-1} -= alpha fB/P
        gc = np.zeros(n_cut)
        E_up = (post_o * (a_k[:, None] * fA / py)).sum(axis=1) * ow
        E_lo = (post_o * (a_k[:, None] * fB / py)).sum(axis=1) * ow
        # oy ranges 0..L-1; tau_y defined for y in 0..L-2 (masked accumulation):
        gc = np.zeros(n_cut)
        m_up = oy <= n_cut - 1
        np.add.at(gc, oy[m_up], E_up[m_up])
        m_lo = oy >= 1
        np.add.at(gc, oy[m_lo] - 1, -E_lo[m_lo])
        if n_cut > 1:
            # chain rule: tau_0 = p0; tau_j = tau_0 + sum_{m<=j} exp(p_m)
            suffix = np.cumsum(gc[::-1])[::-1]     # d/dp0 = sum all; d/dp_m = exp(p_m)*sum_{j>=m}
            gcut = np.empty(n_cut)
            gcut[0] = suffix[0]
            gcut[1:] = np.exp(p[1:n_cut]) * suffix[1:]
        else:
            gcut = gc
        g[:n_cut] = -gcut
        # alpha (log) for big critics
        if n_alpha:
            cuts_ext = np.concatenate([[-np.inf], cut, [np.inf]])
            s = GRID[None, :] + beta[oc][:, None]
            ty = np.where(oy <= n_cut - 1, cuts_ext[oy + 1], np.inf)  # not used; compute directly:
            tau_y = np.array([cut[y] if y < n_cut else np.inf for y in oy])
            tau_ym1 = np.array([cut[y - 1] if y >= 1 else -np.inf for y in oy])
            # boundary categories: the infinite-cutpoint term is absent (its
            # logistic pdf is 0); zero the tau factor there instead of inf*0
            ty_s = np.where(np.isfinite(tau_y), tau_y, 0.0)
            tym1_s = np.where(np.isfinite(tau_ym1), tau_ym1, 0.0)
            d_a = ((ty_s[:, None] - s) * fA - (tym1_s[:, None] - s) * fB) / py
            d_a = np.where(np.isfinite(d_a), d_a, 0.0)
            E_a = (post_o * d_a).sum(axis=1) * ow
            ga = np.zeros(K); np.add.at(ga, oc, E_a)
            ga = ga[alpha_idx] * alpha[alpha_idx] - la / 0.0625
            g[iA:iA + n_alpha] = -ga
        # mu_t / log sig_t from posterior moments (skip sahabi: fixed priors)
        E1 = (post * GRID[None, :]).sum(axis=1)
        E2 = (post * GRID[None, :] ** 2).sum(axis=1)
        free = ~sahabi
        gm = np.zeros(T); gs = np.zeros(T)
        resid = E1 - mu_i
        np.add.at(gm, narr_tab[free], resid[free] / sd_i[free] ** 2)
        np.add.at(gs, narr_tab[free], ((E2 - 2 * mu_i * E1 + mu_i ** 2)[free] / sd_i[free] ** 2 - 1.0))
        gm += -mu_t / 4.0
        gs += -(lsig_t + 0.35) / 0.36
        g[iM:iM + T] = -gm; g[iS:iS + T] = -gs
        # log sig_beta
        g[iSB] = -(((beta ** 2).sum() / sig_b ** 2) - K)
        return -val, g
    # gradient check
    rng = np.random.default_rng(0)
    p0 = np.zeros(NP)
    p0[:n_cut] = np.linspace(-1.5, 1.5, n_cut)
    if n_cut > 1: p0[1:n_cut] = np.log(np.diff(np.linspace(-1.5, 1.5, n_cut)))
    p0[iSB] = np.log(0.5)
    ck = f'fit_ckpt_{name}.json'
    if os.path.exists(ck):
        p0 = np.array(json.load(open(ck))['p'])
        print(f'[{name}] resumed from checkpoint', flush=True)
    f0, g0 = fg(p0)
    idxs = rng.choice(NP, size=min(8, NP), replace=False)
    maxerr = 0.0
    for ix in idxs:
        pp = p0.copy(); pp[ix] += 1e-5
        pm = p0.copy(); pm[ix] -= 1e-5
        num = (fg(pp)[0] - fg(pm)[0]) / 2e-5
        err = abs(num - g0[ix]) / max(1.0, abs(num))
        maxerr = max(maxerr, err)
        if err > 1e-3:
            print(f'  grad mismatch param {ix}: analytic={g0[ix]:.4f} numeric={num:.4f}', flush=True)
    print(f'[{name}] grad check max rel err: {maxerr:.2e} (N={N} K={K} obs={len(oy)} params={NP})', flush=True)
    assert maxerr < 5e-3, 'gradient check FAILED'
    state = {'it': 0}
    def cb(xk):
        state['it'] += 1
        if state['it'] % 20 == 0:
            json.dump({'p': xk.tolist()}, open(ck, 'w'))
            print(f'[{name}] iter {state["it"]} t={time.time()-t0:.0f}s', flush=True)
    bnds = [(None, None)] * NP
    for j in range(iA, iA + n_alpha):
        bnds[j] = (-1.5, 1.5)
    for j in range(iM, iM + T):
        bnds[j] = (-4.0, 6.0)
    for j in range(iS, iS + T):
        bnds[j] = (-1.05, 1.1)   # sigma_t in [0.35, 3.0]: grid step is 0.2; below 0.35 quadrature lies
    bnds[iSB] = (-2.0, 1.1)
    res = minimize(fg, p0, jac=True, method='L-BFGS-B', callback=cb, bounds=bnds,
                   options={'maxiter': 900, 'maxls': 30})
    json.dump({'p': res.x.tolist()}, open(ck, 'w'))
    print(f'[{name}] done negMLL={res.fun:.1f} iters={res.nit} t={time.time()-t0:.0f}s', flush=True)
    val, post, aux = post_and_mll(res.x)
    cut, beta, la, mu_t, lsig_t, lsb, alpha, *_ = aux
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
    pars = {'cutpoints': [round(float(c), 3) for c in cut], 'critics': crit_out,
            'mu_tabaqa': {str(tab_levels[i]): round(float(mu_t[i]), 3) for i in range(T)},
            'sigma_tabaqa': {str(tab_levels[i]): round(float(np.exp(lsig_t[i])), 3) for i in range(T)},
            'sigma_beta': round(float(np.exp(lsb)), 3), 'neg_mll': float(res.fun)}
    return out, pars

hon_out, hon_par = run_axis(0, 3, 'hon')
mem_out, mem_par = run_axis(1, 5, 'mem')
json.dump({'hon': hon_par, 'mem': mem_par}, open('fit_pass1_params.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
merged = {}
for o in hon_out: merged[o['entry']] = dict(o)
for o in mem_out: merged.setdefault(o['entry'], dict(o)).update(o)
json.dump(list(merged.values()), open('fit_pass1_posteriors.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('posteriors written:', len(merged))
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
    if is_b: B_sd.append(o['mem_sd'])
    else: A_x.append(o['mem_mean']); A_y.append(rk); A_sd.append(o['mem_sd'])
rho = spearmanr(A_x, A_y).statistic if len(A_x) > 30 else None
print(f'VALIDATION A: n={len(A_x)} Spearman = {rho}')
print(f'VALIDATION B: n={len(B_sd)} mean sd B = {np.mean(B_sd) if B_sd else None} vs A = {np.mean(A_sd) if A_sd else None}')
json.dump({'subsetA_n': len(A_x), 'spearman_mem': None if rho is None else round(float(rho), 3),
           'subsetB_n': len(B_sd), 'B_mean_sd': round(float(np.mean(B_sd)), 3) if B_sd else None,
           'A_mean_sd': round(float(np.mean(A_sd)), 3) if A_sd else None},
          open('fit_pass1_validation.json', 'w', encoding='utf-8'), indent=1)
print('total time', round(time.time() - t0), 's')
