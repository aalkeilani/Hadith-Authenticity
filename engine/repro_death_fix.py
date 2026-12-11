#!/usr/bin/env python3
"""Reproductions for death_fix.py (parse_ar_num), the fourth parser.
Usage: python3 repro_death_fix.py <project_dir>   (needs death_fix.py there; writes nothing)
"""
import importlib.util as ilu, os, sys
sp = ilu.spec_from_file_location('df', os.path.join(os.path.abspath(sys.argv[1]), 'death_fix.py'))
df = ilu.module_from_spec(sp); sp.loader.exec_module(df)
cases = [
    ('D1 double space breaks the teen key (row 6592)', 'توفي سنة تسع  عشرة ومئة  ', 119),
    ('D1 same phrase, single space (control)', 'توفي سنة تسع عشرة ومئة', 119),
    ('D2 و before the teen (row 6508)', 'مات سنة أربع وعشرة ومئة  ', 114),
    ('D3 unit ومئة + age clause (stage-1 gives 680)', 'مات سنة ست ومئة وهو ابن ثمانين', 106),
    ('D3 unit ومئة + age clause (stage-1 gives 407)', 'مات سنة أربع ومئة وله سبع وسبعون سنة', 104),
    ('D4 key chosen by dict order, not text order', 'مات لإحدى عشرة ليلة خلت سنة ثلاث عشرة ومئة', 113),
    ('D4 two alternatives collapse to one', 'مات سنة ست عشرة أو سبع عشرة ومئة', '116 or 117 (interval)'),
    ('D5 fused مائة hundreds', 'مات سنة إحدى وعشرين وثلاثمائة', 321),
    ('D5 split hundreds', 'مات سنة ثلاث مئة', 300),
    ('D6 genitive twelve (اثنتي) missing', 'مات سنة اثنتي عشرة ومئة', 112),
]
rep = 0
for label, s, exp in cases:
    got = df.parse_ar_num(s[:50])
    ok = got == exp
    rep += not ok
    print(f"{'ok        ' if ok else 'REPRODUCED'} {label:48} actual={got!s:5} expected={exp}")
print(f'\n{rep} reproduced (the control row should print ok; D4 second row is an interval loss, judged by eye)')
