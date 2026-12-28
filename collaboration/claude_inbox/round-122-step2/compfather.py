import json, collections, os, sys, random
S = sys.argv[1]
os.chdir(os.path.join(S, 'fuseR12'))
src = open('fusion_v49e12.py', encoding='utf-8').read()
ns = {'__name__': 'x'}
exec(src[:src.index('_post_by_key = {}')], ns)
rows, cores, fulls = ns['rows'], ns['cores'], ns['fulls']
ism, pat, kun = ns['_ism_of'], ns['_patronymic'], ns['_kunyas']
SAH = [v for v in range(len(rows)) if rows[v].get('is_sahabi') and rows[v].get('merged_into') is None]
print('live Companion rows', len(SAH))
def comp_father(u):
    fk, gk, ggk = pat(u, 1), pat(u, 2), pat(u, 3)
    if not fk: return None, 'no fk'
    du = ns['med_death'](rows[u])
    c = []
    for v in SAH:
        if not (ism(v) == fk or fk in kun(v)): continue
        if gk and pat(v, 1) != gk: continue
        if ggk and pat(v, 2) != ggk: continue
        if not gk and not (ns['_nisba_tokens'](u) & ns['_nisba_tokens'](v)): continue
        dv = ns['med_death'](rows[v])
        if du is not None and dv is not None and not (15 <= du - dv <= 60): continue
        c.append(v)
    c = sorted({ns['_backbone_swap'](v) for v in c})
    if len(c) == 1: return c[0], 'unique'
    return None, 'none' if not c else 'ambiguous %d' % len(c)
res = collections.Counter(); ex = []; seen = {}
for b in ns['BOOKS']:
    for num, body in ns['load_units'](b):
        for ch in ns['extract_all_chains'](body):
            if ns['_pure_kin'](ch[-1]) is None or ns['_pure_kin'](ch[-1]) not in ns['KIN_FATHER']: continue
            bd = ns['bind_chain'](ch)
            if bd[-1] is not None or bd[-2] is None: continue
            u = bd[-2]
            if u not in seen: seen[u] = comp_father(u)
            v, w = seen[u]
            res[w.split()[0]] += 1
            ex.append((b, num, u, v, w))
print(dict(res))
byu = collections.Counter((e[2], e[3]) for e in ex)
for (u, v), n in sorted(((k, n) for k, n in byu.items() if k[1] is not None), key=lambda x: -x[1]):
    print(n, '|', cores[u][:55], '=>', (cores[v][:55] if v is not None else seen[u][1]))
