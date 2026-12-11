"""Rank 1, step 1b: structural parse of Daraqutni cases.
Per case extract: hub (the narrator اختلف عنه), wahm-marked dissenter spans,
mahfuz-side spans, verdict class. Name binding comes next (step 1c)."""
import json, re
from collections import Counter

cases = [json.loads(l) for l in open('daraqutni_cases.jsonl', encoding='utf-8')]

HUB = re.compile(r'(?:يرويه|رواه|حدث به|يحدث به)\s+([^،؛.\n]{3,60}?)(?:،|؛|\s+واختلف|\s+واختلف عنه)')
DIFF = re.compile(r'و?اختلف عن(?:ه)?\s*(?:عن\s+)?([^،؛.\n]{0,40})')
WAHM = re.compile(r'(ووهم|وهم فيه|وهم في|وهم|اخطا|فاخطا|غلط)')
KHILAF = re.compile(r'(?:وخالفهم|وخالفه|وخالف)\s+([^،؛.\n]{3,60})')
SAWAB = re.compile(r'(على الصواب|رواه الحفاظ|المحفوظ|والصواب|واشبه|الصحيح|اصح)')
NAME_SPLIT = re.compile(r'،| و |؛')

def names_in(span):
    out = []
    for part in NAME_SPLIT.split(span or ''):
        p = part.strip(' .،؛:')
        if 2 <= len(p) <= 45 and len(p.split()) >= 1:
            out.append(p)
    return out

stats = Counter(); recs = []
for c in cases:
    a = c['answer']
    hub = None
    m = HUB.search(a)
    if m: hub = m.group(1).strip()
    has_diff = bool(re.search(r'اختلف عن', a))
    wahm_m = WAHM.search(a)
    kh_m = KHILAF.search(a)
    sawab = SAWAB.search(a)
    stats['total'] += 1
    stats['hub'] += bool(hub)
    stats['diff'] += has_diff
    stats['wahm_word'] += bool(wahm_m)
    stats['khalif_named'] += bool(kh_m)
    stats['sawab_word'] += bool(sawab)
    stats['hub+diff'] += bool(hub) and has_diff
    stats['hub+diff+wahm'] += bool(hub) and has_diff and bool(wahm_m)
    stats['hub+diff+khalif'] += bool(hub) and has_diff and bool(kh_m)
    recs.append({'case': c['case'], 'hub_span': hub, 'has_diff': has_diff,
                 'wahm': bool(wahm_m), 'khalif_span': kh_m.group(1).strip() if kh_m else None,
                 'sawab': bool(sawab)})
print(stats)
with open('daraqutni_parse_stageA.jsonl', 'w', encoding='utf-8') as f:
    for r in recs: f.write(json.dumps(r, ensure_ascii=False) + '\n')
for r in recs[:3]: print(r)
