"""cmp_corp16 (e15 H -> e16 H outputs; was cmp_corp): Item-6 (v4 -> v5) and Musnad (v7 -> v8) against the canonical e14 outputs: per book scored
units, median fused, units whose bound chains changed, Companion-terminal share, top terminal rebinds.
Label-free. Usage: cmp_corp.py item6|musnad"""
import json, sys, statistics as st
from collections import Counter
CAN = r'C:\Hadith-Authenticity\data\canonical'
rows = [json.loads(l) for l in open(CAN + r'\tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
def nm(u):
    return 'None' if u is None else f"{u}{'*' if rows[u].get('is_sahabi') else ''} {(rows[u].get('header') or '')[:32].strip()}"
which = sys.argv[1]
if which == 'item6':
    a = json.load(open(r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\e15h\item6_books_fused_v5.json', encoding='utf-8'))['units']
    z = json.load(open('item6_books_fused_v6.json', encoding='utf-8'))['units']
else:
    a = json.load(open(r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\e15h\musnad_ahmad_scored_v8.json', encoding='utf-8'))['units']   # {'ahmad': [...]}
    z = json.load(open('musnad_ahmad_scored_v9.json', encoding='utf-8'))['units']
reb = Counter()
def share(us):
    t = s = 0
    for u in us:
        for ch in u.get('bound_chains') or []:
            if ch and ch[-1] is not None:
                t += 1; s += bool(rows[ch[-1]].get('is_sahabi'))
    return s, t
for b in a:
    x, y = a[b], z[b]
    assert len(x) == len(y), b
    ch = sum(1 for p, q in zip(x, y) if p.get('bound_chains') != q.get('bound_chains'))
    fa = [u['fused'] for u in x if u.get('fused') is not None]
    fz = [u['fused'] for u in y if u.get('fused') is not None]
    for p, q in zip(x, y):
        for c1, c2 in zip(p.get('bound_chains') or [], q.get('bound_chains') or []):
            if c1 and c2 and c1[-1] != c2[-1]:
                reb[(c1[-1], c2[-1])] += 1
    sa, ta = share(x); sz, tz = share(y)
    print(f'{b:13s} scored {len(fa)} -> {len(fz)} | p50 {st.median(fa):.4f} -> {st.median(fz):.4f} | chains changed {ch} '
          f'| Companion terminals {sa}/{ta} ({sa / max(ta, 1):.4f}) -> {sz}/{tz} ({sz / max(tz, 1):.4f})')
print('terminal rebinds:', sum(reb.values()))
for (o, n), k in reb.most_common(25):
    print(f'  {k:4d}  {nm(o)}  ->  {nm(n)}')
