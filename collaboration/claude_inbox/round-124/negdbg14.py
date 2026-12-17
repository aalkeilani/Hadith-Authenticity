"""negdbg14: the clusters still negative under fusion_v49e14 (cluster_fuse17 on stem9).
For each: every chain (single score, source = chain's last node, is_sahabi), the pooled score,
and the pooled score with each chain left out. A chain's source that another chain gives a
teacher is no longer a DAG source ("dropped source")."""
import json, sys, importlib.util
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e14.py'); fus = importlib.util.module_from_spec(spec); sys.argv = ['x']; spec.loader.exec_module(fus)
rows = fus.rows
nm = lambda u: (rows[u].get('header') or '')[:30].strip() if u is not None and u >= 0 else str(u)
cl = {c['cluster']: c for c in json.load(open('eleven_books_clusters_stem9.json', encoding='utf-8'))['clusters']}
fc = {c['cluster']: c for c in json.load(open('eleven_books_clusters_fused_stem9.json', encoding='utf-8'))['clusters']}
f6 = json.load(open('six_books_fused_v64.json', encoding='utf-8'))['units']
fA = json.load(open('musnad_ahmad_scored_v7.json', encoding='utf-8'))['units']
fN = json.load(open('item6_books_fused_v4.json', encoding='utf-8'))['units']
def get(b, p):
    return (f6.get(b) or fA.get(b) or fN.get(b))[p]
neg = [k for k, c in fc.items() if c.get('fused') is not None and c.get('best_single') is not None
       and c['fused'] - c['best_single'] < -1e-9]
for cid in neg:
    c = cl[cid]; print('=== cluster', cid, '| fused', round(fc[cid]['fused'], 4), 'best_single', round(fc[cid]['best_single'], 4))
    pooled = []
    for m in c['members']:
        u = get(m['book'], m['pos'])
        for b in u.get('bound_chains') or []:
            if b and all(x is not None for x in b):
                pooled.append((m['book'], m['num'], b))
    students = {x for _, _, b in pooled for x in b[:-1]}
    for bk, num, b in pooled:
        src = b[-1]
        tag = 'Companion' if rows[src].get('is_sahabi') else 'NON-Companion'
        drop = ' | source gets a teacher in another chain (dropped source)' if src in students else ''
        print(f'  {bk} {num} single {fus.fuse_unit([b])[0]:.4f} | source {src} {nm(src)} ({tag}){drop}')
        print('     ', ' <- '.join(f'{x}:{nm(x)[:18]}' for x in b))
    allc = [b for _, _, b in pooled]
    print('   pooled ->', round(fus.fuse_unit(allc)[0], 4))
    for i, (bk, num, b) in enumerate(pooled):
        rest = allc[:i] + allc[i + 1:]
        if rest:
            print(f'   without {bk} {num}: {fus.fuse_unit(rest)[0]:.4f}')
