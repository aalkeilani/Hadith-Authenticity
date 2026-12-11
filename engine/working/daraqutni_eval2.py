"""Rank 1 gate v2: pair the two sides' versions by cross-matn similarity.
All Six-Books units whose chain has the erring narrator directly above the
case hub vs units with a correct-side narrator there; pair by content-token
Jaccard >= 0.45 (same hadith, two transmissions)."""
import json
from matn_diff3 import detect, toks, content

fus = json.load(open('six_books_fused_v51.json', encoding='utf-8'))
matn_units = [json.loads(l) for l in open('matn_units.jsonl', encoding='utf-8')]
unit_by = {(u['book'], u['num']): u for u in matn_units}
unit_ct = {(u['book'], u['num']): content(toks(u['matn'])) for u in matn_units}
frozen = [json.loads(l) for l in open('daraqutni_eval_frozen.jsonl', encoding='utf-8')]

def side_units(case, student):
    out = []
    for book, arr in fus['units'].items():
        for fu in arr:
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

stats = {'cases': 0, 'evaluable': 0, 'erring_fired': 0, 'control_fired': 0, 'isnad_baseline_correct': 0}
details = []
for case in frozen:
    stats['cases'] += 1
    em = side_units(case, case['erring'])
    cm = []
    for c in case['correct_side']: cm += side_units(case, c)
    if not em or not cm: continue
    best = None
    for e in em:
        for c in cm:
            j = len(e['ct'] & c['ct']) / max(1, len(e['ct'] | c['ct']))
            if best is None or j > best[0]: best = (j, e, c)
    if best is None or best[0] < 0.45: continue
    j, e, c = best
    stats['evaluable'] += 1
    fires = detect(e['matn'], c['matn'])
    ctrl = detect(c['matn'], e['matn'])
    if fires: stats['erring_fired'] += 1
    if ctrl: stats['control_fired'] += 1
    if e['best_single'] < c['best_single']: stats['isnad_baseline_correct'] += 1
    details.append({'case': case['case'], 'jaccard': round(j, 3), 'fires': fires, 'control': ctrl,
                    'erring_unit': (e['book'], e['num']), 'correct_unit': (c['book'], c['num']),
                    'erring_bs': e['best_single'], 'correct_bs': c['best_single']})
print(stats)
json.dump(details, open('daraqutni_eval_details.json', 'w', encoding='utf-8'), ensure_ascii=False)
for d in details: print(d['case'], '| j', d['jaccard'], '| fires:', [f[0] for f in d['fires']], '| control:', [f[0] for f in d['control']], '| bs e/c:', round(d['erring_bs'], 3), round(d['correct_bs'], 3))
