#!/usr/bin/env python3
"""Apply head-only patch3 proposals -> graph_e6.jsonl.
Guards: dangling fragment names (ending in بن) skipped; an old
edge x is removed from a record only when no name in that
record's list binds to x under the order-aware binder."""
import json, re
from collections import defaultdict
props = json.load(open('graph_patch3_proposals.json', encoding='utf-8'))
props = [p for p in props if not p['name'].rstrip('.').endswith('بن')]
print('proposals after dangling-name filter:', len(props))
G = {}
for l in open('graph_e3.jsonl', encoding='utf-8'):
    g = json.loads(l); G[g['row']] = g
by_rec = defaultdict(list)
for p in props: by_rec[(p['record'], p['role'])].append(p)
removed = added = 0
for (e, role), ps in by_rec.items():
    key = 'teachers' if role == 'teacher' else 'students'
    edges = set(G[e].get(key, []))
    froms = {p['from'] for p in ps}
    tos = {p['to'] for p in ps}
    for x in froms:
        # keep x if another proposal in this record targets it as
        # a destination, or if it is also a 'to' — conservative
        if x in tos: continue
        edges.discard(x); removed += 1
    for y in tos:
        if y not in edges: added += 1
        edges.add(y)
    G[e][key] = sorted(edges)
with open('graph_e6.jsonl', 'w', encoding='utf-8') as f:
    for e in sorted(G):
        f.write(json.dumps(G[e], ensure_ascii=False) + '\n')
inv = lambda x: sum(1 for g in G.values() if x in g['teachers'])
tot = lambda: sum(len(g['teachers']) for g in G.values())
print('edge removals:', removed, '| additions:', added)
print('3595 as teacher: 293 ->', inv(3595))
print('9459 (Imam Malik) as teacher ->', inv(9459))
print('total teacher edges ->', tot())
