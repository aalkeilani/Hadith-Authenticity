"""asm65: assemble six_books_fused_v65.json from the per-book runs and compare it with the canonical v64:
units whose bound chains changed, terminal rebinds (old uid -> new uid), scored units, medians."""
import json, sys, statistics as st
from collections import Counter
CAN = r'C:\Hadith-Authenticity\data\canonical'
tag = sys.argv[1] if len(sys.argv) > 1 else 'v65'
v64 = json.load(open(CAN + r'\six_books_fused_v64.json', encoding='utf-8'))
books = ['bukhari', 'muslim', 'abudawud', 'tirmidhi', 'nasai', 'ibnmajah']
per = {b: json.load(open(f'{tag}_{b}.json', encoding='utf-8')) for b in books}
summ = {b: per[b]['summary'] for b in books} if isinstance(v64['summaries'], dict) else [per[b]['summary'] for b in books]
out = {'summaries': summ, 'units': {b: per[b]['units'] for b in books}}
json.dump(out, open(f'six_books_fused_{tag}.json', 'w', encoding='utf-8'), ensure_ascii=False)
rows = [json.loads(l) for l in open(CAN + r'\tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
def nm(u):
    return 'None' if u is None else f"{u}{'*' if rows[u].get('is_sahabi') else ''} {(rows[u].get('header') or '')[:34].strip()}"
reb = Counter(); tot = Counter()
for b in books:
    a, z = v64['units'][b], out['units'][b]
    assert len(a) == len(z)
    ch = sum(1 for x, y in zip(a, z) if x.get('bound_chains') != y.get('bound_chains'))
    d = [y['fused'] - x['fused'] for x, y in zip(a, z) if x.get('fused') is not None and y.get('fused') is not None
         and abs(y['fused'] - x['fused']) > 1e-9]
    sa = sum(x.get('fused') is not None for x in a); sz = sum(y.get('fused') is not None for y in z)
    for x, y in zip(a, z):
        for c1, c2 in zip(x.get('bound_chains') or [], y.get('bound_chains') or []):
            if c1 and c2 and c1[-1] != c2[-1]:
                reb[(c1[-1], c2[-1])] += 1
    tot['chains'] += ch; tot['scored_a'] += sa; tot['scored_z'] += sz; tot['changed'] += len(d)
    print(f'{b:9s} chains changed {ch:4d} | scored {sa} -> {sz} | score changed {len(d):4d} | median d {st.median(d) if d else 0:+.3f} '
          f'| p50 {st.median([u["fused"] for u in a if u.get("fused") is not None]):.4f} -> '
          f'{st.median([u["fused"] for u in z if u.get("fused") is not None]):.4f}')
print('total', dict(tot))
print('terminal rebinds (first chains aligned):', sum(reb.values()))
for (o, n), k in reb.most_common(30):
    print(f'  {k:4d}  {nm(o)}  ->  {nm(n)}')
