"""Graph patch for Rank-4b: records for entities 9828 (Ahmad) and
9829 (Abu Bakr) with teachers/students resolved by strict header-core
match, plus inbound edges: each resolved student's graph record gains
the new entity in its teachers list. Output: graph_rank2b.jsonl"""
import json, sys, importlib.util
spec = importlib.util.spec_from_file_location('fus', 'six_books_fusion10.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)
core2uid = {}
for i, c in enumerate(fus.cores): core2uid.setdefault(fus.norm(c), []).append(i)
def resolve(name):
    hits = core2uid.get(fus.norm(name).strip(), [])
    if len(hits) == 1: return hits[0]
    b = fus.bind_chain([name])
    return b[0] if b and b[0] is not None else None
meta = json.load(open('rank4b_new_entities.json', encoding='utf-8'))
graph = {}
order = []
for l in open('graph_rank2.jsonl', encoding='utf-8'):
    g = json.loads(l); graph[g['row']] = g; order.append(g['row'])
for key, uid in (('ahmad', meta['ahmad_uid']), ('abubakr', meta['abubakr_uid'])):
    teachers = {resolve(t) for t in meta[f'{key}_teachers']}
    teachers = {t for t in teachers if t is not None and t != uid}
    students = {resolve(s) for s in meta[f'{key}_students']}
    students = {s for s in students if s is not None and s != uid}
    graph[uid] = {'row': uid, 'teachers': sorted(teachers), 'students': sorted(students)}
    order.append(uid)
    added = 0
    for s in students:
        if s in graph and uid not in graph[s].get('teachers', []):
            graph[s].setdefault('teachers', []).append(uid); added += 1
    print(key, uid, '| teachers resolved', len(teachers), '| students resolved', len(students),
          '| inbound teacher-lists patched', added)
with open('graph_rank2b.jsonl', 'w', encoding='utf-8') as f:
    for r in order:
        f.write(json.dumps(graph[r], ensure_ascii=False) + '\n')
print('graph_rank2b records:', len(order))
