"""Rank 1 gate: Daraqutni frozen set vs the v3.2 detector.
The disputed hadith is located in the Six Books by the question's matn
snippet; versions whose chains pass through the case hub via the erring
narrator vs via a correct-side narrator are compared with the detector."""
import json, re
from collections import defaultdict
from matn_diff3 import detect, toks, content

fus = json.load(open('six_books_fused_v51.json', encoding='utf-8'))
matn_units = [json.loads(l) for l in open('matn_units.jsonl', encoding='utf-8')]
unit_by = {(u['book'], u['num']): u for u in matn_units}
frozen = [json.loads(l) for l in open('daraqutni_eval_frozen.jsonl', encoding='utf-8')]

# index units by content tokens for snippet matching
unit_toks = {}
for u in matn_units:
    unit_toks[(u['book'], u['num'])] = content(toks(u['matn']))

def side_matns(case, student):
    """Units whose matn matches the question snippet and whose chain has
    student directly above the case hub."""
    q = content(toks(case['question']))
    if len(q) < 4: return []
    out = []
    for book, arr in fus['units'].items():
        for fu in arr:
            key = (book, fu['num'])
            mu = unit_by.get(key)
            if not mu: continue
            mt = unit_toks[key]
            if not mt: continue
            ov = len(q & mt) / max(1, len(q))
            if ov < 0.30: continue
            for ch in fu.get('bound_chains') or []:
                if not ch or any(not isinstance(x, int) for x in ch): continue
                for p in range(1, len(ch)):
                    if ch[p] == case['hub'] and ch[p - 1] == student:
                        out.append({'book': book, 'num': fu['num'], 'matn': mu['matn'],
                                    'best_single': fu.get('best_single') or 0, 'overlap': ov})
                        break
                else:
                    continue
                break
    return out

stats = {'cases': 0, 'evaluable': 0, 'erring_fired': 0, 'control_fired': 0, 'isnad_baseline_correct': 0}
details = []
for case in frozen:
    stats['cases'] += 1
    em = side_matns(case, case['erring'])
    cm = []
    for c in case['correct_side']:
        cm += side_matns(case, c)
    if not em or not cm:
        continue
    stats['evaluable'] += 1
    em.sort(key=lambda x: -x['best_single']); cm.sort(key=lambda x: -x['best_single'])
    fires = detect(em[0]['matn'], cm[0]['matn'])
    ctrl = detect(cm[0]['matn'], em[0]['matn']) if len(cm) == 1 else detect(cm[0]['matn'], cm[1]['matn']) if len(cm) > 1 else []
    if fires: stats['erring_fired'] += 1
    if ctrl: stats['control_fired'] += 1
    if em[0]['best_single'] < cm[0]['best_single']: stats['isnad_baseline_correct'] += 1
    details.append({'case': case['case'], 'fires': fires, 'control': ctrl,
                    'erring_unit': (em[0]['book'], em[0]['num']), 'correct_unit': (cm[0]['book'], cm[0]['num'])})
print(stats)
json.dump(details, open('daraqutni_eval_details.json', 'w', encoding='utf-8'), ensure_ascii=False)
for d in details[:6]: print(d['case'], '| fires:', d['fires'], '| control:', d['control'])
