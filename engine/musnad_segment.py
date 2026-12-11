"""Musnad Ahmad (al-Risala/Arna'ut, Shamela 6193) unit segmentation.
The Shamela file is fully vocalized and its volume parts are scrambled;
the Arna'ut unit numbers are the ordering key. Devocalize (fusion devoc),
strip page/footnote markers, split on line-initial «N -» unit numbers,
track «مسند X» section headers in text order for Companion clamping."""
import re, json
from collections import Counter
import importlib.util, sys
spec = importlib.util.spec_from_file_location('f10', 'six_books_fusion10.py')
# do NOT exec the fusion (it runs); copy its devoc by source extraction
src = open('six_books_fusion10.py', encoding='utf-8').read()
m = re.search(r'def devoc\(.*?\n(?:.*\n)*?    return .*', src)
ns = {'unicodedata': __import__('unicodedata'), 're': re}
exec(m.group(0), ns)
devoc = ns['devoc']

txt = open('musnad_ahmad_raw.txt', encoding='utf-8').read()
txt = re.sub(r'--- \[صفحة \d+\] ---', '\n', txt)
txt = re.sub(r'#+\s*الجزء\s*\d+\s*#+', '\n', txt)
txt = re.sub(r'\(\s*[٠-٩\d]+\s*\)', ' ', txt)
txt = devoc(txt)
DIG = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
txt = txt.translate(DIG)
UNIT = re.compile(r'(?m)(?:^|[•])\s*([0-9]{1,5})\s*-\s+(?=(?:قال|حدثنا|حدثني|اخبرنا|انبانا|وحدثنا|وحدثني|واخبرنا|قرات|سمعت|املى|كتب|وقال رسول الله|وقال النبي))')
SECT = re.compile(r'(?m)^\s*مسند\s+([^\n،]{3,60}?)\s*$')
units = []
sect_iter = list(SECT.finditer(txt))
print('section headers found:', len(sect_iter))
for s in sect_iter[:12]: print('  SECT:', s.group(1)[:50])
ms = list(UNIT.finditer(txt))
print('raw unit splits:', len(ms))
def section_at(pos):
    cur = None
    for s in sect_iter:
        if s.start() < pos: cur = s.group(1).strip()
        else: break
    return cur
for i, mm in enumerate(ms):
    end = ms[i + 1].start() if i + 1 < len(ms) else len(txt)
    body = txt[mm.end():end].strip()
    units.append({'num': int(mm.group(1)), 'section': section_at(mm.start()), 'body': body, 'continuation': body.startswith('وقال رسول الله') or body.startswith('وقال النبي')})
nums = Counter(u['num'] for u in units)
dups = {n: c for n, c in nums.items() if c > 1}
print('unique numbers:', len(nums), '| duplicated numbers:', len(dups), '| max num:', max(nums), '| min:', min(nums))
# duplicate text check on duplicated numbers
bynum = {}
conflict = 0
for u in units:
    if u['num'] in bynum and bynum[u['num']] != u['body'][:200]: conflict += 1
    bynum.setdefault(u['num'], u['body'][:200])
print('duplicated numbers with differing text:', conflict)
with open('musnad_units.jsonl', 'w', encoding='utf-8') as f:
    for u in sorted(units, key=lambda x: x['num']):
        f.write(json.dumps(u, ensure_ascii=False) + '\n')
print('written musnad_units.jsonl:', len(units))
