import json, sys
A, B, fn = sys.argv[1:4]
rows = [json.loads(l) for l in open(B + r'\tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
sah = lambda x: x is not None and bool(rows[x].get('is_sahabi'))
a = json.load(open(A + '\\' + fn, encoding='utf-8'))['units']; b = json.load(open(B + '\\' + fn, encoding='utf-8'))['units']
for bk in a:
    d = [(ua.get('seq', ua.get('num')), ua.get('bound_chains'), ub.get('bound_chains'), ua.get('fused'), ub.get('fused')) for ua, ub in zip(a[bk], b[bk]) if ua.get('bound_chains') != ub.get('bound_chains')]
    sc = lambda us: sum(u.get('fused') is not None for u in us)
    ct = lambda us: sum(1 for u in us if u.get('fused') is not None for ch in [((u.get('bound_chains') or [[None]])[0])] if ch and sah(ch[-1]))
    print(bk, 'differ', len(d), 'scored', sc(a[bk]), '->', sc(b[bk]), 'companion-first-chain(scored)', ct(a[bk]), '->', ct(b[bk]))
    for x in d: print('   ', x[0], x[3], '->', x[4], [c for c in x[1] if c not in x[2]], '->', [c for c in x[2] if c not in x[1]])