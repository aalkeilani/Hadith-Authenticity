"""Why units lost their score or their MUSNAD label under e20 (decision 135).
Run in a directory with both binders and their inputs: python losses.py FLAT_E19 FLAT_E20 LOST.json A2_FLIPS.json [SEED]"""
import json, random, sys
from collections import Counter
FO, FN, LO, FL = sys.argv[1:5]; SEED = int(sys.argv[5]) if len(sys.argv) > 5 else 31
sys.path.insert(0, '.'); sys.argv = ['x']
import fusion_v49e19 as A, fusion_v49e20 as B
from class_counts_units import units
J = lambda p: json.load(open(p, encoding='utf-8'))
fo, fn, lost = J(FO), J(FN), J(LO); down = [x for x in J(FL) if x[2] == 'MARFU_MUSNAD']
U = {b: list(units(b)) for b in fn}
_it = iter(U['ahmad'])  # the scores also count the continuation units, which have no chain of their own
U['ahmad'] = [('', '') if json.loads(l).get('continuation') else next(_it) for l in open('musnad_units.jsonl', encoding='utf-8')]


def kind(b, k):
    t = U[b][k][1]; o, n = A.extract_all_chains(t), B.extract_all_chains(t); t = B.norm(t).replace('\n', ' ')
    if not n: return 'no chain now', o, n, [], t
    x = [m for m, e in zip(n[0], B.bind_chain(n[0])) if e is None]; new = [m for m in x if not o or m not in o[0]]
    return 'a man newly read has no entry' if new else 'a man read before has no entry' if x else 'every man bound', o, n, new or x, t


def show(b, k, w, size=230):
    print(b, U[b][k][0], k, '|', w[0], '|', w[3][:2], '\n  ', *[' < '.join(c[0]) if c else '-' for c in w[1:3]], w[4][:size], sep='\n   ')


rows = [(b, k, kind(b, k)) for b, k, *_ in lost]
print('lost', len(rows), dict(Counter(w[0] for _, _, w in rows))); print({b: dict(Counter(w[0] for c, _, w in rows if c == b)) for b in U})
print('men without an entry', Counter(w[3][0] for _, _, w in rows if w[0].startswith('a man newly')).most_common(45))
random.seed(SEED); print('### LOST, sample')
for x in random.sample(rows, 24): show(*x)
print('### GONE')
for b in U:
    for k in fo[b].keys() - fn[b].keys(): show(b, int(k), kind(b, int(k)))
print('### DEMOTED', len(down))
for b, k, _, label, *_ in down:
    if b not in U: print(b, k, label); continue
    w = kind(b, k); print(b, U[b][k][0], label, '|', ' < '.join(w[1][0][-2:]) if w[1] else '-', '>>', ' < '.join(w[2][0][-3:]) if w[2] else '-', '|', w[3][:1])
