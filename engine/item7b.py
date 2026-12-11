"""Item 7B: Tirmidhi validation diagnosis on v61.
(1) shawahid-backed (وفي الباب) vs single-route slices;
(2) chain-length normalization: rho(grade, S) vs rho(grade, S^(1/L))
    on best-single chains (recomputed exactly as fuse_unit does);
(3) cluster re-check on stem6 clusters + fuse14 pooled scores."""
import json, re, sys
import importlib.util
import numpy as np
from scipy.stats import spearmanr
sys.argv = ['x']
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e10.py')
fus = importlib.util.module_from_spec(spec); spec.loader.exec_module(fus)
spec2 = importlib.util.spec_from_file_location('tv', 'tirmidhi_validate_v60.py')
tv = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(tv)

grades = json.load(open('tirmidhi_grades.json', encoding='utf-8'))
fused61 = json.load(open('six_books_fused_v61.json', encoding='utf-8'))
units = {u['num']: u for u in fused61['units']['tirmidhi']}
bodies = {}
for num, body in fus.load_units('tirmidhi'):
    bodies.setdefault(num, body)

def best_single_L(u):
    best, bestL = None, None
    for bound in (u.get('bound_chains') or []):
        if not bound or len(bound) < 2: continue
        k = fus.bound_suffix(bound)
        if k is None or k != 0: continue
        surv = 1.0
        for j in range(len(bound) - 1):
            p, F, TH = fus.hop_params(bound[j], bound[j + 1])
            surv *= p * F * TH
        distinct = [x for i, x in enumerate(bound) if i == 0 or x != bound[i - 1]]
        if best is None or surv > best:
            best, bestL = surv, len(distinct)
    return best, bestL

rows = []
for num, phrase in grades.items():
    o = tv.grade_ord(phrase)
    if o is None: continue
    u = units.get(num)
    if not u or u.get('fused') is None: continue
    body = bodies.get(num, '')
    shawahid = ('وفي الباب' in body) or ('وفي الباب' in phrase)
    S, L = best_single_L(u)
    rows.append({'num': num, 'grade': o, 'fused': u['fused'], 'shawahid': shawahid,
                 'S': S, 'L': L})
print('graded+scored rows:', len(rows), '| shawahid-backed:', sum(r['shawahid'] for r in rows))

def rho(rows_, key):
    g = np.array([r['grade'] for r in rows_], float)
    v = np.array([key(r) for r in rows_], float)
    m = ~np.isnan(v)
    if m.sum() < 10: return None, int(m.sum())
    r_, _ = spearmanr(g[m], v[m])
    return round(float(r_), 3), int(m.sum())

print('ALL        fused:', rho(rows, lambda r: r['fused']), ' single:', rho(rows, lambda r: r['S'] if r['S'] else np.nan))
sh = [r for r in rows if r['shawahid']]; sr = [r for r in rows if not r['shawahid']]
print('SHAWAHID   fused:', rho(sh, lambda r: r['fused']), ' single:', rho(sh, lambda r: r['S'] if r['S'] else np.nan))
print('SINGLE-RT  fused:', rho(sr, lambda r: r['fused']), ' single:', rho(sr, lambda r: r['S'] if r['S'] else np.nan))
h3s = [r for r in rows if r['grade'] == 3 and r['shawahid']]; h3n = [r for r in rows if r['grade'] == 3 and not r['shawahid']]
print('HASAN-only with shawahid n=', len(h3s), ' without n=', len(h3n))
print('NORM  S raw:', rho(rows, lambda r: r['S'] if r['S'] else np.nan),
      ' S^(1/L):', rho(rows, lambda r: (r['S'] ** (1.0 / r['L'])) if r['S'] else np.nan))
print('NORM single-route S raw:', rho(sr, lambda r: r['S'] if r['S'] else np.nan),
      ' S^(1/L):', rho(sr, lambda r: (r['S'] ** (1.0 / r['L'])) if r['S'] else np.nan))

# (3) cluster re-check on stem6
clusters = json.load(open('eleven_books_clusters_stem6.json', encoding='utf-8'))['clusters']
pooled = {}
fc = json.load(open('eleven_books_clusters_fused_stem6.json', encoding='utf-8'))['clusters']
mem2clu = {}
for c in clusters:
    for m in c['members']: mem2clu[(m['book'], m['num'])] = c
unit_fused = {}
for book, us in fused61['units'].items():
    for u in us: unit_fused[(book, u['num'])] = u.get('fused')
fA = json.load(open('musnad_ahmad_scored_v4.json', encoding='utf-8'))
for u in fA['units']['ahmad']: unit_fused[('ahmad', u['num'])] = u.get('fused')
fN = json.load(open('item6_books_fused.json', encoding='utf-8'))
for book, us in fN['units'].items():
    for u in us: unit_fused[(book, str(u['seq']))] = u.get('fused')
pooled_by_clusterid = {}
for c in clusters:
    ms = [(m['book'], m['num']) for m in c['members']]
    vals = [unit_fused.get(k) for k in ms]
    pooled_by_clusterid[id(c)] = vals
grade_by_num = {r['num']: r['grade'] for r in rows}
clu_rows = []
for c in clusters:
    tnums = [m['num'] for m in c['members'] if m['book'] == 'tirmidhi' and m['num'] in grade_by_num]
    if not tnums: continue
    vals = [unit_fused.get((m['book'], m['num'])) for m in c['members']]
    vals = [v for v in vals if v is not None]
    if not vals: continue
    for tn in tnums:
        clu_rows.append({'grade': grade_by_num[tn], 'unit': unit_fused.get(('tirmidhi', tn)),
                         'cmean': float(np.mean(vals))})
print('clustered graded tirmidhi units:', len(clu_rows))
print('  unit rho:', rho(clu_rows, lambda r: r['unit'] if r['unit'] is not None else np.nan),
      ' cluster-mean rho:', rho(clu_rows, lambda r: r['cmean']))
json.dump({'n': len(rows), 'shawahid_n': len(sh),
           'rho_all_fused': rho(rows, lambda r: r['fused'])[0],
           'rho_shawahid_fused': rho(sh, lambda r: r['fused'])[0],
           'rho_singleroute_fused': rho(sr, lambda r: r['fused'])[0],
           'rho_S': rho(rows, lambda r: r['S'] if r['S'] else np.nan)[0],
           'rho_S_norm': rho(rows, lambda r: (r['S'] ** (1.0 / r['L'])) if r['S'] else np.nan)[0],
           'clustered_n': len(clu_rows),
           'cluster_unit_rho': rho(clu_rows, lambda r: r['unit'] if r['unit'] is not None else np.nan)[0],
           'cluster_mean_rho': rho(clu_rows, lambda r: r['cmean'])[0]},
          open('item7b_results.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('saved item7b_results.json')
