"""Make fit_pass1_ent19_cv.py: a measurement copy of engine/fit_pass1_ent19.py (decision 121).
Adds: TABLE / OUT env paths, SB_MODE (free | box | fixed:<sigma>), FOLD (free | box | fixed:<sigma> | zero = every beta_k pinned at 0; -1 = full data;
0..4 = hold out that fifth of the critics' verdicts and score the held-out log-likelihood),
and a numpy floating-point error counter. The model itself is unchanged."""
import re
SRC = r'C:\Hadith-Authenticity\engine\fit_pass1_ent19.py'
t = open(SRC, encoding='utf-8').read()
def rep(old, new, count=1):
    global t
    n = t.count(old)
    assert n == count, (old[:60], n)
    t = t.replace(old, new)

rep('import json, time\n', 'import json, time, os, sys\n')
rep("rows = [json.loads(l) for l in open('tahdhib_merged_v49is.jsonl', encoding='utf-8')]",
    "TABLE = os.environ['TABLE']; OUT = os.environ['OUT']; SB_MODE = os.environ.get('SB_MODE', 'free')\n"
    "FOLD = int(os.environ.get('FOLD', '-1'))\n"
    "FPE = {'n': 0}\n"
    "def _fpe(kind, flag):\n"
    "    FPE['n'] += 1\n"
    "np.seterrcall(_fpe); np.seterr(divide='call', over='call', invalid='call')\n"
    "RESULT = {'table': TABLE, 'mode': SB_MODE, 'fold': FOLD}\n"
    "rows = [json.loads(l) for l in open(TABLE, encoding='utf-8')]")
rep("    listing_only = np.array([has_listing[ri] and counts[nidx[ri]] == 0 for ri in order])\n"
    "    return (on, np.array(obs_c), np.array(obs_y), np.array(obs_w),\n"
    "            [narr[ri] for ri in order], {v: k for k, v in critics.items()},\n"
    "            np.bincount(np.array(obs_c), minlength=len(critics)), counts, listing_only)",
    "    listing_only = np.array([has_listing[ri] and counts[nidx[ri]] == 0 for ri in order])\n"
    "    hl = np.array([has_listing[ri] for ri in order], dtype=bool)\n"
    "    return (on, np.array(obs_c), np.array(obs_y), np.array(obs_w),\n"
    "            [narr[ri] for ri in order], {v: k for k, v in critics.items()},\n"
    "            np.bincount(np.array(obs_c), minlength=len(critics)), counts, listing_only, hl)")
rep("    on, oc, oy, ow, narr, crit_names, crit_n, n_i, listing_only = build(axis)\n",
    "    on, oc, oy, ow, narr, crit_names, crit_n, n_i, listing_only, hl = build(axis)\n"
    "    fold_id = np.random.default_rng(1000 + axis).integers(0, 5, len(on))\n"
    "    ho = fold_id == FOLD\n"
    "    on_h, oc_h, oy_h, ow_h = on[ho], oc[ho], oy[ho], ow[ho]\n"
    "    on, oc, oy, ow = on[~ho], oc[~ho], oy[~ho], ow[~ho]\n"
    "    n_i = np.bincount(on, minlength=len(narr))\n"
    "    listing_only = hl & (n_i == 0)\n"
    "    crit_n = np.bincount(oc, minlength=len(crit_names))\n")
rep("    res = minimize(fg, p0, jac=True, method='L-BFGS-B',\n"
    "                   options={'maxiter': 500, 'maxls': 30})\n",
    "    bnds = [(None, None)] * NP\n"
    "    if SB_MODE == 'zero':\n"
    "        bnds[iSB] = (0.0, 0.0); p0[iSB] = 0.0\n"
    "        for _j in range(iB, iB + K): bnds[_j] = (0.0, 0.0)\n"
    "    elif SB_MODE == 'box':\n"
    "        bnds[iSB] = (-3.0, 3.0)\n"
    "    elif SB_MODE.startswith('fixed:'):\n"
    "        v = float(np.log(float(SB_MODE[6:]))); bnds[iSB] = (v, v); p0[iSB] = v\n"
    "    fpe0 = FPE['n']\n"
    "    res = minimize(fg, p0, jac=True, method='L-BFGS-B', bounds=bnds,\n"
    "                   options={'maxiter': 500, 'maxls': 30})\n")
rep("    print(f'[{name}] calib done negMLL={res.fun:.1f} iters={res.nit} abar={np.exp(labar):.2f} t={time.time()-t0:.0f}s', flush=True)\n",
    "    print(f'[{name}] calib done negMLL={res.fun:.1f} iters={res.nit} abar={np.exp(labar):.2f} t={time.time()-t0:.0f}s', flush=True)\n"
    "    RESULT[name] = {'neg_mll_calib': float(res.fun), 'iters': int(res.nit), 'success': bool(res.success),\n"
    "                    'message': str(res.message), 'abar': float(np.exp(labar)), 'lsb': float(lsb),\n"
    "                    'sigma_beta': float(np.exp(lsb)), 'beta_sd': float(beta.std()), 'fpe_calib': FPE['n'] - fpe0,\n"
    "                    'n_train': int(len(on)), 'n_holdout': int(ho.sum())}\n")
rep("    sd = np.sqrt((post * (GRID2[None, :] - mean[:, None]) ** 2).sum(axis=1))\n",
    "    sd = np.sqrt((post * (GRID2[None, :] - mean[:, None]) ** 2).sum(axis=1))\n"
    "    if FOLD >= 0:\n"
    "        _, _, _, Ph = probs(cut, beta, alpha, oc_h, oy_h, GRID2)\n"
    "        pl = (post[on_h] * Ph).sum(axis=1)\n"
    "        RESULT[name]['ho_ll'] = float((np.log(pl) * ow_h).sum())\n"
    "        RESULT[name]['ho_w'] = float(ow_h.sum())\n")
rep("open('fit_pass1_ent19_params.json', 'w'", "open(os.path.join(OUT, 'fit_pass1_ent19_params.json'), 'w'")
rep("open('fit_pass1_ent19_posteriors.json', 'w'", "open(os.path.join(OUT, 'fit_pass1_ent19_posteriors.json'), 'w'")
rep("open('fit_pass1_ent19_validation.json', 'w'", "open(os.path.join(OUT, 'fit_pass1_ent19_validation.json'), 'w'")
rep("print('total time', round(time.time() - t0), 's')",
    "RESULT['spearman_all'] = round(float(spearmanr(A_x, A_y).statistic), 4)\n"
    "RESULT['spearman_n3'] = round(float(spearmanr(A3_x, A3_y).statistic), 4)\n"
    "RESULT['fpe_total'] = FPE['n']\n"
    "json.dump(RESULT, open(os.path.join(OUT, 'cv_result.json'), 'w'), indent=1)\n"
    "print('total time', round(time.time() - t0), 's')")
open(r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\fitcv\fit_pass1_ent19_cv.py', 'w', encoding='utf-8').write(t)
print('ok', len(t))
