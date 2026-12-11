"""Item 10 step 1: extract the matn (text) of every scored Six-Books unit.
Reuses cluster_matn.matn_of (text after the isnad's last chain match).
Units keyed by (book, list index) because printed nums repeat in Muslim.
Cluster id from six_books_clusters.json; unclustered units are singletons
(per Gemini round-78 scope ruling). Output: matn_units.jsonl
"""
import json, re, sys
import importlib.util
spec = importlib.util.spec_from_file_location('fus', 'six_books_fusion.py')
fus = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus)
sys.path.insert(0, '.')
from cluster_matn import matn_of, signature

fused = json.load(open('six_books_fused_v49.json', encoding='utf-8'))
clusters = json.load(open('six_books_clusters.json', encoding='utf-8'))
member_cluster = {}
for c in clusters['clusters']:
    for m in c['members']:
        member_cluster[(m['book'], m['num'], m.get('companion'))] = c['cluster']

out = open('matn_units.jsonl', 'w', encoding='utf-8')
n = 0; n_matn = 0
for book in fus.BOOKS:
    raw = {}
    for num, body in fus.load_units(book):
        raw.setdefault(num, body)
    for idx, u in enumerate(fused['units'][book]):
        chains = u.get('bound_chains') or []
        comp = None
        for b in chains:
            bb = [x for x in b if x is not None]
            if bb: comp = bb[-1]; break
        body = raw.get(u['num'], '')
        has_chain = bool(body) and bool(fus.CHAIN_RE.search(fus.norm(body)[:1400]))
        matn = matn_of(body) if body else ''
        # cut post-matn author commentary / edition furniture
        matn = re.split(r'قال ابو عيسي|قال ابو داود|قال ابو عبد الرحمن|قال محمد بن اسماعيل|قال الشيخ|##########|\* \* \*', matn)[0]
        # v3 windowing: prefer the first quoted speech span; else cap window
        qm = re.search(r'["“«](.{20,900}?)["”»]', matn, re.S)
        if qm:
            matn = qm.group(1)
        else:
            matn = matn[:600]
        sig = signature(matn)
        cid = member_cluster.get((book, u['num'], comp))
        rec = {'book': book, 'idx': idx, 'num': u['num'], 'companion': comp,
               'cluster': cid if cid is not None else f'single:{book}:{idx}',
               'matn': matn, 'sig': len(sig), 'has_chain': has_chain}
        out.write(json.dumps(rec, ensure_ascii=False) + '\n')
        n += 1; n_matn += bool(len(matn) >= 10)
out.close()
print('units:', n, '| with usable matn (>=10 chars):', n_matn)
