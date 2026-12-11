"""Rank 1, step 1a: segment 'Ilal al-Daraqutni (Shamela 3241) into cases.
Cases open with «وسئل عن حديث». Front matter before the first case is
dropped. Output: daraqutni_cases.jsonl {case, question, answer} normalized
with extract13.norm (tashkeel stripped)."""
import json, re, sys
import importlib.util
spec = importlib.util.spec_from_file_location('ex13', 'extract13.py')
ex13 = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(ex13)
norm = ex13.norm

t = open('ilal_daraqutni_raw.txt', encoding='utf-8').read()
t = re.sub(r'--- \[صفحة \d+\] ---', '\n', t)
t = norm(t)
# case openings: وسئل عن حديث / وسئل عن (with following text)
starts = [m.start() for m in re.finditer(r'وسئل عن حديث', t)]
parts = []
for i, st in enumerate(starts):
    en = starts[i + 1] if i + 1 < len(starts) else len(t)
    parts.append(t[st:en])
AR2EN = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
cases = []
for p in parts:
    p = p.strip()
    if len(p) < 80: continue
    # question = up to the first فقال (his answer); some cases lack it
    m = re.search(r'فقال[:\s]', p)
    if m:
        q, a = p[:m.start()].strip(), p[m.start():].strip()
    else:
        q, a = p[:200], p
    cases.append({'case': len(cases) + 1, 'question': q, 'answer': a,
                  'printed_no': None})
with open('daraqutni_cases.jsonl', 'w', encoding='utf-8') as f:
    for c in cases: f.write(json.dumps(c, ensure_ascii=False) + '\n')
print('cases segmented:', len(cases))
print('sample Q:', cases[0]['question'][:150])
print('sample A:', cases[0]['answer'][:300])
import statistics
print('answer chars: median', statistics.median(len(c['answer']) for c in cases))
