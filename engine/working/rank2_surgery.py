"""Rank 2 surgery: build v48e_clean from v47e_clean.
- Append 5 recovered/synthesized entities (Sakhtiyani, Jubayr, Hajjaj, Yazid,
  Ibn al-Musaffa) with reduced groups and Taqrib joins.
- Hard evictions on host entities 615, 6361, 868, 1045 (verdict groups their
  rows absorbed from the swallowed entries)."""
import json, re, sys
sys.path.insert(0, '.')
import build_v32_final as B32

def normp(s): return B32.normp(s or '')

slices = json.load(open('rank2_hub_slices.json', encoding='utf-8'))
ents = [json.loads(l) for l in open('tahdhib_merged_v47e_clean.jsonl', encoding='utf-8')]
rows33 = [json.loads(l) for l in open('tahdhib_merged_v33f.jsonl', encoding='utf-8')]
taqrib = json.load(open('taqrib_parsed_v2.json', encoding='utf-8'))
report = {'evictions': [], 'new_entities': []}

def taqrib_find(*needles):
    hits = []
    for t in taqrib:
        nm = t.get('name', '')
        if all(n in nm for n in needles): hits.append(t)
    return hits

CITY = [('البصري', 'basra'), ('الكوفي', 'kufa'), ('الحمصي', 'homs'), ('الشامي', 'sham'),
        ('الدمشقي', 'damascus'), ('المكي', 'makka'), ('المدني', 'madina'), ('البغدادي', 'baghdad')]
def city_tags(header):
    return [c for ar, c in CITY if ar in (header or '')]

def reduced(groups):
    out = []
    for g in groups:
        g = dict(g)
        B32.reduce_group(g)
        out.append(g)
    return out

def mk_entity(entry, header, groups, teachers, students, death, birth, dcands,
              taq, member_rows, comps=None, sama=None, source='tahdhib_recovery'):
    return {'entry': entry, 'entries': [entry] if entry else [], 'header': header,
            'is_sahabi': False, 'death': death, 'birth': birth,
            'death_candidates': dcands or [], 'teachers_n': len(teachers),
            'students_n': len(students), 'groups': reduced(groups),
            'comparatives': comps or [], 'sama_notes': sama or [],
            'cross_book_refs': [], 'canonical_usage': [], 'failures_n': 0,
            'taqrib': taq, 'taqrib_purged': False, 'member_rows': member_rows,
            'city_tags': city_tags(header), 'recovery_source': source,
            '_teachers': teachers, '_students': students}

# ---- Jubayr teacher/student lists: hand-parse his slice (format variant) ----
jb = slices['jubayr']['text']
def clean_items(seg):
    items = []
    for part in re.split(r'،', seg):
        p = re.sub(r'\([^)]*\)', '', part).strip(' .،')
        p = re.sub(r'\s+', ' ', p)
        if len(p) >= 4: items.append(p)
    return items
tseg = jb.split('وعن: ', 1)[1].split('روى عنه: ', 1)[0] if 'وعن: ' in jb else ''
sseg = jb.split('روى عنه: ', 1)[1] if 'روى عنه: ' in jb else ''
sseg = re.split(r'قال |ذكره |مات |توفي ', sseg)[0]
jb_teachers, jb_students = clean_items(tseg), clean_items(sseg)
print('Jubayr lists parsed:', len(jb_teachers), 'teachers,', len(jb_students), 'students')

# ---- the four text-recovered hubs ----
HUBDEF = [
    ('sakhtiyani', '605', ['أيوب', 'السختياني'], 131),
    ('jubayr', '905', ['جبير بن نفير'], 80),
    ('hajjaj', '1112', ['حجاج بن أرطاة'], None),
    ('yazid', '6991', ['يزيد بن أبي زياد'], 137),
]
new_ents = []
for key, entry_no, needles, death_override in HUBDEF:
    sl = slices[key]
    tq_hits = taqrib_find(*needles)
    tq = tq_hits[0] if len(tq_hits) == 1 else None
    if len(tq_hits) != 1:
        print(f'WARN taqrib {key}: {len(tq_hits)} hits', [h["name"][:40] for h in tq_hits])
    death = death_override if death_override is not None else sl.get('death')
    teachers = jb_teachers if key == 'jubayr' else sl.get('teachers', [])
    students = jb_students if key == 'jubayr' else sl.get('students', [])
    e = mk_entity(entry_no, sl['header'], sl['groups'], teachers, students,
                  death, sl.get('birth'), sl.get('death_candidates'), tq,
                  member_rows=[], comps=sl.get('comparatives'), sama=sl.get('sama_notes'))
    new_ents.append(e)
    report['new_entities'].append({'key': key, 'entry': entry_no, 'groups': len(e['groups']),
                                   'death': death, 'taqrib': (tq or {}).get('grade_raw')})
    print(f'{key}: groups {len(e["groups"])} death {death} taqrib {(tq or {}).get("grade_raw")}')

# ---- Ibn al-Musaffa: synthesis (Gemini round-81 fallback b) ----
tq_hits = taqrib_find('المصفى')
print('Musaffa taqrib hits:', [(h['name'][:60], h.get('grade_raw'), h.get('death')) for h in tq_hits])
mus_groups_raw = []
for f in ('jarh_verdicts.jsonl', 'mizan_verdicts.jsonl'):
    for l in open(f, encoding='utf-8'):
        v = json.loads(l)
        if 'مصفى' in json.dumps(v, ensure_ascii=False):
            print(' pool record', f, ':', json.dumps(v, ensure_ascii=False)[:220])
            mus_groups_raw.append(v)
# graph neighborhood (names stored in graph_e6)
neigh_t, neigh_s = [], []
for l in open('graph_e6.jsonl', encoding='utf-8'):
    g = json.loads(l)
    for nm in g.get('teacher_names', []):
        if 'مصفى' in nm or 'مصفا' in nm: neigh_t.append(g['row'])
    for nm in g.get('student_names', []):
        if 'مصفى' in nm or 'مصفا' in nm: neigh_s.append(g['row'])
print('Musaffa graph neighborhood: listed as teacher by entities', neigh_t[:10], '| as student by', neigh_s[:10])
report['musaffa_neighborhood'] = {'as_teacher_of': neigh_t, 'as_student_of': neigh_s}
tq_m = tq_hits[0] if len(tq_hits) == 1 else None
mus = mk_entity('', 'محمد بن المصفى بن بهلول القرشي الحمصي، أبو الحسن',
                [], [], [], (tq_m or {}).get('death'), None, [], tq_m,
                member_rows=[], source='taqrib_crossbook_recovery')
new_ents.append(mus)
report['new_entities'].append({'key': 'musaffa', 'entry': '', 'groups': 0,
                               'death': mus['death'], 'taqrib': (tq_m or {}).get('grade_raw'),
                               'pool_records_found': len(mus_groups_raw)})

# ---- evictions ----
def evict(ent_idx, row_idx, match_fn, label):
    e = ents[ent_idx]
    before = e['groups']
    kept, dropped = [], []
    for g in before:
        (dropped if match_fn(g) else kept).append(g)
    e['groups'] = kept
    report['evictions'].append({'entity': ent_idx, 'row': row_idx, 'label': label,
                                'dropped': [(g.get('critic'), g.get('phrases')) for g in dropped],
                                'kept': len(kept)})
    print(f'evict entity {ent_idx} ({label}): dropped {len(dropped)}, kept {len(kept)}')

sakh = {(g['critic'], tuple(g.get('phrases', []))) for g in slices['sakhtiyani']['groups']}
evict(615, 688, lambda g: (g.get('critic'), tuple(g.get('phrases', []))) in sakh, 'sakhtiyani portfolio')
kufi = {(g['critic'], tuple(g.get('phrases', []))) for g in slices['yazid']['groups']}
evict(6361, 7312, lambda g: (g.get('critic'), tuple(g.get('phrases', []))) in kufi or
      (g.get('critic') == 'شعبة' and any('رفاعا' in p for p in g.get('phrases', []))), 'kufi yazid groups')
evict(868, 973, lambda g: any('جبير بن نفير' in p for p in g.get('phrases', [])), 'nufayr-naming group')
haj = {(g['critic'], tuple(g.get('phrases', []))) for g in slices['hajjaj']['groups']}
evict(1045, 1172, lambda g: (g.get('critic'), tuple(g.get('phrases', []))) in haj, 'ibn artah groups')
# phrase-level: Abu Hatim group on 1045 pooled both men's phrases
e = ents[1045]
for g in e['groups']:
    if g.get('critic') == 'أبو حاتم' and set(g.get('phrases', [])) & {'صدوق', 'يكتب حديثه'}:
        g['phrases'] = [p for p in g['phrases'] if p not in ('صدوق', 'يكتب حديثه')]
        B32.reduce_group(g)
        report['evictions'].append({'entity': 1045, 'label': 'abu hatim phrase-level',
                                    'phrases_now': g['phrases'], 'obs': g.get('obs_2d')})
        print('phrase-level evict on 1045 Abu Hatim ->', g['phrases'], g.get('obs_2d'))

out = ents + new_ents
with open('tahdhib_merged_v48e_clean.jsonl', 'w', encoding='utf-8') as f:
    for e in out:
        f.write(json.dumps(e, ensure_ascii=False) + '\n')
json.dump(report, open('rank2_surgery_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('v48e entities:', len(out), '(new indices 9823-9827)')
