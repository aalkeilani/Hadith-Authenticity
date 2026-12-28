import json, sys, importlib.util
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e13.py'); fus = importlib.util.module_from_spec(spec); sys.argv = ['x']; spec.loader.exec_module(fus)
rows = [json.loads(l) for l in open('tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
nm = lambda u: (rows[u].get('header') or '')[:45].strip() if u is not None and u >= 0 else str(u)
cl = {c['cluster']: c for c in json.load(open('eleven_books_clusters_stem8.json', encoding='utf-8'))['clusters']}
f6 = json.load(open('six_books_fused_v63.json', encoding='utf-8'))['units']
fA = json.load(open('musnad_ahmad_scored_v6.json', encoding='utf-8'))['units']
fN = json.load(open('item6_books_fused_v3.json', encoding='utf-8'))['units']
def get(b, p):
    return (f6.get(b) or fA.get(b) or fN.get(b))[p]
for cid in (75156, 74978, 46893):
    c = cl[cid]; print('=== cluster', cid)
    pooled = []
    for m in c['members']:
        u = get(m['book'], m['pos'])
        for b in u.get('bound_chains') or []:
            print('  ', m['book'], m['num'], 'single', fus.fuse_unit([b])[0], '|', ' <- '.join(f'{x}:{nm(x)[:22]}' for x in b))
            pooled.append(b)
    print('   pooled ->', fus.fuse_unit(pooled))
