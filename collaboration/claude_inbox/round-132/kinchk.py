"""kinchk: kin edges of graph edge files against a fixed list of father / kin edges read in reviews 130-131
(right: should be there; wrong: should not), and the students whose kin_resolved teachers hold two rows of
one name (the same first two name words of the core, «عبد X» one word): the son with two fathers.
Usage: python kinchk.py EDGES [EDGES ...]"""
import json, sys, collections, os
os.environ.setdefault('G12_RULES', 'T,C,J,E,L,K,A,M,S')
_src = open('graph_rebuild_g12.py', encoding='utf-8').read()
_g = {'__name__': 'kinchk'}
exec(compile(_src[:_src.index('def _pers(')], 'g12_head', 'exec'), _g)
CORES, na = _g['cores'], _g['na']
RIGHT = [(10507, 5553), (9107, 3482), (9414, 3954), (9130, 9197), (8601, 3445), (9148, 11021), (5826, 868),
         (2998, 3623), (2786, 8616), (4345, 3448), (3565, 608), (82, 2393), (4385, 8730), (9106, 9288)]
WRONG = [(8788, 410), (5757, 2611), (9989, 2266), (2648, 9186), (2786, 7848), (4345, 10432), (3565, 607),
         (82, 10202), (4385, 1697), (9106, 4488)]
def k2(i):
    w = [na(x) for x in (CORES[i] or '').split() if x not in ('بن', 'ابن', 'بنت')]
    out, k = [], 0
    while k < len(w) and len(out) < 2:
        if w[k] in ('عبد', 'عبيد', 'ابو', 'ابي') and k + 1 < len(w):
            out.append(('ابو' if w[k] == 'ابي' else w[k]) + ' ' + w[k + 1]); k += 2
        else:
            out.append(w[k]); k += 1
    return tuple(out) if len(out) == 2 else None
for f in sys.argv[1:]:
    E = {}
    for l in open(f, encoding='utf-8'):
        o = json.loads(l); E[(o['student'], o['teacher'])] = o['prov']
    r = [e for e in RIGHT if e in E]; w = [e for e in WRONG if e in E]
    kin = collections.defaultdict(lambda: collections.defaultdict(set))
    for (s, t), p in E.items():
        if p == 'kin_resolved' and k2(t): kin[s][k2(t)].add(t)
    dup = [(s, sorted(ts)) for s, g in kin.items() for k, ts in g.items() if len(ts) > 1]
    print(f'{f}: kin_resolved {sum(1 for p in E.values() if p == "kin_resolved")} | right {len(r)}/{len(RIGHT)} '
          f'missing {[e for e in RIGHT if e not in E]} | wrong {len(w)}/{len(WRONG)} {w} | two-row kin teachers {len(dup)}')
    for s, ts in sorted(dup)[:12]:
        print(f'    {s} -> {ts}')
