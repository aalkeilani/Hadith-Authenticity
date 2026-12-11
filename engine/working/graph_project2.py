#!/usr/bin/env python3
"""Project graph_uid4.jsonl (v33f row space) to entity space ->
graph_e4.jsonl aligned with tahdhib_merged_v45e_clean.jsonl rows."""
import json
from collections import defaultdict

em = json.load(open('entity_map_v4.json', encoding='utf-8'))['row_to_entity']
r2e = {int(k): v for k, v in em.items()}
n_ent = sum(1 for _ in open('tahdhib_merged_v45e_clean.jsonl', encoding='utf-8'))
teach = defaultdict(set); stud = defaultdict(set)
tnames = defaultdict(list); snames = defaultdict(list)
for l in open('graph_uid4.jsonl', encoding='utf-8'):
    g = json.loads(l)
    e = r2e.get(g['row'])
    if e is None:
        continue
    for t in g.get('teachers', []):
        te = r2e.get(t)
        if te is not None and te != e:
            teach[e].add(te)
    for s in g.get('students', []):
        se = r2e.get(s)
        if se is not None and se != e:
            stud[e].add(se)
    tnames[e].extend(g.get('teacher_names', []))
    snames[e].extend(g.get('student_names', []))
with open('graph_e4.jsonl', 'w', encoding='utf-8') as f:
    for e in range(n_ent):
        f.write(json.dumps({'row': e, 'teachers': sorted(teach[e]),
                            'students': sorted(stud[e]),
                            'teacher_names': tnames[e],
                            'student_names': snames[e]}, ensure_ascii=False) + '\n')
zero = sum(1 for e in range(n_ent) if not teach[e] and not stud[e])
edges = sum(len(v) for v in teach.values())
print(f'entities: {n_ent} | teacher-direction edges: {edges} | zero-edge records: {zero}')
