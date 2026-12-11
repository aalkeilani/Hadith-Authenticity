#!/usr/bin/env python3
"""Item 9: extract Ibn Hajar's Tabaqat al-Mudallisin entries —
(name head, tier) for all 152 numbered entries, tier taken from
the five maratib chapter headers."""
import json, re
raw = open('tabaqat_mudallisin_raw.txt', encoding='utf-8').read()
# strip the pipeline header (first --- [صفحة] marker region kept simple:
# work on the whole text; chapters located by their headers)
AR2EN = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
TIER_HDR = re.compile(r'المرتبة\s+(الاولى|الأولى|الثانية|الثالثة|الرابعة|الخامسة)')
TIER_NO = {'الاولى': 1, 'الأولى': 1, 'الثانية': 2, 'الثالثة': 3, 'الرابعة': 4, 'الخامسة': 5}
marks = [(m.start(), TIER_NO[m.group(1)]) for m in TIER_HDR.finditer(raw)]
# the FIRST occurrence of each tier header in body order defines sections;
# headers repeat in the editor's intro — take the LAST sequence that is
# monotonically increasing through the file end: use occurrences after the
# intro (intro ends at the first entry marker (١) after a header)
sections = []
for i, (pos, tier) in enumerate(marks):
    end = marks[i + 1][0] if i + 1 < len(marks) else len(raw)
    seg = raw[pos:end]
    if re.search(r'\(\s*[٠-٩]+\s*\)', seg):  # section actually holds entries
        sections.append((tier, seg))
print('sections with entries:', [(t, len(s)) for t, s in sections])
ENTRY = re.compile(r'\(\s*([٠-٩]+)\s*\)')
RANGES = {1: (1, 33), 2: (34, 66), 3: (67, 116), 4: (117, 128), 5: (129, 152)}
entries = []
for tier, seg in sections:
    lo, hi = RANGES[tier]
    hits = [(m.start(), int(m.group(1).translate(AR2EN)), m.end())
            for m in ENTRY.finditer(seg)]
    kept, seen = [], set()
    for start, num, end in hits:
        if lo <= num <= hi and num not in seen:
            kept.append((start, num, end)); seen.add(num)
    kept.sort()
    for k, (start, num, end) in enumerate(kept):
        nxt = kept[k + 1][0] if k + 1 < len(kept) else len(seg)
        entries.append({'num': num, 'tier': tier, 'body': seg[end:nxt].strip()})
entries.sort(key=lambda e: e['num'])
print('entries:', len(entries), '| nums 1..152 complete:', [e['num'] for e in entries] == list(range(1, 153)))
from collections import Counter
print('per tier:', Counter(e['tier'] for e in entries))
json.dump(entries, open('tabaqat_entries.json', 'w', encoding='utf-8'), ensure_ascii=False)
for e in entries[:3] + entries[66:68] + entries[116:118] + entries[128:130]:
    print(e['num'], 'tier', e['tier'], '|', e['body'][:90].replace('\n', ' '))
