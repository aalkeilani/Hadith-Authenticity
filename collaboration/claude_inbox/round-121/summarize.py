"""Summarize the decision-121 grid: per table x mode, the 5-fold held-out log-likelihood of the
critics' own verdicts (per axis, per unit weight), the full-data fit's sigma_beta / abar / negMLL /
fp errors, and (check only, never a selector) Validation A Spearman vs Taqrib."""
import json, os, glob, collections
D = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\fitcv\runs'
R = collections.defaultdict(dict)
for f in glob.glob(os.path.join(D, '*', 'cv_result.json')):
    tb, md, fold = os.path.basename(os.path.dirname(f)).rsplit('_', 2)
    R[(tb, md)][int(fold)] = json.load(open(f))
MODES = ['zero', 'free', 'box'] + [f'fixed{s}' for s in (0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 5.0)]
out = {}
for tb in ('is', 'ksc', 'ks'):
    print(f'== table {tb}')
    print(f"{'mode':10} | {'hon ho_ll':>10} {'mem ho_ll':>10} {'folds':>5} | {'hon sb':>8} {'mem sb':>8} {'mem abar':>8} {'hon nll':>9} {'mem nll':>8} {'fpe':>4} {'mem bsd':>7} | {'spA':>6} {'spA3':>6}")
    for md in MODES:
        r = R.get((tb, md), {})
        folds = [k for k in range(5) if k in r]
        hl = sum(r[k]['hon']['ho_ll'] for k in folds); hw = sum(r[k]['hon']['ho_w'] for k in folds)
        ml = sum(r[k]['mem']['ho_ll'] for k in folds); mw = sum(r[k]['mem']['ho_w'] for k in folds)
        cvfpe = sum(r[k].get('fpe_total', 0) for k in folds)
        f = r.get(-1)
        row = {'hon_ho_ll': hl, 'hon_ho_w': hw, 'mem_ho_ll': ml, 'mem_ho_w': mw, 'folds': len(folds), 'cv_fpe': cvfpe,
               'cv_sigma_beta': {k: (round(r[k]['hon']['sigma_beta'], 4), round(r[k]['mem']['sigma_beta'], 4)) for k in folds}}
        if f:
            row.update(full={a: {x: f[a][x] for x in ('sigma_beta', 'abar', 'neg_mll_calib', 'iters', 'beta_sd', 'message')} for a in ('hon', 'mem')},
                       spearman_all=f['spearman_all'], spearman_n3=f['spearman_n3'], fpe=f['fpe_total'])
        out[f'{tb}|{md}'] = row
        hp = f'{hl / hw:.5f}' if hw else '-'; mp = f'{ml / mw:.5f}' if mw else '-'
        if f:
            print(f"{md:10} | {hp:>10} {mp:>10} {len(folds):>5} | {f['hon']['sigma_beta']:8.3g} {f['mem']['sigma_beta']:8.3g} {f['mem']['abar']:8.2f} {f['hon']['neg_mll_calib']:9.1f} {f['mem']['neg_mll_calib']:8.1f} {f['fpe_total']:4d} {f['mem']['beta_sd']:7.3f} | {f['spearman_all']:6.3f} {f['spearman_n3']:6.3f}")
        else:
            print(f"{md:10} | {hp:>10} {mp:>10} {len(folds):>5} | (no full-data run)")
json.dump(out, open(os.path.join(os.path.dirname(D), 'grid_summary.json'), 'w'), indent=1)
