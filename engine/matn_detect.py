"""Item 10 step 2, v2: deterministic matn detectors (firewalled).
Precision fixes from the v1 audit: (1) only units whose body contains an
isnad are eligible (kills edition front-matter and commentary segments);
(2) classically ambiguous lexicon entries removed (dukhan=smoke, mawlid,
madrasa); (3) payoff restricted to extreme magnitudes (attested idioms
like sab'in kharifan / alf shahr removed). LR in [-1,0] per detector.
Output: matn_flags.jsonl + summary incl. muttafaq FPR gate (<=0.02).
"""
import json, re
from collections import Counter

MAG = [(r'الف الف', -1.0), (r'خمسمائه الف', -1.0),
       (r'مائه الف حسنه|مائه الف درجه|مائه الف دينار|مائه الف درهم', -0.9)]
REWARD = re.compile(r'اجر|ثواب|حسنه|حسنات|الجنه|غفر|مغفره|كتب له|عتق|رضوان')
PUNISH = re.compile(r'عذاب|النار|غضب|لعنه|سخط|ويل|خزي')
ANACH = [
    (r'بغداد', -1.0, 'Baghdad (founded 145H)'),
    (r'القاهره', -1.0, 'Cairo (founded 358H)'),
    (r'خانقاه', -1.0, 'khanqah institution'),
    (r'القهوه', -1.0, 'coffee'),
    (r'الشاي', -1.0, 'tea'),
    (r'الباشا', -1.0, 'Ottoman title pasha'),
    (r'الجوهر والعرض', -0.7, 'kalam jawhar/arad pair'),
    (r'المعتزله', -0.6, 'Mu tazila as sect label'),
    (r'الاشاعره|الاشعريه', -0.7, 'Ash ari label'),
    (r'اهل السنه والجماعه', -0.5, 'ahl al-sunna party label'),
    (r'الصوفيه', -0.5, 'Sufiyya movement label'),
]

def detect(matn):
    flags = []
    for pat, pen in MAG:
        if re.search(pat, matn) and (REWARD.search(matn) or PUNISH.search(matn)):
            flags.append({'detector': 'payoff', 'lr': pen, 'evidence': pat}); break
    for pat, pen, label in ANACH:
        if re.search(pat, matn):
            flags.append({'detector': 'anachronism', 'lr': pen, 'evidence': label})
    return flags

units = [json.loads(l) for l in open('matn_units.jsonl', encoding='utf-8')]
clusters = json.load(open('six_books_clusters.json', encoding='utf-8'))
muttafaq = {c['cluster'] for c in clusters['clusters']
            if 'bukhari' in c['books'] and 'muslim' in c['books']}
out = open('matn_flags.jsonl', 'w', encoding='utf-8')
n_flag = 0; by_det = Counter(); by_book = Counter(); elig = 0
mf_total = mf_flag = 0
for u in units:
    if len(u['matn']) < 10 or not u.get('has_chain'): continue
    elig += 1
    fl = detect(u['matn'])
    if u['cluster'] in muttafaq:
        mf_total += 1; mf_flag += bool(fl)
    if fl:
        n_flag += 1; by_book[u['book']] += 1
        for f in fl: by_det[f['detector']] += 1
        out.write(json.dumps({'book': u['book'], 'idx': u['idx'], 'num': u['num'],
                              'cluster': u['cluster'],
                              'lr_matn': max(-2.0, sum(f['lr'] for f in fl)),
                              'flags': fl}, ensure_ascii=False) + '\n')
out.close()
print('eligible units (matn + isnad):', elig)
print('flagged:', n_flag, '| by detector:', dict(by_det), '| by book:', dict(by_book))
print(f'muttafaq negative control: {mf_flag}/{mf_total} = FPR {mf_flag/max(mf_total,1):.3f} (gate <= 0.02)')
