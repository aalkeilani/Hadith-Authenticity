"""Why an Item-6 book's fused median moves between two runs (a, b): for units scored in both, splits
the fused change by what changed in the bound chains (nothing / terminal / interior / length) and
prints n sampled units with the largest rise: mention chain, both bindings (uid + header head) and
both scores. Usage: i6why.py <a item6_books_fused*.json> <b ...json> <book> <units.jsonl> [n]"""
import sys, json, statistics as st, collections
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
T = [json.loads(l) for l in open(S + r'\fuseC3\tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
h = lambda u: '-' if u is None else f"{u}:{(T[u].get('header') or '')[:28]}"
A = json.load(open(sys.argv[1], encoding='utf-8'))['units'][sys.argv[3]]
B = json.load(open(sys.argv[2], encoding='utf-8'))['units'][sys.argv[3]]
U = [json.loads(l) for l in open(sys.argv[4], encoding='utf-8')]
n = int(sys.argv[5]) if len(sys.argv) > 5 else 12
cls = collections.defaultdict(list)
rows = []
for x, y, u in zip(A, B, U):
    if x.get('fused') is None or y.get('fused') is None:
        continue
    ca, cb = x.get('bound_chains') or [], y.get('bound_chains') or []
    if ca == cb: k = 'same chains'
    elif [c[-1] for c in ca if c] != [c[-1] for c in cb if c]: k = 'terminal changed'
    elif [len(c) for c in ca] != [len(c) for c in cb]: k = 'length changed'
    else: k = 'interior changed'
    d = y['fused'] - x['fused']
    cls[k].append(d)
    rows.append((d, k, u, x, y))
for k, v in sorted(cls.items()):
    print(f'{k:18s} n {len(v):5d}  median d {st.median(v):+.3f}  mean d {sum(v) / len(v):+.3f}')
print('all both-scored medians: a %.3f b %.3f' % (st.median(r[3]['fused'] for r in rows), st.median(r[4]['fused'] for r in rows)))
rows.sort(key=lambda r: -r[0])
for d, k, u, x, y in rows[:n]:
    print(f"== seq {u['seq']} num {u['num']} d {d:+.3f} ({k}) a {x['fused']:.3f} b {y['fused']:.3f}")
    print('   mentions:', ' / '.join(' > '.join(c) for c in u['chains'])[:240])
    print('   a:', ' / '.join(' > '.join(h(v) for v in c) for c in x.get('bound_chains') or [])[:300])
    print('   b:', ' / '.join(' > '.join(h(v) for v in c) for c in y.get('bound_chains') or [])[:300])
