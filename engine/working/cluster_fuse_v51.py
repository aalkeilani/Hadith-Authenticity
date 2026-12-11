"""Item 2b: fuse pooled chains per matn cluster (same hadith across
units/books). Cluster score = P(at least one intact path from the
Companion to any collector terminal) over the pooled DAG, computed
by six_books_fusion.fuse_unit (exact reliability; shared nodes
counted once). Also per-book fused scores within the cluster and
the best single chain. Output: six_books_cluster_scores.json
"""
import json, sys
import importlib.util
import numpy as np
spec = importlib.util.spec_from_file_location('fus', 'six_books_fusion8.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)

MUBARAK = 9467

def main():
    fused = json.load(open('six_books_fused_v51.json', encoding='utf-8'))
    clusters = json.load(open('six_books_clusters.json', encoding='utf-8'))['clusters']
    lookup = {}
    for book, units in fused['units'].items():
        for u in units:
            lookup[(book, u['num'])] = u
    out = []
    for c in clusters:
        pooled, per_book = [], {}
        seen = set()
        for m in c['members']:
            u = lookup.get((m['book'], m['num']))
            if not u:
                continue
            for b in (u.get('bound_chains') or []):
                key = tuple(-1 if x is None else x for x in b)
                if key in seen:
                    continue
                seen.add(key)
                pooled.append(b)
                per_book.setdefault(m['book'], []).append(b)
        if len(pooled) < 2:
            continue
        score, single, bn, n_used = fus.fuse_unit(pooled)
        if score is None:
            continue
        book_scores = {}
        for book, chs in per_book.items():
            if len(chs) >= 1:
                bs, _s, _b, _n = fus.fuse_unit(chs)
                book_scores[book] = bs
        through_mubarak = [b for b in pooled
                            if any(x == MUBARAK for x in b if x is not None)]
        out.append({'cluster': c['cluster'], 'books': c['books'],
                    'n_units': c['n_units'], 'n_chains': len(pooled),
                    'n_used': n_used, 'fused': score, 'best_single': single,
                    'gain': (score - single) if single is not None else None,
                    'bottleneck': bn, 'book_scores': book_scores,
                    'all_through_mubarak': len(through_mubarak) == len(pooled) and len(pooled) >= 2,
                    'some_through_mubarak': 0 < len(through_mubarak) < len(pooled)})
    json.dump({'clusters': out}, open('six_books_cluster_scores_v51.json', 'w', encoding='utf-8'), ensure_ascii=False)
    gains = np.array([o['gain'] for o in out if o['gain'] is not None])
    print('clusters fused:', len(out))
    print('gain over best single chain: median', round(float(np.median(gains)), 3),
          '| mean', round(float(np.mean(gains)), 3),
          '| zero-gain share', round(float((gains < 1e-9).mean()), 2))
    bm = [o for o in out if 'bukhari' in o['books'] and 'muslim' in o['books'] and o['fused'] is not None]
    if bm:
        f = np.array([o['fused'] for o in bm])
        print('muttafaq clusters:', len(bm), '| fused median', round(float(np.median(f)), 3),
              '| p10', round(float(np.percentile(f, 10)), 3))
    allf = np.array([o['fused'] for o in out])
    print('all cluster fused: median', round(float(np.median(allf)), 3),
          '| p90', round(float(np.percentile(allf, 90)), 3))
    mb = [o for o in out if o['all_through_mubarak']]
    print('clusters where ALL chains pass through Mubarak ibn Fadala:', len(mb))
    for o in mb[:5]:
        print('  gain', None if o['gain'] is None else round(o['gain'], 4),
              '| fused', round(o['fused'], 3), '| single', None if o['best_single'] is None else round(o['best_single'], 3),
              '| chains', o['n_chains'], '| books', o['books'])
    sm = [o for o in out if o['some_through_mubarak'] and o['gain'] is not None]
    if sm:
        print('clusters with SOME chains through Mubarak:', len(sm),
              '| median gain', round(float(np.median([o['gain'] for o in sm])), 3))

if __name__ == '__main__':
    main()
