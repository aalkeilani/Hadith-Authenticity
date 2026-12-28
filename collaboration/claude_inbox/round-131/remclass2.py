"""remclass2: remclass with the strict classes of review 130 (finding 1). The edges of BASE that NEW removes
and the e16 chains use, by the first class that holds (one end replaced by row x in NEW):
 layth          the end was Shuʿayb b. al-Layth 8990 and NEW has it on al-Layth 4727
 synth_twin     x and the old end have the same twin key (g12's _twin_key with review 130 3b: the first three
                name words, بن/ابن/بنت skipped, «عبد X» / «عبيد X» / «ابو X» one word, article off) and lie on
                opposite sides of 9830 (a synthesis row and a base row)
 base_3w        the same twin key, both on one side (two base rows, or two synthesis rows)
 alias_2name    x and the old end share two or more core words of three letters or more that are not
                nisbas («ال…ي» / «ال…يه») and not بن/ابو/عبد/الله …
 diff_or_lost   none of these: a different man, or the edge is gone
Prints counts (edges, hop instances) and the diff_or_lost list by hops.
Usage: python remclass2.py BASE NEW [K]"""
import json, sys, collections, re, os
base_f, new_f = sys.argv[1], sys.argv[2]
K = int(sys.argv[3]) if len(sys.argv) > 3 else 40
rows = [json.loads(l) for l in open('tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
os.environ.setdefault('G12_RULES', 'T,C,J,E,L,K,A,M,S')
_src = open('graph_rebuild_g12.py', encoding='utf-8').read()
_g = {'__name__': 'remclass2'}
exec(compile(_src[:_src.index('def _pers(')], 'g12_head', 'exec'), _g)
CORES, na = _g['cores'], _g['na']
def tkey(i):
    w = [na(x) for x in (CORES[i] or '').split() if x not in ('بن', 'ابن', 'بنت')]
    out, k = [], 0
    while k < len(w):
        if w[k] in ('عبد', 'عبيد', 'ابو', 'ابي') and k + 1 < len(w):
            out.append(('ابو' if w[k] == 'ابي' else w[k]) + ' ' + w[k + 1]); k += 2
        else:
            out.append(w[k]); k += 1
    return tuple(out[:3]) if len(out) >= 3 else None
TK = collections.defaultdict(set)
for i in range(len(rows)):
    k = tkey(i)
    if k: TK[k].add(i)
_NOT = {'بن', 'ابن', 'ابو', 'ام', 'ابي', 'بنت', 'عبد', 'عبيد', 'الله', 'الرحمن', 'رحمن', 'له'}
_DT = {}
def dtok(i):
    if i not in _DT:
        _DT[i] = {na(x) for x in (CORES[i] or '').split()
                  if not (x.startswith('ال') and (x.endswith('ي') or x.endswith('يه')))} - _NOT
        _DT[i] = {x for x in _DT[i] if len(x) >= 3}
    return _DT[i]
def load(f):
    E = set()
    for l in open(f, encoding='utf-8'):
        o = json.loads(l); E.add((o['student'], o['teacher']))
    return E
B, G = load(base_f), load(new_f)
hop = collections.Counter()
for p in ('six_books_fused_v66.json', 'musnad_ahmad_scored_v9.json', 'item6_books_fused_v6.json'):
    d = json.load(open(p, encoding='utf-8'))
    for us in d['units'].values():
        for u in us:
            for ch in u.get('bound_chains') or []:
                bb = [x for x in ch if x is not None]
                for k in range(len(bb) - 1): hop[(bb[k], bb[k + 1])] += 1
STUDS = collections.defaultdict(set); TEACH = collections.defaultdict(set)
for (a, b) in G:
    STUDS[b].add(a); TEACH[a].add(b)
def repl(s, t):
    """rows x with (x, t) or (s, x) in NEW: (x, old end)"""
    return [(x, s) for x in STUDS.get(t, ()) if x != s] + [(x, t) for x in TEACH.get(s, ()) if x != t]
cls = collections.defaultdict(list)
for e in B - G:
    if hop[e] == 0: continue
    s, t = e
    if (8990 in e) and ((4727, t) in G if s == 8990 else (s, 4727) in G):
        cls['layth'].append(e); continue
    rp = repl(s, t)
    if any(tkey(x) and tkey(x) == tkey(o) and (x > 9830) != (o > 9830) for x, o in rp):
        cls['synth_twin'].append(e); continue
    if any(tkey(x) and tkey(x) == tkey(o) for x, o in rp):
        cls['base_3w'].append(e); continue
    if any(len(dtok(x) & dtok(o)) >= 2 for x, o in rp):
        cls['alias_2name'].append(e); continue
    cls['diff_or_lost'].append(e)
tot = sum(hop[e] for v in cls.values() for e in v)
print(f'removed & attested: {sum(len(v) for v in cls.values())} edges, {tot} hops')
for c in ('layth', 'synth_twin', 'base_3w', 'alias_2name', 'diff_or_lost'):
    v = cls[c]
    print(f'  {c:12s} {len(v):5d} edges {sum(hop[e] for e in v):6d} hops')
def nm(i): return (rows[i].get('header') or '')[:34].replace('\n', ' ')
print(f'--- diff_or_lost, top {K} by hops')
for e in sorted(cls['diff_or_lost'], key=lambda e: -hop[e])[:K]:
    print(f'{hop[e]:5d}  {e[0]} «{nm(e[0])}» -> {e[1]} «{nm(e[1])}»')
