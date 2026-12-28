"""posdiff: every-position rebinds between two Six-Book (or Musnad / Item-6) fused files, label-free.
Review 126 finding 1: a terminal-only diff misses mid-chain moves. For chains of equal length at the
same unit and chain index, count (old uid -> new uid) at every position; also terminal-only counts and
the Companion-terminal share of both. Usage: posdiff.py A.json B.json [N_TOP]"""
import json, sys
from collections import Counter
CAN = r'C:\Hadith-Authenticity\data\canonical'
rows = [json.loads(l) for l in open(CAN + r'\tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
def nm(u):
    return 'None' if u is None else f"{u}{'*' if rows[u].get('is_sahabi') else ''} {(rows[u].get('header') or '')[:30].strip()}"
A, B = (json.load(open(p, encoding='utf-8'))['units'] for p in sys.argv[1:3])
top = int(sys.argv[3]) if len(sys.argv) > 3 else 40
allp, term, mid = Counter(), Counter(), Counter()
share = {}
for tag, V in (('A', A), ('B', B)):
    t = s = 0
    for b, us in V.items():
        for u in us:
            for ch in u.get('bound_chains') or []:
                if ch and ch[-1] is not None:
                    t += 1; s += bool(rows[ch[-1]].get('is_sahabi'))
    share[tag] = (s, t)
units_changed = 0
for b in A:
    for x, y in zip(A[b], B[b]):
        if x.get('bound_chains') != y.get('bound_chains'):
            units_changed += 1
        for c1, c2 in zip(x.get('bound_chains') or [], y.get('bound_chains') or []):
            if not c1 or not c2 or len(c1) != len(c2):
                continue
            for k, (o, n) in enumerate(zip(c1, c2)):
                if o != n:
                    allp[(o, n)] += 1
                    (term if k == len(c1) - 1 else mid)[(o, n)] += 1
print('Companion-terminal share A %d/%d = %.4f | B %d/%d = %.4f' % (share['A'][0], share['A'][1], share['A'][0] / share['A'][1],
                                                                    share['B'][0], share['B'][1], share['B'][0] / share['B'][1]))
print('units with changed chains:', units_changed, '| position rebinds:', sum(allp.values()),
      '(terminal', sum(term.values()), '/ mid-chain', sum(mid.values()), ')')
gain, loss = Counter(), Counter()
for (o, n), k in allp.items():
    if n is not None: gain[n] += k
    if o is not None: loss[o] += k
print('top position rebinds (old -> new):')
for (o, n), k in allp.most_common(top):
    print(f'  {k:5d}  {nm(o)}  ->  {nm(n)}')
print('rows gaining most positions:', [(nm(u), k) for u, k in gain.most_common(12)])
print('rows losing most positions:', [(nm(u), k) for u, k in loss.most_common(12)])
