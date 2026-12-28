"""Where does the six-books regex extractor (fusion_v49e12 extract_all_chains) stop a chain?
For every Six-Book unit, take each extracted chain's last mention, find it in the normalized
segment, and classify the next 40 characters. Also count units whose first-segment text still
names a Companion-like term after the stop. Loads only the extractor (source cut before the stack
loads), so no table, graph or posteriors are read. Usage: stopwhy.py <fusion.py> <dir with book txts>"""
import sys, os, re, collections, random
src = open(sys.argv[1], encoding='utf-8').read()
_i = src.index('def extract_all_chains')
_m = re.compile(r'\n(?=[^\s#])').search(src, src.index('\n', _i))
cut = _m.start()  # first top-level line after extract_all_chains
ns = {}
exec(src[:cut], ns)
os.chdir(sys.argv[2])
PAT = [
    ('عن X + ligature (dropped)', r'^\s*،?\s*عن [^،.؛]{2,40}?\s*[﵀-﵏ﷺﷻ]'),
    ('عن X + ان (رسول الله|النبي) (dropped: 30-char Prophet break)', r'^\s*،?\s*عن [^،.؛]{2,40}?\s*،?\s*(?:ان|انه|انها) (?:رسول الله|النبي|نبي الله)'),
    ('عن X + قال: قال/سمعت رسول الله (dropped: 30-char break)', r'^\s*،?\s*عن [^،.؛]{2,30}?\s*،?\s*(?:قال|قالت|يقول)[:\s]*(?:قال |سمعت |كان |نهي |امر )?(?:رسول الله|النبي)'),
    ('عن X + رسول الله / النبي directly', r'^\s*،?\s*عن [^،.؛]{2,30}?\s*،?\s*(?:عن )?(?:رسول الله|النبي)'),
    ('عن X + other (dropped)', r'^\s*،?\s*عن '),
    ('انه سمع / انها سمعت', r'^\s*،?\s*(?:انه|انها|انهما|انهم) (?:سمع|سمعت|سمعا|سمعوا)'),
    ('ان X (anna + name)', r'^\s*،?\s*ان [^\s]+'),
    ('يقول / قال + سمعت', r'^\s*،?\s*(?:يقول|قال|تقول|قالت)[:\s]*(?:سمعت|سمعنا|حدثني|حدثنا|اخبرني)'),
    ('قال / يقول + other', r'^\s*،?\s*(?:يقول|قال|تقول|قالت|قالا)\b'),
    ('رفعه / يرفعه / يبلغ به', r'^\s*،?\s*(?:رفعه|يرفعه|يبلغ به|يرويه)'),
    ('ﷺ / رسول الله / النبي (reached the Prophet)', r'^\s*،?\s*(?:قال[:\s]*)?(?:ﷺ|رسول الله|النبي|عن النبي|عن رسول)'),
    ('honorific ligature', r'^\s*[﵀-﵏ﷺﷻ]'),
    ('end of 1200-char window / segment', r'^\s*$'),
]
stops = collections.Counter(); ex = collections.defaultdict(list)
n_units = n_chains = 0
for b in ns['BOOKS']:
    for num, body in ns['load_units'](b):
        n_units += 1
        bn = ns['norm'](body)
        segs = re.split(r'\sح\s+(?=و?(?:قال[:\s]*)?(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا|حثنا))', bn)
        for ch in ns['extract_all_chains'](body)[:1]:
            n_chains += 1
            last = ch[-1]
            seg = segs[0][:1200]
            i = seg.rfind(last)
            if i < 0:
                stops['(last mention not found verbatim)'] += 1
                continue
            tail = seg[i + len(last):i + len(last) + 40]
            for lab, p in PAT:
                if re.match(p, tail):
                    stops[lab] += 1; ex[lab].append((b, num, last, tail)); break
            else:
                stops['other'] += 1; ex['other'].append((b, num, last, tail))
print('units', n_units, 'first chains', n_chains)
for k, v in stops.most_common():
    print(f'{v:6d} {v / n_chains:.3f} {k}')
random.seed(123)
for k in stops:
    if k in ex:
        print('==', k)
        for b, num, last, tail in random.sample(ex[k], min(4, len(ex[k]))):
            print('  ', b, num, '|', last, '||', tail)
