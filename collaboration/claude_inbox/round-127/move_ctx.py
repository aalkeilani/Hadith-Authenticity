"""move_ctx.py A.json B.json OLD NEW [N]: units whose first bound chain's terminal moves OLD -> NEW between two
fused files (Musnad / Item-6 / Six-Book layout {'units': {book: [unit]}}), with the last three mentions."""
import json, sys
from collections import Counter
a = json.load(open(sys.argv[1], encoding='utf-8'))['units']
b = json.load(open(sys.argv[2], encoding='utf-8'))['units']
old, new = int(sys.argv[3]), int(sys.argv[4])
N = int(sys.argv[5]) if len(sys.argv) > 5 else 12
ctx = Counter(); ex = []
for book in a:
    ia = {str(u['num']): u for u in a[book]}
    for u in b.get(book, []):
        o = ia.get(str(u['num']))
        if not o or not o.get('bound_chains') or not u.get('bound_chains'):
            continue
        if o['bound_chains'][0][-1] == old and u['bound_chains'][0][-1] == new:
            ch = (u.get('chains') or [[]])[0]
            k = ' | '.join(ch[-3:]) if ch else '?'
            ctx[k] += 1
            if len(ex) < 3:
                ex.append((book, u['num'], ' | '.join(ch)))
print('moves', sum(ctx.values()))
for k, n in ctx.most_common(N):
    print('%4d  %s' % (n, k))
for e in ex:
    print(e)
