# entity_map.py — Hadith Authenticity Engine
# Role: Builds the row_uid -> entity_id map (round 41-42): merges duplicate rows of one narrator via span collisions, identical entry+name-core, Taqrib number, kunya stubs, shell suppression, and hard overrides (Qatada twins).
# Inputs: tahdhib_merged_v33f.jsonl; spans_merged.json.
# Outputs: entity_map_v3base.json (11,579 rows -> ~9,700 entities before dataset projection).
# Prototype origin: ~/workspace/hadith-library/prototype/entity_map2.py
#
"""Build the row_uid -> entity_id map (round 41).

Union-find over deterministic identity signals:
 S1 span collision: two rows located at the same char span in the corpus.
 S2 same Taqrib entry (taqrib.no) + compatible header cores.
 S3 identical normalized header name-core + same tabaqa or death year.
 S4 kunya cross-reference stubs (header contains تقدم) whose name core
    matches a non-stub row.
Rows stay immutable on disk; the map is the projection layer every fit
will consume.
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
    h = re.sub(r'^\d+\s*-\s*', '', h)          # entry number (arabic-indic too)
    h = re.sub(r'^[٠-٩]+\s*-\s*', '', h)
    h = re.sub(r'^(ع|خ|م|د|ت|س|ق|فق|خت|مد|ل|سي|كن|تمييز|بخاري|مسلم)\s*:\s*', '', h)
    # name zone: up to the first comma or biographical verb marker
    h = re.split(r'[,،.]|يقال|مولي|مولاهم|روي عن|سمع', h)[0]
    toks = [t for t in h.split() if t not in ('بن',)]
    return ' '.join(toks[:6])

rows = [json.loads(l) for l in open('tahdhib_merged_v33f.jsonl', encoding='utf-8')]
N = len(rows)
parent = list(range(N))
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(a, b, stats, key):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[rb] = ra
        stats[key] += 1

cores = [name_core(r) for r in rows]
def core_compat(a, b):
    ca, cb = cores[a], cores[b]
    if not ca or not cb:
        return False
    ta, tb = set(ca.split()), set(cb.split())
    return len(ta & tb) >= 2 and (ta <= tb or tb <= ta or len(ta & tb) >= 3)
stats = defaultdict(int)
spans = {int(k): v for k, v in json.load(open('spans_merged.json', encoding='utf-8')).items()}
by_span = defaultdict(list)
for uid, st in spans.items():
    by_span[st].append(uid)
for st, uids in by_span.items():
    if len(uids) > 5:
        stats['S1_span_skipped_index'] += len(uids)
        continue          # kunya-index pages share one span; not clones
    for u in uids[1:]:
        union(uids[0], u, stats, 'S1_span')
# S0: identical entry number + compatible cores = pure duplicate rows
by_entry = defaultdict(list)
for i, r in enumerate(rows):
    if r.get('entry'):
        by_entry[str(r['entry'])].append(i)
for e, uids in by_entry.items():
    for x in range(len(uids)):
        for y in range(x + 1, len(uids)):
            if core_compat(uids[x], uids[y]):
                union(uids[x], uids[y], stats, 'S0_entry')

by_taqrib = defaultdict(list)
for i, r in enumerate(rows):
    no = (r.get('taqrib') or {}).get('no')
    if no:
        by_taqrib[str(no)].append(i)
cores = [name_core(r) for r in rows]
def core_compat(a, b):
    ca, cb = cores[a], cores[b]
    if not ca or not cb:
        return False
    ta, tb = set(ca.split()), set(cb.split())
    return len(ta & tb) >= 2 and (ta <= tb or tb <= ta or len(ta & tb) >= 3)
for no, uids in by_taqrib.items():
    for x in range(len(uids)):
        for y in range(x + 1, len(uids)):
            if core_compat(uids[x], uids[y]):
                union(uids[x], uids[y], stats, 'S2_taqrib')

def tab(r):
    return (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed')
def med_death(r):
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)]
    return sorted(d)[len(d) // 2] if d else None
by_core = defaultdict(list)
for i, c in enumerate(cores):
    if len(c.split()) >= 2:
        by_core[c].append(i)
for c, uids in by_core.items():
    for x in range(len(uids)):
        for y in range(x + 1, len(uids)):
            a, b = uids[x], uids[y]
            if (tab(rows[a]) and tab(rows[a]) == tab(rows[b])) or \
               (med_death(rows[a]) and med_death(rows[a]) == med_death(rows[b])):
                union(a, b, stats, 'S3_core_era')

stub = [i for i, r in enumerate(rows) if 'تقدم' in (r.get('header') or '')]
for i in stub:
    for j in by_core.get(cores[i], []):
        if j != i and 'تقدم' not in (rows[j].get('header') or ''):
            union(i, j, stats, 'S4_stub')
            break

groups = defaultdict(list)
for i in range(N):
    groups[find(i)].append(i)
entities = sorted(groups.values(), key=lambda g: -len(g))
emap = {}
for eid, members in enumerate(entities):
    for m in members:
        emap[m] = eid
json.dump({'row_to_entity': {str(k): v for k, v in emap.items()},
           'n_entities': len(entities), 'signal_counts': dict(stats)},
          open('entity_map_v3base.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
multi = [g for g in entities if len(g) > 1]
print(f'rows {N} -> entities {len(entities)} | multi-row entities: {len(multi)} '
      f'| rows in multi: {sum(len(g) for g in multi)} | signals: {dict(stats)}')
print('largest entities:', [(len(g), g[:4]) for g in entities[:5]])
def show(name):
    hits = [i for i, r in enumerate(rows) if name in norm(r.get('header') or '')[:90]]
    print(name, '-> rows', hits, 'entities', [emap[h] for h in hits])
show('مالك بن انس')
show('قتاده بن دعامه')
show('سليمان بن مهران')
show('شعيب بن ابي حمزه')
