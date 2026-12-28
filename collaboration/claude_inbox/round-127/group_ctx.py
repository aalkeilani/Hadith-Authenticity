"""group_ctx.py A.json B.json N [SEED K]: the N largest (old -> new) position-rebind groups between two Six-Book
fused files, each with its commonest contexts (previous | mention | next) and books; with SEED and K, also a
uniform random sample of K single rebinds (positions) for adjudication. FZ names B's binder: chains are
re-extracted and re-bound with it to recover each position's mention (b_i == B's bound chain)."""
import os, sys, json, random, importlib.util
from collections import Counter, defaultdict
spec = importlib.util.spec_from_file_location('fz', os.environ['FZ'])
fz = importlib.util.module_from_spec(spec); spec.loader.exec_module(fz)
A = json.load(open(sys.argv[1], encoding='utf-8'))['units']
B = json.load(open(sys.argv[2], encoding='utf-8'))['units']
N = int(sys.argv[3])
SEED, K = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (None, 0)
rows = fz.rows
def lab(u):
    if u is None:
        return 'None'
    return '%d%s %s' % (u, '*' if rows[u].get('is_sahabi') else '', (rows[u].get('header') or '')[:44].strip())
grp = Counter(); ctx = defaultdict(Counter); allpos = []; unmatched = 0
for b in fz.BOOKS:
    oa, ob = iter(A[b]), iter(B[b])
    for num, body in fz.load_units(b):
        chs = fz.extract_all_chains(body)
        if not chs:
            continue
        a, o = next(oa), next(ob)
        assert a['num'] == num == o['num']
        ua, ub = a.get('bound_chains') or [], o.get('bound_chains') or []
        diffs = [(k, p) for k in range(min(len(ua), len(ub))) if len(ua[k]) == len(ub[k])
                 for p in range(len(ua[k])) if ua[k][p] != ub[k][p]]
        if not diffs:
            continue
        bound = [fz.bind_chain(c) for c in chs]
        for k, p in diffs:
            i = next((i for i, x in enumerate(bound) if x == ub[k]), None)
            if i is None:
                unmatched += 1
                continue
            c = chs[i]
            key = (ua[k][p], ub[k][p])
            t = (c[p - 1] if p else '', c[p], c[p + 1] if p + 1 < len(c) else '')
            grp[key] += 1; ctx[key][t] += 1
            allpos.append((b, num, p, len(c), t, key))
print('positions', len(allpos), '| unmatched', unmatched)
for key, n in grp.most_common(N):
    print('%5d  %s  ->  %s' % (n, lab(key[0]), lab(key[1])))
    for (pv, m, nx), k in ctx[key].most_common(4):
        print('        %4d  %s | %s | %s' % (k, pv[:28], m[:28], nx[:28]))
if K:
    random.Random(SEED).shuffle(allpos)
    print('\n=== random sample, seed %d, %d of %d positions' % (SEED, K, len(allpos)))
    for j, (b, num, p, L, (pv, m, nx), key) in enumerate(allpos[:K], 1):
        print('#%02d %s %s pos %d/%d: %s | %s | %s' % (j, b, num, p, L, pv[:30], m[:30], nx[:30]))
        print('      old %s\n      new %s' % (lab(key[0]), lab(key[1])))
