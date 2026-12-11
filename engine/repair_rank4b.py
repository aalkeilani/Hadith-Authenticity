"""Rank-4b (Gemini round-87 option a): recover Ahmad ibn Hanbal
(Tahdhib entry 96 — invisible to the round-21 sweep because its HDR
regex required 3-4 digit marks) and Abu Bakr al-Siddiq (entry 3418 —
head mangled by the «وهو أبو قحافة» parenthetical) from the Tahdhib
page assembly, extract with the Rank-2 machinery (extract13), append
as entities 9828/9829 in v49e2, union the kunya-gloss shells, and
patch the graph (new records + inbound teacher lists)."""
import json, re, sys
sys.path.insert(0, '.')
import extract13 as X

full = open('tahdhib_assembly_c.txt', encoding='utf-8').read()
AR2EN = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
MARK = re.compile(r'(?:^|\n)\s*([٠-٩0-9]{1,4})\s*-\s*')
marks = [(m.start(), m.group(1).translate(AR2EN)) for m in MARK.finditer(full)]

def slice_entry(anchor_text):
    i = full.find(anchor_text)
    assert i > 0, anchor_text
    # the mark at or before the anchor
    cand = [k for k, (pos, no) in enumerate(marks) if pos <= i]
    k = cand[-1]
    start, no = marks[k]
    end = marks[k + 1][0] if k + 1 < len(marks) else len(full)
    return no, full[start:end]

rows = [json.loads(l) for l in open('tahdhib_merged_v49e1_clean.jsonl', encoding='utf-8')]
template = {k: None for k in rows[100].keys()}
new_rows = []
for name, anchor, sahabi in (
        ('ahmad', 'بن حنبل بن هلال بن أسد الشيباني', False),
        ('abubakr', 'عبد الله بن عثمان وهو أبو قحافة', True)):
    no, text = slice_entry(anchor)
    sec, tuples, comps, sama, failures, bio, usage = X.extract_entry(text)
    groups = X.pool(tuples)
    death, birth, dcands = X.extract_dates(text)
    r = dict(template)
    r.update({'entry': no, 'header': sec['header'][:240], 'is_sahabi': sahabi,
              'death': death, 'birth': birth, 'death_candidates': dcands,
              'teachers_n': len(sec['teachers']), 'students_n': len(sec['students']),
              'groups': groups, 'comparatives': comps, 'sama_notes': sama,
              'cross_book_refs': [], 'canonical_usage': usage,
              'failures_n': len(failures), 'taqrib': None, 'repaired': True,
              'entries': [no], 'member_rows': [], '_teachers': sec['teachers'],
              '_students': sec['students'], '_slice_chars': len(text)})
    new_rows.append(r)
    print(name, '| entry', no, '| slice', len(text), 'chars | groups', len(groups),
          '| teachers', r['teachers_n'], '| students', r['students_n'],
          '| death', death, '| header:', r['header'][:70])
AHMAD_UID, ABUBAKR_UID = len(rows), len(rows) + 1
shells = {7396: AHMAD_UID, 7397: AHMAD_UID, 8003: ABUBAKR_UID,
          8086: ABUBAKR_UID, 8087: ABUBAKR_UID}
for idx, target in shells.items():
    rows[idx]['merged_into'] = target
    print('shell', idx, '-> merged_into', target, '|', (rows[idx].get('header') or '')[:50])
out = rows + [{k: v for k, v in r.items() if not k.startswith('_')} for r in new_rows]
with open('tahdhib_merged_v49e2_clean.jsonl', 'w', encoding='utf-8') as f:
    for r in out:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump({'ahmad_uid': AHMAD_UID, 'abubakr_uid': ABUBAKR_UID,
           'ahmad_teachers': new_rows[0]['_teachers'], 'ahmad_students': new_rows[0]['_students'],
           'abubakr_teachers': new_rows[1]['_teachers'], 'abubakr_students': new_rows[1]['_students']},
          open('rank4b_new_entities.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('v49e2 rows:', len(out), '| Ahmad uid', AHMAD_UID, '| Abu Bakr uid', ABUBAKR_UID)
