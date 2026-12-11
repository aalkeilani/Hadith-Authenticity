#!/usr/bin/env python3
"""Entity-ID linker v2 (round 20, issue 4).

v1 failed: shuhrah_index holds only kunya/nisba/laqab tokens — ism tokens
(سفيان، قتادة، شعبة) were never indexed, and nisba tokens map to dozens of
entries. v2 binds against a header name-core index (every entry's name
tokens), with tabaqa feasibility filters; shuhrah only as tiebreak.

Binds: PAIR/GLOBAL_EXCEPT_PAIR scope names in tahdhib_merged_v21.jsonl,
teacher names in sama_merged.jsonl, peer names in bt_merged.jsonl.
Writes tahdhib_merged_v22.jsonl + updated stream files (in place).
"""
import json, re
from collections import Counter

rows = [json.loads(l) for l in open('tahdhib_merged_v21.jsonl', encoding='utf-8')]
by_entry = {}
for i, r in enumerate(rows):
    by_entry.setdefault(r['entry'], []).append(i)

NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
CODES = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')

def name_core(header):
    h = header.strip()
    h = NUM.sub('', h)
    h = CODES.sub('', h).strip()
    h = h.split('،')[0]
    h = re.split(r'\s+(وهو|وكان|قال|حدث|روى)\s+', h)[0]
    return h.strip()

def toks(s):
    if not s:
        return set()
    s = re.sub(r'[،.:؛()]', ' ', s)
    return {t for t in s.split() if len(t) > 1 and t not in ('بن', 'ابن', 'أبو', 'ابي')}

def tabaqa_of(r):
    tq = r.get('taqrib') or {}
    t = tq.get('tabaqa')
    return t if isinstance(t, int) else None

# header index: entry -> (name tokens, tabaqa)
HDR = {}
for e, idxs in by_entry.items():
    r = rows[idxs[0]]
    HDR[e] = (toks(name_core(r.get('header', ''))), tabaqa_of(r))

shuhrah = json.load(open('shuhrah_index.json', encoding='utf-8'))

def bind(name, narrator_entry, mode):
    ntoks = toks(name)
    if not ntoks:
        return None, 'EMPTY'
    nrow = rows[by_entry[narrator_entry][0]] if narrator_entry in by_entry else None
    nt = tabaqa_of(nrow) if nrow else None
    scored = []
    for e, (htoks, ct) in HDR.items():
        if e == narrator_entry or not htoks:
            continue
        inter = len(ntoks & htoks)
        if inter == 0:
            continue
        score = inter / len(ntoks)
        if score < 0.6:
            continue
        if nt is not None and ct is not None:
            if mode == 'teacher' and not (ct < nt and nt - ct <= 4):
                continue
            if mode == 'peer' and abs(ct - nt) > 1:
                continue
        # shuhrah tiebreak evidence
        sh = any(t in shuhrah and e in [str(x) for x in shuhrah[t]] for t in ntoks)
        scored.append((score, sh, e))
    if not scored:
        return None, 'NO_CANDIDATE'
    scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
    top = scored[0]
    if len(scored) > 1 and scored[1][0] == top[0] and scored[1][1] == top[1]:
        return None, 'AMBIGUOUS'
    if top[0] >= 0.99:
        return top[2], 'EXACT'
    return top[2], 'BEST_MATCH'

stats = Counter()
for r in rows:
    for g in r.get('groups', []):
        if g.get('scope_kind') in ('PAIR', 'GLOBAL_EXCEPT_PAIR'):
            name = g.get('scope_teacher') or g.get('scope_teacher_name')
            if name:
                bid, how = bind(name, r['entry'], 'teacher')
                g['scope_teacher_id'] = bid
                g['bind'] = how
                stats['pair_' + how] += 1

sama = [json.loads(l) for l in open('sama_merged.jsonl', encoding='utf-8')]
for s in sama:
    if s.get('teacher_name'):
        bid, how = bind(s['teacher_name'], s['entry'], 'teacher')
        s['teacher_id'] = bid
        s['bind'] = how
        stats['sama_' + how] += 1

bt = [json.loads(l) for l in open('bt_merged.jsonl', encoding='utf-8')]
for b in bt:
    if b.get('over_student_name'):
        bid, how = bind(b['over_student_name'], b['entry'], 'peer')
        b['over_student_id'] = bid
        b['bind'] = how
        stats['bt_' + how] += 1

with open('tahdhib_merged_v22.jsonl', 'w', encoding='utf-8') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
with open('sama_merged.jsonl', 'w', encoding='utf-8') as f:
    for s in sama:
        f.write(json.dumps(s, ensure_ascii=False) + '\n')
with open('bt_merged.jsonl', 'w', encoding='utf-8') as f:
    for b in bt:
        f.write(json.dumps(b, ensure_ascii=False) + '\n')

bound = sum(v for k, v in stats.items() if k.endswith(('EXACT', 'BEST_MATCH')))
print(dict(stats))
print('bound total:', bound)
# spot checks
for l in open('tahdhib_merged_v22.jsonl', encoding='utf-8'):
    d = json.loads(l)
    if d['entry'] == '2399':
        for g in d.get('groups', []):
            if g.get('scope_kind') == 'PAIR':
                print('2399 PAIR:', g.get('scope_teacher'), '->', g.get('scope_teacher_id'), g.get('bind'))
        break
