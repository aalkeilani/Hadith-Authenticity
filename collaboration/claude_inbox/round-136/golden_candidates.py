"""golden_candidates: an unlabelled candidate list for the chain-level binder golden set (review 135, ruling Q3).

Draws 18 chains per slice from all 11 books by the written name only. The binder is imported for its text extraction and
never binds a name here, so the list holds no labels, no row numbers and nothing about what any binder answers.
Run in the staged build folder: python golden_candidates.py OUT.jsonl
"""
import importlib.util
import json
import random
import sys

OUT, PER, SEED = sys.argv[1], 18, 13601
sys.argv = ['x']


def load(path, name):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


B = load('fusion_v49e17.py', 'binder')
mus = load('musnad_fusion13.py', 'mus')
chains = []   # (book, unit index in text order, printed number, chain)
for bk in B.BOOKS:
    for i, (num, body) in enumerate(B.load_units(bk)):
        chains += [(bk, i, str(num), c) for c in B.extract_all_chains(body)]
for i, u in enumerate(map(json.loads, open('musnad_units.jsonl', encoding='utf-8'))):
    chains += [('ahmad', i, str(u['num']), c) for c in B.extract_all_chains(mus.normalize_unit(u['body'][:3000])[0])]
for bk in ('muwatta', 'darimi', 'ibn_khuzayma', 'ibn_hibban'):
    for i, u in enumerate(map(json.loads, open(f'item6_units_{bk}_prod.jsonl', encoding='utf-8'))):
        chains += [(bk, i, str(u.get('num')), c) for c in u.get('chains') or []]

N = B.norm
SLICES = {
    'article': ['الليث', 'المعتمر', 'الحجاج', 'الأشعث', 'الفضيل', 'العباس', 'المبارك', 'الركين', 'الديلم'],
    'cut_header': ['الحميدي', 'أبو إدريس', 'أبي إدريس', 'أبو الطفيل', 'أبي الطفيل', 'أبو إسحاق الفزاري', 'أبي إسحاق الفزاري',
                   'النفيلي', 'الشافعي', 'أبو قلابة', 'أبي قلابة', 'حنش'],
    'synthesis_row': ['الحجاج بن محمد', 'الحجاج بن يوسف', 'حجاج بن محمد', 'الفضيل بن عياض'],
    'neighbour_control': ['سفيان', 'نافع', 'عمرو', 'سعيد المقبري', 'المقبري'],
    'abstention_control': ['أبو نصر', 'أبي نصر', 'عمر بن حفص', 'أبو السائب', 'أبي السائب'],
}
rng, out, seen = random.Random(SEED), [], set()
for name, forms in SLICES.items():
    # one queue per written form, taken in turn, so that a frequent name does not fill the slice
    queues = []
    for f in sorted({N(f) for f in forms}):
        q = [(bk, i, num, c, k) for bk, i, num, c in chains for k, m in enumerate(c) if N(m) == f and len(c) >= 3]
        queues.append(rng.sample(q, min(PER, len(q))))
    if name == 'abstention_control':   # Ibn Hibban's own teachers, the collector's end
        q = [(bk, i, num, c, 0) for bk, i, num, c in chains if bk == 'ibn_hibban' and len(c) >= 3]
        queues.append(rng.sample(q, PER))
    got = 0
    while got < PER and any(queues):
        for q in queues:
            while q and got < PER:
                bk, i, num, c, k = q.pop()
                if (bk, i, k) in seen:
                    continue
                seen.add((bk, i, k))
                out.append({'case_id': len(out) + 1, 'slice': name, 'book': bk, 'unit_index': i, 'num': num,
                            'chain': c, 'pos': k, 'mention': c[k]})
                got += 1
                break
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    for r in out:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print(len(chains), 'chains;', {s: sum(r['slice'] == s for r in out) for s in SLICES}, 'books', sorted({r['book'] for r in out}))
