#!/usr/bin/env python3
"""Reproductions for death_sanitize.py (harvest, merge, Taqrib precedence).

Usage:  python3 repro_sanitize.py <project_dir>
Runs YOUR death_sanitize.py unmodified, in a temporary directory, on six
synthetic rows. extract13 is your real module, except load_book_hybrid,
which is replaced so each synthetic row's member chunk carries a chosen text.
Nothing is written to <project_dir>. The script stops with an IndexError at
its probe section (row 200 onward) because there are only six rows; the
output file is complete by then.
"""
import json, os, runpy, shutil, sys, tempfile, io, contextlib

proj = os.path.abspath(sys.argv[1])
tmp = tempfile.mkdtemp(prefix='repro_san_')
shutil.copy(os.path.join(proj, 'death_sanitize.py'), tmp)
with open(os.path.join(tmp, 'extract13.py'), 'w', encoding='utf-8') as f:
    f.write(
        "import importlib.util as _u, json as _j\n"
        f"_s=_u.spec_from_file_location('_real13', {os.path.join(proj, 'extract13.py')!r})\n"
        "_r=_u.module_from_spec(_s); _s.loader.exec_module(_r)\n"
        "death_candidates=_r.death_candidates; parse_year=_r.parse_year; norm=_r.norm\n"
        "def load_book_hybrid(p, t):\n"
        "    c=[tuple(x) for x in _j.load(open('chunks.json', encoding='utf-8'))]\n"
        "    return c + [('', '', '', '', False)] * (10456 - len(c))\n")

# label, row header, member chunk title, chunk text, old candidates, taqrib, expected med_death
Z = 'روى عنه: فلان. '
cases = [
    ('S2 zone parse error evicts correct old', 'إبراهيم بن سعد بن إبراهيم', 'إبراهيم بن سعد بن إبراهيم',
     Z + 'قال ابن سعد: مات سنة ثلاث وخمسين ومئة وهو ابن أربع وسبعين سنة.',
     [{'value': 153, 'snippet': 'old'}], {'tabaqa': 6, 'death': None}, 153),
    ('S3 x1000 "repair" is old-candidate pass-through', 'زيد بن عمرو بن خالد', 'زيد بن عمرو بن خالد',
     Z + 'مات سنة خمس عشرة ومئة.', [{'value': 109, 'snippet': 'old, deliberately wrong'}],
     {'tabaqa': 4, 'death': None}, 115),
    ('S1 Taqrib parse error overrides correct Tahdhib', 'هقل بن زياد السكسكي', 'هقل بن زياد السكسكي',
     Z + 'مات سنة تسع وسبعين ومئة.', [], {'tabaqa': 9, 'death': 279}, 179),
    ('S4 compound father truncated (عبد الله vs عبد الرحمن)', 'محمد بن عبد الله بن عمرو', 'محمد بن عبد الرحمن بن عمرو',
     Z + 'مات سنة ثلاثين ومئتين.', [], {'tabaqa': None, 'death': None}, None),
    ('S4 guard off when header has no nasab', 'سفيان الثوري الكوفي', 'شعبة بن الحجاج بن الورد',
     Z + 'مات سنة ستين ومئة.', [], {'tabaqa': None, 'death': None}, None),
    ('control: legit alternatives confirmed by Taqrib', 'داود بن نصير الطائي', 'داود بن نصير الطائي',
     Z + 'قال أبو نعيم: مات سنة ستين ومئة. وقال غيره: مات سنة خمس وستين ومئة.', [],
     {'tabaqa': 8, 'death': 165}, 162.5),
]
chunks, rows, relink = [], [], {}
for i, (lab, h, t, txt, old, tq, exp) in enumerate(cases):
    chunks.append(('', t, txt, '', False))
    rows.append({'header': h, 'member_rows': [i], 'death_candidates': old})
    relink[str(i)] = {'taqrib': tq}
os.chdir(tmp)
json.dump(chunks, open('chunks.json', 'w', encoding='utf-8'), ensure_ascii=False)
with open('tahdhib_merged_v49e4_clean.jsonl', 'w', encoding='utf-8') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump(relink, open('taqrib_relink_map.json', 'w', encoding='utf-8'), ensure_ascii=False)
open('tahdhib_stage1_v13_raw.jsonl', 'w').write('{}\n' * 10456)
sys.path.insert(0, tmp)
buf = io.StringIO()
try:
    with contextlib.redirect_stdout(buf):
        runpy.run_path('death_sanitize.py')
except IndexError:
    pass
out = [json.loads(l) for l in open('tahdhib_merged_v49e4s.jsonl', encoding='utf-8')]
rep = 0
for (lab, *_, exp), r in zip(cases, out):
    ok = r['med_death'] == exp
    rep += not ok
    print(f"{'ok        ' if ok else 'REPRODUCED'} {lab:50} med={r['med_death']!s:6} expected={exp!s:6} "
          f"kept={[c['value'] for c in r['death_candidates']]} "
          f"rejected={[(c['value'], c['reason']) for c in r['death_rejected']]}")
os.chdir('/')
shutil.rmtree(tmp)
print(f'\n{rep} reproduced (the control row should print ok)')
