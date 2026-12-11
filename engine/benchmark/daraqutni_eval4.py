"""Rank 5 stage 3: Daraqutni gate re-measure on the stage-1 corpus
(six_books_fused_v56 + musnad_ahmad_scored v49e4 stack), Rank-1
instrument lineage (daraqutni_eval3) with the round-88 protocol change:
matn pairing by STEM content Jaccard (root/lemma alignment) replacing
surface Jaccard; surface counts recomputed alongside for decomposition.
Detector fires on evaluable pairs are dumped for Stage-B adjudication."""
import json, re, sys
import importlib.util
from matn_diff3 import detect, toks, content
from stemmer import stem as _stem
spec = importlib.util.spec_from_file_location('fus', 'six_books_fusion10.py')
fus10 = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus10)

def matn_of(body):
    body = fus10.norm(body)
    last_end = 0
    for m in fus10.CHAIN_RE.finditer(body[:1400]):
        last_end = max(last_end, m.end())
    return re.sub(r'^(?:قال\s*)?["“]?', '', body[last_end:].strip(' ،'))

def stem_content(matn):
    out = set()
    for t in toks(matn):
        st = _stem(t)
        if len(st) >= 3: out.add(st)
    return out

f6 = json.load(open('six_books_fused_v56.json', encoding='utf-8'))
fA = json.load(open('musnad_ahmad_scored.json', encoding='utf-8'))
matn_units = [json.loads(l) for l in open('matn_units.jsonl', encoding='utf-8')]
unit_by = {(u['book'], u['num']): u for u in matn_units}
rawA = {}
for l in open('musnad_units.jsonl', encoding='utf-8'):
    u = json.loads(l)
    rawA.setdefault(str(u['num']), u['body'])
for u in fA['units']['ahmad']:
    if u.get('continuation'): continue
    body = rawA.get(u['num'], '')[:3000]
    unit_by[('ahmad', u['num'])] = {'book': 'ahmad', 'num': u['num'],
                                    'matn': matn_of(body) if body else ''}
unit_surf = {k: content(toks(u['matn'])) for k, u in unit_by.items()}
unit_stem = {k: stem_content(u['matn']) for k, u in unit_by.items()}
frozen = [json.loads(l) for l in open('daraqutni_eval_frozen.jsonl', encoding='utf-8')]
ALL = dict(f6['units']); ALL['ahmad'] = fA['units']['ahmad']

def side_units(case, student, books, cts):
    out = []
    for book in books:
        for fu in ALL[book]:
            for ch in fu.get('bound_chains') or []:
                if not ch or any(not isinstance(x, int) for x in ch): continue
                hit = any(ch[p] == case['hub'] and ch[p - 1] == student for p in range(1, len(ch)))
                if hit:
                    mu = unit_by.get((book, fu['num']))
                    if mu: out.append({'book': book, 'num': fu['num'], 'matn': mu['matn'],
                                       'ct': cts[(book, fu['num'])]})
                    break
    return out

def run(books, cts):
    stats = {'cases': 0, 'evaluable': 0}
    det = []
    for case in frozen:
        stats['cases'] += 1
        em = side_units(case, case['erring'], books, cts)
        cm = []
        for c in case['correct_side']: cm += side_units(case, c, books, cts)
        if not em or not cm: continue
        best = None
        for e in em:
            for c in cm:
                j = len(e['ct'] & c['ct']) / max(1, len(e['ct'] | c['ct']))
                if best is None or j > best[0]: best = (j, e, c)
        if best is None or best[0] < 0.45: continue
        stats['evaluable'] += 1
        det.append({'case': case['case'], 'jaccard': round(best[0], 3),
                    'erring_unit': [best[1]['book'], best[1]['num']],
                    'correct_unit': [best[2]['book'], best[2]['num']],
                    'erring_matn': best[1]['matn'][:600],
                    'correct_matn': best[2]['matn'][:600]})
    return stats, det

for mode, cts in (('surface', unit_surf), ('stem', unit_stem)):
    s6, _ = run(list(f6['units']), cts)
    s7, d7 = run(list(ALL), cts)
    print(f'{mode}: six books {s6} | seven books {s7}')
    if mode == 'stem':
        json.dump(d7, open('daraqutni_gate_pairs.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        for d in d7: print('  pair:', d['case'], d['erring_unit'], 'x', d['correct_unit'], 'J =', d['jaccard'])
