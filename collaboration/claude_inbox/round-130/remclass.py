"""remclass: classify the edges of BASE that NEW removes and the e16 chains use.
 moved_twin   NEW has the edge with the student or the teacher replaced by a name twin (same first three
              name tokens, «ابن» read as «بن»): the edge moved between a synthesis row and its base row
 moved_name   NEW has the edge with one end replaced by another row of the same first two tokens
 moved_alias  NEW has the edge with one end replaced by a row whose core shares two or more telling
              words (three letters or more, not بن/ابو/عبد/الله …) with the old end's core: a kunya-section
              row («ابو خيثمه زهير بن حرب») and the man's main row
 layth        the end was Shuʿayb b. al-Layth 8990 and NEW has it on al-Layth 4727
 other        none of these
Prints counts (edges, hop instances) and the 'other' list by hops.
Usage: python remclass.py BASE NEW [K]"""
import json, sys, collections, re, unicodedata
base_f, new_f = sys.argv[1], sys.argv[2]
K = int(sys.argv[3]) if len(sys.argv) > 3 else 40
def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()
rows = [json.loads(l) for l in open('tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
LEAD = re.compile(r'^[\s\d٠-٩\-–•\[\]()]*(?:[خمدتسقعبكنرفصليهزج٤4]{1,4}\s+){0,8}(?:[خمدتسقعبكنرفصليهزج٤4]{1,4})?\s*[:：]?\s*[-–]?\s*')
import os
os.environ.setdefault('G12_RULES', 'T,C,J,E,L,K,A,M,S')
_src = open('graph_rebuild_g12.py', encoding='utf-8').read()
_g = {'__name__': 'remclass'}
exec(compile(_src[:_src.index('def candidates(')], 'g12_head', 'exec'), _g)
CORES = _g['cores']
def key(i, n):
    t = [x.replace('ابن', 'بن') for x in (CORES[i] or '').split()]
    t = [x[2:] if x.startswith('ال') and len(x) > 3 else x for x in t]
    return tuple(t[:n]) if len(t) >= n else None
K3 = collections.defaultdict(set); K2 = collections.defaultdict(set)
for i in range(len(rows)):
    k = key(i, 3)
    if k: K3[k].add(i)
    k = key(i, 2)
    if k: K2[k].add(i)
def sib(i, D, n):
    k = key(i, n)
    return (D.get(k, set()) - {i}) if k else set()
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
TEACH_OF_IN_G = collections.defaultdict(set); STUD_OF_IN_G = collections.defaultdict(set)
for (a, b) in G:
    TEACH_OF_IN_G[b].add(a)       # students of teacher b in NEW
    STUD_OF_IN_G[a].add(b)        # teachers of student a in NEW
_DT = {}
_NOT = {'بن', 'ابن', 'ابو', 'ام', 'ابي', 'بنت', 'عبد', 'الله', 'الرحمن', 'رحمن'}
def dtok(i):
    if i not in _DT:
        _DT[i] = {x[2:] if x.startswith('ال') and len(x) > 3 else x for x in (CORES[i] or '').split()} - _NOT
        _DT[i] = {x for x in _DT[i] if len(x) >= 3}
    return _DT[i]
cls = collections.defaultdict(list)
for e in B - G:
    if hop[e] == 0: continue
    s, t = e
    if (8990 in e) and ((4727, t) in G if s == 8990 else (s, 4727) in G):
        cls['layth'].append(e); continue
    if any((x, t) in G for x in sib(s, K3, 3)) or any((s, x) in G for x in sib(t, K3, 3)):
        cls['moved_twin'].append(e); continue
    if any((x, t) in G for x in sib(s, K2, 2)) or any((s, x) in G for x in sib(t, K2, 2)):
        cls['moved_name'].append(e); continue
    if any(x != s and len(dtok(x) & dtok(s)) >= 2 for x in TEACH_OF_IN_G.get(t, ())) or \
       any(x != t and len(dtok(x) & dtok(t)) >= 2 for x in STUD_OF_IN_G.get(s, ())):
        cls['moved_alias'].append(e); continue
    cls['other'].append(e)
tot = sum(hop[e] for v in cls.values() for e in v)
print(f'removed & attested: {sum(len(v) for v in cls.values())} edges, {tot} hops')
for c in ('moved_twin', 'moved_name', 'moved_alias', 'layth', 'other'):
    v = cls[c]
    print(f'  {c:11s} {len(v):5d} edges {sum(hop[e] for e in v):6d} hops')
def nm(i): return (rows[i].get('header') or '')[:34].replace('\n', ' ')
print(f'--- other, top {K} by hops')
for e in sorted(cls['other'], key=lambda e: -hop[e])[:K]:
    print(f'{hop[e]:5d}  {e[0]} «{nm(e[0])}» -> {e[1]} «{nm(e[1])}»')
