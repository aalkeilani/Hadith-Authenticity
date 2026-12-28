"""A2 labels, items D and G, and clusters: the canonical stack against the build of decision 135. Run in the build's work directory:
  python measure_down.py REPO FLAT_E19.json FLAT_E20.json [SEED]     the flat files come from measure_scores.py; they give each row its unit of text.
Rows of the Six Books are matched by unit, because e20 reads units that had no chain before and so shifts the positions."""
import json, random, re, sys
from collections import Counter
REPO, FO, FN = sys.argv[1:4]; SEED = int(sys.argv[4]) if len(sys.argv) > 4 else 7; C = REPO + '/data/canonical/'
J = lambda p: json.load(open(p, encoding='utf-8')); L = lambda p: [json.loads(l) for l in open(p, encoding='utf-8')]
sys.path.insert(0, '.'); sys.argv = ['x']
fo, fn = J(FO), J(FN); KO, KN = ({b: [int(k) for k in x] for b, x in f.items()} for f in (fo, fn))
def key(K): return lambda b, p: (b, K[b][p]) if b in K else (b, p)
O, N = key(KO), key(KN)
print('units with a chain', {b: (len(KO[b]), len(KN[b])) for b in KN}, 'gone', {b: len(set(KO[b]) - set(KN[b])) for b in KN})
a = {O(r['book'], r['pos']): r for r in L(C + 'a2_labels_v8.jsonl')}; b = {N(r['book'], r['pos']): r for r in L('a2_labels_v9.jsonl')}
print('A2 rows', len(a), len(b)); ca, cb = Counter(r['label'] for r in a.values()), Counter(r['label'] for r in b.values())
print('A2 totals', {k: (ca[k], cb[k], cb[k] - ca[k]) for k in sorted(ca | cb)})
tr = Counter((a[k]['label'] if k in a else '-', b[k]['label'] if k in b else '-') for k in a.keys() | b.keys())
print('A2 moves', sorted(((n, x, y) for (x, y), n in tr.items() if x != y), reverse=True))
flips = [k for k in a.keys() & b.keys() if a[k]['label'] != b[k]['label']]; down = [k for k in flips if a[k]['label'] == 'MARFU_MUSNAD']
json.dump([[k[0], k[1], a[k]['label'], b[k]['label'], a[k]['evidence'].get('terminal_surface'), b[k]['evidence'].get('terminal_surface')] for k in sorted(flips)], open('a2_flips.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('A2 flips', len(flips), 'MUSNAD demotions', len(down))
D = L('tahdhib_core_columns_v11.jsonl'); G = L('report_layer_intervals_v11.jsonl')
print('D rows', len(L(C + 'tahdhib_core_columns_v10.jsonl')), len(D), J('itemD_stats_v11.json') if len(json.dumps(J('itemD_stats_v11.json'))) < 1500 else 'stats long')
bad = [r for r in G if any(r[k] is None or r[k] != r[k] for k in ('S_05', 'S_50', 'S_95'))]
print('G rows', len(L(C + 'report_layer_intervals_v10.jsonl')), len(G), 'NaN', len(bad), 'inverted', sum(not r['S_05'] <= r['S_50'] <= r['S_95'] for r in G if r not in bad[:0] and r['S_05'] is not None), 'zero width', sum(r['S_05'] == r['S_95'] for r in G))
cl = lambda p, m: [(frozenset(m(x['book'], x['pos']) for x in c['members']), c['cluster']) for c in J(p)['clusters']]
co, cn = cl(C + 'eleven_books_clusters_stem15.json', O), cl('eleven_books_clusters_stem16.json', N); so, sn = {c for c, _ in co}, {c for c, _ in cn}
bm = lambda c: {'bukhari', 'muslim'} <= {b for b, _ in c}
print('clusters', len(co), len(cn), 'same', len(so & sn), 'Bukhari and Muslim', sum(map(bm, so)), sum(map(bm, sn)), 'largest', sorted(map(len, so))[-4:], sorted(map(len, sn))[-4:])
pairs = lambda S: {(x, y) for c in S for x in c if x[0] == 'bukhari' for y in c if y[0] == 'muslim'}
po, pn = pairs(so), pairs(sn); print('pairs', len(po), len(pn), 'gained', len(pn - po), 'lost', sorted(po - pn)[:20], len(po - pn))
for t, p, q in (('old', C + 'eleven_books_clusters_fused_stem15.json', co), ('new', 'eleven_books_clusters_fused_stem16.json', cn)):
    q = {i: c for c, i in q}; f = J(p)['clusters']; neg = [(round(c['fused'] - c['best_single'], 4), sorted(q[c['cluster']])[:5]) for c in f if c['fused'] is not None and c['best_single'] and c['fused'] < c['best_single'] - 1e-9]
    print(t, 'fused clusters', sum(c['fused'] is not None for c in f), 'below the best single', len(neg), neg[:12])