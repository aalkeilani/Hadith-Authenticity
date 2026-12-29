#!/usr/bin/env python3
"""Pass-1 GRM fit, ent22 (decision 139): ent21 on tahdhib_merged_v49kt, every record saved under its row.

Method unchanged. Two things around it change:
- ent21 saved its records under «entry number | first 20 letters of the header». 165 rows shared such a key with another row, so one of the two lost its rating and got the other's
  (Ibn Ulayya, 423, got the rating of 424). Records now carry `uid`, the row, and every reader looks up by it.
- A recovered row that is the same man as a Tahdhib row (`same_man`, engine/synth_verdicts.py) gets that row's rating; its record says so in `rated_as`. These copies are not in the validation figures.
Reads tahdhib_merged_v49kt.jsonl. Writes fit_pass1_ent22_params.json, fit_pass1_ent22_posteriors.json, fit_pass1_ent22_validation.json. Readers: fit_pass2_rank11, layer3_build_ent24, fusion_v49e22.
ent21 header:

Pass-1 GRM fit, ent21: ent19 with the critic severity offsets removed (decision 121, ruled Z).

Role: per-narrator memory / honesty posteriors from the critics' grm-eligible GLOBAL verdicts.

Model (unchanged from ent19 except beta):
- P(Y<=c) = expit(tau_c - alpha_k * eta); beta_k = 0 for every critic. ent19's
  beta_k ~ N(0, sigma_beta^2) with sigma_beta free in a joint MAP was singular:
  pen = -0.5*sum(beta^2)/sigma^2 - K*log(sigma) runs to +inf as sigma -> 0 with
  beta = 0, so L-BFGS stopped early on that term and never converged (ent19 mem
  abar 3.26, cut[0] -9.70; hon abar 5.37). Ruling 121: beta and lsb are removed from
  the optimization. Critic offsets come back only after critic-alias
  canonicalization, two-sided source-selection modelling, and a REML /
  multi-verdict CV selector (decision 121, follow-up 1).
- Epsilon-contaminated robust likelihood: P_rob = 0.95*P + 0.05/L.
- The Ibn Hibban listing (ابن حبان [ثقات]) is kept out of the ordinal likelihood. Listing-only narrators
  get a fixed weak prior in the posterior pass: mem N(+0.15, 0.90^2), hon N(+0.50, 0.85^2).
- Narrator priors: N(0, 1) for non-Companions; Companions mem N(1.64, 0.55^2),
  hon N(2.33, 0.45^2). Discrimination alpha_k = exp(labar + delta_k), with a sum-zero
  delta_k for big critics (n_calib >= 50). The hon axis keeps the round-100 B2 prior:
  ln alpha_k ~ N(0, 0.5^2) for every critic. The mem axis keeps delta_k ~ N(0, 0.25^2).
- Hyperparameters are fitted on the n_i(explicit) >= 2 subgraph. Gradients are analytic and FD-checked.
- Hard checks: res.success and zero floating-point errors (divide / overflow / invalid)
  during calibration and the posterior pass, on both axes (ruling 121, gate 1).

Inputs (cwd): tahdhib_merged_v49ksc.jsonl (E2 table).
Outputs (cwd): fit_pass1_ent21_params.json, fit_pass1_ent21_posteriors.json,
fit_pass1_ent21_validation.json. The schema is ent19's: every critic carries 'beta': 0.0, and
'sigma_beta' is 0.0. Validation A/B uses Taqrib grades, so it is a check only and never a selector.
Stack: v49ksc (E2) + graph_v49g4. Downstream successors: fit_pass2_rank8, layer3_build_ent21.
"""
import json, time
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import spearmanr

t0 = time.time()
FPE = {'n': 0}
def _fpe(kind, flag):
    FPE['n'] += 1
np.seterrcall(_fpe); np.seterr(divide='call', over='call', invalid='call')
rows = [json.loads(l) for l in open('tahdhib_merged_v49kt.jsonl', encoding='utf-8')]
LISTING_CRITIC = 'ابن حبان [ثقات]'
EPS = 0.05

def critic_key(g):
    if g['critic'] == 'ابن حبان':
        phr = ' '.join(g.get('phrases', []))
        if 'الثقات' in phr or g.get('semantics') == ['LISTING_POS']:
            return LISTING_CRITIC
    return g['critic']

def build(axis):
    """Returns explicit-obs arrays + per-narrator listing-only flag."""
    obs_n, obs_c, obs_y, obs_w = [], [], [], []
    narr, critics = {}, {}
    has_listing = {}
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
                has_listing[ri] = False
            if ck == LISTING_CRITIC:
                has_listing[ri] = True
                continue
            if ck not in critics:
                critics[ck] = len(critics)
            obs_n.append(ri); obs_c.append(critics[ck])
            obs_y.append(int(y)); obs_w.append(float(g.get('fit_weight', 1.0)))
    order = sorted(narr)
    nidx = {ri: i for i, ri in enumerate(order)}
    on = np.array([nidx[i] for i in obs_n])
    counts = np.bincount(on, minlength=len(order))
    listing_only = np.array([has_listing[ri] and counts[nidx[ri]] == 0 for ri in order])
    return (on, np.array(obs_c), np.array(obs_y), np.array(obs_w),
            [narr[ri] for ri in order], {v: k for k, v in critics.items()},
            np.bincount(np.array(obs_c), minlength=len(critics)), counts, listing_only)

def run_axis(axis, n_levels, name):
    on, oc, oy, ow, narr, crit_names, crit_n, n_i, listing_only = build(axis)
    N, K = len(narr), len(crit_names)
    sahabi = np.array([n['sahabi'] for n in narr], dtype=bool)
    calib = n_i >= 2
    calib_idx = np.where(calib)[0]
    remap = {old: i for i, old in enumerate(calib_idx)}
    m = np.isin(on, calib_idx)
    con = np.array([remap[i] for i in on[m]])
    coc, coy, cow = oc[m], oy[m], ow[m]
    crit_n_cal = np.bincount(coc, minlength=K)
    big = crit_n_cal >= 50
    big_idx = np.where(big)[0]
    B = len(big_idx)
    n_cut = n_levels - 1
    iAB = n_cut; iD = iAB + 1                     # layout: [cutpoints | labar | delta_big]
    NP = iD + B
    mu_s = 2.33 if axis == 0 else 1.64
    sd_s = 0.45 if axis == 0 else 0.55
    GRID = np.arange(-6.0, 9.01, 0.2)
    G = len(GRID)
    def unpack(p):
        if n_cut > 1:
            cut = p[0] + np.concatenate([[0.0], np.cumsum(np.exp(p[1:n_cut]))])
        else:
            cut = p[:1].copy()
        labar = p[iAB]
        delta = np.zeros(K)
        if B:
            d = p[iD:iD + B]
            delta[big_idx] = d - d.mean()
        return cut, labar, delta, np.exp(labar + delta)
    def probs(cut, alpha, oc_, oy_, GRID_):
        cuts_ext = np.concatenate([[-np.inf], cut, [np.inf]])
        base = cuts_ext[oy_ + 1][:, None]
        base_lo = cuts_ext[oy_][:, None]
        A = base - alpha[oc_][:, None] * GRID_[None, :]
        Bm = base_lo - alpha[oc_][:, None] * GRID_[None, :]
        FA, FB = expit(A), expit(Bm)
        P = np.clip(FA - FB, 0.0, 1.0)
        Prob = (1 - EPS) * P + EPS / n_levels
        return FA, FB, P, Prob
    def post_calib(p):
        cut, labar, delta, alpha = unpack(p)
        Nc = len(calib_idx)
        mu_i = np.zeros(Nc); sd_i = np.ones(Nc)
        sh = sahabi[calib_idx]
        mu_i[sh] = mu_s; sd_i[sh] = sd_s
        logprior = -0.5 * ((GRID[None, :] - mu_i[:, None]) / sd_i[:, None]) ** 2 - np.log(sd_i)[:, None]
        FA, FB, P, Prob = probs(cut, alpha, coc, coy, GRID)
        L = np.zeros((Nc, G)); np.add.at(L, con, np.log(Prob) * cow[:, None])
        LP = logprior + L
        mx = LP.max(axis=1, keepdims=True)
        w_ = np.exp(LP - mx)
        lse = mx[:, 0] + np.log(w_.sum(axis=1))
        post = w_ / w_.sum(axis=1, keepdims=True)
        pen = 0.0
        if axis == 0:
            # B2 (Item 2, ratified round 100): ln alpha_k ~ N(0, 0.5^2) for
            # EVERY critic on the hon axis (alpha_k = exp(labar + delta_k);
            # small critics have delta = 0). Replaces the delta-only prior.
            la = labar + delta
            pen += -0.5 * (la ** 2).sum() / 0.25
        elif B: pen += -0.5 * (delta[big_idx] ** 2).sum() / 0.0625
        return (lse.sum() + pen), post, (cut, labar, delta, alpha, FA, FB, P, Prob)
    def fg(p):
        val, post, aux = post_calib(p)
        cut, labar, delta, alpha, FA, FB, P, Prob = aux
        fA = FA * (1 - FA); fB = FB * (1 - FB)
        post_o = post[con]
        Q = (1 - EPS) * (fB - fA) / Prob                    # d logProb / d (tau shift) integrand
        g = np.zeros(NP)
        R_up = (1 - EPS) * fA / Prob
        R_lo = (1 - EPS) * fB / Prob
        E_up = (post_o * R_up).sum(axis=1) * cow
        E_lo = (post_o * R_lo).sum(axis=1) * cow
        gc = np.zeros(n_cut)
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
        E_a = (post_o * Q * GRID[None, :]).sum(axis=1) * cow   # d/d alpha integrand = eta * Q
        ga = np.zeros(K); np.add.at(ga, coc, E_a)
        ga = ga * alpha                                        # -> d / d log alpha_k
        if axis == 0:
            g[iAB] = -ga.sum() + (K * labar + delta.sum()) / 0.25
            if B:
                gd = ga[big_idx] - ga[big_idx].mean()
                gd += -delta[big_idx] / 0.25
                g[iD:iD + B] = -gd
        else:
            g[iAB] = -ga.sum()
            if B:
                gd = ga[big_idx] - ga[big_idx].mean()
                gd += -delta[big_idx] / 0.0625
                g[iD:iD + B] = -gd
        return -val, g
    p0 = np.zeros(NP)
    p0[:n_cut] = np.linspace(-1.5, 1.5, n_cut)
    if n_cut > 1: p0[1:n_cut] = np.log(np.diff(np.linspace(-1.5, 1.5, n_cut)))
    p0[iAB] = np.log(1.5)
    f0, g0 = fg(p0)
    rng = np.random.default_rng(2)
    idxs = rng.choice(NP, size=min(8, NP), replace=False)
    maxerr = 0.0
    for ix in idxs:
        pp = p0.copy(); pp[ix] += 1e-5
        pm = p0.copy(); pm[ix] -= 1e-5
        num = (fg(pp)[0] - fg(pm)[0]) / 2e-5
        maxerr = max(maxerr, abs(num - g0[ix]) / max(1.0, abs(num)))
    print(f'[{name}] grad check: {maxerr:.2e} | calib={int(calib.sum())}/{N} critics={K} big={B}', flush=True)
    assert maxerr < 5e-3
    fpe0 = FPE['n']
    res = minimize(fg, p0, jac=True, method='L-BFGS-B',
                   options={'maxiter': 500, 'maxls': 30})
    cut, labar, delta, alpha = unpack(res.x)
    print(f'[{name}] calib done negMLL={res.fun:.1f} iters={res.nit} abar={np.exp(labar):.3f} '
          f'success={res.success} ({res.message}) t={time.time()-t0:.0f}s', flush=True)
    # posterior pass, all narrators, finer grid
    GRID2 = np.arange(-6.0, 9.01, 0.1)
    mu_i = np.zeros(N); sd_i = np.ones(N)
    mu_i[sahabi] = mu_s; sd_i[sahabi] = sd_s
    if axis == 1:
        mu_i[listing_only] = 0.15; sd_i[listing_only] = 0.90
    else:
        mu_i[listing_only] = 0.50; sd_i[listing_only] = 0.85
    logprior = -0.5 * ((GRID2[None, :] - mu_i[:, None]) / sd_i[:, None]) ** 2 - np.log(sd_i)[:, None]
    FA, FB, P, Prob = probs(cut, alpha, oc, oy, GRID2)
    L = np.zeros((N, len(GRID2))); np.add.at(L, on, np.log(Prob) * ow[:, None])
    LP = logprior + L
    post = np.exp(LP - LP.max(axis=1, keepdims=True))
    post /= post.sum(axis=1, keepdims=True)
    mean = (post * GRID2[None, :]).sum(axis=1)
    sd = np.sqrt((post * (GRID2[None, :] - mean[:, None]) ** 2).sum(axis=1))
    fpe = FPE['n'] - fpe0
    print(f'[{name}] floating-point errors (calibration + posterior pass): {fpe}', flush=True)
    assert res.success, f'[{name}] L-BFGS-B did not converge: {res.message}'
    assert fpe == 0, f'[{name}] {fpe} floating-point errors'
    out = []
    for i, n in enumerate(narr):
        r = rows[n['row']]
        out.append({'uid': n['row'], 'entry': str(r.get('entry')), 'header': r.get('header'),
                    'taqrib_no': (r.get('taqrib') or {}).get('no'),
                    'grade_raw': (r.get('taqrib') or {}).get('grade_raw'),
                    'sahabi': n['sahabi'], 'n_obs': int(n_i[i]),
                    'listing_only': bool(listing_only[i]),
                    f'{name}_mean': round(float(mean[i]), 3), f'{name}_sd': round(float(sd[i]), 3)})
    crit_out = {crit_names[k]: {'beta': 0.0, 'alpha': round(float(alpha[k]), 3),
                                'n': int(crit_n[k]), 'n_calib': int(crit_n_cal[k])} for k in range(K)}
    return out, {'cutpoints': [round(float(c), 3) for c in cut], 'abar': round(float(np.exp(labar)), 3),
                 'critics': crit_out, 'sigma_beta': 0.0,
                 'neg_mll_calib': float(res.fun), 'iters': int(res.nit), 'converged': bool(res.success),
                 'fpe': int(fpe)}

hon_out, hon_par = run_axis(0, 3, 'hon')
mem_out, mem_par = run_axis(1, 5, 'mem')
json.dump({'hon': hon_par, 'mem': mem_par}, open('fit_pass1_ent22_params.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
merged = {}
for o in hon_out: merged[o['uid']] = dict(o)
for o in mem_out: merged.setdefault(o['uid'], dict(o)).update(o)
own = dict(merged)      # what the fit gave; the validation below reads these only
for i, r in enumerate(rows):
    if r.get('same_man') in own:
        merged[i] = {**own[r['same_man']], 'uid': i, 'entry': str(r.get('entry')), 'header': r.get('header'), 'taqrib_no': (r.get('taqrib') or {}).get('no'),
                     'grade_raw': (r.get('taqrib') or {}).get('grade_raw'), 'rated_as': r['same_man']}
json.dump([merged[i] for i in sorted(merged)], open('fit_pass1_ent22_posteriors.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
print('posteriors written:', len(merged), '| taken from the Tahdhib row of the same man:', sum('rated_as' in o for o in merged.values()))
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
for o in own.values():
    rk, is_b = grade_rank(o.get('grade_raw'))
    if rk is None or 'mem_mean' not in o: continue
    if is_b:
        B_sd.append(o['mem_sd'])
        if o.get('listing_only'): Blo_sd.append(o['mem_sd'])
    else:
        A_x.append(o['mem_mean']); A_y.append(rk); A_sd.append(o['mem_sd'])
        if o.get('n_obs', 0) >= 3: A3_x.append(o['mem_mean']); A3_y.append(rk)
        if o.get('n_obs', 0) in (1, 2) and not o.get('listing_only'): A12_sd.append(o['mem_sd'])
print(f"VALIDATION A overall (check only): n={len(A_x)} Spearman={spearmanr(A_x, A_y).statistic:.3f}")
print(f"VALIDATION A n>=3: n={len(A3_x)} Spearman={spearmanr(A3_x, A3_y).statistic:.3f}")
print(f"VALIDATION B: sd B={np.mean(B_sd):.3f} (n={len(B_sd)}) vs A={np.mean(A_sd):.3f}")
print(f"VALIDATION B matched: listing-only B sd={np.mean(Blo_sd):.3f} (n={len(Blo_sd)}) vs explicit A n=1-2 sd={np.mean(A12_sd):.3f} (n={len(A12_sd)})")
json.dump({'spearman_all': round(float(spearmanr(A_x, A_y).statistic), 3),
           'spearman_n3': round(float(spearmanr(A3_x, A3_y).statistic), 3),
           'B_mean_sd': round(float(np.mean(B_sd)), 3), 'A_mean_sd': round(float(np.mean(A_sd)), 3),
           'B_listing_only_sd': round(float(np.mean(Blo_sd)), 3) if Blo_sd else None,
           'A_n12_sd': round(float(np.mean(A12_sd)), 3) if A12_sd else None},
          open('fit_pass1_ent22_validation.json', 'w', encoding='utf-8'), indent=1)
print('total time', round(time.time() - t0), 's')
