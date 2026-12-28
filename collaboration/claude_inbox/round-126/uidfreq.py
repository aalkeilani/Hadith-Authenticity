"""uidfreq: how often each Tahdhib row is bound (any chain position) in the Six Books, canonical v64 against
one or more variant six_books_fused_v65.json files. Prints the given rows, then the largest gains and losses.
Usage: uidfreq.py VARIANT_JSON [VARIANT_JSON ...] [--rows 1702,9014,...]"""
import json, sys
from collections import Counter
CAN = r'C:\Hadith-Authenticity\data\canonical'
args = [a for a in sys.argv[1:] if not a.startswith('--rows')]
rows_req = []
for a in sys.argv[1:]:
    if a.startswith('--rows='):
        rows_req = [int(x) for x in a.split('=', 1)[1].split(',') if x]
rows = [json.loads(l) for l in open(CAN + r'\tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
def nm(u):
    return f"{u}{'*' if rows[u].get('is_sahabi') else ''} {(rows[u].get('header') or '')[:38].strip()}"
def freq(path):
    v = json.load(open(path, encoding='utf-8'))
    c = Counter()
    for b, us in v['units'].items():
        for u in us:
            for ch in u.get('bound_chains') or []:
                for x in ch or []:
                    if x is not None:
                        c[x] += 1
    return c
base = freq(CAN + r'\six_books_fused_v64.json')
vs = [freq(p) for p in args]
print('row'.ljust(48), 'v64', *[f'v{i}' for i in range(len(vs))])
for u in rows_req:
    print(nm(u).ljust(48), base[u], *[v[u] for v in vs])
last = vs[-1]
d = Counter({u: last[u] - base[u] for u in set(base) | set(last)})
print('--- gains (last variant)')
for u, k in d.most_common(25):
    print(f'{k:+6d}', nm(u))
print('--- losses')
for u, k in sorted(d.items(), key=lambda x: x[1])[:25]:
    print(f'{k:+6d}', nm(u))
