"""Which numbered rows claim a bare kunya as their own (the _kunya_owner test, all hits listed),
with each row's sigla, for the unaliased kunya fragments of the e15 build."""
import importlib.util, sys
spec = importlib.util.spec_from_file_location('F', 'fusion_v49e15.py')
F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
def owners(w):
    out = []
    for t in sorted(F.tok2ent.get(w[1], ())):
        if t in F.FRAGMENT or not F.rows[t].get('entries'):
            continue
        z = F._zone(t)
        if any(z[k] in ({'ام'} if w[0] == 'ام' else {'ابو', 'ابي'}) and z[k + 1] == w[1]
               and (k == 0 or not F._not_own(z[k - 1])) for k in range(len(z) - 1)) and set(w[2:]) <= set(z):
            out.append(t)
    return out
for a in sorted(F.FRAGMENT):
    if a in F.ALIAS:
        continue
    nm = F._alias_name(F.rows[a].get('header'))
    w = [F._acc_fold(x) for x in F.norm(nm).split()]
    if not nm or w[0] not in ('ابو', 'ام'):
        continue
    o = owners(w)
    print(a, repr(nm), (F.rows[a].get('header') or '')[:60].replace('\n', ' '))
    for t in o:
        print('    ', t, '*' if F.rows[t].get('is_sahabi') else ' ', (F.rows[t].get('header') or '')[:70].replace('\n', ' '))
