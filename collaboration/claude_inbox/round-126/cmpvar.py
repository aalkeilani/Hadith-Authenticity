"""cmpvar: compare Six-Book binding variants (label-free diagnostics). For canonical v64 and each variant:
scored units, terminals bound, terminals on a flagged Companion row (is_sahabi), units whose chains changed.
Then terminal rebinds between the last two files given. Usage: cmpvar.py A.json B.json [...]"""
import json, sys
from collections import Counter
CAN = r'C:\Hadith-Authenticity\data\canonical'
rows = [json.loads(l) for l in open(CAN + r'\tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
def nm(u):
    return 'None' if u is None else f"{u}{'*' if rows[u].get('is_sahabi') else ''} {(rows[u].get('header') or '')[:32].strip()}"
paths = [CAN + r'\six_books_fused_v64.json'] + sys.argv[1:]
V = [json.load(open(p, encoding='utf-8')) for p in paths]
books = list(V[0]['units'])
for p, v in zip(['v64'] + sys.argv[1:], V):
    sc = term = sah = 0
    for b in books:
        for u in v['units'][b]:
            sc += u.get('fused') is not None
            for ch in u.get('bound_chains') or []:
                if ch and ch[-1] is not None:
                    term += 1
                    sah += bool(rows[ch[-1]].get('is_sahabi'))
    print(f'{p[-60:]:60s} scored {sc} | terminals {term} | on Companion rows {sah} ({sah / max(term, 1):.4f})')
a, z = V[-2], V[-1]
reb = Counter()
for b in books:
    for x, y in zip(a['units'][b], z['units'][b]):
        for c1, c2 in zip(x.get('bound_chains') or [], y.get('bound_chains') or []):
            if c1 and c2 and c1[-1] != c2[-1]:
                reb[(c1[-1], c2[-1])] += 1
print('terminal rebinds, last two:', sum(reb.values()))
for (o, n), k in reb.most_common(40):
    print(f'  {k:4d}  {nm(o)}  ->  {nm(n)}')
