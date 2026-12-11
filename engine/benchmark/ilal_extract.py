#!/usr/bin/env python3
# ilal_extract.py — Hadith Authenticity Engine
# Role: 'Ilal benchmark stage 1: splits Ibn Abi Hatim's al-'Ilal (al-Humayd ed.) into numbered cases and parses isnad chains (3-9 named narrators) for classification.
# Inputs: ilal_ibn_abi_hatim.txt (Shamela book 1207, from the Drive library).
# Outputs: ilal_cases_stage1.jsonl (2,358 numbered cases; 1,270 with parseable chains).
# Prototype origin: ~/workspace/hadith-library/prototype/ilal_extract.py
#
"""Extract numbered cases + isnads from 'Ilal Ibn Abi Hatim (al-Humayd ed.).
Deterministic stage: case split, chain parse (رواه X عن Y عن ...), verdict text.
Blame attribution is a separate constrained-LLM stage over these shards.
"""
import json, re, unicodedata

raw = open('ilal_ibn_abi_hatim.txt', encoding='utf-8').read()
def clean(s):
    s = re.sub(r'--- \[صفحة [^\]]*\] ---', '\n', s)
    s = re.sub(r'\(¬[٠-٩\d]*\)', '', s)
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = unicodedata.normalize('NFKC', s)
    return s
text = clean(raw)
# case headers: "<num> - وسألت" or "<num> - سألت"
HEAD = re.compile(r'(?:^|\n)\s*([٠-٩\d]{1,4})\s*-\s*(?=(?:و)?سألت|و?سئل)')
def ar2int(s):
    tbl = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
    return int(s.translate(tbl))
parts = []
last = None
for m in HEAD.finditer(text):
    if last is not None:
        parts.append((last[0], text[last[1]:m.start()]))
    last = (ar2int(m.group(1)), m.end())
if last is not None:
    parts.append((last[0], text[last[1]:]))
print('cases found:', len(parts))
# keep the longest monotonically increasing run (the book body; the editor's
# introduction quotes isolated cases with colliding numbers)
best, cur = [], [parts[0]]
for prev, nxt in zip(parts, parts[1:]):
    if nxt[0] > prev[0]:
        cur.append(nxt)
    else:
        if len(cur) > len(best):
            best = cur
        cur = [nxt]
if len(cur) > len(best):
    best = cur
print(f'body run: {len(best)} cases, numbers {best[0][0]}..{best[-1][0]}')
parts = best

CHAIN = re.compile(r'عن حديث رواه\s+(.+?)(?:؛|في |،\s*في|\.\s|\n)', re.S)
cases = []
for num, body in parts:
    m = CHAIN.search(body)
    if not m:
        continue
    chain_txt = ' '.join(m.group(1).split())
    names = [n.strip(' ،.') for n in chain_txt.split(' عن ')]
    names = [n for n in names if n and 'النبي' not in n and 'رسول الله' not in n]
    if not (3 <= len(names) <= 9):
        continue
    verdict = body[m.end():m.end() + 1200]
    cases.append({'case': num, 'chain_names': names, 'chain_raw': chain_txt,
                  'verdict_text': ' '.join(verdict.split())})
print('cases with parseable chains (3-9 hops):', len(cases))
with open('ilal_cases_stage1.jsonl', 'w', encoding='utf-8') as f:
    for c in cases:
        f.write(json.dumps(c, ensure_ascii=False) + '\n')
for c in cases[:3]:
    print('CASE', c['case'], '| chain:', ' <- '.join(c['chain_names']))
    print('   verdict:', c['verdict_text'][:150])
