"""e14 vs e15 ʿIlal ent4 bindings (same uid space, ksc): every changed position with both rows' headers.
Usage: cmp_ilal.py OLD NEW KSC"""
import json, sys, collections
old = {json.loads(l)['case']: json.loads(l) for l in open(sys.argv[1], encoding='utf-8')}
new = {json.loads(l)['case']: json.loads(l) for l in open(sys.argv[2], encoding='utf-8')}
ksc = [json.loads(l) for l in open(sys.argv[3], encoding='utf-8')]
def h(u):
    if u is None:
        return 'None'
    return ('%d%s %s' % (u, '*' if ksc[u].get('is_sahabi') else '', (ksc[u].get('header') or '').strip()))[:46]
c = collections.Counter()
moves = collections.Counter()
for k in sorted(old):
    a, b = old[k], new[k]
    c[('fb', a['fully_bound'], '->', b['fully_bound'])] += 1
    ra = a['bound_rows_partial']   # the binder's positions, None where unbound
    rb = b['bound_rows_partial']
    a, b = dict(a, bound_rows=ra), dict(b, bound_rows=rb)
    diff = [j for j, (x, y) in enumerate(zip(ra, rb)) if x != y]
    if not diff:
        continue
    c['changed'] += 1
    print(f'== case {k} mode {a["mode"]} cat {a.get("category")} fb {a["fully_bound"]}->{b["fully_bound"]}')
    for j in diff:
        x, y = a['bound_rows'][j], b['bound_rows'][j]
        moves[(x, y)] += 1
        print(f'   [{j}] {a["chain_names"][j][:24]:24} | {h(x):46} -> {h(y)}')
print(dict(c))
print('moves:')
for (x, y), n in moves.most_common(40):
    print(f'  {n:3d}  {h(x):46} -> {h(y)}')
