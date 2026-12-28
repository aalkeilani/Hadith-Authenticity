"""Decision 137 against the stack before it. Run in the build's work directory:  python measure_137.py REPO OLD_UNITS_DIR NEW_UNITS_DIR [BEFORE_DIR]
BEFORE_DIR holds the files of the stack before (default data/canonical of REPO). Prints scores per book, A2 moves, items D and G, clusters;
writes lost.jsonl (units that lose their score) and rises.jsonl (units that move by more than 0.15) with old and new chains for reading."""
import json, sys, os
from collections import Counter
REPO, UO, UN = sys.argv[1:4]; C = (sys.argv[4] if len(sys.argv) > 4 else REPO + '/data/canonical') + '/'
J = lambda p: json.load(open(p, encoding='utf-8')); L = lambda p: [json.loads(l) for l in open(p, encoding='utf-8')]
BOOKS = ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'); new = J('item6_books_fused_v11.json')['units']; old = J(C + 'item6_books_fused_v10.json')['units']
lost, moved, tot = [], [], [0, 0]
q = lambda v, p: round(sorted(v)[int(p * (len(v) - 1))], 3)
for b in BOOKS:
    uo, un = (L(f'{d}/item6_units_{b}_prod.jsonl') for d in (UO, UN)); O, N = old[b], new[b]; assert len(O) == len(N) == len(uo) == len(un)
    c = Counter()
    for i, (o, n) in enumerate(zip(O, N)):
        same = uo[i]['chains'] == un[i]['chains']; x, y = o['fused'], n['fused']; c['scored before'] += x is not None; c['scored after'] += y is not None
        row = {'b': b, 'pos': i, 'num': n['num'], 'old': x, 'new': y, 'chains_old': uo[i]['chains'], 'chains_new': un[i]['chains'], 'bound_old': o.get('bound_chains'), 'bound_new': n.get('bound_chains'), 'body': un[i]['body'][:500]}
        if x is None and y is None: continue
        if x is None: c['gained'] += 1; continue
        if y is None: c['lost'] += 1; lost.append(row); continue
        if x != y: c['changed, chains ' + ('same' if same else 'differ')] += 1; c['up' if y > x else 'down'] += 1
        if abs(y - x) > .15: moved.append(row); c['up over .15' if y > x else 'down over .15'] += 1
    tot[0] += c['scored before']; tot[1] += c['scored after']
    for v, r in (('before', O), ('after', N)): f = [u['fused'] for u in r if u['fused'] is not None]; c[v] = str([q(f, p) for p in (.1, .5, .9)])
    neg = lambda r: sum(u['fused'] is not None and u.get('best_single') is not None and u['fused'] < u['best_single'] - 1e-9 for u in r)
    c['below best single'] = str((neg(O), neg(N))); print(b, dict(c))
print('scored', *tot)
for n, r in (('lost', lost), ('rises', moved)):
    with open(n + '.jsonl', 'w', encoding='utf-8') as f: f.writelines(json.dumps(x, ensure_ascii=False) + '\n' for x in r)
a = {(r['book'], r['pos']): r for r in L(C + 'a2_labels_v10.jsonl')}; z = {(r['book'], r['pos']): r for r in L('a2_labels_v11.jsonl')}
ca, cz = Counter(r['label'] for r in a.values()), Counter(r['label'] for r in z.values()); print('A2 rows', len(a), len(z), {k: (ca[k], cz[k]) for k in sorted(ca | cz)})
tr = Counter((k[0], a[k]['label'] if k in a else '-', z[k]['label'] if k in z else '-') for k in a.keys() | z.keys())
print('A2 moves', sorted(((n, *k) for k, n in tr.items() if k[1] != k[2]), reverse=True))
json.dump([[*k, a[k]['label'], z[k]['label']] for k in sorted(a.keys() & z.keys()) if a[k]['label'] != z[k]['label']], open('a2_flips_137.json', 'w'))
G = L('report_layer_intervals_v13.jsonl'); bad = [r for r in G if any(r[k] is None or r[k] != r[k] for k in ('S_05', 'S_50', 'S_95'))]
print('D rows', len(L(C + 'tahdhib_core_columns_v12.jsonl')), len(L('tahdhib_core_columns_v13.jsonl')), json.dumps(J('itemD_stats_v13.json'))[:900])
print('G rows', len(L(C + 'report_layer_intervals_v12.jsonl')), len(G), 'NaN', len(bad), 'inverted', sum(not r['S_05'] <= r['S_50'] <= r['S_95'] for r in G if r not in bad))
cl = lambda p: {c['cluster']: frozenset((x['book'], x['pos']) for x in c['members']) for c in J(p)['clusters']}
co, cn = cl(C + 'eleven_books_clusters_stem17.json'), cl('eleven_books_clusters_stem18.json'); so, sn = set(co.values()), set(cn.values())
print('clusters', len(co), len(cn), 'same', len(so & sn), 'largest', sorted(map(len, so))[-4:], sorted(map(len, sn))[-4:])
pairs = lambda S: {(x, y) for c in S for x in c for y in c if x < y and (x[0] in BOOKS or y[0] in BOOKS)}
po, pn = pairs(so), pairs(sn); print('pairs with an Item-6 book', len(po), len(pn), 'gained', len(pn - po), 'lost', len(po - pn), sorted(po - pn)[:12])
N = {}
for t, p, k in (('old', C + 'eleven_books_clusters_fused_stem17.json', co), ('new', 'eleven_books_clusters_fused_stem18.json', cn)):
    f = J(p)['clusters']; N[t] = {k[c['cluster']]: round(c['fused'] - c['best_single'], 4) for c in f if c['fused'] is not None and c['best_single'] and c['fused'] < c['best_single'] - 1e-9}
    print(t, 'fused clusters', sum(c['fused'] is not None for c in f), 'below the best single', len(N[t]))
print('new negative clusters'); [print('  ', v, sorted(k)[:6]) for k, v in sorted(N['new'].items(), key=lambda x: x[1]) if k not in N['old']]
