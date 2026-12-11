"""Rank 3: segment Tahdhib al-Tahdhib (book 1163, Dubai ed.).
Headers: [١٩٧] (ت) Name... — bracketed sequence + sigla. Manuscript-plate
blocks interleaved by the edition are dropped by keyword; footnote
markers (¬N) stripped. قلت zones isolated per Gemini's strict boundary."""
import json, re
import importlib.util, sys
spec = importlib.util.spec_from_file_location('ex13', 'extract13.py')
ex13 = importlib.util.module_from_spec(spec); sys.argv = ['x']; spec.loader.exec_module(ex13)
norm = ex13.norm

raw = open('tahdhib_tahdhib_raw.txt', encoding='utf-8').read()
raw = re.sub(r'--- \[صفحة \d+\] ---', '\n', raw)
parts = re.split(r'#{5,} الجزء [^#]+ #{5,}', raw)
PLATE = ('صفحة العنوان', 'الورقة الأخيرة', 'نسخة المحمودية', 'نسخة برنستون', 'القدر الذي وقفنا عليه')
kept = [p for p in parts if not any(k in p[:400] for k in PLATE)]
print('segments:', len(parts), '| kept:', len(kept))
text = norm('\n'.join(kept))
text = re.sub(r'\(¬[٠-٩0-9]+\)', '', text)
print('normalized chars:', len(text))
HDR = re.compile(r'\[([٠-٩0-9]{1,4})\]\s*(?:\(([^)]{0,8})\)\s*)?([^\n]{3,80})')
starts = [(m.start(), m.group(1), m.group(3).strip()) for m in HDR.finditer(text)]
print('header hits:', len(starts))
entries = []
for i, (pos, num, name) in enumerate(starts):
    end = starts[i + 1][0] if i + 1 < len(starts) else len(text)
    entries.append({'tt_idx': i, 'seq': num, 'header': name, 'body': text[pos:end]})
qult = [e for e in entries if 'قلت' in e['body']]
zones = sum(e['body'].count('قلت') for e in qult)
zchars = sum(sum(len(p) for p in e['body'].split('قلت')[1:]) for e in qult)
print('entries:', len(entries), '| with قلت:', len(qult), '| zones:', zones, '| zone chars:', zchars)
with open('tt_entries.jsonl', 'w', encoding='utf-8') as f:
    for e in entries: f.write(json.dumps(e, ensure_ascii=False) + '\n')
e = next(x for x in qult if 'سفيان بن حسين' in x['body'] and 'دارقطني' in x['body'])
print('CHECK — entry seq', e['seq'], '| header:', e['header'][:50])
i = e['body'].find('قلت')
print(e['body'][max(0, i-80):i+260])
