"""Ruling 122 Q1 (D3 check): units whose fused DAG reaches Anas ibn Malik (574) as a chain terminal,
per book, per fusion run. Usage: anas.py dir1 dir2 ... (each holds six_books_fused_v61.json)."""
import json, sys, os, collections
BOOKS = ('bukhari', 'muslim', 'abudawud', 'tirmidhi', 'nasai', 'ibnmajah')
TARGETS = {574: 'Anas b. Malik', 7302: 'Abu Hurayra', 8417: 'Aisha', 8647: 'Jabir b. Abd Allah'}
rows = []
for d in sys.argv[1:]:
    o = json.load(open(os.path.join(d, 'six_books_fused_v61.json'), encoding='utf-8'))
    c = collections.Counter()
    for b in BOOKS:
        for u in o['units'][b]:
            if u.get('fused') is None:
                continue
            terms = {ch[-1] for ch in u.get('bound_chains') or [] if ch and ch[-1] is not None}
            for t in TARGETS:
                if t in terms:
                    c[(b, t)] += 1
    rows.append((os.path.basename(d), c))
for t, name in TARGETS.items():
    print(f'== {t} {name}')
    print('run'.ljust(10), ' '.join(b[:8].rjust(8) for b in BOOKS), 'total'.rjust(7))
    for r, c in rows:
        v = [c[(b, t)] for b in BOOKS]
        print(r.ljust(10), ' '.join(str(x).rjust(8) for x in v), str(sum(v)).rjust(7))
