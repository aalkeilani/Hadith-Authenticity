"""Item 10: al-Mawdu'at recall check (Gemini round-78 protocol: recall only,
overall + stratified by whether Ibn al-Jawzi cites matn cues explicitly).
Segments the book on حديث في / باب markers; matn = quoted spans in segment.
Detectors imported from matn_detect.py source (single source of truth).
"""
import json, re, sys
import importlib.util
spec = importlib.util.spec_from_file_location('fus', 'six_books_fusion.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)

src = open('matn_detect.py', encoding='utf-8').read()
head = src.split('def detect')[0].split('"""')[2]  # imports + pattern tables
ns = {}
exec('import json, re\nfrom collections import Counter\n' + head.split('import json, re\nfrom collections import Counter\n',1)[1], ns)
exec('def detect' + src.split('def detect', 1)[1].split('\n\nunits')[0], ns)
detect = ns['detect']

txt = fus.norm(open('mawduat_ibn_jawzi_raw.txt', encoding='utf-8').read())
segs = re.split(r'(?=حديث في )|(?=باب )', txt)
MATN_CUE = re.compile(r'ركيك|ارك الموضوعات|يخالف|مستحيل|لا يشبه|بارد|سمج|منكر المتن|متنه يدل|لفظه يدل|معناه يدل')
n = 0; flagged = 0; cue_n = 0; cue_flagged = 0; ex = []
for s in segs:
    quotes = re.findall(r'"(.{15,2000}?)"', s, re.S)
    if not quotes: continue
    matn = ' '.join(quotes)
    if len(matn) < 15: continue
    n += 1
    fl = detect(matn)
    verdict_zone = s[len(s) - 1200:]
    has_cue = bool(MATN_CUE.search(verdict_zone))
    if has_cue: cue_n += 1
    if fl:
        flagged += 1
        if has_cue: cue_flagged += 1
        if len(ex) < 5: ex.append({'flags': fl, 'matn': matn[:150]})
print(f'entries with quoted matn: {n}')
print(f'OVERALL detector recall on al-Mawdu\'at: {flagged}/{n} = {flagged/max(n,1):.3f}')
print(f'stratified (Ibn al-Jawzi cites matn cues): {cue_flagged}/{cue_n} = {cue_flagged/max(cue_n,1):.3f}')
for e in ex: print('  HIT:', e['flags'], '::', e['matn'][:120])
