"""Rank 4 closing re-measure: Rank 1's gate instrument (daraqutni_eval2)
re-run verbatim on the enlarged corpus — Six Books v53 + Musnad Ahmad.
Evaluable = an erring-side unit and a correct-side unit (student directly
above the case hub in a fully-bound chain) whose matns pair at content
Jaccard >= 0.45. Six-Books-only count recomputed on v53 for comparison
(Rank 1 reported 4/92 on v51)."""
import json, re, sys
import importlib.util
from matn_diff3 import detect, toks, content
spec = importlib.util.spec_from_file_location('fus', 'six_books_fusion10.py')
fus10 = importlib.util.module_from_spec(spec); sys.argv = ['x']
spec.loader.exec_module(fus10)

def matn_of(body):
    body = fus10.norm(body)
    last_end = 0
    for m in fus10.CHAIN_RE.finditer(body[:1400]):
        last_end = max(last_end, m.end())
    return re.sub(r'^(?:قال\s*)?["“]?', '', body[last_end:].strip(' ،'))

f6 = json.load(open('six_books_fused_v53.json', encoding='utf-8'))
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
unit_ct = {k: content(toks(u['matn'])) for k, u in unit_by.items()}
frozen = [json.loads(l) for l in open('daraqutni_eval_frozen.jsonl', encoding='utf-8')]
ALL = dict(f6['units']); ALL['ahmad'] = fA['units']['ahmad']

def side_units(case, student, books):
    out = []
    for book in books:
        for fu in ALL[book]:
            for ch in fu.get('bound_chains') or []:
                if not ch or any(not isinstance(x, int) for x in ch): continue
                hit = any(ch[p] == case['hub'] and ch[p - 1] == student for p in range(1, len(ch)))
                if hit:
                    mu = unit_by.get((book, fu['num']))
                    if mu: out.append({'book': book, 'num': fu['num'], 'matn': mu['matn'],
                                       'best_single': fu.get('best_single') or 0,
                                       'ct': unit_ct[(book, fu['num'])]})
                    break
    return out

def run(books):
    stats = {'cases': 0, 'evaluable': 0}
    det = []
    for case in frozen:
        stats['cases'] += 1
        em = side_units(case, case['erring'], books)
        cm = []
        for c in case['correct_side']: cm += side_units(case, c, books)
        if not em or not cm: continue
        best = None
        for e in em:
            for c in cm:
                j = len(e['ct'] & c['ct']) / max(1, len(e['ct'] | c['ct']))
                if best is None or j > best[0]: best = (j, e, c)
        if best is None or best[0] < 0.45: continue
        stats['evaluable'] += 1
        det.append({'case': case['case'], 'jaccard': round(best[0], 3),
                    'erring_unit': (best[1]['book'], best[1]['num']),
                    'correct_unit': (best[2]['book'], best[2]['num'])})
    return stats, det
s6, d6 = run(list(f6['units']))
s7, d7 = run(list(ALL))
print('six books (v53):', s6)
print('seven books:', s7)
for d in d7: print(d)
