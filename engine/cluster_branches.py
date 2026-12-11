"""Rank 1: build per-cluster branch structures.
Cluster -> hub (deepest widely-shared narrator with >=2 distinct students
in the chains) -> branches keyed by the student directly above the hub,
each with units, matns, and an isnad weight (layer3 hop fidelity of the
isolating hop x branch chain reliability)."""
import json, re
from collections import defaultdict, Counter

fus = json.load(open('six_books_fused_v51.json', encoding='utf-8'))
units = {}
for book, arr in fus['units'].items():
    for u in arr:
        units[(book, u['num'])] = u
matn_units = [json.loads(l) for l in open('matn_units.jsonl', encoding='utf-8')]
L3 = {}
for l in open('layer3_edges_ent12.jsonl', encoding='utf-8'):
    e = json.loads(l)
    L3[(e['student_uid'], e['teacher_uid'])] = e['hop_fidelity']

clusters = defaultdict(list)
for mu in matn_units:
    cid = mu['cluster']
    if str(cid).startswith('single:'): continue
    fu = units.get((mu['book'], mu['num']))
    if not fu or not fu.get('bound_chains'): continue
    clusters[cid].append({'book': mu['book'], 'num': mu['num'], 'matn': mu['matn'],
                          'chains': fu['bound_chains'], 'fused': fu.get('fused'),
                          'best_single': fu.get('best_single')})
print('multi-unit clusters with chains:', len(clusters))

def branches_of(members):
    # candidate hubs: entities in >=2 chains with >=2 distinct predecessors (students)
    cover = defaultdict(set); preds = defaultdict(set)
    for mi, m in enumerate(members):
        for ch in m['chains']:
            for p, e in enumerate(ch):
                cover[e].add(mi)
                if p > 0: preds[e].add(ch[p - 1])
    best = None
    for e, ms in cover.items():
        if len(ms) >= 2 and len(preds[e]) >= 2:
            depth = 0
            for mi, m in enumerate(members):
                for ch in m['chains']:
                    if e in ch: depth += ch.index(e)
            score = (len(ms), depth)
            if best is None or score > best[0]: best = (score, e)
    if best is None: return None
    hub = best[1]
    branches = defaultdict(list)
    for m in members:
        for ch in m['chains']:
            if hub in ch:
                p = ch.index(hub)
                head = ch[p - 1] if p > 0 else -1
                branches[head].append({'book': m['book'], 'num': m['num'], 'matn': m['matn'],
                                       'fused': m['fused'], 'best_single': m['best_single'], 'chain': ch})
                break
    if len(branches) < 2: return None
    out = {}
    for head, items in branches.items():
        items.sort(key=lambda x: -(x['best_single'] or 0))
        hop = L3.get((head, hub), None)
        w = (hop if hop is not None else 0.8) * max(0.05, items[0]['best_single'] or 0.05)
        out[head] = {'weight': w, 'hop_fidelity': hop, 'rep_matn': items[0]['matn'],
                     'rep': (items[0]['book'], items[0]['num']), 'n_units': len(items), 'items': items}
    return {'hub': hub, 'branches': out}

built = {}
for cid, members in clusters.items():
    b = branches_of(members)
    if b: built[cid] = b
print('clusters with a >=2-branch hub:', len(built))
with open('cluster_branches.json', 'w', encoding='utf-8') as f:
    json.dump(built, f, ensure_ascii=False)
hubs = Counter(b['hub'] for b in built.values())
print('top hubs:', hubs.most_common(5))
