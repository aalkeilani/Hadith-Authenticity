#!/usr/bin/env python3
"""Part (a) reproductions: date parsers in extract13.py and the Taqrib path.

Usage:  python3 repro_part_a.py <project_dir>
<project_dir> must contain extract13.py, extract9.py, taqrib_join5.py and
taqrib_deaths_fix.py. Nothing is written to <project_dir>: the Taqrib cases
run in a temporary directory on a synthetic taqrib_pages.jsonl.

Each line prints the finding id, the input, ACTUAL and EXPECTED.
A line marked REPRODUCED means the defect is present in the code you ran.
"""
import importlib.util as ilu, json, os, shutil, subprocess, sys, tempfile

proj = os.path.abspath(sys.argv[1])

def load(name, path):
    spec = ilu.spec_from_file_location(name, path)
    m = ilu.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

e13 = load('extract13_repro', os.path.join(proj, 'extract13.py'))
n_rep = n_ok = 0

def check(fid, label, actual, expected):
    global n_rep, n_ok
    if isinstance(expected, tuple) and len(expected) == 2 and callable(expected[1]):
        exp, ok = expected[0], expected[1](actual)
    else:
        exp, ok = expected, actual == expected
    tag = 'ok        ' if ok else 'REPRODUCED'
    n_ok += ok
    n_rep += (not ok)
    print(f'{tag} {fid:4} {label:52} actual={actual!r}  expected={exp!r}')

py = e13.parse_year
print('== extract13.parse_year (line 612) ==')
check('A1', 'سنة أربع عشرة ومئة', py('سنة أربع عشرة ومئة'), 114)
check('A1', 'سنة إحدى عشرة ومائة', py('سنة إحدى عشرة ومائة'), 111)
check('A2', 'سنة ست ومئة', py('سنة ست ومئة'), 106)
check('A2', 'سنة عشر ومئة', py('سنة عشر ومئة'), 110)
check('A2', 'سنة ست ومئة وله ثمانون (unit x100 + age)', py('سنة ست ومئة وله ثمانون'), 106)
check('A3', 'سنة ثلاث وخمسين ومئة وهو ابن أربع وسبعين', py('سنة ثلاث وخمسين ومئة وهو ابن أربع وسبعين'), 153)
check('A3', 'سنة ثلاث أو أربع وثمانين ومئة', py('سنة ثلاث أو أربع وثمانين ومئة'), ('183 or 184', lambda v: v in (183, 184, [183, 184])))
check('A3', 'ستين وقيل خمس وستين', py('ستين وقيل خمس وستين'), ('60 or 65', lambda v: v in (60, 65, [60, 65])))
check('A3', 'ستين ومئتين يوم الثلاثاء لأربع بقين', py('ستين ومئتين يوم الثلاثاء لأربع بقين'), 260)
check('A3', 'ثمان وستين ... موضع واحد', py('ثمان وستين ليس له عند مسلم سوى موضع واحد'), 68)
check('A4', 'سنة ثنتين وأربعين ومئة', py('سنة ثنتين وأربعين ومئة'), 142)
check('A4', 'سنة اثنتي عشرة ومئتين', py('سنة اثنتي عشرة ومئتين'), 212)
check('A4', 'سنة ثماني عشرة ومئتين', py('سنة ثماني عشرة ومئتين'), 218)
check('A4', 'سنة ثلاث عشره ومئتين (ه for ة)', py('سنة ثلاث عشره ومئتين'), 213)
check('A4', 'سنة إحدى وعشرين وثلاثمئة (fused مئة)', py('سنة إحدى وعشرين وثلاثمئة'), 321)
check('A5', 'سنة تسعين', py('سنة تسعين'), 90)
check('A5', 'سنة مئة', py('سنة مئة'), 100)
check('A5', 'سنة ثلاثمائة', py('سنة ثلاثمائة'), 300)
check('A5', 'بضع وعشرين', py('بضع وعشرين'), ('an interval in 23..29', lambda v: v is not None))
check('A6', 'digits first: ست عشرة ومائتين ع ١٠٧٠- حبان', py('ست عشرة ومائتين ع ١٠٧٠- حبان'), 216)
check('A6', 'digits: ١٠٠٤ (4-digit run)', py('١٠٠٤'), 1004)
check('A7', '40/44-char cut: ...سنة أربع وست', py('خمس وأربعين قاله الفلاس والصواب سنة أربع وست'), ('not 55 (45 or 64)', lambda v: v != 55))

print('\n== extract13.death_candidates / extract_dates (lines 645-708) ==')
dc = e13.death_candidates
def vals(t):
    return [c['value'] for c in dc(t)]
check('B1', 'خلافة هشام بن عبد الملك', vals('مات في خلافة هشام بن عبد الملك'), [[105, 125]])
check('B1', 'خلافة سليمان بن عبد الملك', vals('توفي في خلافة سليمان بن عبد الملك'), [[96, 99]])
check('B1', 'خلافة يزيد بن معاوية', vals('مات في خلافة يزيد بن معاوية'), [[60, 64]])
check('B1', 'خلافة معاوية سنة خمس وأربعين (explicit year)', vals('مات في خلافة معاوية سنة خمس وأربعين'), [45])
check('B2', 'Companion: مات بعد الأربعين', vals('مات بعد الأربعين'), ('41..49 for a Companion', lambda v: v != [[141, 149]]))
check('B3', 'kinship between verb and year: مات أبوه سنة...', vals('مات أبوه سنة ثلاث وعشرين ومئة'), [])
check('B4', 'verb inside word: بعد مقتل عثمان سنة...', vals('وكان ذلك بعد مقتل عثمان سنة خمس وثلاثين'), [])
check('B5', 'سنة تسعين في خلافة الوليد (consumed)', vals('توفي بالمدينة سنة تسعين في خلافة الوليد بن عبد الملك'), ('one candidate, 90', lambda v: len(v) >= 1))
b = e13.extract_dates('قال يحيى: ولدت سنة عشرين ومئة في أولها، وولد معاذ بن معاذ سنة تسع عشرة في آخرها')[1]
check('B6', 'birth: subject ولدت 120, other person وولد 119', b, 120)

print('\n== Taqrib path: taqrib_join5.parse_taqrib + taqrib_deaths_fix.py ==')
H = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
def hdr(n):
    return str(n).translate(H) + '-'
entries = [
    (1069, 'حبان ابن هلال أبو حبيب البصري ثقة ثبت من التاسعة مات سنة ست عشرة ومائتين ع ' + hdr(1070) + ' حبان ابن واسع صدوق من الخامسة م د ت ق'),
    (7314, 'هقل ابن زياد السكسكي الدمشقي ثقة من التاسعة مات سنة تسع وسبعين [ومائة] أو بعدها م ٤'),
    (2278, 'سعيد ابن جبير الأسدي ثقة ثبت فقيه من الثالثة قتل بين يدي الحجاج [دون المائة] سنة خمس وتسعين ولم يكمل الخمسين ع'),
    (1816, 'داود ابن نصير الطائي ثقة فقيه زاهد من الثامنة مات سنة ستين وقيل خمس وستين س'),
    (5032, 'عمرو ابن زرارة النيسابوري ثقة ثبت من العاشرة مات سنة ثمان وثلاثين وكان مولده سنة ستين خ م س'),
    (1576, 'حنش ابن عبد الله الصنعاني ثقة من الثالثة مات سنة مائة م ٤'),
    (468, 'إسماعيل ابن عبيد ابن أبي كريمة الحراني ثقة يغرب من الحادية عشرة مات سنة أربعين س ق'),
    (6279, 'محمد ابن مرداس الرازي القطان صدوق من العاشره مات سنة خمس وأربعين تمييز'),
]
expect = {'1069': 216, '1070': 'present', '7314': 179, '2278': 95, '1816': (160, 165),
          '5032': 238, '1576': 100, '468': 240, '6279': 245}
body = '\n'.join(hdr(n) + ' ' + t for n, t in entries)
tmp = tempfile.mkdtemp(prefix='repro_a_')
for f in ('taqrib_join5.py', 'taqrib_deaths_fix.py', 'extract9.py', 'extract13.py'):
    shutil.copy(os.path.join(proj, f), tmp)
with open(os.path.join(tmp, 'taqrib_pages.jsonl'), 'w', encoding='utf-8') as fh:
    fh.write(json.dumps({'page_id': 1, 'sequence_num': 1, 'body': body}, ensure_ascii=False) + '\n')
r = subprocess.run([sys.executable, 'taqrib_deaths_fix.py'], cwd=tmp, capture_output=True, text=True)
if r.returncode:
    sys.exit('taqrib_deaths_fix.py failed:\n' + r.stderr)
out = json.load(open(os.path.join(tmp, 'taqrib_fixed.json'), encoding='utf-8'))
for k, e in expect.items():
    got = out.get(k)
    if e == 'present':
        check('C1', f'entry {k} (header on same line as 1069)', 'present' if got else 'MISSING', 'present')
        continue
    d = got['death'] if got else 'MISSING'
    if isinstance(e, tuple):
        check('C*', f'entry {k}', d, (f'{e[0]} or {e[1]}', lambda v, e=e: isinstance(v, int) and e[0] <= v <= e[1]))
    else:
        check('C*', f'entry {k}', d, e)
small = os.path.join(tmp, 'p2.jsonl')
with open(small, 'w', encoding='utf-8') as fh:
    fh.write(json.dumps({'page_id': 2, 'sequence_num': 1, 'body': hdr(60) + ' أحمد ابن مثال ثقة من العاشرة مات سنة خمسين خ\n' + hdr(100) + ' أحمد ابن آخر ثقة من العاشرة خ'}, ensure_ascii=False) + '\n')
sys.path.insert(0, tmp)
tj5 = load('tj5_repro', os.path.join(tmp, 'taqrib_join5.py'))
nos = [t['no'] for t in tj5.parse_taqrib(small)]
check('C2', 'two-digit header ٦٠- parsed as an entry', '60' in nos, True)
shutil.rmtree(tmp)
print(f'\n{n_rep} reproduced, {n_ok} ok')
