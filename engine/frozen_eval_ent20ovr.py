#!/usr/bin/env python3
"""Phase 3 Item 1 Step 1B gate eval: frozen-cohort + common-cohort Spearman
for ent18 (v49fs refit) vs the ent15_plus Phase-2 baselines.
GRADE_MAP/grade_rank are extracted verbatim from fit_pass1_ent15.py so the
grade semantics are identical to the fits' own validation. The ent15_plus
frozen number must reproduce the locked 0.602 baseline (harness check)."""
import json, re
from scipy.stats import spearmanr

src = open('fit_pass1_ent15.py', encoding='utf-8').read()
i = src.index('GRADE_MAP')
j = src.index('A_x, A_y')
ns = {}
exec(src[i:j], ns)
grade_rank = ns['grade_rank']

def load(fn):
    recs = json.load(open(fn, encoding='utf-8'))
    return {o['entry'] + '|' + o['header'][:20]: o for o in recs}

p15 = load('fit_pass1_ent15_posteriors_plus.json')
p18 = load('fit_pass1_ent18_posteriors.json')
p19 = load('fit_pass1_ent20ovr_posteriors.json')
cohort = set(json.load(open('frozen_cohort_keys.json', encoding='utf-8')))

def frozen(post):
    fx, fy = [], []
    for k, o in post.items():
        if k not in cohort:
            continue
        rk, is_b = grade_rank(o.get('grade_raw'))
        if rk is None or is_b or 'mem_mean' not in o or o.get('n_obs', 0) < 3:
            continue
        fx.append(o['mem_mean']); fy.append(rk)
    return len(fx), spearmanr(fx, fy).statistic

n15, s15 = frozen(p15)
n18, s18 = frozen(p18)
n19, s19 = frozen(p19)
print(f'FROZEN cohort: ent15 n={n15} Spearman={s15:.3f} [baseline 0.602] | '
      f'ent18 n={n18} Spearman={s18:.3f} | ent20ovr n={n19} Spearman={s19:.3f}')

# common expanded cohort: graded, non-B, n_obs>=3 in BOTH fits
cx, cy, cz = [], [], []
for k in p15.keys() & p19.keys():
    o15, o18 = p15[k], p19[k]
    rk, is_b = grade_rank(o15.get('grade_raw'))
    if rk is None or is_b or 'mem_mean' not in o15 or 'mem_mean' not in o18:
        continue
    if o15.get('n_obs', 0) < 3 or o18.get('n_obs', 0) < 3:
        continue
    cx.append(o15['mem_mean']); cz.append(o18['mem_mean']); cy.append(rk)
print(f'COMMON expanded (n_obs>=3 both fits): n={len(cx)} | '
      f'ent15 Spearman={spearmanr(cx, cy).statistic:.3f} | '
      f'ent20ovr Spearman={spearmanr(cz, cy).statistic:.3f}')

# diagnostic: rows graded in ent18 but absent from ent15 (the recoveries)
nx, ny = [], []
for k, o in p19.items():
    if k in p15:
        continue
    rk, is_b = grade_rank(o.get('grade_raw'))
    if rk is None or is_b or 'mem_mean' not in o:
        continue
    nx.append(o['mem_mean']); ny.append(rk)
if len(nx) > 2:
    print(f'NEW graded rows only in ent20ovr: n={len(nx)} Spearman={spearmanr(nx, ny).statistic:.3f}')
json.dump({'frozen_ent15': [n15, round(float(s15), 3)], 'frozen_ent18': [n18, round(float(s18), 3)],
           'frozen_ent20ovr': [n19, round(float(s19), 3)],
           'common_n': len(cx), 'common_ent15': round(float(spearmanr(cx, cy).statistic), 3),
           'common_ent20ovr': round(float(spearmanr(cz, cy).statistic), 3)},
          open('regate_spearman_eval.json', 'w'), indent=1)
