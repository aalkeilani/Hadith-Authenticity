"""Item 7A stage 1: why did new-book units fail to join stem3 clusters?
Stratified sample (25/book) of UNCLUSTERED new-book units with sig>=4.
For each: find best candidate matches corpus-wide by containment over the
stem-signature inverted index; classify the primary failure cause:
  ANCHOR_MISS  strong match (J>=0.55 or containment>=0.70) under another anchor
  BLEED        same-anchor match reaches J>=0.55 only after trailing
               collector-commentary strip, or containment>=0.70 with J<0.55
  WORDING      same-anchor best containment 0.40-0.70 even after strip
  UNIQUE       no candidate with containment >= 0.40
Also global stats: sig-size and anchor-type distributions."""
import json, re, random
from collections import defaultdict, Counter
import importlib.util
spec = importlib.util.spec_from_file_location('cs3', 'cluster_stem3.py')
cs3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(cs3)
matn_of_v2, signature = cs3.matn_of_v2, cs3.signature

NEW = ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban')
units = [json.loads(l) for l in open('item6_cluster_units.jsonl', encoding='utf-8')]
by_key = {(u['book'], u['num']): u for u in units}
clusters = json.load(open('eleven_books_clusters_stem3.json', encoding='utf-8'))['clusters']
clustered = {(m['book'], m['num']) for c in clusters for m in c['members']}
rows = [json.loads(l) for l in open('tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
def med_death(r):
    dc = r.get('death_candidates') or []
    vals = [c['value'] if isinstance(c, dict) else c for c in dc]
    vals = [v for v in vals if isinstance(v, (int, float))]
    return sorted(vals)[len(vals) // 2] if vals else r.get('med_death')
def anchor_type(uid):
    if uid is None: return 'none'
    if uid == 9459: return 'malik_root'
    d = med_death(rows[uid])
    return 'companion' if (d is not None and d <= 110) else 'tabii_or_later'

# global stats
for b in NEW:
    us = [u for u in units if u['book'] == b]
    small = sum(1 for u in us if len(u['sig']) < 4)
    at = Counter(anchor_type(u['companion']) for u in us)
    print(b, 'units', len(us), '| sig<4:', small, '| anchors:', dict(at))
usA = [u for u in units if u['book'] == 'ahmad']
print('ahmad sig<4:', sum(1 for u in usA if len(u['sig']) < 4), 'of', len(usA))

# bodies for new books (matn recompute + strip test)
bodies = {}
for b in NEW:
    for l in open(f'item6_units_{b}_prod.jsonl', encoding='utf-8'):
        u0 = json.loads(l); bodies[(b, str(u0['seq']))] = u0['body']
COLLECTOR_TURN = re.compile(r'(قال مالك|قال أبو بكر|قال أبو حاتم|قال الدارمي|قال محمد بن إسحاق|قال ابن حبان|قال الشافعي|وقال مالك|وقال أبو بكر)')
def strip_trailing(matn):
    m = COLLECTOR_TURN.search(matn[200:])
    if not m: return matn
    cut = 200 + m.start()
    return matn[:cut] if cut > 120 else matn

# inverted index over all units with sig>=4
inv = defaultdict(list)
for i, u in enumerate(units):
    if len(u['sig']) >= 4:
        for t in u['sig']: inv[t].append(i)
def best_matches(u, topn=3):
    cnt = Counter()
    su = set(u['sig'])
    for t in su:
        for i in inv[t]:
            if units[i] is not u: cnt[i] += 1
    out = []
    for i, inter in cnt.most_common(60):
        v = units[i]; sv = set(v['sig'])
        jac = inter / len(su | sv); cont = inter / min(len(su), len(sv))
        out.append((jac, cont, v))
    out.sort(key=lambda x: (-x[1], -x[0]))
    return out[:topn]

random.seed(7)
sample = []
for b in NEW:
    pool = [u for u in units if u['book'] == b and len(u['sig']) >= 4
            and (b, u['num']) not in clustered]
    sample += random.sample(pool, 25)
results = []
for u in sample:
    key = (u['book'], u['num'])
    cands = best_matches(u)
    same = [c for c in cands if c[2]['companion'] == u['companion']]
    diff = [c for c in cands if c[2]['companion'] != u['companion']]
    cls, detail = None, {}
    strong_diff = diff and (diff[0][0] >= 0.55 or diff[0][1] >= 0.70)
    if strong_diff and not (same and same[0][0] >= 0.55):
        cls = 'ANCHOR_MISS'
        detail = {'match': (diff[0][2]['book'], diff[0][2]['num'], round(diff[0][0], 2), round(diff[0][1], 2)),
                  'my_anchor': (u['companion'], anchor_type(u['companion'])),
                  'their_anchor': (diff[0][2]['companion'], anchor_type(diff[0][2]['companion']))}
    elif same:
        jac, cont, v = same[0]
        if jac >= 0.55:
            cls = 'SHOULD_HAVE_JOINED'  # candidate pair missed by index pruning?
            detail = {'match': (v['book'], v['num'], round(jac, 2), round(cont, 2))}
        else:
            matn = matn_of_v2(bodies.get(key, ''))
            sig2 = signature(strip_trailing(matn))
            if len(sig2) >= 4:
                inter = len(sig2 & set(v['sig']))
                jac2 = inter / len(sig2 | set(v['sig']))
            else:
                jac2 = 0.0
            if jac2 >= 0.55 or cont >= 0.70:
                cls = 'BLEED'
                detail = {'match': (v['book'], v['num'], round(jac, 2), round(cont, 2)), 'jac_after_strip': round(jac2, 2)}
            elif cont >= 0.40:
                cls = 'WORDING'
                detail = {'match': (v['book'], v['num'], round(jac, 2), round(cont, 2)), 'jac_after_strip': round(jac2, 2)}
            else:
                cls = 'UNIQUE'; detail = {'best_cont': round(cont, 2)}
    else:
        cls = 'UNIQUE'; detail = {'best_cont': round(cands[0][1], 2) if cands else 0.0}
    results.append({'book': u['book'], 'num': u['num'], 'companion': u['companion'],
                    'class': cls, 'detail': detail})
    print(u['book'], u['num'], cls, json.dumps(detail, ensure_ascii=False))
print()
print(Counter(r['class'] for r in results))
json.dump(results, open('item7a_sample.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
