"""Diff two fused outputs unit by unit: units whose bound chains change, units whose fused score
changes (|d| > 1e-9), scored -> unscored and back (a unit absent from one side counts as unscored
there), and the median fused change among units scored in both.
Six-Book run dirs are aligned by text-order index (seqmap.py replays each run's own extractor).
A JSON file argument (Musnad, Item-6: every unit is written, from the same parsed units) is aligned
by position, and both sides must list the same nums.
Usage: fdiff.py <a> <b>"""
import sys, os, json, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from seqmap import seq_units
def load(p):
    if os.path.isdir(p):
        return seq_units(p)
    u = json.load(open(p, encoding='utf-8'))['units']
    return {b: dict(enumerate(us)) for b, us in u.items()}
A, B = load(sys.argv[1]), load(sys.argv[2])
for b in A:
    ka, kb = A[b], B[b]
    if not os.path.isdir(sys.argv[1]):
        assert [ka[k]['num'] for k in sorted(ka)] == [kb[k]['num'] for k in sorted(kb)], b
    ch = fc = lost = gain = 0
    d = []
    for k in ka.keys() | kb.keys():
        x, y = ka.get(k, {}), kb.get(k, {})
        ch += (x.get('bound_chains') or []) != (y.get('bound_chains') or [])
        fx, fy = x.get('fused'), y.get('fused')
        if fx is not None and fy is None: lost += 1
        elif fx is None and fy is not None: gain += 1
        elif fx is not None and abs(fx - fy) > 1e-9:
            fc += 1; d.append(fy - fx)
    print(f'{b:12s} units {len(ka):5d}/{len(kb):5d} bound-changed {ch:5d} fused-changed {fc:5d} lost {lost:4d}'
          f" gained {gain:4d} median d {st.median(d) if d else 0:+.3f}")
