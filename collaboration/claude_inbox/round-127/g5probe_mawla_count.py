"""mawla_count.py: how often a Tahdhīb al-Kamāl teacher / student list item carries a relational word that
names its man only through the entry's subject («ومولاه عبد الله بن عمر», «ونافع مولاه», «وابنه …», «وأخيه …»).
Zones: from «روى عن:» to «روى عنه:» (teachers), from «روى عنه:» to the next sentence break after the
list (students); items split on «،». Counts only, from the raw page text (normalized for matching).
Read-only diagnostic for decision 127 ask 2."""
import json, re, unicodedata
from collections import Counter
P = r'C:\Hadith-Authenticity\data\artifacts\tahdhib_pages.jsonl'
def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[\u064B-\u0670\u065F]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s)
pages = [json.loads(l) for l in open(P, encoding='utf-8')]
pages.sort(key=lambda p: p.get('sequence_num', 0))
t = norm(' '.join(p.get('body', '') for p in pages))
REL = ['مولاه', 'مولاته', 'مولاها', 'ابنه', 'ابنته', 'ابنها', 'اخيه', 'اخوه', 'اخته', 'ابيه', 'ابوه', 'امه', 'جده',
       'جدته', 'عمه', 'عمته', 'خاله', 'خالته', 'زوجته', 'زوجها', 'امراته', 'ابن اخيه', 'ابن اخته', 'ابن عمه']
pre, suf, items = Counter(), Counter(), Counter()
for m in re.finditer(r'روي عن: (.*?)روي عنه: (.*?)(?:\.|قال )', t):
    for zone, lst in (('T', m.group(1)), ('S', m.group(2))):
        for it in lst.split('،'):
            w = re.sub(r'\([^)]*\)', '', it).strip()
            w = re.sub(r'^و', '', w).strip()
            if not w:
                continue
            items[zone] += 1
            for r in sorted(REL, key=len, reverse=True):
                if w.startswith(r + ' '):
                    pre[(zone, r)] += 1
                    break
                if w.endswith(' ' + r):
                    suf[(zone, r)] += 1
                    break
print('list items: teachers %d, students %d' % (items['T'], items['S']))
print('relational word FIRST («ومولاه عبد الله بن عمر»):')
for (z, r), n in pre.most_common(20):
    print('  %s %-10s %d' % (z, r, n))
print('relational word LAST («ونافع مولاه»):')
for (z, r), n in suf.most_common(20):
    print('  %s %-10s %d' % (z, r, n))
print('total first %d, last %d' % (sum(pre.values()), sum(suf.values())))
