"""Decision 139 against the stack before it. Run in the build's work directory: python measure_139.py REPO BEFORE_DIR
BEFORE_DIR holds the stack of decision 138. Only ratings should change, so the chains, the labels and the matn clusters must be those of before. Prints that, scores per book,
the regression pairs of Pass 2, items D and G, the fused clusters; writes moved.jsonl (units that move by more than 0.15) and low.jsonl (units now below their best single chain)."""
import json, os, statistics as st, sys
REPO, C = os.path.abspath(sys.argv[1]), sys.argv[2]
J = lambda p: json.load(open(p, encoding='utf-8')); L = lambda p: [json.loads(l) for l in open(p, encoding='utf-8')]
same = lambda a, b: open(a, 'rb').read() == open(b, 'rb').read()
print('book | units | scored | chains and counts the same | median | up, down, moved >0.05, >0.15 | below best single chain')
moved, low = [], []; ALL = []
for a, b in (('six_books_fused_v71.json', 'six_books_fused_v72.json'), ('musnad_ahmad_scored_v13.json', 'musnad_ahmad_scored_v14.json'), ('item6_books_fused_v12.json', 'item6_books_fused_v13.json')):
    O, N = J(f'{C}/{a}')['units'], J(b)['units']; assert O.keys() == N.keys()
    for k in O:
        o, n = O[k], N[k]; assert len(o) == len(n); keep = lambda u: {x: v for x, v in u.items() if x not in ('fused', 'best_single', 'bottleneck')}
        eq = sum(keep(x) == keep(y) for x, y in zip(o, n)); P = [(i, x, y) for i, (x, y) in enumerate(zip(o, n)) if x.get('fused') is not None and y.get('fused') is not None]
        assert sum(x.get('fused') is not None for x in o) == sum(y.get('fused') is not None for y in n) == len(P)
        d = [y['fused'] - x['fused'] for _, x, y in P]; ALL += d; bl = lambda us: sum(u.get('best_single') is not None and u['fused'] < u['best_single'] - 1e-9 for u in us)
        moved += [{'b': k, 'i': i, 'num': x.get('num'), 'old': x['fused'], 'new': y['fused'], 'chains': y['bound_chains']} for i, x, y in P if abs(y['fused'] - x['fused']) > .15]
        low += [{'b': k, 'i': i, 'num': y.get('num'), 'new': y['fused'], 'best': y['best_single'], 'chains': y['bound_chains']} for i, x, y in P if y.get('best_single') is not None and y['fused'] < y['best_single'] - 1e-9 and not x['fused'] < x['best_single'] - 1e-9]
        print(f"{k} | {len(o)} | {len(P)} | {eq} | {st.median(x['fused'] for _, x, _ in P):.3f} {st.median(y['fused'] for _, _, y in P):.3f} | {sum(z > 0 for z in d)}, {sum(z < 0 for z in d)}, {sum(abs(z) > .05 for z in d)}, {sum(abs(z) > .15 for z in d)} | {bl(x for _, x, _ in P)} {bl(y for _, _, y in P)}")
print('all', len(ALL), 'up >0.05', sum(z > .05 for z in ALL), 'down >0.05', sum(z < -.05 for z in ALL), 'median move', round(st.median(ALL), 4), 'moved >0.15', len(moved))
for n, r in (('moved.jsonl', moved), ('low.jsonl', low)):
    with open(n, 'w', encoding='utf-8') as f: f.writelines(json.dumps(x, ensure_ascii=False) + '\n' for x in r)
lab = lambda p: [(r.get('book'), r.get('pos'), r.get('label')) for r in L(p)]
print('A2 labels the same', lab(f'{C}/a2_labels_v12.jsonl') == lab('a2_labels_v13.jsonl'), '| bytes', same(f'{C}/a2_labels_v12.jsonl', 'a2_labels_v13.jsonl'))
print('clusters the same', same(f'{C}/eleven_books_clusters_stem19.json', 'eleven_books_clusters_stem20.json'), '| signatures without the score', (lambda f: f(f'{C}/item7_cluster_units_v14.jsonl') == f('item7_cluster_units_v15.jsonl'))(lambda p: [{k: v for k, v in r.items() if k not in ('fused', 'best_single', 'bottleneck')} for r in L(p)]))
for n, p in (('before', f'{C}/eleven_books_clusters_fused_stem19.json'), ('now', 'eleven_books_clusters_fused_stem20.json')):
    d = J(p); c = d.get('clusters', d) if isinstance(d, dict) else d; c = list(c.values()) if isinstance(c, dict) else c
    f = [x for x in c if isinstance(x, dict) and x.get('fused') is not None]; print('fused clusters', n, len(f), 'median', round(st.median(x['fused'] for x in f), 4), 'keys', sorted(f[0])[:9])
pair = lambda p: {(r['student_uid'], r['teacher_uid'], r['axis']): r for r in L(p)}
a, b = pair(next(f'{C}/{n}' for n in ('pass2_delta_pair_rank10.jsonl', 'pass2_delta_pair_rank5b.jsonl') if os.path.exists(f'{C}/{n}'))), pair('pass2_delta_pair_rank11.jsonl'); print('Pass 2 pairs', len(a), len(b), 'only before', len(a.keys() - b.keys()), 'only now', len(b.keys() - a.keys()))
T = L('tahdhib_merged_v49kt.jsonl'); nm = lambda u: ' '.join((T[u].get('header') or '').split())[:60]
for k in sorted(b):
    h = nm(k[0])
    if k[1] == 9437 and k[2] == 'mem' and ('سفيان بن حسين' in h or 'معمر بن راشد' in h): print('  delta', h, '->', nm(k[1])[:40], a.get(k, {}).get('delta_mean'), b[k]['delta_mean'])
q = [k for k in b if k[2] == 'mem' and k[1] == 2398]; print('  Qatada: pairs', len(q), 'largest change', max((abs(b[k]['delta_mean'] - a[k]['delta_mean']) for k in q if k in a), default=None))
s0, s1 = J(f'{REPO}/data/artifacts/itemD_stats_v14.json') if os.path.exists(f'{REPO}/data/artifacts/itemD_stats_v14.json') else None, J('itemD_stats_v15.json'); print('Item D', json.dumps(s1, ensure_ascii=False)[:500])
g0, g1 = L(f'{C}/report_layer_intervals_v14.jsonl'), L('report_layer_intervals_v15.jsonl'); w = lambda g: round(st.median(r['S_95'] - r['S_05'] for r in g), 4)
print('Item G', len(g0), len(g1), 'median width', w(g0), w(g1), 'score inside its interval', *(round(sum(r['S_05'] <= r['fused'] <= r['S_95'] for r in g) / len(g), 4) for g in (g0, g1)))
