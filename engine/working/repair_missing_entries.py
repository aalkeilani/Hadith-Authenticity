#!/usr/bin/env python3
"""Round-21 repair: missing-number sweep.

Al-Zuhri's Tahdhib entry (5606) exists in the text but the TOC-hybrid loader
never emitted a row for it (5605/5607 exist; 5606 was swallowed at a page
boundary). Sweep: find every numbered entry header present in the page text
that has no row, slice its text between consecutive header marks, run the
Stage-1 extractor on the slice, and insert a repaired row.
Output: tahdhib_merged_v24.jsonl (v23 rows + repaired rows flagged).
"""
import json, re, sys
sys.path.insert(0, '.')
import extract12 as E
import extract13 as X

pages = []
for line in open('tahdhib_pages.jsonl', encoding='utf-8'):
    line = line.strip()
    if line:
        pages.append(json.loads(line))
pages.sort(key=lambda p: p.get('sequence_num', 0))
full = '\n'.join(E.norm(p.get('body', '')) for p in pages)

HDR = re.compile(r'(?:^|\n)\s*([٠-٩0-9]{3,4})\s*-\s*')
AR2EN = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
marks = [(m.start(), m.group(1).translate(AR2EN)) for m in HDR.finditer(full)]
print('header marks in text:', len(marks))

rows = [json.loads(l) for l in open('tahdhib_merged_v23.jsonl', encoding='utf-8')]
have = {r['entry'] for r in rows if r['entry']}

missing = []
for i, (pos, no) in enumerate(marks):
    if no not in have:
        end = marks[i + 1][0] if i + 1 < len(marks) else len(full)
        missing.append((no, full[pos:end]))
print('missing numbers found:', len(missing))

repaired = []
for no, text in missing:
    if len(text) < 200:
        continue
    sec, tuples, comps, sama, failures, bio, usage = X.extract_entry(text)
    if not sec['teachers'] and not tuples and not failures:
        continue  # false-positive mark (not a biography opening)
    groups = X.pool(tuples)
    death, birth, dcands = X.extract_dates(text)
    repaired.append({
        'entry': no, 'header': sec['header'][:240], 'is_sahabi': False,
        'death': death, 'birth': birth, 'death_candidates': dcands,
        'teachers_n': len(sec['teachers']), 'students_n': len(sec['students']),
        'groups': groups, 'comparatives': comps, 'sama_notes': sama,
        'cross_book_refs': [], 'canonical_usage': usage,
        'failures_n': len(failures), 'taqrib': None, 'repaired': True,
        '_failures': failures, '_teachers': sec['teachers'],
        '_students': sec['students']})
print('repaired rows built:', len(repaired))
for r in repaired[:12]:
    print(' +', r['entry'], '| groups', len(r['groups']), '| teachers', r['teachers_n'],
          '|', r['header'][:60])
zuh = [r for r in repaired if r['entry'] == '5606']
print('ZUHRI repaired:', bool(zuh),
      ('groups ' + str(len(zuh[0]['groups'])) + ' teachers ' + str(zuh[0]['teachers_n'])) if zuh else '')

with open('tahdhib_merged_v24.jsonl', 'w', encoding='utf-8') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
    for r in repaired:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump(repaired, open('repaired_rows.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('v24 rows:', len(rows) + len(repaired))
