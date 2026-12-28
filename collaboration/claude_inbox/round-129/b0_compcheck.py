"""b0_compcheck: a label-free check of b0_sigs2.py's body cuts. For every unit whose matn start moved,
filled or emptied under the cuts (Six Books, Musnad, Ibn Ḥibbān), it asks whether the unit's own bound
Companion is named within the 200 characters before the matn start (or its first 40), in the old body and
in the cut body. "gain" = only the new start names it, "loss" = only the old one did. The Companion
name is the first word (two for «عبد / أبو / أم / ابن», «عبد الله بن X» or «ابن X» for ʿAbd Allāh) of
the Tahdhīb header. A bound Companion can itself come from foreign text, so this is a proxy, not a gate.
Run in the staged e16 folder with b0_sigs2.py. Output: stdout (b0_compcheck.txt); b0_compcheck_sum.py
totals it."""
import json, re, sys, random
from collections import Counter, defaultdict
sys.argv = ['x']
import importlib.util
sp = importlib.util.spec_from_file_location('b2', 'b0_sigs2.py'); b2 = importlib.util.module_from_spec(sp); sp.loader.exec_module(b2)
cs = b2.cs; N = cs.fus.norm
rows = [json.loads(l) for l in open('tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
CODES = re.compile(r'^\s*(?:[٠-٩0-9]+\s*-\s*)?(?:(?:[\u0621-\u064a٠-٩]{1,3}\s+){0,8}[\u0621-\u064a٠-٩]{1,3}\s*:\s*)?')
def keys(uid):
    if uid is None or uid >= len(rows): return None
    h = N(rows[uid].get('header') or ''); h = CODES.sub('', h, count=1)
    t = re.findall(r'[\u0621-\u064a]+', h)
    if not t: return None
    if t[0] == 'عبد' and len(t) > 3 and t[1] == 'الله' and t[2] == 'بن': return ['عبد الله بن ' + t[3], 'ابن ' + t[3]]
    if t[0] in ('عبد', 'ابو', 'ام', 'ابن', 'ابي') and len(t) > 1:
        k = [t[0] + ' ' + t[1]]
        if t[0] == 'ابو': k.append('ابي ' + t[1])
        return k
    return [t[0]]
fused6 = json.load(open('six_books_fused_v66.json', encoding='utf-8'))
fusedN = json.load(open('item6_books_fused_v6.json', encoding='utf-8'))
fusedA = json.load(open('musnad_ahmad_scored_v9.json', encoding='utf-8'))
res = Counter(); ex = defaultdict(list)
def win(nb, m):
    m = m.strip(' .')
    if not m: return ''
    i = nb.find(m[:30])
    return nb[max(0, i - 200): i + 40] if i >= 0 else m[:40]
def look(book, num, body, chains):
    bb, pc, _ = b2.precut(book, body)
    if not pc: return
    mo, mn = cs.matn_of_v2(body), cs.matn_of_v2(bb + ' .')
    a, b = mo.strip(' .'), mn.strip(' .')
    k = '+'.join(sorted(set(pc)))
    if not b and a: c = 'emptied'
    elif not a and b: c = 'filled'
    elif a.startswith(b[:30]) or b.startswith(a[:30]): c = 'same_start'
    else: c = 'start_moved'
    if c == 'same_start':
        res[(k, c)] += 1; return
    ks = keys(cs.companion_of(chains))
    if not ks:
        res[(k, c, 'nocomp')] += 1; return
    wo, wn = win(N(body), mo), win(N(bb + ' .'), mn)
    ho = any(x in wo for x in ks); hn = any(x in wn for x in ks)
    res[(k, c, 'old' if ho else '-', 'new' if hn else '-')] += 1
    ex[(k, c, ho, hn)].append((book, num, ks[0], a[:100], b[:100]))
for book in cs.fus.BOOKS:
    fu = fused6['units'][book]
    for u, body in zip(fu, cs.six_bodies(book, fu)):
        look(book, u['num'], body, u.get('bound_chains') or [])
rawA, seen = {}, {}
for l in open('musnad_units.jsonl', encoding='utf-8'):
    u = json.loads(l); n = u['num']; seen[n] = seen.get(n, 0) + 1
    rawA[str(n) if seen[n] == 1 else f'{n}#{seen[n]}'] = u['body']
for u in fusedA['units']['ahmad']:
    if u.get('continuation'): continue
    look('ahmad', u['num'], rawA.get(u['num'], ''), u.get('bound_chains') or [])
raw = {}
for l in open('item6_units_ibn_hibban_prod.jsonl', encoding='utf-8'):
    u0 = json.loads(l); raw[u0['seq']] = u0['body']
for u in fusedN['units']['ibn_hibban']:
    if u.get('sludge'): continue
    look('ibn_hibban', u['seq'], raw.get(u['seq'], ''), u.get('bound_chains') or [])
for k, v in sorted(res.items()): print(k, v)
rng = random.Random(13)
for key in sorted(ex):
    if key[2] and not key[3] and len(ex[key]) >= 1:
        print('\n###### old-has new-lacks', key[:2], len(ex[key]))
        for r in rng.sample(ex[key], min(4, len(ex[key]))): print(' ', r)