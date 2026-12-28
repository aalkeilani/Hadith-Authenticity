import json, collections
f60 = json.load(open('six_books_fused_v60.json', encoding='utf-8'))
fA = json.load(open('musnad_ahmad_scored_v3.json', encoding='utf-8'))
hop = collections.Counter()
def eat(chains):
    for ch in chains:
        bb = [x for x in ch if x is not None]
        for k in range(len(bb) - 1): hop[(bb[k], bb[k + 1])] += 1
for units in f60['units'].values():
    for u in units: eat(u.get('bound_chains') or [])
for u in fA['units']['ahmad']: eat(u.get('bound_chains') or [])
tot = sum(hop.values())
for f in ('graph_v49g4_edges.jsonl', 'graph_v49g5_edges.jsonl'):
    E = {}
    for l in open(f, encoding='utf-8'):
        o = json.loads(l); E[(o['student'], o['teacher'])] = o.get('provenance') or o.get('prov')
    att = sum(1 for e in E if hop[e] > 0)
    cov = sum(c for e, c in hop.items() if e in E)
    byp = collections.defaultdict(lambda: [0, 0])
    for e, p in E.items():
        byp[p][0] += 1; byp[p][1] += hop[e] > 0
    print(f, 'edges', len(E), 'chain-attested', att, f'({att/len(E):.3f})', 'hop-instance coverage', f'{cov/tot:.4f}', 'distinct hops >=5 covered', sum(1 for e, c in hop.items() if c >= 5 and e in E), '/', sum(1 for c in hop.values() if c >= 5))
    print('   by provenance (n, attested share):', {p: (n, round(a / n, 3)) for p, (n, a) in sorted(byp.items(), key=lambda x: -x[1][0])})

