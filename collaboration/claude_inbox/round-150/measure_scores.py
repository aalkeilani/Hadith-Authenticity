"""Scores of two builds, unit by unit (decision 135). Run in a build's work directory.
  python measure_scores.py flat BINDER SIX.json MUSNAD.json OUT.json    one row per unit of text: [fused, best single, chains, last man is a Companion, bound chains]
  python measure_scores.py compare OLD.json NEW.json [LOST.json]        counts per book; the units that lost their score go to LOST.json
E20_WAVE2 / E20_BYFORM must be set as in the build that is flattened, since the rows are aligned by which units have a chain."""
import json, sys
sys.path.insert(0, '.')
import numpy as np
A = sys.argv[1:]; J = lambda p: json.load(open(p, encoding='utf-8'))
if A[0] == 'flat':
    sys.argv = ['x']; F = __import__(A[1]); O = {}
    def row(u):
        b = u['bound_chains']; e = [c[-1] for c in b if c]
        return [u['fused'], u.get('best_single'), u.get('n_chains', 0), any(x is not None and bool(F.rows[x].get('is_sahabi')) for x in e), b]
    for b, us in J(A[2])['units'].items():
        k = [u['unit'] for u in us] if b == 'muslim' else [i for i, (n, t) in enumerate(F.load_units(b)) if F.extract_all_chains(t)]
        assert len(k) == len(us), (b, len(k), len(us))
        O[b] = {i: row(u) for i, u in zip(k, us)}
    O['ahmad'] = {i: row(u) for i, u in enumerate(J(A[3])['units']['ahmad'])}
    json.dump(O, open(A[4], 'w', encoding='utf-8')); sys.exit(print('flat', A[4], {b: len(x) for b, x in O.items()}))
P, Q = J(A[1]), J(A[2]); lost = []
print('book | scored old new (gained, lost) | median old new | units up, down, moved >0.1 | last man a Companion, share of scored old new | fused < best single old new')
for b in Q:
    p, q = ({k: r for k, r in X[b].items() if r[0] is not None} for X in (P, Q)); both = p.keys() & q.keys()
    d = np.array([q[k][0] - p[k][0] for k in both]); l = sorted(p.keys() - q.keys(), key=int); lost += [(b, int(k), p[k][0], p[k][4], Q[b].get(k, [None] * 5)[4]) for k in l]
    sh = lambda x: f"{100 * sum(r[3] for r in x.values()) / len(x):.1f}%"; ng = lambda x: sum(r[1] is not None and r[0] < r[1] - 1e-9 for r in x.values())
    md = lambda x: f"{np.median([r[0] for r in x.values()]):.4f}"
    print(f"{b} | {len(p)} {len(q)} (+{len(q.keys() - p.keys())}, -{len(l)}, {100 * (len(q) - len(p)) / len(p):+.1f}%) | {md(p)} {md(q)} | {(d > 1e-9).sum()}, {(d < -1e-9).sum()}, {(abs(d) > .1).sum()} | {sh(p)} {sh(q)} | {ng(p)} {ng(q)}")
print('lost', len(lost))
if len(A) > 3: json.dump(lost, open(A[3], 'w', encoding='utf-8'))