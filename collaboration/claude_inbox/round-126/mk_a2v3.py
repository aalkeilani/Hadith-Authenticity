"""mk_a2v3 (decision 126): build engine/a2_classify3.py and engine/a2_run3.py from the v2 scripts.
Every replacement must match exactly once."""
import sys
E = r'C:\Hadith-Authenticity\engine'


def patch(src, dst, reps):
    s = open(src, encoding='utf-8').read()
    for old, new in reps:
        n = s.count(old)
        if n != 1:
            sys.exit(f'{dst}: expected 1 match, got {n}: {old[:70]!r}')
        s = s.replace(old, new)
    open(dst, 'w', encoding='utf-8', newline='\n').write(s)
    print('wrote', dst)


C_HDR_OLD = '"""'
classify = open(E + r'\a2_classify2.py', encoding='utf-8').read()
assert classify.startswith('"""')
patch(E + r'\a2_classify2.py', E + r'\a2_classify3.py', [
    ('        if huk == \'على عهد النبي\' and status != \'companion\' and not companion_before_prophet(zone) \\\n'
     '                and not quoted_speaker(zone.split()):   # v2 patch21b\n'
     '            huk = None                   # v2 patch21: a Successor\'s «في زمان رسول الله» is his own account\n',
     '        if huk in (\'على عهد النبي\', \'من السنة\', \'أمرنا/نهينا\') and status != \'companion\' \\\n'
     '                and not companion_before_prophet(zone) and not quoted_speaker(zone.split()):   # v2 patch21b, v3\n'
     '            huk = None                   # v2 patch21: a Successor\'s «في زمان رسول الله» is his own account;\n'
     '                                         # v3: so is his own «مضت السنة» / «أمرنا» (review 124 finding 6)\n'),
])
# header paragraph for v3 (prepended inside the docstring)
s = open(E + r'\a2_classify3.py', encoding='utf-8').read()
s = s.replace('"""', '"""a2_classify3 (decision 126; review 124 finding 6): a2_classify2 with one change. The guard of\n'
              'patch 21 / 21b on «على عهد النبي» now also covers the ḥukman formulas «من السنة» and «أمرنا / نهينا».\n'
              'When the terminal is not a Companion, the formula counts as a Companion\'s ḥukman only if a Companion is\n'
              'named in the attribution zone (companion_before_prophet) or quoted as its speaker (quoted_speaker).\n'
              'Otherwise it is the Successor\'s own word (Ibn Shihāb: «مضت السنة …»; Makḥūl: «السنة سنتان …»), and the\n'
              'unit is labelled as his. No new constant. a2_classify2 header follows.\n\n', 1)
open(E + r'\a2_classify3.py', 'w', encoding='utf-8', newline='\n').write(s)

patch(E + r'\a2_run2.py', E + r'\a2_run3.py', [
    ('"""a2_run2 (ruling 123):',
     '"""a2_run3 (decision 126): a2_run2 with a2_classify3, reading the e15 outputs\n'
     '(six_books_fused_v65.json, musnad_ahmad_scored_v8.json, item6_books_fused_v5.json; their own names, review\n'
     '124b nit 1) through fusion_v49e15 and musnad_fusion11 (decision 126: the kunya gender rule changes bindings,\n'
     'so terminals and labels move with it). Writes\n'
     'a2_labels_v3.jsonl and a2_stats_v3.json. a2_run2 header:\n\n'
     'a2_run2 (ruling 123):'),
    ("fus = _load('fus', 'fusion_v49e13.py')", "fus = _load('fus', 'fusion_v49e15.py')"),
    ("mf8 = _load('mf8', 'musnad_fusion9.py')", "mf8 = _load('mf8', 'musnad_fusion11.py')"),
    ("a2 = _load('a2', 'a2_classify2.py')", "a2 = _load('a2', os.environ.get('A2_CLASSIFIER', 'a2_classify3.py'))"),
    ('import json, sys, importlib.util\n', 'import json, sys, os, importlib.util\n'),
    ("open('six_books_fused_v63.json'", "open('six_books_fused_v65.json'"),
    ("open('musnad_ahmad_scored_v6.json'", "open('musnad_ahmad_scored_v8.json'"),
    ("open('item6_books_fused_v3.json'", "open('item6_books_fused_v5.json'"),
    ("open('a2_labels_v2.jsonl', 'w'", "open(os.environ.get('A2_OUT', 'a2_labels_v3.jsonl'), 'w'"),
    ("open('a2_stats_v2.json', 'w'", "open(os.environ.get('A2_STATS', 'a2_stats_v3.json'), 'w'"),
])
