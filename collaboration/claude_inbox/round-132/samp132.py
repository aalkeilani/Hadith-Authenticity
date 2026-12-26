"""samp132: round-132 samples. For each rule left out: the edges FINAL has and the leave-out graph lacks (adds)
and the reverse (removals), split by provenance; and FINAL against round 131's graph (x). Fresh fixed seeds.
Adds up to 20 each go to sp_<name>.txt for spotread.py. Usage: python samp132.py"""
import json, random, collections
def load(tag):
    E = {}
    for l in open(f'graph_v49g6_{tag}_edges.jsonl', encoding='utf-8'):
        o = json.loads(l); E[(o['student'], o['teacher'])] = o['prov']
    return E
Y = load('y')
for k, (n, tag) in enumerate((('F', 'yLnoF'), ('V', 'yLnoV'), ('H', 'yLnoH'), ('N', 'yLnoN'), ('X', 'x'))):
    B = load(tag)
    add = sorted(e for e in Y if e not in B); rem = sorted(e for e in B if e not in Y)
    print(n, len(B), '->', len(Y), '| adds', len(add), dict(collections.Counter(Y[e] for e in add)),
          '| removals', len(rem), dict(collections.Counter(B[e] for e in rem)))
    for m, pool, seed in (('add', add, 13301 + k), ('rem', rem, 13401 + k)):
        s = random.Random(seed).sample(pool, min(60 if n == 'F' and m == 'add' else 20, len(pool)))
        open(f'sp_{n}_{m}.txt', 'w', encoding='utf-8').write('\n'.join(f'{a}:{b}' for a, b in s) + '\n')
for e in ((3260, 5914), (8991, 5001), (222, 9722), (765, 6779), (9106, 9288), (5001, 3490), (8417, 8324), (6013, 8664)):
    print(e, Y.get(e))

