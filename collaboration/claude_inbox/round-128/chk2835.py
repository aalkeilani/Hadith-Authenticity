import json, sys
from collections import Counter
S = sys.argv[1]
for tag, d in (('e15h', S + r'\e15h'), ('e16h', S + r'\e16h')):
    v = '65' if tag == 'e15h' else '66'
    c = Counter()
    for fn, key in ((f'six_books_fused_v{v}.json', None), (f'musnad_ahmad_scored_v{"8" if v=="65" else "9"}.json', None), (f'item6_books_fused_v{"5" if v=="65" else "6"}.json', None)):
        f = json.load(open(d + '\\' + fn, encoding='utf-8'))
        for b, us in f['units'].items():
            for u in us:
                for ch in u.get('bound_chains') or []:
                    bb = [x for x in ch if x is not None]
                    if len(ch) >= 2 and ch[-1] in (2835, 2573):
                        c[(ch[-1], ch[-2])] += 1
    print(tag, {k: c[k] for k in ((2835, 5837), (2573, 9225), (2573, 5832))}, 'all 2835', sum(v for k, v in c.items() if k[0] == 2835), 'all 2573', sum(v for k, v in c.items() if k[0] == 2573))