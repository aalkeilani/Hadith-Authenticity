"""findrow: rows of tahdhib_merged_v49ksc.jsonl whose normalized header has the query in its first 80
characters: row, merged_into, med_death, header. Usage: python findrow.py QUERY [QUERY ...]"""
import json, re, sys, unicodedata
def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()
rows = [json.loads(l) for l in open('tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
for q in sys.argv[1:]:
    q = norm(q)
    print('==', q)
    for i, r in enumerate(rows):
        h = norm(r.get('header') or '')
        if q in h[:80]:
            print(' ', i, r.get('merged_into'), r.get('med_death'), h[:110])
