#!/usr/bin/env python3
"""Step 1: rebuild teacher/student lists keyed by row_uid.

Spans are re-located in the normalized book text: unique-occurrence anchors
first, then monotone fill between anchors (row order = book order), with
alternate header keys for kunya-first / short headers. Lists are extracted
from the روى عن / روى عنه zones of each span and bound to row_uids with
name overlap + era compatibility against the owner row.
"""
import json, re, unicodedata, bisect
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

pages = [json.loads(l) for l in open('tahdhib_pages.jsonl', encoding='utf-8')]
pages.sort(key=lambda p: p.get('sequence_num', 0))
book = norm(' '.join(p.get('body', '') for p in pages))
print('book chars:', len(book))

rows = [json.loads(l) for l in open('tahdhib_merged_v33.jsonl', encoding='utf-8')]
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def header_core(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    return re.split(r'[،(]', h)[0].strip()
cores = [header_core(r.get('header') or '') for r in rows]

def all_occ(key):
    out, start = [], 0
    if len(key) < 6:
        return out
    while True:
        p = book.find(key, start)
        if p < 0:
            return out
        out.append(p)
        start = p + 1

def keys_for(i):
    c = cores[i]
    ks = []
    if len(c) >= 8:
        ks.append(c[:34])
    toks = c.split()
    if len(toks) >= 3:
        ks.append(' '.join(toks[:4]))                    # ism + father (+ grandfather)
    if toks and toks[0] in ('ابو', 'ام', 'ابن') and len(toks) >= 4:
        ks.append(' '.join(toks[2:5]))                   # drop kunya
    return [k for k in ks if len(k) >= 8]

occ = {}
for i in range(len(rows)):
    found = []
    for k in keys_for(i):
        found = all_occ(k)
        if found:
            break
    if found:
        occ[i] = found
anchors = {i: ps[0] for i, ps in occ.items() if len(ps) == 1}
print(f'rows with any occurrence: {len(occ)} | unique anchors: {len(anchors)}')
# monotone fill: walk rows in order, keep cursor at last chosen position
pos_of = dict(anchors)
cursor = -1
order = sorted(range(len(rows)))
anchor_positions = sorted(anchors.values())
for i in order:
    if i in pos_of:
        cursor = max(cursor, pos_of[i])
        continue
    ps = occ.get(i, [])
    nxt = [p for p in ps if p >= cursor]
    if nxt:
        pos_of[i] = nxt[0]
        cursor = nxt[0]
located = len(pos_of)
print(f'located after monotone fill: {located}/{len(rows)}')
starts = sorted(pos_of.values())
owner = {p: i for i, p in pos_of.items()}
def span_of(i):
    p = pos_of.get(i)
    if p is None:
        return None
    j = bisect.bisect_right(starts, p)
    end = starts[j] if j < len(starts) else len(book)
    return book[p:end]

TEACH = ('روي عن', 'روى عن')
STUD = ('روي عنه', 'روى عنه')
def zone(span, markers, enders):
    best = None
    for m in markers:
        p = span.find(m)
        if p >= 0 and (best is None or p < best[0]):
            best = (p, p + len(m))
    if best is None:
        return None
    seg = span[best[1]:best[1] + 4000]
    cut = len(seg)
    for e in enders:
        q = seg.find(e)
        if 0 <= q < cut:
            cut = q
    return seg[:cut]
def parse_list(seg):
    if not seg:
        return []
    seg = seg.split('وغيرهم')[0].split('واخرين')[0].split('وآخرين')[0]
    items = []
    for raw in seg.replace('؛', '،').split('،'):
        raw = raw.strip().lstrip('و').strip()
        raw = re.sub(r'^(عن|من)\s+', '', raw)
        if 3 <= len(raw) <= 60 and not any(w in raw for w in ('قال', 'حديث', 'سمعت')):
            items.append(' '.join(raw.split()[:7]))
    return items

# name -> candidate rows via token inverted index
tok2rows = defaultdict(set)
core_toks = []
for i, c in enumerate(cores):
    ct = set(c.split())
    core_toks.append(ct)
    for t in ct:
        tok2rows[t].add(i)
ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165, 9: 180, 10: 200, 11: 225, 12: 250}
def era(r):
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)]
    if d:
        return sorted(d)[len(d) // 2]
    t = (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed')
    return ERA_MU.get(t)
def bind(name, owner_i, role):
    toks = set(norm(name).split())
    if not toks:
        return None
    cand = set()
    for t in toks:
        cand |= tok2rows.get(t, set())
    oe = era(rows[owner_i])
    best, bs = None, 0.0
    for ci in cand:
        if ci == owner_i:
            continue
        ct = core_toks[ci]
        inter = len(toks & ct)
        if not inter:
            continue
        score = inter / max(len(toks), 1)
        if toks <= ct or ct <= toks:
            score += 0.5
        ce = era(rows[ci])
        if oe and ce:
            gap = (oe - ce) if role == 'teacher' else (ce - oe)
            if -25 <= gap <= 75:
                score += 0.4
            elif gap < -60 or gap > 110:
                score -= 0.8
        if score > bs:
            best, bs = ci, score
    return best if bs >= 0.6 else None

graph = {}
stats = {'spans': 0, 'teacher_names': 0, 'student_names': 0, 't_bound': 0, 's_bound': 0}
for i in range(len(rows)):
    sp = span_of(i)
    if sp is None:
        continue
    stats['spans'] += 1
    tz = zone(sp, TEACH, STUD + ('وقال', 'قال ابو', 'قال أبو'))
    sz = zone(sp, STUD, ('وقال', 'قال ابو', 'قال أبو'))
    tnames = parse_list(tz)
    snames = parse_list(sz)
    stats['teacher_names'] += len(tnames)
    stats['student_names'] += len(snames)
    tb = [b for b in (bind(n, i, 'teacher') for n in tnames) if b is not None]
    sb = [b for b in (bind(n, i, 'student') for n in snames) if b is not None]
    stats['t_bound'] += len(tb)
    stats['s_bound'] += len(sb)
    graph[i] = {'teachers': sorted(set(tb)), 'students': sorted(set(sb)),
                'teacher_names': tnames, 'student_names': snames}
print(stats)
json.dump(graph, open('graph_uid.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('graph_uid.json rows:', len(graph))
