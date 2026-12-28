"""Face check (not a selector): per-critic severity offsets beta_k of a full-data run, big critics
(n_calib >= 50), sorted. Under P(Y<=c) = expit(tau_c - beta_k - alpha_k*eta), a higher beta_k
means the critic gives higher (more favourable) verdicts at the same eta: lenient."""
import json, sys, os
D = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\fitcv\runs'
for run in sys.argv[1:]:
    P = json.load(open(os.path.join(D, run, 'fit_pass1_ent19_params.json'), encoding='utf-8'))
    for ax in ('mem', 'hon'):
        cr = [(v['beta'], v['alpha'], v['n_calib'], k) for k, v in P[ax]['critics'].items() if v['n_calib'] >= 50]
        cr.sort()
        print(f'== {run} {ax} sigma_beta {P[ax]["sigma_beta"]} abar {P[ax]["abar"]} big critics {len(cr)}')
        for b, a, n, k in cr:
            print(f'  beta {b:+.3f} alpha {a:.2f} n {n:5d}  {k}')
