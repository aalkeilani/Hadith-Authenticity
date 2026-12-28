"""Planted test for decision 137. Run: python plant_routes.py REPO UNITS_DIR [SEED]     (UNITS_DIR as make_units.py writes it)
Takes two hadiths of one chain each that share their first two to four men and then part, writes them as one isnad the way the books do
(«… عن الأعرج، عن أبي هريرة، وابن عجلان، عن أبيه، عن أبي هريرة»), lets the parser read it with the book's own knowledge, less this one witness for the
join, and counts: both routes right; first right and second left out; a wrong chain."""
import sys, json, random, importlib
from collections import Counter, defaultdict
REPO, U = sys.argv[1:3]; SEED = int(sys.argv[3]) if len(sys.argv) > 3 else 15301
sys.path.insert(0, REPO + '/engine')
def nm(x): return x.replace('أبو ', 'أبي ', 1) if x.startswith('أبو ') else x
tot = Counter()
for b in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'):
    m = importlib.import_module('parse_' + b); rng = random.Random(SEED); n = [0]; res, bad = Counter(), []
    raw = (U if b == 'ibn_hibban' else REPO + '/data/texts') + (f'/{b}_ordered.txt' if b == 'ibn_hibban' else f'/{b}_raw.txt')
    text = open(raw, encoding='utf-8').read()
    def read():
        units = m.read_units(text, True) if b == 'ibn_hibban' else m.read_units(text); n[0] += 1
        if n[0] == 3:
            one = sorted({tuple(u['chains'][0]) for u in units if len(u['chains']) == 1 and 4 <= len(u['chains'][0]) <= 8
                          and all(len(x.split()) < 6 and 'رجل' not in x for x in u['chains'][0]) and m.LASTS[m.akey(u['chains'][0][-1])] >= 3})
            by = defaultdict(list)
            for c in one:
                for k in (2, 3, 4):
                    if len(c) > k + 1: by[c[:k]].append(c)
            pairs = [(k, x, y) for k, v in sorted(by.items()) for x in v for y in v if x[len(k)] != y[len(k)] and not set(x[len(k):-1]) & set(y[len(k):-1])]
            for k, x, y in rng.sample(pairs, min(150, len(pairs))):
                t = '، '.join(f'{"حدثنا" if i < 2 else "عن"} {x[i] if i < 2 else nm(x[i])}' for i in range(len(x))) + '، و' + nm(y[len(k)]) + ''.join('، عن ' + nm(z) for z in y[len(k) + 1:])
                w = (m.akey(k[-1]), m.akey(y[len(k)])); m.NEXT[w] -= 1
                c = m.parse_isnad(m.tokenize(t + '، أن رسول الله ﷺ قال: «كذا»'), m.CFG, info={})[0]; m.NEXT[w] += 1
                r = 'both right' if sorted(map(tuple, c)) == sorted({x, y}) else 'second left out' if [tuple(z) for z in c] == [x] else 'wrong'
                res[r] += 1
                if r == 'wrong': bad.append((t, c))
        return units
    m.read_twice(read); print(b, dict(res)); tot += res
    for t, c in rng.sample(bad, min(4, len(bad))): print('   ', t, '\n      ', ' | '.join(' > '.join(x) for x in c))
print('all', dict(tot))
