"""What decision 132 changes in Ibn Hibban: units, chains, scores, clusters. Run: python measure_132.py REPO WORK (after build_132.py)
Old and new units are matched by number, first line and how often that pair came before; seq shifts with the page order."""
import json, os, random, statistics as S, sys
from collections import Counter
R, W = map(os.path.abspath, sys.argv[1:3]); B = 'ibn_hibban'
rows = lambda p: [json.loads(x) for x in open(p, encoding='utf-8')]
load = lambda p: json.load(open(p, encoding='utf-8'))
uo, un = rows(f'{R}/data/units/item6_units_{B}_prod.jsonl'), rows(f'{W}/item6_units_{B}_prod.jsonl')
fo, fn = load(f'{R}/data/canonical/item6_books_fused_v8.json')['units'][B], load(f'{W}/item6_books_fused_v8.json')['units'][B]
def keyed(us, fs):
    c, out = Counter(), {}
    for u, f in zip(us, fs):
        assert u['seq'] == f['seq']; k = (u['num'], u['body'].split('\n')[0]); c[k] += 1; out[k + (c[k],)] = (u, f)
    return out
o, n = keyed(uo, fo), keyed(un, fn)
print('units', len(o), len(n), 'unmatched', len(o.keys() ^ n.keys()))
sc = lambda x: x[1].get('fused')
ch = [k for k in o if o[k][0]['chains'] != n[k][0]['chains']]; size = lambda x: sum(map(len, x[0]['chains']))
print('body changed', sum(o[k][0]['body'] != n[k][0]['body'] for k in o), '| chains changed', len(ch), 'longer', sum(size(n[k]) > size(o[k]) for k in ch), 'shorter', sum(size(n[k]) < size(o[k]) for k in ch))
print('over 20000 characters (unscored)', sum(bool(x[1].get('sludge')) for x in o.values()), sum(bool(x[1].get('sludge')) for x in n.values()))
print('scored', sum(sc(x) is not None for x in o.values()), sum(sc(x) is not None for x in n.values()), 'gained', sum(sc(o[k]) is None and sc(n[k]) is not None for k in o), 'lost', sum(sc(o[k]) is not None and sc(n[k]) is None for k in o))
both = [k for k in o if sc(o[k]) is not None and sc(n[k]) is not None]; d = {k: sc(n[k]) - sc(o[k]) for k in both if abs(sc(n[k]) - sc(o[k])) > 1e-9}
print('scores changed', len(d), 'down', sum(v < 0 for v in d.values()), 'up', sum(v > 0 for v in d.values()), 'by more than 0.1', sum(abs(v) > .1 for v in d.values()), '| changed without a chain change', len(set(d) - set(ch)))
print('median score', round(S.median(sc(x) for x in o.values() if sc(x) is not None), 4), round(S.median(sc(x) for x in n.values() if sc(x) is not None), 4), '| above 0.5 among changed', sum(sc(o[k]) > .5 for k in d), sum(sc(n[k]) > .5 for k in d))
show = lambda k: print('  ', k[0], sc(o[k]), '->', sc(n[k]), o[k][0]['chains'], '->', n[k][0]['chains'])
random.seed(132)
lost = [k for k in o if sc(o[k]) is not None and sc(n[k]) is None]; print('LOST')
for k in random.sample(lost, min(12, len(lost))): show(k); print('      bound', o[k][1].get('bound_chains'), n[k][1].get('bound_chains'))
print('UP'); [show(k) for k in sorted(d, key=lambda k: -d[k])[:6]]
print('DOWN'); [show(k) for k in sorted(d, key=lambda k: d[k])[:6]]
for a in ('eleven_books_clusters_stem13.json', 'eleven_books_clusters_fused_stem13.json'):
    x, y = load(f'{R}/data/canonical/{a}')['clusters'], load(f'{W}/{a}')['clusters']; print(a, len(x), len(y), list(x[0])[:12] if isinstance(x, list) else '')
for a in ('report_layer_intervals_v8.jsonl', 'tahdhib_core_columns_v8.jsonl', 'item7_cluster_units_v8.jsonl'): print(a, len(rows(f'{R}/data/canonical/{a}')), len(rows(f'{W}/{a}')))