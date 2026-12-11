"""Contradiction audit of tt_entity_map binds, v2 (Gemini r85 audit pt 3).
Parses name chains positionally after stripping the «NUM - SIGLA:» prefix.
Rejects a bind on: R0 ism (عبد-merged), R1 grandfather (token after the
second بن), R2 kunya (first أبو/أم not preceded by بن)."""
import json, re
from daraq_bind import rows, toks

STOP = {'تمييز', 'فصل', 'الكنى', 'الأسماء'}
SIGLA = {'خ', 'م', 'د', 'س', 'ت', 'ق', 'ع', 'خت', 'مق', 'عس', 'بخ', 'خد', 'مد', 'ي', 'ص', 'ر', 'ف', 'سي', 'ل', 'عه', '٤'}
def head_tokens(header):
    head = (header or '').split('،')[0]
    if ':' in head:
        pre = head.split(':', 1)[0]
        if len(pre) <= 20 and any(c.isdigit() for c in pre):
            head = head.split(':', 1)[1]
    t = toks(head)
    while t:
        tok = t[0].strip('():-• ')
        if tok in STOP or tok in SIGLA or len(tok) <= 1 or any(c.isdigit() for c in tok):
            t = t[1:]
        else:
            break
    return t
def parse(header):
    t = head_tokens(header)
    # عبد-merge the ism
    if t and t[0] == 'عبد' and len(t) > 1:
        ism, rest = 'عبد' + t[1], t[2:]
    elif t:
        ism, rest = t[0], t[1:]
    else:
        ism, rest = None, []
    father = grandfather = None
    if len(rest) >= 2 and rest[0] in ('بن', 'ابن'):
        father = rest[1]
        if len(rest) >= 4 and rest[2] in ('بن', 'ابن'): grandfather = rest[3]
        elif len(rest) >= 3 and rest[2] in ('بن', 'ابن'): grandfather = None
    kunya = None
    allt = toks(header or '')
    for i, tok in enumerate(allt):
        if tok in ('أبو', 'أبا', 'أم') and (i == 0 or allt[i - 1] not in ('بن', 'ابن')):
            if i + 1 < len(allt): kunya = allt[i + 1]
            break
    chain = [ism] + [x for x in rest if x not in ('بن', 'ابن')]
    return {'ism': ism, 'father': father, 'grandfather': grandfather, 'kunya': kunya,
            'chain': chain}

tt_entries = [json.loads(l) for l in open('tt_entries.jsonl', encoding='utf-8')]
emap = {int(k): v for k, v in json.load(open('tt_entity_map.json', encoding='utf-8')).items()}
rejected = {}
for tt_idx, ent in emap.items():
    if ent is None: continue
    a = parse(tt_entries[tt_idx]['header']); b = parse(rows[ent].get('header') or '')
    reasons = []
    if a['ism'] and b['ism'] and a['ism'] != b['ism']: reasons.append('R0_ism')
    if (a['grandfather'] and b['grandfather'] and a['grandfather'] != b['grandfather']
            and a['grandfather'] not in b['chain'] and b['grandfather'] not in a['chain']):
        reasons.append('R1_grandfather')
    if a['kunya'] and b['kunya'] and a['kunya'] != b['kunya']: reasons.append('R2_kunya')
    if reasons: rejected[tt_idx] = {'entity': ent, 'reasons': reasons}
print('binds audited:', sum(1 for v in emap.values() if v is not None), '| rejected:', len(rejected))
from collections import Counter
print(Counter(r for v in rejected.values() for r in v['reasons']))
json.dump(rejected, open('tt_bind_rejected.json', 'w', encoding='utf-8'), ensure_ascii=False)
# known-bad check
for target, bad_tt in ((9741, 3931), (3461, 4273)):
    print('known-bad tt', bad_tt, '-> rejected:', bad_tt in rejected)
