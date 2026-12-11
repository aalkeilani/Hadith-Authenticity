"""Rank 4: extend the Six-Books matn clusters with Musnad Ahmad units.
Method identical to cluster_matn.py (companion anchor = bound chain's
final entity; signature = content tokens >=3 chars minus stoplist;
union on Jaccard >= 0.55 within a Companion group via rarest-token
inverted index), seeded with the existing six_books_clusters as
pre-unioned sets so the Six-Books clustering is preserved verbatim.
Output: seven_books_clusters.json + delta counts."""
import json, re, sys
import importlib.util
spec = importlib.util.spec_from_file_location('fus', 'six_books_fusion10.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)

STOPW = set('قال عن ان الله رسول النبي صلي عليه وسلم حدثنا حدثني اخبرنا اخبرني انبانا حدث سمعت باب كتاب ما في من الي علي هو هي كان يكون لم لن لا ذا ذلك هذه هذا ثم او بل قد لقد انه انها به بها له لها فيه فيها منه منها عند بين غير كل اي يا ابا ابو ابن بن ام'.split())

def matn_of(body):
    body = fus.norm(body)
    last_end = 0
    for m in fus.CHAIN_RE.finditer(body[:1400]):
        last_end = max(last_end, m.end())
    matn = body[last_end:]
    return re.sub(r'^(?:قال\s*)?["“]?', '', matn.strip(' ،'))

def signature(matn):
    toks = re.findall(r'[^\s،.؛:!"“”()«»]+', matn)
    return {t for t in toks if len(t) >= 3 and t not in STOPW}

def companion_of(chains):
    for b in chains:
        bb = [x for x in b if x is not None]
        if bb: return bb[-1]
    return None

def main():
    fused6 = json.load(open('six_books_fused_v56.json', encoding='utf-8'))
    fusedA = json.load(open('musnad_ahmad_scored.json', encoding='utf-8'))
    rawA = {}
    for l in open('musnad_units.jsonl', encoding='utf-8'):
        u = json.loads(l)
        rawA.setdefault(str(u['num']), u['body'])
        rawA.setdefault(f"{u['num']}#2", u['body'])
    units = []  # dicts: book, num, companion, sig
    for book in fus.BOOKS:
        raw = {}
        for num, body in fus.load_units(book):
            raw.setdefault(num, body)
        for u in fused6['units'][book]:
            chains = u.get('bound_chains') or []
            body = raw.get(u['num'], '')
            sig = signature(matn_of(body)) if body else set()
            units.append({'book': book, 'num': u['num'],
                          'companion': companion_of(chains), 'sig': sig})
    n6 = len(units)
    for u in fusedA['units']['ahmad']:
        if u.get('continuation'): continue
        chains = u.get('bound_chains') or []
        body = rawA.get(u['num'], '')[:3000]
        sig = signature(matn_of(body)) if body else set()
        units.append({'book': 'ahmad', 'num': u['num'],
                      'companion': companion_of(chains), 'sig': sig})
    print('units total:', len(units), '| ahmad:', len(units) - n6)
    parent = list(range(len(units)))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb: parent[ra] = rb
    idx_of = {(u['book'], u['num']): i for i, u in enumerate(units)}
    old = json.load(open('six_books_clusters.json', encoding='utf-8'))['clusters']
    for c in old:
        ids = [idx_of[(m['book'], m['num'])] for m in c['members']
               if (m['book'], m['num']) in idx_of]
        for j in ids[1:]: union(ids[0], j)
    by_comp = {}
    for i, u in enumerate(units):
        if u['companion'] is not None and len(u['sig']) >= 4:
            by_comp.setdefault(u['companion'], []).append(i)
    from collections import defaultdict
    n_union = 0
    for comp, ids in by_comp.items():
        from collections import Counter
        freq = Counter()
        for i in ids: freq.update(units[i]['sig'])
        inv = defaultdict(list)
        for i in ids:
            sig = units[i]['sig']
            rare = min(sig, key=lambda t: freq[t])
            inv[rare].append(i)
        cand = set()
        for t, lst in inv.items():
            for a in range(len(lst)):
                for b in range(a + 1, len(lst)):
                    cand.add((lst[a], lst[b]))
        # also full candidate pairs within small groups
        if len(ids) <= 60:
            for a in range(len(ids)):
                for b in range(a + 1, len(ids)):
                    cand.add((ids[a], ids[b]))
        for a, b in cand:
            sa, sb = units[a]['sig'], units[b]['sig']
            j = len(sa & sb) / max(1, len(sa | sb))
            if j >= 0.55:
                if find(a) != find(b): n_union += 1
                union(a, b)
    print('new unions:', n_union)
    groups = {}
    for i, u in enumerate(units):
        groups.setdefault(find(i), []).append(i)
    clusters, gained, ahmad_only, ahmad_clustered = [], 0, 0, 0
    for root, ids in groups.items():
        if len(ids) < 2: continue
        members = [{'book': units[i]['book'], 'num': units[i]['num'],
                    'companion': units[i]['companion']} for i in ids]
        books = sorted({m['book'] for m in members})
        has_a = 'ahmad' in books
        has_6 = any(b != 'ahmad' for b in books)
        if has_a and has_6: gained += 1
        if has_a and not has_6: ahmad_only += 1
        if has_a: ahmad_clustered += sum(1 for m in members if m['book'] == 'ahmad')
        clusters.append({'cluster': root, 'members': members,
                         'books': books, 'n_units': len(members)})
    json.dump({'clusters': clusters},
              open('seven_books_clusters.json', 'w', encoding='utf-8'),
              ensure_ascii=False)
    print(f'clusters total {len(clusters)} | gaining ahmad {gained} | '
          f'ahmad-only {ahmad_only} | ahmad units clustered {ahmad_clustered}')

if __name__ == '__main__':
    main()
