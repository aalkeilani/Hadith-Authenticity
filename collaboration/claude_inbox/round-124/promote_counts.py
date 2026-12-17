"""promote_counts: before/after counts for the rescore promotion (decision 124 Q4, review 124
finding 4). Reads the canonical file and its replacement for each pair and prints one table row
each: rows, and for score files the scored units and p50 per corpus. Read-only.

usage: python promote_counts.py <repo root> <staged dir> e13|e14
The staged dir is data/artifacts/rescore_e13 (MANIFEST.md lists the pairs)."""
import json, sys, os, statistics as st

repo, staged, which = sys.argv[1], sys.argv[2], sys.argv[3]
CAN = os.path.join(repo, 'data', 'canonical')
UNITS = os.path.join(repo, 'data', 'units')
OUT = {'e13': {'six': 'six_books_fused_v63.json', 'mus': 'musnad_ahmad_scored_v6.json',
               'i6': 'item6_books_fused_v3.json', 'cl': 'eleven_books_clusters_stem8.json',
               'clf': 'eleven_books_clusters_fused_stem8.json', 'cu': 'item7_cluster_units_v3.jsonl',
               'core': 'tahdhib_core_columns_v3.jsonl', 'ivl': 'report_layer_intervals_v3.jsonl'},
       'e14': {'six': 'six_books_fused_v64.json', 'mus': 'musnad_ahmad_scored_v7.json',
               'i6': 'item6_books_fused_v4.json', 'cl': 'eleven_books_clusters_stem9.json',
               'clf': 'eleven_books_clusters_fused_stem9.json', 'cu': 'item7_cluster_units_v4.jsonl',
               'core': 'tahdhib_core_columns_v4.jsonl', 'ivl': 'report_layer_intervals_v4.jsonl'}}[which]
PAIRS = [
    ('tahdhib_merged_v49ks.jsonl', 'tahdhib_merged_v49ksc.jsonl'),
    ('graph_v49g2.jsonl', 'graph_v49g4.jsonl'),
    ('graph_v49g2_edges.jsonl', 'graph_v49g4_edges.jsonl'),
    ('fit_pass1_ent19_posteriors.json', 'fit_pass1_ent21_posteriors.json'),
    ('pass2_delta_pair_rank5b.jsonl', 'pass2_delta_pair_rank9.jsonl'),
    ('layer3_edges_ent20h.jsonl', 'layer3_edges_ent22.jsonl'),
    ('six_books_fused_v61.json', OUT['six']),
    ('musnad_ahmad_scored_v4.json', OUT['mus']),
    ('item6_books_fused.json', OUT['i6']),
    ('eleven_books_clusters_stem6.json', OUT['cl']),
    ('eleven_books_clusters_fused_stem6.json', OUT['clf']),
    ('tahdhib_core_columns.jsonl', OUT['core']),
    ('report_layer_intervals.jsonl', OUT['ivl']),
    (None, OUT['cu']),
    (None, 'a2_labels_v2.jsonl'),
    ('pass2_bt_rank5.json', None),
]


def nlines(p):
    with open(p, encoding='utf-8') as f:
        return sum(1 for l in f if l.strip())


def describe(p):
    if p.endswith('.jsonl'):
        return f'{nlines(p):,} rows'
    d = json.load(open(p, encoding='utf-8'))
    if isinstance(d, dict) and 'units' in d:
        parts = []
        for b, us in d['units'].items():
            sc = [u['fused'] for u in us if u.get('fused') is not None]
            parts.append(f'{b} {len(sc):,} / p50 {st.median(sc):.3f}' if sc else f'{b} 0')
        return '; '.join(parts)
    if isinstance(d, dict) and 'clusters' in d:
        cl = d['clusters']
        fz = sum(1 for c in cl if c.get('fused') is not None)
        return f'{len(cl):,} clusters' + (f', {fz:,} fused' if any('fused' in c for c in cl) else '')
    return f'{len(d):,} entries'


print('| canonical (before) | before | replacement (after) | after |')
print('|---|---|---|---|')
for a, b in PAIRS:
    pa = os.path.join(CAN, a) if a else None
    pb = os.path.join(staged, b) if b else None
    da = describe(pa) if pa else '(none)'
    db = describe(pb) if pb else '(kept)'
    print(f'| `{a or "—"}` | {da} | `{b or a}` | {db} |')
print()
print('| data/units (before) | before | after |')
print('|---|---|---|')
for bk in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'):
    n = f'item6_units_{bk}_prod.jsonl'
    print(f'| `{n}` | {nlines(os.path.join(UNITS, n)):,} rows | '
          f'{nlines(os.path.join(staged, "units_guard_on", n)):,} rows |')
