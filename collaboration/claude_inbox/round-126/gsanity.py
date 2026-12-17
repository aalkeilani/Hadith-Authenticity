"""Item G sanity (as decision 124): NaN, inverted intervals (S05 <= S50 <= S95), zero-width rows; and A2
label totals, e14 (classifier v3 on the e14 chains) against e15. Label-free."""
import json, math, re
from collections import Counter
rows = [json.loads(l) for l in open('report_layer_intervals_v5.jsonl', encoding='utf-8')]
keys = [k for k in rows[0] if re.match(r'^S_?0?5$|^S_?50$|^S_?95$', k)]
print('interval keys:', keys, '| rows', len(rows))
k05, k50, k95 = sorted(keys, key=lambda k: int(re.sub(r'\D', '', k)))
nan = sum(1 for r in rows if any(r.get(k) is None or (isinstance(r.get(k), float) and math.isnan(r[k])) for k in (k05, k50, k95)))
inv = sum(1 for r in rows if not (r[k05] <= r[k50] + 1e-12 and r[k50] <= r[k95] + 1e-12))
zero = sum(1 for r in rows if abs(r[k95] - r[k05]) < 1e-12)
print(f'NaN {nan} | inverted {inv} | zero-width {zero}')
def tot(path):
    c = Counter()
    for l in open(path, encoding='utf-8'):
        c[json.loads(l).get('label')] += 1
    return c
a = tot(r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\a2v3\a2_labels_v3.jsonl')
z = tot('a2_labels_v3.jsonl')
for k in sorted(set(a) | set(z), key=str):
    print(f'{str(k):14s} e14 {a[k]:6d} -> e15 {z[k]:6d} ({z[k] - a[k]:+d})')
print('total', sum(a.values()), '->', sum(z.values()))
