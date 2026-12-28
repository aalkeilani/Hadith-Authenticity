"""Unit counts between two staged builds (decision 131). Usage: python count_units.py OLD_DIR NEW_DIR
Writes changed_units.json in the current directory. Units are paired by sequence, not by printed number."""
import json
import os
import sys
from collections import Counter
from difflib import SequenceMatcher

A, B = sys.argv[1:3]
rd = lambda d, f: json.load(open(os.path.join(d, f), encoding='utf-8'))['units']
sc = lambda x: x.get('fused') is not None
unb = lambda L: sum(v is None for x in L for q in x.get('bound_chains') or [] for v in q)
above = lambda L: sum(sc(x) and x.get('best_single') is not None and x['fused'] > x['best_single'] + 1e-9 for x in L)
total, changed = Counter(), []
for f in ('six_books_fused_v67.json', 'musnad_ahmad_scored_v10.json', 'item6_books_fused_v7.json'):
    a, b = rd(A, f), rd(B, f)
    for k in b:
        X, Y = a[k], b[k]
        nx, ny = [str(x['num']) for x in X], [str(x['num']) for x in Y]
        pairs = list(zip(range(len(X)), range(len(Y)))) if nx == ny else [
            (m.a + i, m.b + i) for m in SequenceMatcher(None, nx, ny, False).get_matching_blocks() for i in range(m.size)]
        won = lost = ch = 0
        for i, j in pairs:
            p, q = sc(X[i]), sc(Y[j])
            won += q and not p
            lost += p and not q
            if X[i].get('bound_chains') != Y[j].get('bound_chains'):
                ch += 1
                changed.append((k, i, j, X[i], Y[j]))
        i1, j1 = {i for i, _ in pairs}, {j for _, j in pairs}
        won += sum(sc(y) for j, y in enumerate(Y) if j not in j1)
        lost += sum(sc(x) for i, x in enumerate(X) if i not in i1)
        print(k, 'units', len(X), len(Y), 'unpaired', len(X) - len(i1), len(Y) - len(j1), 'scored', sum(map(sc, X)), sum(map(sc, Y)),
              f'+{won} -{lost} changed {ch}', 'unbound', unb(X), unb(Y), 'above best single', above(X), above(Y))
        total.update(before=sum(map(sc, X)), after=sum(map(sc, Y)), won=won, lost=lost, changed=ch)
print(dict(total))
name = lambda r: next(v for v in r.values() if isinstance(v, str) and (v.startswith('MARFU_') or v in ('MAWQUF', 'MAQTU', 'UNRESOLVED')))
for d in (A, B):
    L = [json.loads(x) for x in open(os.path.join(d, 'a2_labels_v5.jsonl'), encoding='utf-8')]
    print('A2 rows', len(L), dict(Counter(map(name, L))))
json.dump([(k, i, j, x['num'], x.get('bound_chains'), y.get('bound_chains'), x.get('fused'), y.get('fused')) for k, i, j, x, y in changed],
          open('changed_units.json', 'w', encoding='utf-8'), ensure_ascii=False)
