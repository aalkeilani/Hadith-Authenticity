"""cluster_fuse28 (decision 139): cluster_fuse27 on fusion_v49e22, where every man has his own rating. Method unchanged.
Writes eleven_books_clusters_fused_stem20.json. cluster_fuse27 header:

cluster_fuse27 (decision 138): cluster_fuse26 on fusion_v49e21, whose reader knows more second routes and more ways of introducing a man. Method unchanged.
Writes eleven_books_clusters_fused_stem19.json. cluster_fuse26 header:
cluster_fuse26 (decision 137): cluster_fuse25 on the Item-6 chains of decision 137. Method unchanged.
Reads item6_books_fused_v11.json and eleven_books_clusters_stem18.json. Writes eleven_books_clusters_fused_stem18.json. cluster_fuse25 header:

cluster_fuse25 (decision 136): cluster_fuse24 on the Item-6 chains of decision 136. Method unchanged. Reads item6_books_fused_v10.json. Writes eleven_books_clusters_fused_stem17.json. cluster_fuse24 header:

cluster_fuse24 (decision 135): cluster_fuse23 on fusion_v49e20, which skips fewer narrators and keeps the last one of «أن عائشة قالت». The texts of the Muwatta, Darimi and
Ibn Khuzayma are those without chapter headings (decision 134). Method unchanged. Writes eleven_books_clusters_fused_stem16.json. cluster_fuse23 header:

cluster_fuse23 (decision 133): cluster_fuse22 on fusion_v49e19, which reads Muslim's records one by one and attaches those without a number of
their own to the unit with their serial. Method unchanged.
Writes eleven_books_clusters_fused_stem15.json.
cluster_fuse22 header:

cluster_fuse22 (decision 132): cluster_fuse21 with Ibn Hibban's units from his text in page order (engine/page_order_hibban.py). Method unchanged.
Reads item6_books_fused_v9.json and eleven_books_clusters_stem14.json. Writes eleven_books_clusters_fused_stem14.json.
cluster_fuse21 header:

cluster_fuse21 (decisions 130, 131): cluster_fuse20 on fusion_v49e18, which reads «زيد، هو: ابن أسلم» as one man, and on the source texts in page
order. Method unchanged. Reads eleven_books_clusters_stem13.json. Writes eleven_books_clusters_fused_stem13.json.
cluster_fuse20 header:

cluster_fuse20 (decision 129): cluster_fuse19 on fusion_v49e17, i.e. with the names of decision 129 (a man headed «ليث» is also read as «الليث», and names cut at 120
characters get their nisba and kunya back from header_names_v2.jsonl, a new input).
Method unchanged. Reads the e17 outputs and eleven_books_clusters_stem12.json. Output:
eleven_books_clusters_fused_stem12.json.
cluster_fuse19 header:

cluster_fuse19 (decision 127): cluster_fuse18 on the e16 outputs and eleven_books_clusters_stem11.json,
importing fusion_v49e16 (the tie rescue of decision 127 (a candidate cut by the ten-best prune re-enters the DP when the graph
links it to a kept candidate of a neighbouring mention and its name score equals the best kept one, so
the prune cut it on the degree term alone: «عن أبي وائل، عن عبد الله» binds Ibn Masʿūd, no longer Ibn
ʿUmar)). Output: eleven_books_clusters_fused_stem11.json.
cluster_fuse18 header:

cluster_fuse18 (decision 126): cluster_fuse17 on the e15 outputs and eleven_books_clusters_stem10.json,
importing fusion_v49e15 (the Companion-identity rules of decision 126: kunya gender («أم سلمة» no longer binds Abū Salama),
own kunya, list-fragment and kunya-pointer rows read for the man they name («أبي سعيد الخدري» no
longer binds the fragment 7286), a kunya matches only a kunya («أبي صالح» binds Dhakwān, not
Abū Ṣāliḥ al-Ashʿarī or Ṣāliḥ b. Abī Ṣāliḥ), and, after review 126, «فصل» headings and bare
relational words («عن عمه») never bind)). Output: eleven_books_clusters_fused_stem10.json.
cluster_fuse17 header:

cluster_fuse17 (decision 124 Q6): cluster_fuse16 on the e14 outputs and eleven_books_clusters_stem9.json,
importing fusion_v49e14 (the sink rule of decision 124 Q6 (every used chain's collector-side end is a sink; through e13 a
chain extended by one front link took the sink away from the shorter chain)). Output: eleven_books_clusters_fused_stem9.json.
cluster_fuse16 header:

cluster_fuse16 (ruling 123): cluster_fuse15 on the e13 outputs and eleven_books_clusters_stem8.json,
importing fusion_v49e13. Method unchanged. Output: eleven_books_clusters_fused_stem8.json. cluster_fuse15
header:

cluster_fuse15 (decision 122 run-order step 7): cluster_fuse14 on the rescore outputs and
eleven_books_clusters_stem7.json, importing fusion_v49e12. Method unchanged. Change: members are
looked up by (book, pos), the index in the book's fused unit list that cluster_stem7 writes.
cluster_fuse14 looked them up by (book, num); Six-Book nums repeat (5,185 of 5,315 fused Muslim
units in v62 share a num), so every repeat resolved to the last unit with that num. It also
reports the cluster sanity gate of ruling 122 (unit count; gain = fused - best_single).
Output: eleven_books_clusters_fused_stem7.json. cluster_fuse14 header follows.

Rank 4: fuse the seven-books clusters. For every cluster that
contains Musnad Ahmad units, compute (a) the pooled 7-book DAG score,
(b) the pooled score of the Six-Books chains alone — the difference
is Ahmad's exact corroboration delta on that cluster — and (c)
per-book scores. Ahmad-only clusters are scored too (their delta is
undefined). Output: eleven_books_clusters_fused_stem6.json"""
import json, sys
import importlib.util
import numpy as np
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e22.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)

def main():
    f6 = json.load(open('six_books_fused_v72.json', encoding='utf-8'))
    fA = json.load(open('musnad_ahmad_scored_v14.json', encoding='utf-8'))
    clusters = json.load(open('eleven_books_clusters_stem20.json', encoding='utf-8'))['clusters']
    lookup = {}
    for book, units in f6['units'].items():
        for pos, u in enumerate(units): lookup[(book, pos)] = u
    for pos, u in enumerate(fA['units']['ahmad']):
        lookup[('ahmad', pos)] = u
    fN = json.load(open('item6_books_fused_v13.json', encoding='utf-8'))
    NEW = ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban')
    for book in NEW:
        for pos, u in enumerate(fN['units'][book]):
            lookup[(book, pos)] = u
    out = []
    for c in clusters:
        pooled, pooled6, pooled_old, per_book = [], [], [], {}
        seen = set()
        for m in c['members']:
            u = lookup.get((m['book'], m['pos']))
            if not u: continue
            for b in (u.get('bound_chains') or []):
                key = tuple(-1 if x is None else x for x in b)
                if key in seen: continue
                seen.add(key)
                pooled.append(b)
                per_book.setdefault(m['book'], []).append(b)
                if m['book'] != 'ahmad': pooled6.append(b)
                if m['book'] not in NEW: pooled_old.append(b)
        if len(pooled) < 2: continue
        score, single, bn, n_used = fus.fuse_unit(pooled)
        if score is None: continue
        has_a = 'ahmad' in per_book
        score6 = None
        if has_a and pooled6:
            score6, _s, _b, _n = fus.fuse_unit(pooled6)
        has_new = any(b in per_book for b in NEW)
        score_old = None
        if has_new and pooled_old:
            score_old, _s2, _b2, _n2 = fus.fuse_unit(pooled_old)
        book_scores = {}
        for book, chs in per_book.items():
            bs, _s, _b, _n = fus.fuse_unit(chs)
            book_scores[book] = bs
        out.append({'cluster': c['cluster'], 'books': c['books'],
                    'n_units': c['n_units'], 'n_chains': len(pooled),
                    'n_used': n_used, 'fused': score, 'best_single': single,
                    'fused_six_only': score6,
                    'ahmad_delta': (score - score6) if score6 is not None else None,
                    'fused_without_new': score_old,
                    'new_books_delta': (score - score_old) if score_old is not None else None,
                    'bottleneck': bn, 'book_scores': book_scores})
    json.dump({'clusters': out},
              open('eleven_books_clusters_fused_stem20.json', 'w', encoding='utf-8'),
              ensure_ascii=False)
    print('clusters fused:', len(out), 'of', len(clusters))
    g = np.array([o['fused'] - o['best_single'] for o in out if o['best_single'] is not None])
    print(f'gate: gain = fused - best_single: n {len(g)} | mean {g.mean():.4f} | median {np.median(g):.4f} '
          f'| negative {(g < -1e-9).sum()}')
    d = np.array([o['ahmad_delta'] for o in out if o['ahmad_delta'] is not None])
    if len(d):
        print(f'clusters with an Ahmad delta: {len(d)} | median delta {np.median(d):.3f} '
              f'| mean {d.mean():.3f} | zero-delta share {(d < 1e-9).mean():.2f} '
              f'| delta>=0.05 share {(d >= 0.05).mean():.2f}')
    nd = np.array([o['new_books_delta'] for o in out if o.get('new_books_delta') is not None])
    if len(nd):
        print(f'clusters with a new-books delta: {len(nd)} | median delta {np.median(nd):.3f} '
              f'| mean {nd.mean():.3f} | zero-delta share {(nd < 1e-9).mean():.2f} '
              f'| delta>=0.05 share {(nd >= 0.05).mean():.2f}')
    bm = [o for o in out if 'bukhari' in o['books'] and 'muslim' in o['books']]
    if bm:
        print('muttafaq clusters:', len(bm), '| fused median',
              round(float(np.median([o['fused'] for o in bm])), 3))

if __name__ == '__main__':
    main()
