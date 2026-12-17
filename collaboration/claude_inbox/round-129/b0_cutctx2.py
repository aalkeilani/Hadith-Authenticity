"""b0_cutctx2: for each matn cut that b0_sigs2.py adds (review 127b findings 3-4), a seeded sample (seed 1292,
8 per kind) of the text around the cut point: 70 characters kept | 90 cut. Run on the body-cut matn, as
b0_sigs2.py builds it. Label-free."""
import json, random, sys
from collections import defaultdict
sys.argv = ['x']
import importlib.util
spec = importlib.util.spec_from_file_location('b2', 'b0_sigs2.py')
b2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(b2)
cs, v1 = b2.cs, b2.v1
by = defaultdict(list)
def look(book, num, body):
    if not body:
        return
    bb, pc, _ = b2.precut(book, body)
    m0 = cs.matn_of_v2(bb + ' .') if pc else cs.matn_of_v2(body)
    if book == 'ibn_hibban':
        m0 = b2.REF.sub(' ', m0)
    m1, _ = v1.clean(book, m0)
    end, which = len(m1), None
    for name, books, rx in b2.EXTRA:
        if books is not None and book not in books:
            continue
        for x in rx.finditer(m1):
            if x.start() == 0 and name == 'heading_dhikr':
                continue
            if x.start() < end:
                end, which = x.start(), name
            break
    if which:
        by[which].append((book, num, m1[max(0, end - 70):end], m1[end:end + 90]))
f6 = json.load(open('six_books_fused_v66.json', encoding='utf-8'))
fa = json.load(open('musnad_ahmad_scored_v9.json', encoding='utf-8'))
fn = json.load(open('item6_books_fused_v6.json', encoding='utf-8'))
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
        u0 = json.loads(l); raw[u0['seq']] = u0['body']
    for u in fn['units'][b]:
        look(b, str(u['seq']), '' if u.get('sludge') else raw.get(u['seq'], ''))
rng = random.Random(1292)
with open('b0_cutctx2.txt', 'w', encoding='utf-8', newline='\n') as f:
    f.write('Matn cuts added by b0_sigs2.py (review 127b findings 3-4): 8 per kind, seed 1292. kept | cut.\n')
    for k in sorted(by):
        f.write(f'\n== {k}: {len(by[k])} units\n')
        for book, num, a, c in sorted(rng.sample(by[k], min(8, len(by[k])))):
            f.write(f'{book} {num}\n   ...{a.replace(chr(10), " / ")} | {c.replace(chr(10), " / ")}\n')