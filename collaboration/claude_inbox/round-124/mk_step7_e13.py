"""Generate the e13 successors of the step-7 scripts: file names only, in the code below each docstring.
Every listed token must occur in the code part at least once."""
import os
E = r'C:\Hadith-Authenticity\engine'
IN6 = [('six_books_fused_v62.json', 'six_books_fused_v63.json'),
       ('musnad_ahmad_scored_v5.json', 'musnad_ahmad_scored_v6.json'),
       ('item6_books_fused_v2.json', 'item6_books_fused_v3.json')]
E13 = [('fusion_v49e12.py', 'fusion_v49e13.py')]
JOBS = [
    ('cluster_stem7.py', 'cluster_stem8.py',
     'cluster_stem8 (ruling 123): cluster_stem7 on the e13 outputs (six_books_fused_v63,\n'
     'musnad_ahmad_scored_v6, item6_books_fused_v3), replaying fusion_v49e13\'s load_units + extract_all_chains\n'
     'for the alignment. Method unchanged. Outputs: eleven_books_clusters_stem8.json,\n'
     'item7_cluster_units_v3.jsonl. cluster_stem7 header:\n\n',
     E13 + IN6 + [('eleven_books_clusters_stem7.json', 'eleven_books_clusters_stem8.json'),
                  ('item7_cluster_units_v2.jsonl', 'item7_cluster_units_v3.jsonl')]),
    ('cluster_fuse15.py', 'cluster_fuse16.py',
     'cluster_fuse16 (ruling 123): cluster_fuse15 on the e13 outputs and eleven_books_clusters_stem8.json,\n'
     'importing fusion_v49e13. Method unchanged. Output: eleven_books_clusters_fused_stem8.json. cluster_fuse15\n'
     'header:\n\n',
     E13 + IN6 + [('eleven_books_clusters_stem7.json', 'eleven_books_clusters_stem8.json'),
                  ('eleven_books_clusters_fused_stem7.json', 'eleven_books_clusters_fused_stem8.json')]),
    ('itemD_build2.py', 'itemD_build3.py',
     'Item D v3 (ruling 123): itemD_build2 on the e13 outputs, importing fusion_v49e13. Columns and gate\n'
     'unchanged. Outputs: tahdhib_core_columns_v3.jsonl, itemD_stats_v3.json. v2 header:\n\n',
     E13 + IN6 + [('tahdhib_core_columns_v2.jsonl', 'tahdhib_core_columns_v3.jsonl'),
                  ('itemD_stats_v2.json', 'itemD_stats_v3.json')]),
    ('itemG_mc2.py', 'itemG_mc3.py',
     'Item G v3 (ruling 123): itemG_mc2 on the e13 outputs, importing fusion_v49e13. Method unchanged.\n'
     'Output: report_layer_intervals_v3.jsonl. v2 header:\n\n',
     E13 + IN6 + [('report_layer_intervals_v2.jsonl', 'report_layer_intervals_v3.jsonl')]),
    ('itemG_calibrate2.py', 'itemG_calibrate3.py',
     'Item G calibration v3 (ruling 123): itemG_calibrate2 on report_layer_intervals_v3 /\n'
     'tahdhib_core_columns_v3. v2 header:\n\n',
     [('report_layer_intervals_v2.jsonl', 'report_layer_intervals_v3.jsonl'),
      ('tahdhib_core_columns_v2.jsonl', 'tahdhib_core_columns_v3.jsonl')]),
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
