#!/usr/bin/env python3
"""Bind 'Ilal benchmark chains to Tahdhib rows (two-sided joint binding).

Rules locked in rounds 31-32: kinship tokens resolve from the student's own
header patronymic; interior homonyms scored jointly against BOTH neighbors
(name strength + era compatibility + graph attestation), except attestation
is not allowed to 'repair' the hop the critic ruled LINK_BREAK; the quote
guard requires the supporting quote to mention a chain narrator.
"""
import json, re, unicodedata
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def header_core(h):
    h = NUM.sub('', norm(h))
    h = CD.sub('', h).strip()
    return re.split(r'[،(]', h)[0].strip()

rows = [json.loads(l) for l in open('tahdhib_merged_v33.jsonl', encoding='utf-8')]
cores = [header_core(r.get('header') or '') for r in rows]
core_toks = [set(c.split()) for c in cores]
by_entry = defaultdict(list)
for i, r in enumerate(rows):
    by_entry[str(r.get('entry'))].append(i)
shuhrah = json.load(open('shuhrah_index.json', encoding='utf-8'))
attested = set()
for _l in open('graph_uid.jsonl', encoding='utf-8'):
    _o = json.loads(_l)
    for _t in _o['teachers']:
        attested.add((_o['row'], _t))
    for _s in _o['students']:
        attested.add((_s, _o['row']))
ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165, 9: 180, 10: 200, 11: 225, 12: 250}
def era(r):
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)]
    if d:
        return sorted(d)[len(d) // 2]
    t = (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed')
    return ERA_MU.get(t)
def candidates(name):
    n = norm(name)
    toks = set(n.split())
    out = []
    # shuhrah-first for kunya/laqab-only references (الأعمش، أبو وائل)
    if n in shuhrah:
        for e in shuhrah[n]:
            for i in by_entry.get(str(e), []):
                if str(rows[i].get('entry')):
                    out.append((2.0, i))
    for i, ct in enumerate(core_toks):
        if not ct or not str(rows[i].get('entry')):
            continue
        inter = len(toks & ct)
        if inter and (toks <= ct or ct <= toks or inter >= min(len(toks), 3)):
            out.append((inter / max(len(toks), 1), i))
    out.sort(reverse=True)
    seen, res = set(), []
    for _, i in out:
        if i not in seen:
            seen.add(i)
            res.append(i)
    return res[:6]

KINSHIP = {'ابيه': 'father', 'جده': 'grandfather', 'عمه': 'uncle', 'اخيه': 'brother'}
def father_name(student_core, kind):
    toks = student_core.split()
    # core form: ISM بن FATHER بن GRANDFATHER ...
    try:
        b = toks.index('بن')
    except ValueError:
        return None
    if kind == 'father':
        return ' '.join(toks[b + 1:])
    if kind == 'grandfather':
        rest = toks[b + 1:]
        try:
            b2 = rest.index('بن')
        except ValueError:
            return None
        return ' '.join(rest[b2 + 1:])
    return None

stage1 = {json.loads(l)['case']: json.loads(l) for l in open('ilal_cases_stage1.jsonl', encoding='utf-8')}
classified = [json.loads(l) for l in open('ilal_cases_classified.jsonl', encoding='utf-8')]
out = []
stats = {'cases': 0, 'fully_bound': 0, 'quote_guard_fail': 0, 'kinship_resolved': 0}
for c in classified:
    if not c.get('usable'):
        continue
    s1 = stage1[c['case']]
    names = s1['chain_names']
    # quote guard (round 32 catch 4): quote must mention a chain narrator token
    quote = norm(c.get('quote') or '')
    qtoks = set(quote.split())
    if not any(set(norm(n).split()) & qtoks for n in names):
        stats['quote_guard_fail'] += 1
        continue
    stats['cases'] += 1
    cand = []
    for i, n in enumerate(names):
        nn = norm(n).rstrip('ح')  # trailing ح is a manuscript siglum
        if nn in KINSHIP and i > 0 and cand and cand[i - 1]:
            fn = father_name(cores[cand[i - 1][0]], KINSHIP[nn]) if cand[i - 1] else None
            if fn:
                cand.append(candidates(fn))
                stats['kinship_resolved'] += 1
                continue
        cand.append(candidates(nn))
    # two-sided refinement: pick per position maximizing name score + neighbor era fit + attestation
    blamed = c.get('blamed_student_index')
    bound = [cs[0] if cs else None for cs in cand]
    for i in range(len(names)):
        if not cand[i] or len(cand[i]) == 1:
            continue
        best, best_score = bound[i], -1
        for ci in cand[i]:
            score = 0.0
            e_ci = era(rows[ci])
            for j in (i - 1, i + 1):
                if 0 <= j < len(names) and bound[j] is not None:
                    e_n = era(rows[bound[j]])
                    if e_ci and e_n:
                        gap = (e_n - e_ci) if j == i - 1 else (e_ci - e_n)
                        # j=i-1 is the student (later), j=i+1 the teacher (earlier)
                        if -25 <= gap <= 75:
                            score += 1.0
                        else:
                            score -= 1.5
                    # attestation between ci and neighbor (skip for ruled LINK_BREAK hop)
                    ruled_break = (c.get('category') == 'LINK_BREAK' and blamed is not None
                                   and ((j == i - 1 and blamed == i - 1) or (j == i + 1 and blamed == i)))
                    if not ruled_break and bound[j] is not None:
                        if (bound[j], ci) in attested or (ci, bound[j]) in attested:
                            score += 1.5
            if score > best_score:
                best, best_score = ci, score
        bound[i] = best
    full = all(b is not None for b in bound)
    if full:
        stats['fully_bound'] += 1
    out.append({'case': c['case'], 'mode': c['mode'], 'category': c.get('category'),
                'critic': c.get('critic'), 'blamed_student_index': blamed,
                'chain_names': names, 'bound_rows': bound, 'fully_bound': full,
                'quote': c.get('quote')})
print(stats)
with open('ilal_bound.jsonl', 'w', encoding='utf-8') as f:
    for o in out:
        f.write(json.dumps(o, ensure_ascii=False) + '\n')
print('ilal_bound.jsonl:', len(out))
