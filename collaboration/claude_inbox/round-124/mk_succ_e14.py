"""Generate the e14 successors (decision 124 Q6, the sink rule): file names only, in the code below each
docstring. Every listed token must occur in the code part at least once. a2_run needs no successor:
e14 changes no binding and no None-ness of a fused score, so the A2 labels cannot change (checked
on the outputs)."""
import os
E = r'C:\Hadith-Authenticity\engine'
IN6 = [('six_books_fused_v63.json', 'six_books_fused_v64.json'),
       ('musnad_ahmad_scored_v6.json', 'musnad_ahmad_scored_v7.json'),
       ('item6_books_fused_v3.json', 'item6_books_fused_v4.json')]
E14 = [('fusion_v49e13.py', 'fusion_v49e14.py')]
Q6 = ('the sink rule of decision 124 Q6 (every used chain\'s collector-side end is a sink; through e13 a\n'
      'chain extended by one front link took the sink away from the shorter chain)')
JOBS = [
    ('musnad_fusion9.py', 'musnad_fusion10.py',
     'musnad_fusion10 (decision 124 Q6): musnad_fusion9 on fusion_v49e14, i.e. with ' + Q6 + '.\n'
     'Same staging. Writes musnad_ahmad_scored_v7.json. musnad_fusion9 header:\n\n',
     [('fusion_v49e13', 'fusion_v49e14'), ('musnad_ahmad_scored_v6.json', 'musnad_ahmad_scored_v7.json')]),
    ('item6_fusion3.py', 'item6_fusion4.py',
     'item6_fusion4 (decision 124 Q6): item6_fusion3 on fusion_v49e14, i.e. with ' + Q6 + '.\n'
     'Same staging. Writes item6_books_fused_v4.json. item6_fusion3 header:\n\n',
     [('fusion_v49e13', 'fusion_v49e14'), ('item6_books_fused_v3.json', 'item6_books_fused_v4.json')]),
    ('cluster_stem8.py', 'cluster_stem9.py',
     'cluster_stem9 (decision 124 Q6): cluster_stem8 on the e14 outputs (six_books_fused_v64,\n'
     'musnad_ahmad_scored_v7, item6_books_fused_v4), replaying fusion_v49e14. Method unchanged; e14 changes\n'
     'scores only, so the clusters should equal stem8\'s. Outputs: eleven_books_clusters_stem9.json,\n'
     'item7_cluster_units_v4.jsonl. cluster_stem8 header:\n\n',
     E14 + IN6 + [('eleven_books_clusters_stem8.json', 'eleven_books_clusters_stem9.json'),
                  ('item7_cluster_units_v3.jsonl', 'item7_cluster_units_v4.jsonl')]),
    ('cluster_fuse16.py', 'cluster_fuse17.py',
     'cluster_fuse17 (decision 124 Q6): cluster_fuse16 on the e14 outputs and eleven_books_clusters_stem9.json,\n'
     'importing fusion_v49e14 (' + Q6 + '). Output: eleven_books_clusters_fused_stem9.json.\n'
     'cluster_fuse16 header:\n\n',
     E14 + IN6 + [('eleven_books_clusters_stem8.json', 'eleven_books_clusters_stem9.json'),
                  ('eleven_books_clusters_fused_stem8.json', 'eleven_books_clusters_fused_stem9.json')]),
    ('itemD_build3.py', 'itemD_build4.py',
     'Item D v4 (decision 124 Q6): itemD_build3 on the e14 outputs, importing fusion_v49e14. Columns and gate\n'
     'unchanged. Outputs: tahdhib_core_columns_v4.jsonl, itemD_stats_v4.json. v3 header:\n\n',
     E14 + IN6 + [('tahdhib_core_columns_v3.jsonl', 'tahdhib_core_columns_v4.jsonl'),
                  ('itemD_stats_v3.json', 'itemD_stats_v4.json')]),
    ('itemG_mc3.py', 'itemG_mc4.py',
     'Item G v4 (decision 124 Q6): itemG_mc3 on the e14 outputs, importing fusion_v49e14. Method unchanged.\n'
     'Output: report_layer_intervals_v4.jsonl. v3 header:\n\n',
     E14 + IN6 + [('report_layer_intervals_v3.jsonl', 'report_layer_intervals_v4.jsonl')]),
    ('itemG_calibrate3.py', 'itemG_calibrate4.py',
     'Item G calibration v4 (decision 124 Q6): itemG_calibrate3 on report_layer_intervals_v4 /\n'
     'tahdhib_core_columns_v4. v3 header:\n\n',
     [('report_layer_intervals_v3.jsonl', 'report_layer_intervals_v4.jsonl'),
      ('tahdhib_core_columns_v3.jsonl', 'tahdhib_core_columns_v4.jsonl')]),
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
