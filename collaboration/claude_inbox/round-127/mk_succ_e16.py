"""Generate the e16 successors (decision 127, the binder's tie rescue): file names only, in the code
below each docstring. Every listed token must occur in the code part at least once."""
import os
E = r'C:\Hadith-Authenticity\engine'
IN6 = [('six_books_fused_v65.json', 'six_books_fused_v66.json'),
       ('musnad_ahmad_scored_v8.json', 'musnad_ahmad_scored_v9.json'),
       ('item6_books_fused_v5.json', 'item6_books_fused_v6.json')]
E16 = [('fusion_v49e15', 'fusion_v49e16')]
G = ('the tie rescue of decision 127 (a candidate cut by the ten-best prune re-enters the DP when the graph\n'
     'links it to a kept candidate of a neighbouring mention and its name score equals the best kept one, so\n'
     'the prune cut it on the degree term alone: «عن أبي وائل، عن عبد الله» binds Ibn Masʿūd, no longer Ibn\n'
     'ʿUmar)')
JOBS = [
    ('musnad_fusion11.py', 'musnad_fusion12.py',
     'musnad_fusion12 (decision 127): musnad_fusion11 on fusion_v49e16, i.e. with ' + G + '.\n'
     'Same staging. Writes musnad_ahmad_scored_v9.json. musnad_fusion11 header:\n\n',
     E16 + [('musnad_ahmad_scored_v8.json', 'musnad_ahmad_scored_v9.json')]),
    ('item6_fusion5.py', 'item6_fusion6.py',
     'item6_fusion6 (decision 127): item6_fusion5 on fusion_v49e16, i.e. with ' + G + '.\n'
     'Same staging. Writes item6_books_fused_v6.json. item6_fusion5 header:\n\n',
     E16 + [('item6_books_fused_v5.json', 'item6_books_fused_v6.json')]),
    ('cluster_stem10.py', 'cluster_stem11.py',
     'cluster_stem11 (decision 127): cluster_stem10 on the e16 outputs (six_books_fused_v66,\n'
     'musnad_ahmad_scored_v9, item6_books_fused_v6), replaying fusion_v49e16 (' + G + ').\n'
     'Method unchanged. Outputs: eleven_books_clusters_stem11.json, item7_cluster_units_v6.jsonl.\n'
     'cluster_stem10 header:\n\n',
     E16 + IN6 + [('eleven_books_clusters_stem10.json', 'eleven_books_clusters_stem11.json'),
                  ('item7_cluster_units_v5.jsonl', 'item7_cluster_units_v6.jsonl')]),
    ('cluster_fuse18.py', 'cluster_fuse19.py',
     'cluster_fuse19 (decision 127): cluster_fuse18 on the e16 outputs and eleven_books_clusters_stem11.json,\n'
     'importing fusion_v49e16 (' + G + '). Output: eleven_books_clusters_fused_stem11.json.\n'
     'cluster_fuse18 header:\n\n',
     E16 + IN6 + [('eleven_books_clusters_fused_stem10.json', 'eleven_books_clusters_fused_stem11.json'),
                  ('eleven_books_clusters_stem10.json', 'eleven_books_clusters_stem11.json')]),
    ('itemD_build5.py', 'itemD_build6.py',
     'Item D v6 (decision 127): itemD_build5 on the e16 outputs, importing fusion_v49e16. Columns and gate\n'
     'unchanged. Outputs: tahdhib_core_columns_v6.jsonl, itemD_stats_v6.json. v5 header:\n\n',
     E16 + IN6 + [('tahdhib_core_columns_v5.jsonl', 'tahdhib_core_columns_v6.jsonl'),
                  ('itemD_stats_v5.json', 'itemD_stats_v6.json')]),
    ('itemG_mc5.py', 'itemG_mc6.py',
     'Item G v6 (decision 127): itemG_mc5 on the e16 outputs, importing fusion_v49e16. Method unchanged.\n'
     'Output: report_layer_intervals_v6.jsonl. v5 header:\n\n',
     E16 + IN6 + [('report_layer_intervals_v5.jsonl', 'report_layer_intervals_v6.jsonl')]),
    ('itemG_calibrate5.py', 'itemG_calibrate6.py',
     'Item G calibration v6 (decision 127): itemG_calibrate5 on report_layer_intervals_v6 /\n'
     'tahdhib_core_columns_v6. v5 header:\n\n',
     [('report_layer_intervals_v5.jsonl', 'report_layer_intervals_v6.jsonl'),
      ('tahdhib_core_columns_v5.jsonl', 'tahdhib_core_columns_v6.jsonl')]),
    ('a2_run3.py', 'a2_run4.py',
     'a2_run4 (decision 127): a2_run3 on the e16 outputs (six_books_fused_v66.json, musnad_ahmad_scored_v9.json,\n'
     'item6_books_fused_v6.json) through fusion_v49e16 and musnad_fusion12 (' + G + '). Classifier unchanged\n'
     '(a2_classify3). Env A2_CLASSIFIER, A2_OUT, A2_STATS (defaults a2_classify3.py, a2_labels_v4.jsonl,\n'
     'a2_stats_v4.json). Writes a2_labels_v4.jsonl and a2_stats_v4.json. a2_run3 header:\n\n',
     E16 + IN6 + [('musnad_fusion11', 'musnad_fusion12'), ('a2_labels_v3.jsonl', 'a2_labels_v4.jsonl'),
                  ('a2_stats_v3.json', 'a2_stats_v4.json')]),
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
