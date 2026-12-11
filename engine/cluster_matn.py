"""Item 2b: cluster Six-Books units by matn (same hadith, wherever
it is transmitted) so mutaba'at fusion can pool chains ACROSS
units and books. Method: matn = unit body after the isnad's last
chain match; signature = content-token set; group by Companion
anchor (bound chain's final entity); union-find within group on
Jaccard >= 0.55, candidate pairs via rarest-token inverted index.
Output: six_books_clusters.json
"""
import json, re, sys
import importlib.util
spec = importlib.util.spec_from_file_location('fus', 'six_books_fusion.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)

STOPW = set('قال عن ان الله رسول النبي صلي عليه وسلم حدثنا حدثني اخبرنا اخبرني انبانا حدث سمعت باب كتاب ما في من الي علي هو هي كان يكون لم لن لا ذا ذلك هذه هذا ثم او بل قد لقد انه انها به بها له لها فيه فيها منه منها عند بين غير كل اي يا ابا ابو ابن بن ام'.split())

def matn_of(body):
    body = fus.norm(body)
    last_end = 0
    for m in fus.CHAIN_RE.finditer(body[:1400]):
        last_end = max(last_end, m.end())
    matn = body[last_end:]
    matn = re.sub(r'^(?:قال\s*)?["“]?', '', matn.strip(' ،'))
    return matn

def signature(matn):
    toks = re.findall(r'[^\s،.؛:!"“”()«»]+', matn)
    return {t for t in toks if len(t) >= 3 and t not in STOPW}

def main():
    fused = json.load(open('six_books_fused.json', encoding='utf-8'))
    units = []  # (book, num, companion, sig, bound_chains)
    for book in fus.BOOKS:
        raw = dict()
        for num, body in fus.load_units(book):
            raw.setdefault(num, body)
        for u in fused['units'][book]:
            chains = u.get('bound_chains') or []
            comp = None
            for b in chains:
                bb = [x for x in b if x is not None]
                if bb:
                    comp = bb[-1]; break
            body = raw.get(u['num'], '')
            sig = signature(matn_of(body)) if body else set()
            units.append({'book': book, 'num': u['num'], 'companion': comp,
                          'sig': sig, 'chains': chains})
    print('units:', len(units))
    by_comp = {}
    for i, u in enumerate(units):
        if u['companion'] is not None and len(u['sig']) >= 4:
            by_comp.setdefault(u['companion'], []).append(i)
    parent = list(range(len(units)))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb: parent[ra] = rb
    n_pairs = 0
    from collections import Counter
    for comp, idxs in by_comp.items():
        cand = set()
        if len(idxs) <= 60:
            for a in range(len(idxs)):
                for b in range(a + 1, len(idxs)):
                    cand.add((idxs[a], idxs[b]))
        else:
            df = Counter()
            for i in idxs:
                for t in units[i]['sig']:
                    df[t] += 1
            inv = {}
            for i in idxs:
                for t in units[i]['sig']:
                    if df[t] <= 40:
                        inv.setdefault(t, []).append(i)
            for t, ii in inv.items():
                for a in range(len(ii)):
                    for b in range(a + 1, len(ii)):
                        cand.add((ii[a], ii[b]))
        for a, b in cand:
            sa, sb = units[a]['sig'], units[b]['sig']
            j = len(sa & sb) / max(1, len(sa | sb))
            if j >= 0.55:
                union(a, b); n_pairs += 1
    clusters = {}
    for i, u in enumerate(units):
        clusters.setdefault(find(i), []).append(i)
    multi = {k: v for k, v in clusters.items() if len(v) > 1}
    print('clusters total:', len(clusters), '| multi-unit clusters:', len(multi),
          '| units in multi:', sum(len(v) for v in multi.values()), '| unions:', n_pairs)
    out = []
    for k, idxs in multi.items():
        members = [{'book': units[i]['book'], 'num': units[i]['num'],
                    'companion': units[i]['companion']} for i in idxs]
        books = sorted({m['book'] for m in members})
        out.append({'cluster': k, 'members': members, 'books': books,
                    'n_units': len(members)})
    out.sort(key=lambda c: -c['n_units'])
    json.dump({'clusters': out, 'n_units_total': len(units)},
              open('six_books_clusters.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('largest clusters:', [(c['n_units'], c['books']) for c in out[:8]])
    both = [c for c in out if 'bukhari' in c['books'] and 'muslim' in c['books']]
    print('clusters in both Bukhari and Muslim (muttafaq candidates):', len(both))

if __name__ == '__main__':
    main()
