"""who_mentions.py V6JSON ROW [ROW ...]: for each row, the mention strings (previous | mention | next) that bind
to it in the Six-Book file, at any chain position. run_book skips units without chains, so units are matched
in order on the ones with chains; only units whose output holds a wanted row are re-bound (binder: FZ)."""
import os, sys, json, importlib.util
from collections import Counter, defaultdict
spec = importlib.util.spec_from_file_location('fz', os.environ.get('FZ', 'fusion_v49e15.py'))
fz = importlib.util.module_from_spec(spec); spec.loader.exec_module(fz)
v = json.load(open(sys.argv[1], encoding='utf-8'))['units']
want = {int(x) for x in sys.argv[2:]}
hits = defaultdict(Counter)
nmis = 0
for b in fz.BOOKS:
    outs = iter(v[b])
    for num, body in fz.load_units(b):
        chs = fz.extract_all_chains(body)
        if not chs:
            continue
        o = next(outs)
        if o['num'] != num:
            nmis += 1
            continue
        if not any(set(bc or []) & want for bc in o.get('bound_chains') or []):
            continue
        for ch in chs:
            bc = fz.bind_chain(ch)
            for k, u in enumerate(bc):
                if u in want:
                    hits[u][(ch[k - 1] if k else '', ch[k], ch[k + 1] if k + 1 < len(ch) else '')] += 1
print('misaligned units:', nmis)
for u in sorted(want):
    print(u, (fz.rows[u].get('header') or '')[:70], '| positions:', sum(hits[u].values()))
    for (p, m, n), k in hits[u].most_common(8):
        print(f'   {k:4d}  {p} | {m} | {n}')
