"""smp_all (review 134, finding 2): random samples of the hops that change between two binders, over all 11 books.

It replaces smp_oos.py, which dropped the whole Musnad (musnad_units.jsonl has no `chains` key). Here the units whose
bound chains differ between the two builds are bound again with both binders, from the same chains the pipeline uses:
extract_all_chains for the Six Books, normalize_unit + extract_all_chains for the Musnad, the unit's own `chains` for
Item 6. No chain is dropped; the script counts any chain whose two bindings differ in length.

Run in the staged build folder. Usage: python smp_all.py OLD_BINDER OLD_DIR NEW_BINDER SEED_BASE N
  OLD_DIR holds the old build's fused files ('.' when their names differ from the new ones: v66 / v9 / v6).
Prints counts, then N random changed hops of the Six Books and N of the other books, without those that go to al-Layth
4727 or al-Ḥumaydī 2863."""
import importlib.util
import json
import os
import random
import re
import sys
from collections import Counter

OLD, ODIR, NEW, SEED, N = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
sys.argv = ['x']


def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


def units(path):
    u = json.load(open(path, encoding='utf-8'))['units']
    return u if isinstance(u, dict) else {'ahmad': u}


A, B = load(OLD, 'old_binder'), load(NEW, 'new_binder')
mus = load('musnad_fusion13.py', 'mus')
new_f = ['six_books_fused_v67.json', 'musnad_ahmad_scored_v10.json', 'item6_books_fused_v7.json']
old_f = (['six_books_fused_v66.json', 'musnad_ahmad_scored_v9.json', 'item6_books_fused_v6.json'] if ODIR == '.'
         else [os.path.join(ODIR, f) for f in new_f])
pool, stats = [], Counter()
for part, (fo, fn) in enumerate(zip(old_f, new_f)):
    uo, un = units(fo), units(fn)
    for bk in un:
        if part == 0:
            src = [u[-1] if not isinstance(u, dict) else u['body'] for u in B.load_units(bk)]
            chains_all = [c for c in (B.extract_all_chains(b) for b in src) if c]
        elif part == 1:
            src = [json.loads(l) for l in open('musnad_units.jsonl', encoding='utf-8')]
            chains_all = None
        else:
            src = [json.loads(l) for l in open(f'item6_units_{bk}_prod.jsonl', encoding='utf-8')]
            chains_all = [u.get('chains') or [] for u in src]
        size = len(chains_all) if chains_all is not None else len(src)
        assert size == len(un[bk]) == len(uo[bk]), (bk, size, len(un[bk]), len(uo[bk]))
        for i, (p, q) in enumerate(zip(uo[bk], un[bk])):
            if (p.get('bound_chains') or []) == (q.get('bound_chains') or []):
                continue
            stats['units'] += 1
            chains = (chains_all[i] if chains_all is not None
                      else B.extract_all_chains(mus.normalize_unit(src[i]['body'][:3000])[0]))
            for c in chains:
                x, y = A.bind_chain(c), B.bind_chain(c)
                if len(x) != len(y) or len(x) != len(c):
                    stats['length differs'] += 1
                    continue
                pool += [(part, bk, c, k, g, h) for k, (g, h) in enumerate(zip(x, y)) if g != h]
rows = B.rows
K = {r['uid']: r['name'] for r in map(json.loads, open('header_names_v2.jsonl', encoding='utf-8'))}


def nm(u):
    if u is None:
        return '∅'
    return f"{u} {re.sub('[' + chr(0x64b) + '-' + chr(0x652) + ']', '', rows[u].get('header') or '')[:62]}" + (
        ' ++' + K[u][:40] if u in K else '')


print(dict(stats), '| changed hops', len(pool), dict(Counter(x[1] for x in pool)), '| unbound -> bound',
      sum(x[4] is None for x in pool), '| bound -> unbound', sum(x[5] is None for x in pool))
print('most frequent:')
for (g, h), v in Counter((x[4], x[5]) for x in pool).most_common(30):
    print('  ', v, nm(g)[:48], '=>', nm(h)[:70])
for label, want in (('Six Books', lambda p: p == 0), ('other books', lambda p: p > 0)):
    q = [x for x in pool if want(x[0]) and x[5] not in (4727, 2863)]
    print(f'--- {label}: {min(N, len(q))} of {len(q)}, seed {SEED}')
    for part, bk, c, k, g, h in random.Random(SEED).sample(q, min(N, len(q))):
        print(bk, '|', ' > '.join('**' + m + '**' if i == k else m for i, m in enumerate(c[:9])), '|', nm(g)[:52], '=>', nm(h))
    SEED += 1
