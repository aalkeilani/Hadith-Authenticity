#!/usr/bin/env python3
"""Step 1 v2: row_uid teacher/student graph rebuild (fast monotone locator).

Rows 0..10455 are in page order (walk with cursor). Rows 10456.. are the
round-21 recovered block appended at the tail — located by global search and
disambiguated against entry-number neighbors' anchor positions.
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
print('book chars:', len(book), flush=True)

rows = [json.loads(l) for l in open('tahdhib_merged_v33.jsonl', encoding='utf-8')]
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def header_core(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    return re.split(r'[،(]', h)[0].strip()
cores = [header_core(r.get('header') or '') for r in rows]
def key_of(i):
    c = cores[i]
    if len(c) >= 8:
        return c[:34]
    toks = c.split()
    return ' '.join(toks[:5]) if len(' '.join(toks[:5])) >= 8 else None

MAIN = 10456
pos_of = {}
cursor = 0
misses = []
for i in range(min(MAIN, len(rows))):
    k = key_of(i)
    if not k:
        misses.append(i)
        continue
    p = book.find(k, cursor)
    if p < 0:
        p = book.find(k)
    if p >= 0:
        pos_of[i] = p
        if p >= cursor:
            cursor = p
    else:
        misses.append(i)
print(f'main block located: {len(pos_of)}/{MAIN} (misses {len(misses)})', flush=True)
# recovered block: global occurrences, choose nearest to entry-neighbor anchors
by_entry_pos = sorted((int(str(rows[i].get('entry'))), pos_of[i]) for i in pos_of
                      if str(rows[i].get('entry', '')).isdigit())
ent_nums = [e for e, _ in by_entry_pos]
def predicted_pos(entry):
    if not ent_nums:
        return None
    j = bisect.bisect_left(ent_nums, entry)
    cands = [by_entry_pos[x][1] for x in (j - 1, j) if 0 <= x < len(by_entry_pos)]
    return sum(cands) / len(cands) if cands else None
rec_located = 0
for i in range(MAIN, len(rows)):
    k = key_of(i)
    if not k:
        continue
    occ, start = [], 0
    while len(occ) < 10:
        p = book.find(k, start)
        if p < 0:
            break
        occ.append(p)
        start = p + 1
    if not occ:
        continue
    e = str(rows[i].get('entry', ''))
    pred = predicted_pos(int(e)) if e.isdigit() else None
    pos_of[i] = min(occ, key=lambda p: abs(p - pred)) if pred is not None else occ[0]
    rec_located += 1
print(f'recovered block located: {rec_located}/{len(rows) - MAIN}', flush=True)
print(f'TOTAL located: {len(pos_of)}/{len(rows)}', flush=True)

starts = sorted(pos_of.values())
def span_of(i):
    p = pos_of.get(i)
    if p is None:
        return None
    j = bisect.bisect_right(starts, p)
    return book[p:starts[j] if j < len(starts) else len(book)]

TEACH = ('روي عن', 'روى عن')
STUD = ('روي عنه', 'روى عنه')
def zone(span, markers, cap):
    best = None
    for m in markers:
        p = span.find(m)
        if p >= 0 and (best is None or p < best[0]):
            best = (p, p + len(m))
    if best is None:
        return None
    seg = span[best[1]:best[1] + cap]
    cut = len(seg)
    for e in ('وقال', 'قال أبو حاتم', 'قال ابو حاتم', 'قال عبد الرحمن'):
        q = seg.find(e, 600)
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
        raw = re.sub(r'\s+', ' ', raw)
        if 3 <= len(raw) <= 60 and not any(w in raw for w in ('قال', 'حديث', 'سمعت', 'حرف')):
            items.append(' '.join(raw.split()[:7]))
    return items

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
stats = {'spans': 0, 'teacher_names': 0, 'student_names': 0, 't_bound': 0, 's_bound': 0,
         'count_check_rows': 0, 'count_match': 0}
for i in range(len(rows)):
    sp = span_of(i)
    if sp is None:
        continue
    stats['spans'] += 1
    tz = zone(sp, TEACH, 6000)
    sz = zone(sp, STUD, 25000)
    tnames, snames = parse_list(tz), parse_list(sz)
    stats['teacher_names'] += len(tnames)
    stats['student_names'] += len(snames)
    tb = [b for b in (bind(n, i, 'teacher') for n in tnames) if b is not None]
    sb = [b for b in (bind(n, i, 'student') for n in snames) if b is not None]
    stats['t_bound'] += len(tb)
    stats['s_bound'] += len(sb)
    sn = rows[i].get('students_n') or 0
    if sn:
        stats['count_check_rows'] += 1
        if abs(len(snames) - sn) <= max(2, 0.25 * sn):
            stats['count_match'] += 1
    graph[i] = {'teachers': sorted(set(tb)), 'students': sorted(set(sb)),
                'teacher_names': tnames, 'student_names': snames}
print(stats, flush=True)
json.dump(graph, open('graph_uid.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('graph_uid.json rows:', len(graph))
