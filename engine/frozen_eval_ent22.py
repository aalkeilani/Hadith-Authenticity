#!/usr/bin/env python3
"""frozen_eval_ent22 (decision 139): Pass-1 ratings against the Taqrib's grades, which no fit reads, on the same men for both fits.

A check, never a selector. Role of frozen_eval_ent20, for ratings that carry `uid`. The key «entry | first 20 letters» of the older files is turned into a row only where one row has it.
Prints, for each cohort, n and the Spearman correlation of mem_mean with the grade:
  frozen    the men of data/artifacts/frozen_cohort_keys.json with three verdicts or more in both fits;
  common    every graded man with three verdicts or more in both fits; common, all: the same without the condition on verdicts;
  only one  graded men rated by one of the fits only.
Usage: python frozen_eval_ent22.py REPO TABLE OLD_POSTERIORS NEW_POSTERIORS
"""
import json, sys
from collections import Counter
from scipy.stats import spearmanr
R, table, *fits = sys.argv[1:5]
src = open(f'{R}/engine/fit_pass1_ent22.py', encoding='utf-8').read(); ns = {}
exec(src[src.index('GRADE_MAP ='):src.index('A_x, A_y')], ns)
rows = [json.loads(l) for l in open(table, encoding='utf-8')]
key = lambda e, h: str(e) + '|' + (h or '')[:20]
n_key = Counter(key(r.get('entry'), r.get('header')) for r in rows)
row_of = {key(r.get('entry'), r.get('header')): i for i, r in enumerate(rows) if n_key[key(r.get('entry'), r.get('header'))] == 1}
def load(f):
    out = {}
    for o in json.load(open(f, encoding='utf-8')):
        u = o.get('uid', row_of.get(key(o['entry'], o['header'])))
        rk, unknown = ns['grade_rank'](o.get('grade_raw'))
        if u is not None and rk is not None and not unknown and 'mem_mean' in o and 'rated_as' not in o: out[u] = (o['mem_mean'], rk, o.get('n_obs', 0))
    return out
a, b = map(load, fits)
cohort = {row_of[k] for k in json.load(open(f'{R}/data/artifacts/frozen_cohort_keys.json', encoding='utf-8')) if k in row_of}
def show(name, us):
    us = sorted(us); g = [a[u][1] for u in us]
    print(f'{name}: n={len(us)} old {spearmanr([a[u][0] for u in us], g).statistic:.3f} new {spearmanr([b[u][0] for u in us], g).statistic:.3f}')
both = a.keys() & b.keys(); three = {u for u in both if a[u][2] >= 3 and b[u][2] >= 3}
show('frozen', three & cohort); show('common', three); show('common, all', both)
for name, x, y in (('only in old', a, b), ('only in new', b, a)):
    us = sorted(x.keys() - y.keys())
    if len(us) > 2: print(f'{name}: n={len(us)} {spearmanr([x[u][0] for u in us], [x[u][1] for u in us]).statistic:.3f}')
