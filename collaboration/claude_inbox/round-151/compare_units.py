"""Old against new unit files of the four Item-6 books (decision 136).
python compare_units.py REPO OLDDIR NEWDIR OUT.jsonl
Counts changed chains (longer, shorter, other), changed texts, and the development golden; writes every changed unit to OUT.jsonl."""
import sys, json, re, unicodedata
from collections import Counter, defaultdict
repo, old, new, out = sys.argv[1:5]
BOOKS = ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban')


def load(d, b): return [json.loads(l) for l in open(f'{d}/item6_units_{b}_prod.jsonl', encoding='utf-8')]


rows = []
for b in BOOKS:
    A, B, c = load(old, b), load(new, b), Counter()
    assert [(x['seq'], x['num'], x['section']) for x in A] == [(x['seq'], x['num'], x['section']) for x in B]
    for x, y in zip(A, B):
        c['text'] += x['body'] != y['body']
        if x['chains'] == y['chains']:
            continue
        p, q = (x['chains'] or [[]])[0], (y['chains'] or [[]])[0]
        hero = bool((x.get('an_subject') or {}).get('appended')) and not (y.get('an_subject') or {}).get('appended') and len(q) < len(p)
        kind = 'hero' if hero else 'longer' if len(q) > len(p) else 'shorter' if len(q) < len(p) else 'other'
        c[kind] += 1
        rows.append({'b': b, 'seq': y['seq'], 'num': y['num'], 'kind': kind, 'old': x['chains'], 'new': y['chains'], 'body': y['body'][:700]})
    print(b, len(B), dict(c))
with open(out, 'w', encoding='utf-8') as f:
    f.writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in rows)

# development golden: the Ibn Hibban labels carry the seq of an older segmentation, so they are matched by number and first name
ok = Counter()
N = {b: load(new, b) for b in BOOKS}
O = {b: load(old, b) for b in BOOKS}
for g in map(json.loads, open(f'{repo}/golden/golden_item6_dev.jsonl', encoding='utf-8')):
    b = g['book']
    if b == 'ibn_hibban':
        cand = [i for i, u in enumerate(N[b]) if u['num'] == g['num']]
        first = lambda i: O[b][i]['chains'] and g['chains'] and O[b][i]['chains'][0][0] == g['chains'][0][0]
        cand = sorted(cand, key=lambda i: (O[b][i]['chains'] != g['chains'], not first(i)))
        i = cand[0]
    else:
        i = next(i for i, u in enumerate(N[b]) if u['seq'] == g['seq'])
    was, now = O[b][i]['chains'] == g['chains'], N[b][i]['chains'] == g['chains']
    ok[b, 'old'] += was
    ok[b, 'new'] += now
    if was and not now:
        print('golden differs', b, g['num'], '\n  gold', g['chains'], '\n  new ', N[b][i]['chains'], '\n  ', N[b][i]['body'][:330].replace('\n', ' '))
print('dev golden', {f'{b} {k}': v for (b, k), v in sorted(ok.items())})
