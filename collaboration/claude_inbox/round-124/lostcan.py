import json, importlib.util, random
from collections import Counter
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
E10 = load('e10', r'C:\Hadith-Authenticity\engine\fusion_v49e10.py')
E13 = load('e13', r'C:\Hadith-Authenticity\engine\fusion_v49e13.py')
V61 = json.load(open(r'C:\Hadith-Authenticity\data\canonical\six_books_fused_v61.json', encoding='utf-8'))['units']
random.seed(3)
for b in ('abudawud', 'tirmidhi'):
    u10 = E10.load_units(b); u13 = E13.load_units(b)
    assert len(u10) == len(u13)
    s10 = [i for i, (n, body) in enumerate(u10) if E10.extract_all_chains(body)]
    s13 = [i for i, (n, body) in enumerate(u13) if E13.extract_all_chains(body)]
    assert len(s10) == len(V61[b]), (len(s10), len(V61[b]))
    a = {i: r for i, r in zip(s10, V61[b])}
    v = json.load(open(f'v63_{b}.json', encoding='utf-8'))['units']
    c = {i: r for i, r in zip(s13, v)}
    lost = [i for i, r in a.items() if r.get('fused') is not None and (i not in c or c[i].get('fused') is None)]
    gained = [i for i, r in c.items() if r.get('fused') is not None and (i not in a or a[i].get('fused') is None)]
    cause = Counter()
    for i in lost:
        if i not in c: cause['no chain in e13'] += 1
        else:
            bc = c[i].get('bound_chains') or []
            cause['chain, terminal unbound' if bc and all(x and x[-1] is None for x in bc) else 'chain, unscored (other)'] += 1
    print(b, 'v61 scored', sum(1 for r in a.values() if r.get('fused') is not None), 'v63 scored', sum(1 for r in c.values() if r.get('fused') is not None), '| lost', len(lost), dict(cause), '| gained', len(gained))
    for i in random.sample(lost, 6):
        print('   seq', i, 'v61', a[i]['bound_chains'][:1], '| e13 chains', E13.extract_all_chains(u13[i][1])[:1], '|', u13[i][1][:110].replace('\n', ' '))
