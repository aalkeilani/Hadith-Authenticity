"""Decision 131 after review 139: Musnad changes by cause, sections, clamps, agreement of chain and section.
Run: python section_stats.py OLD_BUILD NEW_BUILD [SEED]   (staged builds; changed_units.json in the current directory).
Writes clamps.json (every clamp) in the current directory."""
import json, os, random, sys
from collections import Counter, defaultdict
old, new = map(os.path.abspath, sys.argv[1:3]); seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
here = os.getcwd(); os.chdir(new); sys.path.insert(0, new); sys.argv = ['x']
import musnad_fusion13 as M; F = M.fus
os.chdir(here)
rd = lambda p: [json.loads(x) for x in open(p, encoding='utf-8')]
o, n = rd(old + '/musnad_units.jsonl'), rd(new + '/musnad_units.jsonl')
E = lambda u: F.extract_all_chains(M.normalize_unit(u['body'][:3000])[0])
c = Counter()
for k, i, j, num, a, b, fa, fb in json.load(open('changed_units.json', encoding='utf-8')):
    if k != 'ahmad': continue
    t = 'text' if E(o[i]) != E(n[j]) else 'clamp'
    c[t] += 1; c[t + (' won' if fa is None and fb is not None else ' lost' if fa is not None and fb is None else ' other')] += 1
print('changes by cause', dict(c))
B = []
for u in n:
    ch = [] if u.get('continuation') else E(u)
    B.append((ch, [F.bind_chain(m) for m in ch]))
clamps = []
for name, units in (('old headings', o), ('new headings', n)):
    f = defaultdict(Counter)
    for u, (_, bs) in zip(units, B):
        for i in {b[-1] for b in bs if b and b[-1] is not None}: f[u.get('section')][i] += 1
    R = {s: M.resolve_section(s, f.get(s)) for s in {u.get('section') for u in units}}
    same = diff = loops = 0
    for u, (ch, bs) in zip(units, B):
        r = R[u.get('section')]
        if r is None: continue
        for m, b in zip(ch, bs):
            if b and b[-1] is not None and M._companion(b[-1]): same += b[-1] == r; diff += b[-1] != r
            if name == 'new headings' and b and b[-1] is None:
                x, ok = M.clamp_chain(b, r, m, u['section'])
                if ok: clamps.append((u['num'], u['section'], r, F.cores[r][:45], ' < '.join(y[:45] for y in m[-2:]))); loops += x.count(r) > 1
    print(name, '| sections resolved', sum(v is not None for v in R.values()), '| hadiths under them', sum(R[u.get('section')] is not None for u in units),
          '| chain and section both name a Companion', same + diff, 'agree', round(100 * same / max(1, same + diff), 1), '| settled by votes', sum(len(M.section_candidates(s)) > 1 for s, v in R.items() if v is not None))
print('clamped chains', len(clamps), 'with the man twice', loops)
json.dump(clamps, open('clamps.json', 'w', encoding='utf-8'), ensure_ascii=False)
for x in random.Random(seed).sample(clamps, 60): print('  ', *x, sep=' | ')
