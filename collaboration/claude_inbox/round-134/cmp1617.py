"""cmp1617: e16 against e17 on every corpus: scored units, score changes, terminal changes, A2 label moves, and the
reference narrators' counts of bound hops."""
import json
import statistics as st
from collections import Counter
W = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\e16g6Y' + '\\'
rows = [json.loads(l) for l in open(r'C:\Hadith-Authenticity\data\canonical\tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
J = lambda f: json.load(open(W + f, encoding='utf-8'))


def books(f):
    u = J(f)['units']
    return u if isinstance(u, dict) else {'all': u}


def nm(u):
    return 'None' if u is None else f"{u} {(rows[u].get('header') or '')[:40]}"


CA, CB, lost_ex = Counter(), Counter(), []
for a, b in (('six_books_fused_v66.json', 'six_books_fused_v67.json'), ('musnad_ahmad_scored_v9.json', 'musnad_ahmad_scored_v10.json'),
             ('item6_books_fused_v6.json', 'item6_books_fused_v7.json')):
    A, B = books(a), books(b)
    for k in A:
        x, y = A[k], B[k]
        assert len(x) == len(y), (k, len(x), len(y))
        f = lambda r: r.get('fused')
        d = [f(q) - f(p) for p, q in zip(x, y) if f(p) is not None and f(q) is not None and abs(f(q) - f(p)) > 1e-9]
        new = sum(f(p) is None and f(q) is not None for p, q in zip(x, y))
        lost = [q for p, q in zip(x, y) if f(p) is not None and f(q) is None]
        ch = term = 0
        for p, q in zip(x, y):
            bp, bq = p.get('bound_chains') or [], q.get('bound_chains') or []
            ch += bp != bq
            for c in bp: CA.update(c)
            for c in bq: CB.update(c)
            if bp and bq and bp[0] and bq[0]: term += bp[0][-1] != bq[0][-1]
        big = sum(abs(v) > .1 for v in d)
        print(f"{k:13s} units {len(x):6d} chains changed {ch:5d} terminal {term:4d} | scored {sum(f(p) is not None for p in x)} -> "
              f"{sum(f(q) is not None for q in y)} (new {new}, lost {len(lost)}) | changed {len(d)} up {sum(v > 0 for v in d)} down {sum(v < 0 for v in d)}"
              f" |d|>0.1 {big} median {st.median(d) if d else 0:+.4f}")
print('largest moves in bound hops, all books:')
for u in sorted(set(CA) | set(CB), key=lambda u: -abs(CB[u] - CA[u]))[:26]:
    print(f'  {CA[u]:6d} -> {CB[u]:6d} ({CB[u] - CA[u]:+d}) {nm(u)}')
la = [json.loads(l) for l in open(W + 'a2_labels_v4.jsonl', encoding='utf-8')]
lb = [json.loads(l) for l in open(W + 'a2_labels_v5.jsonl', encoding='utf-8')]
key = next(k for k in la[0] if k in ('label', 'a2', 'cls', 'raf'))
print('A2 rows', len(la), len(lb), '| moves', Counter((p[key], q[key]) for p, q in zip(la, lb) if p[key] != q[key]).most_common(12))
