"""fixdelta.py DIR_A DIR_B V6 VM VI: every bound-chain difference between two builds' corpus outputs
(six_books_fused_v<V6>.json, musnad_ahmad_scored_v<VM>.json, item6_books_fused_v<VI>.json in each dir),
and the scored / Companion-terminal counts of each."""
import json, sys
from collections import Counter
A, B, V6, VM, VI = sys.argv[1:6]
rows = [json.loads(l) for l in open(B + r'\tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
sah = lambda x: x is not None and x < len(rows) and bool(rows[x].get('is_sahabi'))
for fn in (f'six_books_fused_v{V6}.json', f'musnad_ahmad_scored_v{VM}.json', f'item6_books_fused_v{VI}.json'):
    a = json.load(open(A + '\\' + fn, encoding='utf-8'))['units']
    b = json.load(open(B + '\\' + fn, encoding='utf-8'))['units']
    nd, hops, st = 0, Counter(), Counter()
    for bk in a:
        assert len(a[bk]) == len(b[bk]), (fn, bk)
        for ua, ub in zip(a[bk], b[bk]):
            for side, u in (('A', ua), ('B', ub)):
                st[side + ' scored'] += u.get('fused') is not None
                for ch in u.get('bound_chains') or []:
                    st[side + ' chains'] += 1
                    st[side + ' companion'] += sah(ch[-1]) if ch else 0
            ca, cb = ua.get('bound_chains') or [], ub.get('bound_chains') or []
            if ca != cb:
                nd += 1
                for x, y in zip(ca, cb):
                    if x != y:
                        for p, (h1, h2) in enumerate(zip(x, y)):
                            if h1 != h2:
                                hops[(h1, h2)] += 1
                print(f'  {fn[:12]} {bk} {ua.get("num", ua.get("seq"))}: fused {ua.get("fused")} -> {ub.get("fused")}')
    print(fn, '| units differing', nd, '| hop changes', dict(hops), '|', dict(st))
