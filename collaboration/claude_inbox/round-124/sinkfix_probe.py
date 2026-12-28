"""sinkfix_probe: effect of the sink rule in fuse_unit. Current (e13): a sink is a node that teaches
no one in the pooled DAG. Fix: every used chain's collector-side end (seg[0]) is a sink. Measured on
every multi-chain unit of the 11 books and on every cluster of stem8."""
import json, sys, inspect, importlib.util, statistics as st
import numpy as np
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e13.py'); fus = importlib.util.module_from_spec(spec); sys.argv = ['x']; spec.loader.exec_module(fus)
src = inspect.getsource(fus.fuse_unit)
old = """    terminals = [v for v in nodes if v not in sources and
                 not any(v in ts for ts in teachers_in.values())] or list(students)"""
assert src.count(old) == 1
new = """    terminals = sorted({c[0] for c in used if c[0] not in sources} or set(students))"""
ns = dict(fus.__dict__); exec(src.replace(old, new).replace('def fuse_unit(', 'def fuse_unit_fix('), ns)
fix = ns['fuse_unit_fix']
f6 = json.load(open('six_books_fused_v63.json', encoding='utf-8'))['units']
fA = json.load(open('musnad_ahmad_scored_v6.json', encoding='utf-8'))['units']
fN = json.load(open('item6_books_fused_v3.json', encoding='utf-8'))['units']
allu = {**f6, **fA, **fN}
print('== units (>= 2 bound chains)')
import os
SKIP_UNITS = os.environ.get('SKIP_UNITS')
tot = 0
for b, units in ([] if SKIP_UNITS else allu.items()):
    n = ch = 0; d = []
    for u in units:
        bc = u.get('bound_chains') or []
        if len(bc) < 2 or u.get('fused') is None: continue
        n += 1
        a = fus.fuse_unit(bc)[0]; z = fix(bc)[0]
        if a is None or z is None: continue
        if abs(a - z) > 1e-9: ch += 1; d.append(z - a)
    tot += ch
    print(f'  {b:13s} multi-chain {n:5d} | changed {ch:4d} | median change {st.median(d) if d else 0:+.3f} | max {max(d) if d else 0:+.3f} | min {min(d) if d else 0:+.3f}')
print('  total changed units', tot)
cl = json.load(open('eleven_books_clusters_stem8.json', encoding='utf-8'))['clusters']
lookup = {}
for b, units in allu.items():
    for p, u in enumerate(units): lookup[(b, p)] = u
g_old, g_new, chg = [], [], 0
for c in cl:
    pooled, seen = [], set()
    for m in c['members']:
        u = lookup.get((m['book'], m['pos']))
        if not u: continue
        for b in u.get('bound_chains') or []:
            k = tuple(-1 if x is None else x for x in b)
            if k in seen: continue
            seen.add(k); pooled.append(b)
    if len(pooled) < 2: continue
    s0, single, _b, _n = fus.fuse_unit(pooled)
    if s0 is None or single is None: continue
    s1 = fix(pooled)[0]
    g_old.append(s0 - single); g_new.append(s1 - single); chg += abs(s1 - s0) > 1e-9
    if s1 - single < -1e-9: print('  still negative', c['cluster'], c['books'], round(s0, 3), round(s1, 3), round(single, 3), [len(x) for x in pooled], [x[0] for x in pooled], [x[-1] for x in pooled])
g_old, g_new = np.array(g_old), np.array(g_new)
print('== clusters: n', len(g_old), '| changed', chg)
print('  gain now: mean %.4f median %.4f negative %d min %.3f' % (g_old.mean(), np.median(g_old), (g_old < -1e-9).sum(), g_old.min()))
print('  gain fix: mean %.4f median %.4f negative %d min %.3f' % (g_new.mean(), np.median(g_new), (g_new < -1e-9).sum(), g_new.min()))
