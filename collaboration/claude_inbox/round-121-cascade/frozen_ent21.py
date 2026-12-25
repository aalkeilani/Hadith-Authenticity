"""Headline CHECK (never a selector): frozen-cohort / common-expanded Spearman for fit_pass1_ent21 (frozen labels)."""
import json
from scipy.stats import spearmanr
R = r'C:\Hadith-Authenticity'
src = open(R + r'\engine\fit_pass1_ent15.py', encoding='utf-8').read()
ns = {}; exec(src[src.index('GRADE_MAP'):src.index('A_x, A_y')], ns); grade_rank = ns['grade_rank']
def load(fn):
    return {o['entry'] + '|' + o['header'][:20]: o for o in json.load(open(fn, encoding='utf-8'))}
p15 = load(R + r'\data\artifacts\fit_pass1_ent15_posteriors_plus.json')
canon = load(R + r'\data\canonical\fit_pass1_ent19_posteriors.json')
frozen_labels = {k: o.get('grade_raw') for k, o in canon.items()}
cohort = set(json.load(open(R + r'\data\artifacts\frozen_cohort_keys.json', encoding='utf-8')))
def score(P):
    fx, fy = [], []
    for k, o in P.items():
        if k not in cohort: continue
        rk, b = grade_rank(frozen_labels.get(k))
        if rk is None or b or 'mem_mean' not in o or o.get('n_obs', 0) < 3: continue
        fx.append(o['mem_mean']); fy.append(rk)
    cx, cy = [], []
    for k in p15.keys() & P.keys():
        o15, o = p15[k], P[k]
        rk, b = grade_rank(o15.get('grade_raw'))
        if rk is None or b or 'mem_mean' not in o15 or 'mem_mean' not in o: continue
        if o15.get('n_obs', 0) < 3 or o.get('n_obs', 0) < 3: continue
        cx.append(o['mem_mean']); cy.append(rk)
    return (len(fx), round(float(spearmanr(fx, fy).statistic), 4)), (len(cx), round(float(spearmanr(cx, cy).statistic), 4))
print('canonical ent19', score(canon))
print('ent21          ', score(load('fit_pass1_ent21_posteriors.json')))
