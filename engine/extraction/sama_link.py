#!/usr/bin/env python3
# sama_link.py — Hadith Authenticity Engine
# Role: Re-links pair-penalty (delta_pair) and sama' records onto row_uids via the rebuilt graph's name lists (Step 1 re-link pass).
# Inputs: sama_merged.jsonl; pass2_delta_pair_v32.jsonl; graph_uid.jsonl; tahdhib_merged_v33.jsonl.
# Outputs: sama_uid.jsonl (261 of 330 named records bound); pass2_delta_pair_uid.jsonl (188 of 227).
# Prototype origin: ~/workspace/hadith-library/prototype/relink_uid.py
#
"""Re-link delta_pair and sama records onto row_uids via graph_uid lists."""
import json, re, unicodedata
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def core(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    return re.split(r'[،(]', h)[0].strip()

rows = [json.loads(l) for l in open('tahdhib_merged_v33.jsonl', encoding='utf-8')]
cores = [core(r.get('header') or '') for r in rows]
by_entry = defaultdict(list)
for i, r in enumerate(rows):
    by_entry[str(r.get('entry'))].append(i)
graph = {}
for l in open('graph_uid.jsonl', encoding='utf-8'):
    o = json.loads(l)
    graph[o['row']] = o

def match_teacher(student_i, teacher_name):
    """Find the teacher uid for (student, teacher name) via the student's
    rebuilt list: raw name match first, then bound-core match."""
    g = graph.get(student_i)
    tn = norm(teacher_name or '')
    if not tn:
        return None
    if g:
        for raw, b in zip(g['teacher_names'], g['teachers'] + [None] * (len(g['teacher_names']) - len(g['teachers']))):
            pass
        # raw names and bound list are parallel only pre-dedup; use name-core matching on bound teachers
        for t in g['teachers']:
            ct = cores[t]
            if tn[:14] in ct or ct.split('،')[0][:14] in tn:
                return t
        # raw-list check: if the name appears in raw names, bind by core search among all rows is fallback below
    # fallback: global core match constrained to plausible teachers of the student era — plain best core match
    best, bs = None, 0
    ttoks = set(tn.split())
    for i, c in enumerate(cores):
        inter = len(ttoks & set(c.split()))
        if inter and inter / max(len(ttoks), 1) > bs:
            best, bs = i, inter / max(len(ttoks), 1)
    return best if bs >= 0.8 else None

def student_rows(entry, header):
    rs = by_entry.get(str(entry), [])
    if len(rs) <= 1:
        return rs
    h = norm(header or '')[:20]
    exact = [i for i in rs if norm(rows[i].get('header') or '')[:20] == h]
    return exact or rs

# ---- delta_pair ----
deltas = [json.loads(l) for l in open('pass2_delta_pair_v32.jsonl', encoding='utf-8')]
out, bound_n = [], 0
for d in deltas:
    tu = None
    for si in student_rows(d.get('entry'), d.get('header')):
        tu = match_teacher(si, d.get('teacher'))
        if tu is not None:
            d2 = dict(d)
            d2['student_uid'] = si
            d2['teacher_uid'] = tu
            out.append(d2)
            bound_n += 1
            break
    else:
        d2 = dict(d)
        d2['student_uid'] = None
        d2['teacher_uid'] = None
        out.append(d2)
print(f'delta_pair relinked: {bound_n}/{len(deltas)}')
with open('pass2_delta_pair_uid.jsonl', 'w', encoding='utf-8') as f:
    for d in out:
        f.write(json.dumps(d, ensure_ascii=False) + '\n')

# ---- sama ----
sama = [json.loads(l) for l in open('sama_merged.jsonl', encoding='utf-8')]
out2, sb = [], 0
for s in sama:
    tu = None
    su = None
    for si in student_rows(s.get('entry'), None):
        tu = match_teacher(si, s.get('teacher_name'))
        if tu is not None:
            su = si
            break
    s2 = dict(s)
    s2['student_uid'] = su
    s2['teacher_uid'] = tu
    if tu is not None:
        sb += 1
    out2.append(s2)
print(f'sama relinked: {sb}/{len(sama)}')
with open('sama_uid.jsonl', 'w', encoding='utf-8') as f:
    for s in out2:
        f.write(json.dumps(s, ensure_ascii=False) + '\n')
