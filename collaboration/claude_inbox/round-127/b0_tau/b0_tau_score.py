"""Score the tau-grid reading: per-bin precision (Wilson 95 % CI), the pair-count-weighted precision at each
grid tau, and the TERM / PARSE tallies. '?' counts as N. A second precision counts TERM pairs as false,
since a TERM pair adds no second Companion to C."""
import json, math, re
from collections import defaultdict
counts = json.load(open('b0_pairs_counts.json', encoding='utf-8'))
binsz = {float(re.match(r'\[(\d\.\d)', k).group(1)): v['pairs'] for k, v in counts['bins'].items()}
samp = {json.loads(l)['id']: json.loads(l) for l in open('b0_tau_sample.jsonl', encoding='utf-8')}
ver = {}
for l in open('b0_tau_verdicts.txt', encoding='utf-8'):
    if not l.strip() or l.startswith('#'):
        continue
    p = l.split()
    ver[int(p[0])] = (p[1], {f for f in p[2:4] if f in ('TERM', 'PARSE')})
assert set(ver) == set(samp), (len(ver), len(samp))
def wilson(k, n, z=1.96):
    if not n:
        return (0, 0)
    ph = k / n; d = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / d; h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return (round(c - h, 3), round(c + h, 3))
per = defaultdict(lambda: {'n': 0, 'Y': 0, 'N': 0, '?': 0, 'TERM': 0, 'PARSE': 0, 'Y_noterm': 0})
for i, s in samp.items():
    v, fl = ver[i]; b = per[s['bin']]
    b['n'] += 1; b[v] += 1
    for f in fl:
        b[f] += 1
    if v == 'Y' and 'TERM' not in fl:
        b['Y_noterm'] += 1
taus = sorted(per)
print('bin  pairs   n  Y  N  ?  TERM PARSE  precision (95% CI)      Y without TERM')
for t in taus:
    b = per[t]
    print(f"{t:.1f} {binsz[t]:6d} {b['n']:3d} {b['Y']:2d} {b['N']:2d} {b['?']:2d} {b['TERM']:4d} {b['PARSE']:5d}  "
          f"{b['Y'] / b['n']:.3f} {wilson(b['Y'], b['n'])}   {b['Y_noterm'] / b['n']:.3f}")
print('precision at tau (pair-count-weighted over the bins >= tau):')
for k, t in enumerate(taus):
    sel = taus[k:]
    w = sum(binsz[x] for x in sel)
    p = sum(binsz[x] * per[x]['Y'] / per[x]['n'] for x in sel) / w
    q = sum(binsz[x] * per[x]['Y_noterm'] / per[x]['n'] for x in sel) / w
    print(f'  tau {t:.1f}: pairs {w:6d} | matcher precision {p:.3f} | cross-Companion precision (TERM false) {q:.3f}')
