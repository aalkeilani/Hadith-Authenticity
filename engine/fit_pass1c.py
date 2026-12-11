#!/usr/bin/env python3
"""Pass-1 GRM fit v3 (round-25 fixes):
- scale identified by FIXING narrator prior N(0,1) for all non-Companions
  (mu_t = 0, sigma_t = 1); free global discrimination abar with per-critic
  delta_k (sum-to-zero) for big critics.
- hyperparameters fitted ONLY on narrators with >=2 observations per axis;
  posteriors for all narrators in a forward grid pass afterwards.
- Ibn Hibban split: listing groups (Kitab al-Thiqat inclusions) become a
  separate sensor 'ابن حبان [ثقات]' with its own beta and delta.
- Companions keep locked strong priors (Beta translations): hon N(2.33, .45),
  mem N(1.64, .55).
Analytic gradients, FD-checked. Outputs fit_pass1c_*.json.
"""
import json, time
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import spearmanr

t0 = time.time()
rows = [json.loads(l) for l in open('tahdhib_merged_v31.jsonl', encoding='utf-8')]
LISTING_CRITIC = 'ابن حبان [ثقات]'

def critic_key(g):
    if g['critic'] == 'ابن حبان':
        phr = ' '.join(g.get('phrases', []))
        if 'الثقات' in phr or g.get('semantics') == ['LISTING_POS']:
            return LISTING_CRITIC
    return g['critic']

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
            ck = critic_key(g)
            if ri not in narr:
                narr[ri] = {'row': ri, 'sahabi': bool(r.get('is_sahabi'))}
            if ck not in critics:
                critics[ck] = len(critics)
            obs_n.append(ri); obs_c.append(critics[ck])
            obs_y.append(int(y)); obs_w.append(float(g.get('fit_weight', 1.0)))
    order = sorted(narr)
    nidx = {ri: i for i, ri in enumerate(order)}
    on = np.array([nidx[i] for i in obs_n])
    counts = np.bincount(on, minlength=len(order))
    return (on, np.array(obs_c), np.array(obs_y), np.array(obs_w),
            [narr[ri] for ri in order], {v: k for k, v in critics.items()},
            np.bincount(np.array(obs_c), minlength=len(critics)), counts)

def run_axis(axis, n_levels, name):
    on, oc, oy, ow, narr, crit_names, crit_n, n_i = build(axis)
    N, K = len(narr), len(crit_names)
    sahabi = np.array([n['sahabi'] for n in narr], dtype=bool)
    calib = n_i >= 2
    calib_idx = np.where(calib)[0]
    remap = {old: i for i, old in enumerate(calib_idx)}
    m = np.isin(on, calib_idx)
    con = np.array([remap[i] for i in on[m]])
    coc, coy, cow = oc[m], oy[m], ow[m]
    crit_n_cal = np.bincount(coc, minlength=K)
    big = (crit_n_cal >= 50)
    if LISTING_CRITIC in crit_names.values():
        lk = [k for k, v in crit_names.items() if v == LISTING_CRITIC][0]
        big[lk] = True
    big_idx = np.where(big)[0]
    B = len(big_idx)
    big_pos = {k: i for i, k in enumerate(big_idx)}
    n_cut = n_levels - 1
    iB = n_cut; iAB = iB + K; iD = iAB + 1; iSB = iD + B
    NP = iSB + 1
    mu_s = 2.33 if axis == 0 else 1.64
    sd_s = 0.45 if axis == 0 else 0.55
    def unpack(p):
        if n_cut > 1:
            cut = p[0] + np.concatenate([[0.0], np.cumsum(np.exp(p[1:n_cut]))])
        else:
            cut = p[:1].copy()
        beta = p[iB:iB + K]
        labar = p[iAB]
        delta = np.zeros(K)
        if B:
            d = p[iD:iD + B]
            delta[big_idx] = d - d.mean()
        alpha = np.exp(labar + delta)
        return cut, beta, labar, delta, alpha, p[iSB]
    def post_calib(p):
        cut, beta, labar, delta, alpha, lsb = unpack(p)
        sig_b = np.exp(lsb)
        Nc = len(calib_idx)
        mu_i = np.zeros(Nc); sd_i = np.ones(Nc)
        sh = sahabi[calib_idx]
        mu_i[sh] = mu_s; sd_i[sh] = sd_s
        GRID = np.arange(-6.0, 9.01, 0.2)
        logprior = -0.5 * ((GRID[None, :] - mu_i[:, None]) / sd_i[:, None]) ** 2 - np.log(sd_i)[:, None]
        s = GRID[None, :] + beta[coc][:, None]
        a_k = alpha[coc][:, None]
        cuts_ext = np.concatenate([[-np.inf], cut, [np.inf]])
        A = a_k * (cuts_ext[coy + 1][:, None] - s)
        Bm = a_k * (cuts_ext[coy][:, None] - s)
        FA, FB = expit(A), expit(Bm)
        py = np.clip(FA - FB, 1e-12, 1.0)
        L = np.zeros((Nc, len(GRID))); np.add.at(L, con, np.log(py) * cow[:, None])
        LP = logprior + L
        mx = LP.max(axis=1, keepdims=True)
        w_ = np.exp(LP - mx)
        lse = mx[:, 0] + np.log(w_.sum(axis=1))
        post = w_ / w_.sum(axis=1, keepdims=True)
        pen = -0.5 * (beta ** 2).sum() / sig_b ** 2 - K * lsb
        pen += -0.5 * (delta[big_idx] ** 2).sum() / 0.25 ** 2 if B else 0.0
        return (lse.sum() + pen), post, (cut, beta, labar, delta, alpha, lsb, FA, FB, py, GRID)
    def fg(p):
        val, post, aux = post_calib(p)
        cut, beta, labar, delta, alpha, lsb, FA, FB, py, GRID = aux
        sig_b = np.exp(lsb)
        fA = FA * (1 - FA); fB = FB * (1 - FB)
        a_k = alpha[coc]
        post_o = post[con]
        d_s = -a_k[:, None] * (fA - fB) / py
        E_s = (post_o * d_s).sum(axis=1) * cow
        g = np.zeros(NP)
        gb = np.zeros(K); np.add.at(gb, coc, E_s)
        gb += -beta / sig_b ** 2
        g[iB:iB + K] = -gb
        gc = np.zeros(n_cut)
        E_up = (post_o * (a_k[:, None] * fA / py)).sum(axis=1) * cow
        E_lo = (post_o * (a_k[:, None] * fB / py)).sum(axis=1) * cow
        m_up = coy <= n_cut - 1
        np.add.at(gc, coy[m_up], E_up[m_up])
        m_lo = coy >= 1
        np.add.at(gc, coy[m_lo] - 1, -E_lo[m_lo])
        if n_cut > 1:
            suffix = np.cumsum(gc[::-1])[::-1]
            gcut = np.empty(n_cut)
            gcut[0] = suffix[0]
            gcut[1:] = np.exp(p[1:n_cut]) * suffix[1:]
        else:
            gcut = gc
        g[:n_cut] = -gcut
        # virtual per-critic log-alpha gradients -> (labar, delta)
        s = GRID[None, :] + beta[coc][:, None]
        tau_y = np.array([cut[y] if y < n_cut else np.inf for y in coy])
        tau_ym1 = np.array([cut[y - 1] if y >= 1 else -np.inf for y in coy])
        ty_s = np.where(np.isfinite(tau_y), tau_y, 0.0)
        tym1_s = np.where(np.isfinite(tau_ym1), tau_ym1, 0.0)
        d_a = ((ty_s[:, None] - s) * fA - (tym1_s[:, None] - s) * fB) / py
        d_a = np.where(np.isfinite(d_a), d_a, 0.0)
        E_a = (post_o * d_a).sum(axis=1) * cow
        ga = np.zeros(K); np.add.at(ga, coc, E_a)
        ga = ga * alpha          # d/d log alpha_k
        g[iAB] = -ga.sum()
        if B:
            gd = ga[big_idx] - ga[big_idx].mean()
            gd += -delta[big_idx] / 0.0625
            g[iD:iD + B] = -gd
        g[iSB] = -(((beta ** 2).sum() / sig_b ** 2) - K)
        return -val, g
    p0 = np.zeros(NP)
    p0[:n_cut] = np.linspace(-1.5, 1.5, n_cut)
    if n_cut > 1: p0[1:n_cut] = np.log(np.diff(np.linspace(-1.5, 1.5, n_cut)))
    p0[iAB] = np.log(1.5)
    p0[iSB] = np.log(0.5)
    f0, g0 = fg(p0)
    rng = np.random.default_rng(1)
    idxs = rng.choice(NP, size=min(8, NP), replace=False)
    maxerr = 0.0
    for ix in idxs:
        pp = p0.copy(); pp[ix] += 1e-5
        pm = p0.copy(); pm[ix] -= 1e-5
        num = (fg(pp)[0] - fg(pm)[0]) / 2e-5
        maxerr = max(maxerr, abs(num - g0[ix]) / max(1.0, abs(num)))
    print(f'[{name}] grad check: {maxerr:.2e} | calib narrators={int(calib.sum())}/{N} critics={K} big={B}', flush=True)
    assert maxerr < 5e-3
    res = minimize(fg, p0, jac=True, method='L-BFGS-B',
                   options={'maxiter': 500, 'maxls': 30})
    cut, beta, labar, delta, alpha, lsb = unpack(res.x)
    print(f'[{name}] calib done negMLL={res.fun:.1f} iters={res.nit} abar={np.exp(labar):.2f} t={time.time()-t0:.0f}s', flush=True)
    # forward posterior pass for ALL narrators, finer grid
    GRID = np.arange(-6.0, 9.01, 0.1)
    mu_i = np.zeros(N); sd_i = np.ones(N)
    mu_i[sahabi] = mu_s; sd_i[sahabi] = sd_s
    logprior = -0.5 * ((GRID[None, :] - mu_i[:, None]) / sd_i[:, None]) ** 2 - np.log(sd_i)[:, None]
    s = GRID[None, :] + beta[oc][:, None]
    a_k = alpha[oc][:, None]
    cuts_ext = np.concatenate([[-np.inf], cut, [np.inf]])
    py = np.clip(expit(a_k * (cuts_ext[oy + 1][:, None] - s)) -
                 expit(a_k * (cuts_ext[oy][:, None] - s)), 1e-12, 1.0)
    L = np.zeros((N, len(GRID))); np.add.at(L, on, np.log(py) * ow[:, None])
    LP = logprior + L
    post = np.exp(LP - LP.max(axis=1, keepdims=True))
    post /= post.sum(axis=1, keepdims=True)
    mean = (post * GRID[None, :]).sum(axis=1)
    sd = np.sqrt((post * (GRID[None, :] - mean[:, None]) ** 2).sum(axis=1))
    out = []
    for i, n in enumerate(narr):
        r = rows[n['row']]
        out.append({'entry': str(r.get('entry')), 'header': r.get('header'),
                    'taqrib_no': (r.get('taqrib') or {}).get('no'),
                    'grade_raw': (r.get('taqrib') or {}).get('grade_raw'),
                    'sahabi': n['sahabi'], 'n_obs': int(n_i[i]),
                    f'{name}_mean': round(float(mean[i]), 3), f'{name}_sd': round(float(sd[i]), 3)})
    crit_out = {crit_names[k]: {'beta': round(float(beta[k]), 3), 'alpha': round(float(alpha[k]), 3),
                                'n': int(crit_n[k]), 'n_calib': int(crit_n_cal[k])} for k in range(K)}
    return out, {'cutpoints': [round(float(c), 3) for c in cut], 'abar': round(float(np.exp(labar)), 3),
                 'critics': crit_out, 'sigma_beta': round(float(np.exp(lsb)), 3),
                 'neg_mll_calib': float(res.fun)}

hon_out, hon_par = run_axis(0, 3, 'hon')
mem_out, mem_par = run_axis(1, 5, 'mem')
json.dump({'hon': hon_par, 'mem': mem_par}, open('fit_pass1c_params.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
merged = {}
for o in hon_out: merged[o['entry']] = dict(o)
for o in mem_out: merged.setdefault(o['entry'], dict(o)).update(o)
json.dump(list(merged.values()), open('fit_pass1c_posteriors.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('posteriors written:', len(merged))
# listing-only flags for Subset B matched comparison
listing_only = set()
for ri, r in enumerate(rows):
    cks = [critic_key(g) for g in r.get('groups', [])
           if g.get('grm_eligible') and g.get('scope_kind') in ('GLOBAL', 'GLOBAL_EXCEPT_PAIR')
           and g.get('obs_2d', [None, None])[1] is not None]
    if cks and all(c == LISTING_CRITIC for c in cks):
        listing_only.add(str(r.get('entry')))
GRADE_MAP = [('كذاب', 0), ('وضاع', 0), ('متروك', 1), ('ضعيف جدا', 1), ('ضعيف', 2),
             ('لين الحديث', 2), ('مقبول', 2.5), ('مستور', 2.5), ('صدوق يخطئ', 3),
             ('صدوق له أوهام', 3), ('صدوق', 4), ('ثقة', 5)]
def grade_rank(gr):
    if not gr: return None, False
    is_b = ('مقبول' in gr or 'مستور' in gr)
    for k, v in GRADE_MAP:
        if k in gr: return v, is_b
    return None, is_b
A_x, A_y, A3_x, A3_y, B_sd, A_sd, Blo_sd, A12_sd = [], [], [], [], [], [], [], []
for o in merged.values():
    rk, is_b = grade_rank(o.get('grade_raw'))
    if rk is None or 'mem_mean' not in o: continue
    if is_b:
        B_sd.append(o['mem_sd'])
        if o['entry'] in listing_only: Blo_sd.append(o['mem_sd'])
    else:
        A_x.append(o['mem_mean']); A_y.append(rk); A_sd.append(o['mem_sd'])
        if o.get('n_obs', 0) >= 3: A3_x.append(o['mem_mean']); A3_y.append(rk)
        if o.get('n_obs', 0) in (1, 2) and o['entry'] not in listing_only: A12_sd.append(o['mem_sd'])
print(f"VALIDATION A overall: n={len(A_x)} Spearman={spearmanr(A_x, A_y).statistic:.3f}")
print(f"VALIDATION A n>=3: n={len(A3_x)} Spearman={spearmanr(A3_x, A3_y).statistic:.3f}")
print(f"VALIDATION B: mean sd B={np.mean(B_sd):.3f} (n={len(B_sd)}) vs A={np.mean(A_sd):.3f}")
print(f"VALIDATION B matched: listing-only B sd={np.mean(Blo_sd):.3f} (n={len(Blo_sd)}) vs explicit A n=1-2 sd={np.mean(A12_sd):.3f} (n={len(A12_sd)})")
json.dump({'spearman_all': round(float(spearmanr(A_x, A_y).statistic), 3),
           'spearman_n3': round(float(spearmanr(A3_x, A3_y).statistic), 3),
           'B_mean_sd': round(float(np.mean(B_sd)), 3), 'A_mean_sd': round(float(np.mean(A_sd)), 3),
           'B_listing_only_sd': round(float(np.mean(Blo_sd)), 3) if Blo_sd else None,
           'A_n12_sd': round(float(np.mean(A12_sd)), 3) if A12_sd else None},
          open('fit_pass1c_validation.json', 'w', encoding='utf-8'), indent=1)
print('total time', round(time.time() - t0), 's')
