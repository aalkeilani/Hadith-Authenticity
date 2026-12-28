import json, collections, re, os, sys, random
S = sys.argv[1]
os.chdir(os.path.join(S, 'fuseR12'))
src = open('fusion_v49e12.py', encoding='utf-8').read()
cut = src.index('_post_by_key = {}')
ns = {'__name__': 'x'}
exec(src[:cut], ns)
B = json.load(open('six_books_fused_v62.json', encoding='utf-8'))['units']
rows, cores = ns['rows'], ns['cores']
sons = collections.Counter(); why = collections.Counter(); ex = []
for b in ns['BOOKS']:
    kb = collections.defaultdict(list)
    for u in B[b]: kb[u['num']].append(u)
    for num, body in ns['load_units'](b):
        for ch in ns['extract_all_chains'](body):
            if ns['_pure_kin'](ch[-1]) is None: continue
            bd = ns['bind_chain'](ch)
            if bd[-1] is not None or bd[-2] is None: continue
            u = bd[-2]
            sons[u] += 1
            fk = ns['_patronymic'](u, 1)
            tea = ns['teachers_of'].get(u, ())
            if not fk: w = 'son row has no patronymic'
            elif not tea: w = 'son has no graph teachers'
            elif not [t for t in tea if ns['_ism_of'](t) == fk]: w = 'no teacher with ism = patronymic'
            else: w = 'teacher found but grandfather mismatch / ambiguous'
            why[w] += 1
            ex.append((b, num, ' > '.join(ch[-3:]), u, cores[u][:60], fk, w))
print('kin-terminal unbound chains:', sum(sons.values()), dict(why))
for u, n in sons.most_common(25):
    print(n, u, cores[u][:70], '| fk:', ns['_patronymic'](u, 1), '| teachers:', len(ns['teachers_of'].get(u, ())), '| twins:', ns['_TWINS_OF'].get(u))
random.seed(5)
for e in random.sample(ex, 10): print(e)
