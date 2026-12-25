"""Generate the e15 successors (decision 126, the binder's Companion-identity rules): file names only, in
the code below each docstring. Every listed token must occur in the code part at least once."""
import os
E = r'C:\Hadith-Authenticity\engine'
IN6 = [('six_books_fused_v64.json', 'six_books_fused_v65.json'),
       ('musnad_ahmad_scored_v7.json', 'musnad_ahmad_scored_v8.json'),
       ('item6_books_fused_v4.json', 'item6_books_fused_v5.json')]
E15 = [('fusion_v49e14.py', 'fusion_v49e15.py')]
G = ('the Companion-identity rules of decision 126: kunya gender («أم سلمة» no longer binds Abū Salama),\n'
     'own kunya, list-fragment and kunya-pointer rows read for the man they name («أبي سعيد الخدري» no\n'
     'longer binds the fragment 7286), a kunya matches only a kunya («أبي صالح» binds Dhakwān, not\n'
     'Abū Ṣāliḥ al-Ashʿarī or Ṣāliḥ b. Abī Ṣāliḥ), and, after review 126, «فصل» headings and bare\n'
     'relational words («عن عمه») never bind)')
JOBS = [
    ('musnad_fusion10.py', 'musnad_fusion11.py',
     'musnad_fusion11 (decision 126): musnad_fusion10 on fusion_v49e15, i.e. with ' + G + '.\n'
     'Same staging. Writes musnad_ahmad_scored_v8.json. musnad_fusion10 header:\n\n',
     [('fusion_v49e14', 'fusion_v49e15'), ('musnad_ahmad_scored_v7.json', 'musnad_ahmad_scored_v8.json')]),
    ('item6_fusion4.py', 'item6_fusion5.py',
     'item6_fusion5 (decision 126): item6_fusion4 on fusion_v49e15, i.e. with ' + G + '.\n'
     'Same staging. Writes item6_books_fused_v5.json. item6_fusion4 header:\n\n',
     [('fusion_v49e14', 'fusion_v49e15'), ('item6_books_fused_v4.json', 'item6_books_fused_v5.json')]),
    ('cluster_stem9.py', 'cluster_stem10.py',
     'cluster_stem10 (decision 126): cluster_stem9 on the e15 outputs (six_books_fused_v65,\n'
     'musnad_ahmad_scored_v8, item6_books_fused_v5), replaying fusion_v49e15 (' + G + ').\n'
     'Method unchanged. Outputs: eleven_books_clusters_stem10.json, item7_cluster_units_v5.jsonl.\n'
     'cluster_stem9 header:\n\n',
     E15 + IN6 + [('eleven_books_clusters_stem9.json', 'eleven_books_clusters_stem10.json'),
                  ('item7_cluster_units_v4.jsonl', 'item7_cluster_units_v5.jsonl')]),
    ('cluster_fuse17.py', 'cluster_fuse18.py',
     'cluster_fuse18 (decision 126): cluster_fuse17 on the e15 outputs and eleven_books_clusters_stem10.json,\n'
     'importing fusion_v49e15 (' + G + '). Output: eleven_books_clusters_fused_stem10.json.\n'
     'cluster_fuse17 header:\n\n',
     E15 + IN6 + [('eleven_books_clusters_stem9.json', 'eleven_books_clusters_stem10.json'),
                  ('eleven_books_clusters_fused_stem9.json', 'eleven_books_clusters_fused_stem10.json')]),
    ('itemD_build4.py', 'itemD_build5.py',
     'Item D v5 (decision 126): itemD_build4 on the e15 outputs, importing fusion_v49e15. Columns and gate\n'
     'unchanged. Outputs: tahdhib_core_columns_v5.jsonl, itemD_stats_v5.json. v4 header:\n\n',
     E15 + IN6 + [('tahdhib_core_columns_v4.jsonl', 'tahdhib_core_columns_v5.jsonl'),
                  ('itemD_stats_v4.json', 'itemD_stats_v5.json')]),
    ('itemG_mc4.py', 'itemG_mc5.py',
     'Item G v5 (decision 126): itemG_mc4 on the e15 outputs, importing fusion_v49e15. Method unchanged.\n'
     'Output: report_layer_intervals_v5.jsonl. v4 header:\n\n',
     E15 + IN6 + [('report_layer_intervals_v4.jsonl', 'report_layer_intervals_v5.jsonl')]),
    ('itemG_calibrate4.py', 'itemG_calibrate5.py',
     'Item G calibration v5 (decision 126): itemG_calibrate4 on report_layer_intervals_v5 /\n'
     'tahdhib_core_columns_v5. v4 header:\n\n',
     [('report_layer_intervals_v4.jsonl', 'report_layer_intervals_v5.jsonl'),
      ('tahdhib_core_columns_v4.jsonl', 'tahdhib_core_columns_v5.jsonl')]),
]
for src, dst, head, reps in JOBS:
    s = open(os.path.join(E, src), encoding='utf-8').read()
    assert s.startswith('"""'), src
    end = s.index('"""', 3) + 3
    doc, code = s[:end], s[end:]
    for a, b in reps:
        n = code.count(a)
        assert n >= 1, (src, a)
        code = code.replace(a, b)
    out = '"""' + head + doc[3:] + code
    open(os.path.join(E, dst), 'w', encoding='utf-8', newline='\n').write(out)
    print('written', dst, [(a, code.count(b)) for a, b in reps])
