"""Why does a bare «الزهري» bind to 6869 in 'Ilal cases 431/463? Show the DP's candidate list per
position (instrumented copy of _bind_dp's candidate stage) and edges among the key rows."""
import os, sys, json, importlib.util, re
d = sys.argv[1]; os.chdir(d)
src = open('fusion_v49e12.py', encoding='utf-8').read()
# instrument: record cand_lists when the DP builds them
src = src.replace('def _bind_dp(mentions, ban=frozenset()):\n    cand_lists = []',
                  'PROBE = {}\ndef _bind_dp(mentions, ban=frozenset()):\n    cand_lists = []\n    PROBE["c"] = cand_lists', 1)
assert 'PROBE["c"] = cand_lists' in src
ns = {'__name__': 'probe'}
exec(compile(src, 'fusion_v49e12_probe', 'exec'), ns)
cases = {json.loads(l)['case']: json.loads(l) for l in open('ilal_bound_ent3.jsonl', encoding='utf-8')}
H = lambda u: (ns['rows'][u].get('header') or '')[:40].strip()
T = ns['teachers_of']
for k in map(int, sys.argv[2:]):
    m = [ns['norm'](n).rstrip(' ح') for n in cases[k]['chain_names']]
    b = ns['bind_chain'](m)
    print('== case', k, m, '->', b)
    for j, cl in enumerate(ns['PROBE']['c']):
        ids = [c if isinstance(c, int) else (c[0] if isinstance(c, (tuple, list)) else c) for c in cl][:12]
        print(f'  [{j}] {m[j][:20]:20} n={len(cl)} 9437 in? {9437 in ids or any((isinstance(c,(tuple,list)) and c and c[0]==9437) for c in cl)} | first: {cl[:6]}')
print('edges 2438->9437', 9437 in T.get(2438, ()), '| 9437->9148', 9148 in T.get(9437, ()), '| 2156->9437', 9437 in T.get(2156, ()), '| 9437->408', 408 in T.get(9437, ()))
print('tok2ent الزهري size', len(ns['tok2ent'].get('الزهري', ())), '| 9437 in it', 9437 in ns['tok2ent'].get('الزهري', ()))
print('9437 header', H(9437), '| core', ns['cores'][9437][:60])
