"""loo_table: one row per rule: what the final graph (all rules) has that the graph without that rule
lacks, and the reverse. Columns: edges and reciprocal of the leave-one-out graph, e16 / v60 hop-instance
coverage of it and of the final graph, edges the rule adds (attested by e16 chains) and removes
(attested). Usage: python loo_table.py FINAL_EDGES rule=LOO_EDGES ..."""
import json, sys, collections, os
def hops_of(paths):
    hop = collections.Counter()
    for p in paths:
        d = json.load(open(p, encoding='utf-8'))
        units = d.get('units', d)
        it = (u for us in units.values() for u in us) if isinstance(units, dict) else iter(units)
        for u in it:
            for ch in u.get('bound_chains') or []:
                bb = [x for x in ch if x is not None]
                for k in range(len(bb) - 1): hop[(bb[k], bb[k + 1])] += 1
    return hop
H16 = hops_of(['six_books_fused_v66.json', 'musnad_ahmad_scored_v9.json', 'item6_books_fused_v6.json'])
H60 = hops_of(['six_books_fused_v60.json', 'musnad_ahmad_scored_v3.json'])
T16, T60 = sum(H16.values()), sum(H60.values())
def load(f):
    E = {}
    for l in open(f, encoding='utf-8'):
        o = json.loads(l); E[(o['student'], o['teacher'])] = o['prov']
    return E
def cov(E, H, T): return sum(c for e, c in H.items() if e in E) / T
F = load(sys.argv[1])
print(f'final: edges {len(F)} reciprocal {sum(1 for p in F.values() if p == "reciprocal")} '
      f'cov e16 {cov(F, H16, T16):.4f} v60 {cov(F, H60, T60):.4f}')
print('| rule | edges without | reciprocal without | e16 cov without -> with | v60 cov without -> with | '
      'adds (e16-attested, hops) | removes (e16-attested, hops) |')
print('|---|---|---|---|---|---|---|')
for spec in sys.argv[2:]:
    r, f = spec.split('=', 1)
    L = load(f)
    add = set(F) - set(L); rem = set(L) - set(F)
    aa = [e for e in add if H16[e]]; ra = [e for e in rem if H16[e]]
    print(f'| {r} | {len(L):,} | {sum(1 for p in L.values() if p == "reciprocal"):,} | '
          f'{cov(L, H16, T16):.4f} -> {cov(F, H16, T16):.4f} | {cov(L, H60, T60):.4f} -> {cov(F, H60, T60):.4f} | '
          f'{len(add):,} ({len(aa):,}, {sum(H16[e] for e in aa):,}) | {len(rem):,} ({len(ra):,}, {sum(H16[e] for e in ra):,}) |')
