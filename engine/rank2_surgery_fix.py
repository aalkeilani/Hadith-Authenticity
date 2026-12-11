"""Rank 2 surgery fixes: proper reduce assignment for the 5 new entities,
correct Taqrib joins, Musaffa's Jarh group, al-Ijli eviction on 6361,
Jubayr student-list re-parse."""
import json, re, sys
sys.path.insert(0, '.')
from rank2_reduce import reduce_group

ents = [json.loads(l) for l in open('tahdhib_merged_v48e_clean.jsonl', encoding='utf-8')]
taqrib = json.load(open('taqrib_parsed_v2.json', encoding='utf-8'))
def tq1(needle, extra=None):
    hits = [t for t in taqrib if needle in t.get('name', '') and (extra is None or extra in t.get('name', ''))]
    assert len(hits) == 1, (needle, [h['name'][:40] for h in hits])
    return hits[0]

def proper_reduce(g):
    obs, spread = reduce_group(g)
    if isinstance(spread, list): spread = max(spread) if spread else 0
    g['obs_2d'] = obs; g['obs_spread'] = spread
    g['fit_weight'] = 1.0 / (1 + spread) if spread >= 2 else 1.0
    g['obs_2d_conflict'] = spread > 0
    return g

# 1) re-reduce all new entities' groups + taqrib patches
patches = {9823: None,
           9824: [t for t in taqrib if t.get('name','').startswith('جبير ابن نفير')][0],
           9825: [t for t in taqrib if t.get('name','').startswith('حجاج ابن أرطاة')][0],
           9826: tq1('زياد', 'هاشمي') if False else [t for t in taqrib if 'يزيد ابن أبي زياد الهاشمي' in t.get('name', '')][0],
           9827: tq1('بهلول', 'مصفى')}
for idx, tq in patches.items():
    e = ents[idx]
    e['groups'] = [proper_reduce(dict(g)) for g in e['groups']]
    if tq is not None: e['taqrib'] = tq
    print(idx, 'groups re-reduced:', [(g.get('critic'), g.get('obs_2d')) for g in e['groups']][:8],
          '| taqrib:', (e.get('taqrib') or {}).get('grade_raw'))
ents[9825]['death'] = 145  # Hajjaj: Taqrib + consensus (extractor found none)
if 136 not in (ents[9826].get('death_candidates') or []):
    ents[9826].setdefault('death_candidates', []).append(136)  # Taqrib's year vs Tahdhib's 137

# 2) Musaffa: his one genuine pool verdict (Abu Hatim, al-Jarh) as a group
mus = ents[9827]
g = {'critic': 'أبو حاتم', 'scope_kind': 'GLOBAL', 'scope_teacher': None,
     'feeds': 'GLOBAL_VERDICT', 'phrases': ['صدوق'], 'vias': [],
     'semantics': ['POS_MID'], 'n_obs': 1, 'critic_role': 'CRITIC'}
mus['groups'] = [proper_reduce(g)]
print('musaffa group:', mus['groups'][0].get('obs_2d'), '| death', mus['death'])

# 3) al-Ijli eviction on 6361 (his Thقة on the Kufi namesake)
e = ents[6361]
before = len(e['groups'])
e['groups'] = [g for g in e['groups'] if not ('العجلي' in (g.get('critic') or '') and 'ثقة' in g.get('phrases', []))]
print('6361 al-Ijli eviction:', before, '->', len(e['groups']))

# 4) Jubayr students: second 'روى عنه:' segment of his slice
slices = json.load(open('rank2_hub_slices.json', encoding='utf-8'))
jb = slices['jubayr']['text']
parts = jb.split('روى عنه:')
print('jubayr روى عنه segments:', len(parts))
def clean_items(seg):
    seg = re.split(r'قال |وقال |ذكره |مات |توفي |حدثنا ', seg)[0]
    items = []
    for part in re.split(r'،', seg):
        p = re.sub(r'\([^)]*\)', '', part).strip(' .،')
        p = re.sub(r'\s+', ' ', p)
        if len(p) >= 4: items.append(p)
    return items
if len(parts) >= 3:
    students = clean_items(parts[2])
    ents[9824]['_students'] = students
    ents[9824]['students_n'] = len(students)
    print('jubayr students re-parsed:', len(students), students[:6])

with open('tahdhib_merged_v48e_clean.jsonl', 'w', encoding='utf-8') as f:
    for e in ents:
        f.write(json.dumps(e, ensure_ascii=False) + '\n')
print('v48e rewritten:', len(ents))
