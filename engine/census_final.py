#!/usr/bin/env python3
"""Phase-3 Item 1 census FINAL reconciliation.

Three header shapes in the Shamela Tahdhib text (assembly c):
 A: 'NNN - name'          (numbered)
 B: ' - sigla/name'       (unnumbered continuation of a same-name group)
 C: 'NNN name' (no dash)  (validated only as implied+1 in sequence order)
The dataset's `entries` field cannot carry the census (Western digits only,
2,098 rows empty). This pass instead matches every A/B/C event's NAME CORE
(extract13.norm, sigla stripped, first 3 tokens) against dataset row headers
and stage1 headers, and assigns each event a disposition:
 ROW          - a dataset row header carries the name core
 STAGE1_ONLY  - only a stage1 header carries it (row lost in merges?)
 MISSING      - nowhere: census yield (recovery worklist)
Also reconciles the reverse direction: dataset rows with no event
(synthesized rows, kunya/women sections, front matter).
"""
import json, re, sys, collections
sys.path.insert(0, '.')
import extract13 as ex

rows = [json.loads(l) for l in open('tahdhib_merged_v49e4_clean.jsonl', encoding='utf-8')]
s13 = [json.loads(l) for l in open('tahdhib_stage1_v13_raw.jsonl', encoding='utf-8')]
c4 = json.load(open('census4.json', encoding='utf-8'))
c5 = json.load(open('census5.json', encoding='utf-8'))

SIG = {'خ', 'م', 'د', 'ت', 'س', 'ق', 'ع', 'كن', 'مد', 'سي', 'قد', 'عخ', 'خت', 'تم',
       'بخ', 'كد', 'ف', 'ل', 'ص', 'ي', 'ر', 'ز', 'فق', 'عس', 'مق', 'دسي', 'دت', '٤'}

def core(s):
    s = ex.norm(s or '')
    s = re.sub(r'^\s*[٠-٩0-9]{1,4}\s*-\s*', '', s)
    s = re.sub(r'^\s*-\s*', '', s)
    toks = [w.strip(' :،.()[]') for w in re.split(r'\s+', s)]
    toks = [t for t in toks if t and t not in SIG and t not in ('تمييز', '[وهم]', 'وهم', 'ومن', 'الأوهام')]
    return ' '.join(toks[:3])

row_by_core = collections.defaultdict(list)
for i, r in enumerate(rows):
    row_by_core[core(r.get('header'))].append(i)
s13_by_core = collections.defaultdict(list)
for i, r in enumerate(s13):
    s13_by_core[core(r.get('header'))].append(i)

events = []
for ci, v in c4['own'].items():
    events.append({'kind': 'A', 'num': v['num'], 'off': v['off'], 'name': v['name'], 'chunk': int(ci)})
for s in c4['swallowed']:
    events.append({'kind': 'A-swallowed', 'num': s['num'], 'off': s['off'], 'name': s['name'],
                   'chunk': s['host_chunk']})
for e in c5['b_events']:
    events.append({'kind': 'B', 'num': e.get('implied'), 'off': e['off'], 'name': e['name']})
for e in c5['c_events']:
    events.append({'kind': 'C', 'num': e.get('implied'), 'off': e['off'], 'name': e['name']})
events.sort(key=lambda e: e['off'])

disp = collections.Counter()
missing = []
for e in events:
    c = core(e['name'])
    if not c:
        e['disp'] = 'NO_CORE'
    elif c in row_by_core:
        e['disp'] = 'ROW'
        e['rows'] = row_by_core[c]
    elif c in s13_by_core:
        e['disp'] = 'STAGE1_ONLY'
        e['s13'] = s13_by_core[c]
    else:
        e['disp'] = 'MISSING'
        missing.append(e)
    disp[e['disp']] += 1

print('events total:', len(events))
print('dispositions:', dict(disp))
print('MISSING by kind:', dict(collections.Counter(e['kind'] for e in missing)))
json.dump({'events': events, 'missing': missing},
          open('census_final.json', 'w', encoding='utf-8'), ensure_ascii=False)
for e in missing[:25]:
    print('  MISSING', e['kind'], '| num/implied:', e['num'], '| off:', e['off'], '|', e['name'][:52])
