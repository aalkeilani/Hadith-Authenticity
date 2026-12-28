"""b0_cutctx: for each b0_sigs cut kind, a seeded sample of units with the text around the cut point
(60 chars kept | 80 chars cut), to read whether a cut ever removes the hadith's own matn. Label-free."""
import json, random, sys
from collections import defaultdict
sys.argv = ['x']
import importlib.util
spec = importlib.util.spec_from_file_location('b0s', 'b0_sigs.py')
b0 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b0)
cs = b0.cs
K = 8
f6 = json.load(open('six_books_fused_v66.json', encoding='utf-8'))
fa = json.load(open('musnad_ahmad_scored_v9.json', encoding='utf-8'))
fn = json.load(open('item6_books_fused_v6.json', encoding='utf-8'))
by = defaultdict(list)
def look(book, num, body):
    if not body:
        return
    m0 = cs.matn_of_v2(body)
    m, cuts = b0.clean(book, m0)
    for c in cuts:
        if c == 'ref':
            continue
        k = len(m)
        # the cut point in m0: the cleaned matn is m0's prefix (after ref removal); find it
        src = b0.REF.sub(' ', m0) if book == 'ibn_hibban' else m0
        p = src.find(m[-30:]) + len(m[-30:]) if m else 0
        by[c].append((book, num, src[max(0, p - 60):p], src[p:p + 80]))
for b in cs.fus.BOOKS:
    for u, body in zip(f6['units'][b], cs.six_bodies(b, f6['units'][b])):
        look(b, u['num'], body)
rawA, seen = {}, {}
for l in open('musnad_units.jsonl', encoding='utf-8'):
    u = json.loads(l); num = u['num']; seen[num] = seen.get(num, 0) + 1
    rawA[str(num) if seen[num] == 1 else f'{num}#{seen[num]}'] = u['body']
for u in fa['units']['ahmad']:
    if not u.get('continuation'):
        look('ahmad', u['num'], rawA.get(u['num'], ''))
for b in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'):
    raw = {}
    for l in open(f'item6_units_{b}_prod.jsonl', encoding='utf-8'):
        u = json.loads(l); raw[u['seq']] = u['body']
    for u in fn['units'][b]:
        look(b, u['seq'], '' if u.get('sludge') else raw.get(u['seq'], ''))
rng = random.Random(1281)
for c in sorted(by):
    xs = by[c]
    print(f'== {c}: {len(xs)} units')
    for book, num, a, z in (xs if len(xs) <= K else rng.sample(xs, K)):
        print(f'  {book} {num}: …{a} ‖ {z}…')
