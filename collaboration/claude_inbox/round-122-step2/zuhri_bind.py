"""Bare-nisba mentions («الزهري», «الاعمش», «الثوري», «الاوزاعي» ...) in the Six Books: bound uid
distribution per binder on one staged stack. usage: zuhri_bind.py <dir> <binder.py> [book ...]"""
import os, sys, json, importlib.util, collections
d, bf = sys.argv[1], sys.argv[2]
books = sys.argv[3:] or ['bukhari', 'muslim', 'abudawud', 'tirmidhi', 'nasai', 'ibnmajah']
os.chdir(d)
spec = importlib.util.spec_from_file_location('F', os.path.join(d, bf))
F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
WATCH = ('الزهري', 'الاعمش', 'الثوري', 'الاوزاعي', 'قتاده', 'الشعبي', 'ابن شهاب')
dist = {w: collections.Counter() for w in WATCH}
for b in books:
    for num, body in F.load_units(b):
        for ch in F.extract_all_chains(body):
            hit = [j for j, m in enumerate(ch) if m.strip(' ،') in WATCH]
            if not hit:
                continue
            bd = F.bind_chain(ch)
            for j in hit:
                dist[ch[j].strip(' ،')][bd[j]] += 1
H = lambda u: (F.rows[u].get('header') or '')[:34].strip() if u is not None else '-'
for w, c in dist.items():
    tot = sum(c.values())
    print(f'{w} n={tot}:', [(u, n, H(u)) for u, n in c.most_common(5)])
