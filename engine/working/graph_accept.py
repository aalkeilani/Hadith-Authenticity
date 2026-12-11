#!/usr/bin/env python3
"""Item 6 acceptance tests on graph_e4.jsonl (entity space)."""
import json
rows = [json.loads(l) for l in open('tahdhib_merged_v45e_clean.jsonl', encoding='utf-8')]
G = {}
for l in open('graph_e4.jsonl', encoding='utf-8'):
    g = json.loads(l); G[g['row']] = g
def find(sub):
    return [i for i, r in enumerate(rows) if sub in (r.get('header') or '')]
def T(a, b):  # a narrates from b (b in a's teachers)
    return b in G[a]['teachers']
am = find('سليمان بن مهران')[0]; amaw = find('محمد بن خازم')[0]
abu_sal = [i for i in find('ذكوان') if 'صالح' in (rows[i].get('header') or '')][0]
print(f"al-A'mash={am} Abu Mu'awiya={amaw} Abu Salih={abu_sal}")
print('TEST 1a Abu Muawiya -> al-A\'mash:', T(amaw, am))
print('TEST 1b al-A\'mash -> Abu Salih:', T(am, abu_sal))
qat = 2398
for nm in ('هشام بن حسان', 'سعيد بن أبي عروبة', 'شعبة بن الحجاج'):
    hits = find(nm)
    if not hits: print('TEST 2', nm, ': NOT FOUND'); continue
    s = hits[0]
    print(f'TEST 2 Qatada({qat}) <- {nm}({s}): qatada-from-him={T(qat, s)} | he-from-qatada={T(s, qat)}')
zero = [e for e in G if not G[e]['teachers'] and not G[e]['students']]
print('TEST 3 zero-edge records:', len(zero), '(Gemini threshold: <100)')
