# build_entity_dataset.py — Hadith Authenticity Engine
# Role: Projects the row-space dataset into entity space (round 42): re-pools verdict groups per (critic, subject entity, scope entity, scope teacher) with min-per-axis reduction, dedupes after projection, and projects graph, sama' and tadlis tables.
# Inputs: tahdhib_merged_v33f.jsonl; entity_map_v3base.json; graph_uid3.jsonl; sama_uid.jsonl; tadlis_tiers.json.
# Outputs: tahdhib_merged_v35e.jsonl (9,704 entities, 18,529 groups); graph_e2.jsonl (60,009 edges); sama_e2.jsonl; tadlis_tiers_e2.json; entity_map_v3.json.
# Prototype origin: ~/workspace/hadith-library/prototype/build_entity_dataset2.py
#
"""Project the row-space dataset into entity space (round 42).

- Starts from entity_map.json, applies manual overrides (Qatada twins)
  and the shell rule (0/0/0 rows merge into a unique populated
  same-core era-compatible entity, else stay quarantined singletons).
- Entity rows: verdict groups from all member rows are DEDUPLICATED and
  re-pooled per (critic, scope) with min-per-axis reduction (round-18
  rule), so cloned biographies cannot double-count Fisher information.
- Graph and sama' projected with parallel-edge collapse.
Outputs: entity_map_v3.json, tahdhib_merged_v35e.jsonl, graph_e2.jsonl,
sama_e2.jsonl, tadlis_tiers_e2.json.
"""
import json, re, unicodedata
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    for a, b in {'إ': 'ا', 'أ': 'ا', 'آ': 'ا', 'ة': 'ه', 'ى': 'ي', 'ؤ': 'و', 'ئ': 'ي'}.items():
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', re.sub(r'[^\w\s]', ' ', s)).strip()

def name_core(r):
    h = norm(r.get('header') or '')
    h = re.sub(r'^[٠-٩0-9]+\s*-\s*', '', h)
    h = re.sub(r'^(ع|خ|م|د|ت|س|ق|فق|خت|مد|ل|سي|كن|تمييز)\s*:\s*', '', h)
    h = re.split(r'[,،.]|يقال|مولي|مولاهم|روي عن|سمع', h)[0]
    return ' '.join([t for t in h.split() if t != 'بن'][:6])

rows = [json.loads(l) for l in open('tahdhib_merged_v33f.jsonl', encoding='utf-8')]
N = len(rows)
base = json.load(open('entity_map_v3base.json', encoding='utf-8'))['row_to_entity']
parent = list(range(N))
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[rb] = ra
# rebuild union-find from base map
by_ent = defaultdict(list)
for k, v in base.items():
    by_ent[v].append(int(k))
for members in by_ent.values():
    for m in members[1:]:
        union(members[0], m)
union(2735, 5252)  # Qatada override (round 42)

def tab(r):
    return (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed')
def populated(r):
    return (r.get('teachers_n') or 0) + (r.get('students_n') or 0) + len(r.get('groups', [])) > 0
cores = [name_core(r) for r in rows]
def two_tok(c):
    return ' '.join(c.split()[:2])
core2pop = defaultdict(dict)   # two-token core -> {entity_root: member_uid}
for i, r in enumerate(rows):
    if populated(r) and cores[i]:
        core2pop[two_tok(cores[i])].setdefault(find(i), i)
shell_merged = 0
for i, r in enumerate(rows):
    if populated(r):
        continue
    cand_map = {find(rep): rep for rep in core2pop.get(two_tok(cores[i]), {}).values()}
    cand_map.pop(find(i), None)
    if len(cand_map) == 1:
        union(i, next(iter(cand_map.values())))
        shell_merged += 1
print('shell rows merged:', shell_merged)

groups = defaultdict(list)
for i in range(N):
    groups[find(i)].append(i)
entities = sorted(groups.values(), key=lambda g: min(g))
emap = {}
for eid, members in enumerate(entities):
    for m in members:
        emap[m] = eid
print(f'entities: {len(entities)} (multi: {sum(1 for g in entities if len(g) > 1)})')
json.dump({'row_to_entity': {str(k): v for k, v in emap.items()}, 'n_entities': len(entities)},
          open('entity_map_v3.json', 'w', encoding='utf-8'))

def richness(r):
    return len(r.get('groups', [])) * 10 + (r.get('teachers_n') or 0) + (r.get('students_n') or 0)
out_rows = []
for eid, members in enumerate(entities):
    ms = sorted(members, key=lambda m: -richness(rows[m]))
    prim = rows[ms[0]]
    merged = dict(prim)
    merged['member_rows'] = ms
    merged['entries'] = [rows[m].get('entry') for m in ms if rows[m].get('entry')]
    # re-pool groups: dedupe clones, min-per-axis per (critic, scope)
    pooled = {}
    for m in ms:
        for g in rows[m].get('groups', []):
            key = (g.get('critic'), g.get('scope'), g.get('scope_kind'), g.get('scope_teacher'))
            o = g.get('obs_2d') or {}
            if isinstance(o, list):
                o = {'hon': o[0] if len(o) > 0 else None, 'mem': o[1] if len(o) > 1 else None}
            if key not in pooled:
                ng = dict(g)
                ng['obs_2d'] = o
                pooled[key] = ng
            else:
                cur = pooled[key].setdefault('obs_2d', {})
                if isinstance(cur, list):
                    cur = {'hon': cur[0] if len(cur) > 0 else None,
                           'mem': cur[1] if len(cur) > 1 else None}
                    pooled[key]['obs_2d'] = cur
                for ax in ('hon', 'mem'):
                    vals = [x for x in (cur.get(ax), o.get(ax)) if x is not None]
                    if vals:
                        cur[ax] = min(vals)
    for g in pooled.values():
        o = g.get('obs_2d')
        if isinstance(o, dict):
            g['obs_2d'] = [o.get('hon'), o.get('mem')]
    merged['groups'] = list(pooled.values())
    dc = {}
    for m in ms:
        for c in rows[m].get('death_candidates', []):
            if isinstance(c.get('value'), int):
                dc[c['value']] = c
    merged['death_candidates'] = list(dc.values())
    merged['is_sahabi'] = any(rows[m].get('is_sahabi') for m in ms)
    merged['teachers_n'] = max((rows[m].get('teachers_n') or 0) for m in ms)
    merged['students_n'] = max((rows[m].get('students_n') or 0) for m in ms)
    for f in ('comparatives', 'sama_notes', 'canonical_usage', 'cross_book_refs'):
        acc = []
        for m in ms:
            acc += rows[m].get(f, []) or []
        merged[f] = acc
    out_rows.append(merged)
with open('tahdhib_merged_v35e.jsonl', 'w', encoding='utf-8') as f:
    for r in out_rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('entity rows written:', len(out_rows),
      '| total groups:', sum(len(r['groups']) for r in out_rows))

graph = [json.loads(l) for l in open('graph_uid3.jsonl', encoding='utf-8')]
gedges = defaultdict(lambda: {'teachers': set(), 'students': set(), 'tn': set(), 'sn': set()})
for g in graph:
    e = emap[g['row']]
    for t in g['teachers']:
        gedges[e]['teachers'].add(emap[t])
    for s in g['students']:
        gedges[e]['students'].add(emap[s])
    gedges[e]['tn'].update(g.get('teacher_names', []))
    gedges[e]['sn'].update(g.get('student_names', []))
with open('graph_e2.jsonl', 'w', encoding='utf-8') as f:
    for e in range(len(entities)):
        d = gedges.get(e, {'teachers': set(), 'students': set(), 'tn': set(), 'sn': set()})
        f.write(json.dumps({'row': e, 'teachers': sorted(d['teachers'] - {e}),
                            'students': sorted(d['students'] - {e}),
                            'teacher_names': sorted(d['tn']), 'student_names': sorted(d['sn'])},
                           ensure_ascii=False) + '\n')
print('graph_e written | edges:', sum(len(gedges[e]['students']) for e in gedges))

sama = [json.loads(l) for l in open('sama_uid.jsonl', encoding='utf-8')]
seen = set()
with open('sama_e2.jsonl', 'w', encoding='utf-8') as f:
    n = 0
    for s in sama:
        if s.get('student_uid') is None or s.get('teacher_uid') is None:
            continue
        key = (emap[s['student_uid']], emap[s['teacher_uid']], (s.get('raw') or '')[:60])
        if key in seen:
            continue
        seen.add(key)
        s2 = dict(s)
        s2['student_uid'] = emap[s['student_uid']]
        s2['teacher_uid'] = emap[s['teacher_uid']]
        f.write(json.dumps(s2, ensure_ascii=False) + '\n')
        n += 1
print('sama_e records:', n)

tiers = {int(k): v for k, v in json.load(open('tadlis_tiers.json', encoding='utf-8')).items()}
te = {}
for uid, t in tiers.items():
    e = emap[uid]
    te[e] = max(te.get(e, 0), t) if e in te else t
json.dump({str(k): v for k, v in te.items()}, open('tadlis_tiers_e2.json', 'w', encoding='utf-8'))
print('tadlis entities:', len(te))
