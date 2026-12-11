"""Rank 4: fuse the seven-books clusters. For every cluster that
contains Musnad Ahmad units, compute (a) the pooled 7-book DAG score,
(b) the pooled score of the Six-Books chains alone — the difference
is Ahmad's exact corroboration delta on that cluster — and (c)
per-book scores. Ahmad-only clusters are scored too (their delta is
undefined). Output: seven_books_clusters_fused_stem2.json"""
import json, sys
import importlib.util
import numpy as np
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e9.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)

def main():
    f6 = json.load(open('six_books_fused_v60.json', encoding='utf-8'))
    fA = json.load(open('musnad_ahmad_scored_v3.json', encoding='utf-8'))
    clusters = json.load(open('seven_books_clusters_stem2.json', encoding='utf-8'))['clusters']
    lookup = {}
    for book, units in f6['units'].items():
        for u in units: lookup[(book, u['num'])] = u
    for u in fA['units']['ahmad']:
        lookup[('ahmad', u['num'])] = u
    out = []
    for c in clusters:
        pooled, pooled6, per_book = [], [], {}
        seen = set()
        for m in c['members']:
            u = lookup.get((m['book'], m['num']))
            if not u: continue
            for b in (u.get('bound_chains') or []):
                key = tuple(-1 if x is None else x for x in b)
                if key in seen: continue
                seen.add(key)
                pooled.append(b)
                per_book.setdefault(m['book'], []).append(b)
                if m['book'] != 'ahmad': pooled6.append(b)
        if len(pooled) < 2: continue
        score, single, bn, n_used = fus.fuse_unit(pooled)
        if score is None: continue
        has_a = 'ahmad' in per_book
        score6 = None
        if has_a and pooled6:
            score6, _s, _b, _n = fus.fuse_unit(pooled6)
        book_scores = {}
        for book, chs in per_book.items():
            bs, _s, _b, _n = fus.fuse_unit(chs)
            book_scores[book] = bs
        out.append({'cluster': c['cluster'], 'books': c['books'],
                    'n_units': c['n_units'], 'n_chains': len(pooled),
                    'n_used': n_used, 'fused': score, 'best_single': single,
                    'fused_six_only': score6,
                    'ahmad_delta': (score - score6) if score6 is not None else None,
                    'bottleneck': bn, 'book_scores': book_scores})
    json.dump({'clusters': out},
              open('seven_books_clusters_fused_stem2.json', 'w', encoding='utf-8'),
              ensure_ascii=False)
    print('clusters fused:', len(out))
    d = np.array([o['ahmad_delta'] for o in out if o['ahmad_delta'] is not None])
    if len(d):
        print(f'clusters with an Ahmad delta: {len(d)} | median delta {np.median(d):.3f} '
              f'| mean {d.mean():.3f} | zero-delta share {(d < 1e-9).mean():.2f} '
              f'| delta>=0.05 share {(d >= 0.05).mean():.2f}')
    bm = [o for o in out if 'bukhari' in o['books'] and 'muslim' in o['books']]
    if bm:
        print('muttafaq clusters:', len(bm), '| fused median',
              round(float(np.median([o['fused'] for o in bm])), 3))

if __name__ == '__main__':
    main()
