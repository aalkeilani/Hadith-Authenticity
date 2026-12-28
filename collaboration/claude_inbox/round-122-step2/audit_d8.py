"""D8 audit: compare e11 (fuseC1) and e12 (fuseD8) outputs on the same stack. Counts scored-unit and
terminal-binding changes, and prints a deterministic stratified sample of changed terminals
(the trimmed mention plus the bound row's header) for hand-checking.
usage: audit_d8.py <e11 dir> <e12 dir> <sample per book>"""
import os, sys, json, random, collections, importlib.util
d11, d12, k = sys.argv[1], sys.argv[2], int(sys.argv[3])
O11 = json.load(open(os.path.join(d11, 'six_books_fused_v61.json'), encoding='utf-8'))
O12 = json.load(open(os.path.join(d12, 'six_books_fused_v61.json'), encoding='utf-8'))
os.chdir(d12)
spec = importlib.util.spec_from_file_location('fz', os.path.join(d12, 'fusion_v49e12.py'))
F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
s11 = {s['book']: s for s in O11['summaries']}; s12 = {s['book']: s for s in O12['summaries']}
for b in s11:
    print(f"{b:9s} scored {s11[b]['scored_units']} -> {s12[b]['scored_units']} | p50 {s11[b]['fused_p50']:.3f} -> {s12[b]['fused_p50']:.3f}")
rng = random.Random(122)
tot = collections.Counter()
for b in s11:
    units = dict(F.load_units(b))
    newly, rebound = [], []
    for u, w in zip(O11['units'][b], O12['units'][b]):
        assert u['num'] == w['num']
        t11 = {tuple(c) for c in u['bound_chains']}
        for c in w['bound_chains']:
            if tuple(c) in t11: continue
            # find the e11 chain with the same prefix (all but the terminal)
            mate = [x for x in u['bound_chains'] if len(x) == len(c) and x[:-1] == c[:-1]]
            if not mate: tot['other_change'] += 1; continue
            if mate[0][-1] is None and c[-1] is not None: newly.append((u['num'], c)); tot['newly_bound'] += 1
            elif mate[0][-1] is not None and c[-1] is None: tot['lost'] += 1
            elif mate[0][-1] != c[-1]: rebound.append((u['num'], mate[0][-1], c)); tot['rebound'] += 1
    for tag, lst in (('NEW', newly), ('REB', rebound)):
        for item in rng.sample(lst, min(k, len(lst))):
            num = item[0]; c = item[-1]
            ms = [m for m in F.extract_all_chains(units[num]) if len(m) == len(c)]
            term = ms[0][-1] if ms else '?'
            h = (F.rows[c[-1]].get('header') or '')[:60].strip() if c[-1] is not None else None
            prev = f" was {item[1]} {(F.rows[item[1]].get('header') or '')[:40].strip()}" if tag == 'REB' else ''
            print(f'{tag} {b} {num} | {term!r} -> {c[-1]} {h}{prev}')
print(dict(tot))
