"""mubham: rows of the mubhamat sections («سفيان الثوري. عن: رجل، عن الحسن …»): the entry is about the unnamed
narrator, but its core is the named one's name. Counts them and the edges each build gives them.
Usage: python mubham.py EDGES [EDGES ...]"""
import sys, json, re
rows = [json.loads(l) for l in open('tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
def nz(s):
    s = re.sub(r'[ً-ْٰ]', '', s or '')
    return s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
ANON = r'(?:رجل|شيخ|عمه|عم|ابيه|امه|نفر|بعض|امراه|اخيه|اخته|جده|جدته|خاله|خالته|رجال|ناس|اصحاب|مولي|مولاه|ابن|بنت|ام|زوجته|غير واحد|اشياخ|اهل)'
MUB = re.compile(r'^\s*[^\d٠-٩.:]{3,70}\.\s*(?:عن|روي عن|روت عن)\s*:\s*' + ANON + r'(?![^\s،,])')
mub = {i for i, r in enumerate(rows) if MUB.match(nz(r.get('header') or ''))}
print('mubham rows:', len(mub), '| range', min(mub), max(mub))
ex = sorted(mub)
for i in ex[::max(1, len(ex) // 12)][:12]:
    print('  ', i, nz(rows[i].get('header') or '')[:90].replace('\n', ' '))
for p in sys.argv[1:]:
    E = [json.loads(l) for l in open(p, encoding='utf-8')]
    t = sum(1 for e in E if e['teacher'] in mub)
    s = sum(1 for e in E if e['student'] in mub)
    print(f'{p}: edges {len(E)} | mubham as teacher {t} | as student {s}')
