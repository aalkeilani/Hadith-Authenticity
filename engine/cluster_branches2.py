"""Rank 1: branch structures at EVERY hub level of each cluster.
{cid: {hub: {head: branch}}} — a case's dispute may sit at any level."""
import json
from collections import defaultdict

fus = json.load(open('six_books_fused_v51.json', encoding='utf-8'))
units = {}
for book, arr in fus['units'].items():
    for u in arr: units[(book, u['num'])] = u
matn_units = [json.loads(l) for l in open('matn_units.jsonl', encoding='utf-8')]
L3 = {}
for l in open('layer3_edges_ent12.jsonl', encoding='utf-8'):
    e = json.loads(l); L3[(e['student_uid'], e['teacher_uid'])] = e['hop_fidelity']
clusters = defaultdict(list)
for mu in matn_units:
    cid = mu['cluster']
    if str(cid).startswith('single:'): continue
    fu = units.get((mu['book'], mu['num']))
    if not fu or not fu.get('bound_chains'): continue
    chains = [ch for ch in fu['bound_chains'] if ch and all(isinstance(x, int) for x in ch)]
    if not chains: continue
    clusters[cid].append({'book': mu['book'], 'num': mu['num'], 'matn': mu['matn'],
                          'chains': chains, 'fused': fu.get('fused'),
                          'best_single': fu.get('best_single')})
out = {}
for cid, members in clusters.items():
    levels = defaultdict(lambda: defaultdict(list))
    for m in members:
        seen = set()
        for ch in m['chains']:
            for p, e in enumerate(ch):
                if p == 0 or (e, ch[p - 1]) in seen: continue
                seen.add((e, ch[p - 1]))
                levels[e][ch[p - 1]].append({'book': m['book'], 'num': m['num'], 'matn': m['matn'],
                                             'fused': m['fused'], 'best_single': m['best_single'], 'chain': ch})
    lv = {}
    for hub, brs in levels.items():
        if len(brs) < 2: continue
        bout = {}
        for head, items in brs.items():
            items.sort(key=lambda x: -(x['best_single'] or 0))
            hop = L3.get((head, hub))
            w = (hop if hop is not None else 0.8) * max(0.05, items[0]['best_single'] or 0.05)
            bout[head] = {'weight': w, 'hop_fidelity': hop, 'rep_matn': items[0]['matn'],
                          'rep': (items[0]['book'], items[0]['num']), 'n_units': len(items)}
        lv[hub] = bout
    if lv: out[cid] = lv
print('clusters with >=1 branch level:', len(out))
print('total (cluster,hub) levels:', sum(len(v) for v in out.values()))
json.dump(out, open('cluster_branches2.json', 'w', encoding='utf-8'), ensure_ascii=False)
