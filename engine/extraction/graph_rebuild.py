#!/usr/bin/env python3
# graph_rebuild.py — Hadith Authenticity Engine
# Role: Checkpointed row_uid transmission-graph rebuild (Step 1, final form): locates entry spans, extracts teacher/student name lists, binds names to rows with era gating and the kunya-prefix guard. Consumes the death-fixed v33f rows and the merged repaired spans.
# Inputs: tahdhib_merged_v33f.jsonl; tahdhib_pages.jsonl; spans_merged.json.
# Outputs: graph_uid3.jsonl (per-row bound teacher/student row ids + raw name lists).
# Prototype origin: ~/workspace/hadith-library/prototype/graph_rebuild5.py
#
"""Step 1 v3: checkpointed row_uid graph rebuild.
Stage A: locate spans (30-char key + fallbacks) -> spans.json.
Stage B: extract + bind in chunks of 400 rows -> graph_uid3.jsonl (append,
resumable: rows already present are skipped).
"""
import json, re, os, sys, unicodedata, bisect
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

rows = [json.loads(l) for l in open('tahdhib_merged_v33f.jsonl', encoding='utf-8')]
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def header_core(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    return re.split(r'[،(]', h)[0].strip()
cores = [header_core(r.get('header') or '') for r in rows]

if not os.path.exists('spans.json'):
    pages = [json.loads(l) for l in open('tahdhib_pages.jsonl', encoding='utf-8')]
    pages.sort(key=lambda p: p.get('sequence_num', 0))
    book = norm(' '.join(p.get('body', '') for p in pages))
    json.dump({'book_len': len(book)}, open('spans_meta.json', 'w'))
    def keys_of(i):
        c = cores[i]
        ks = []
        if len(c) >= 8:
            ks.append(c[:30])
        toks = c.split()
        if len(toks) >= 3:
            ks.append(' '.join(toks[:4]))
        if toks and toks[0] in ('ابو', 'ام', 'ابن') and len(toks) >= 4:
            ks.append(' '.join(toks[2:6]))
        return [k for k in dict.fromkeys(ks) if len(k) >= 8]
    MAIN = 10456
    pos_of = {}
    cursor = 0
    for i in range(min(MAIN, len(rows))):
        for k in keys_of(i):
            p = book.find(k, cursor)
            if p < 0:
                p = book.find(k)
            if p >= 0:
                pos_of[i] = p
                if p >= cursor:
                    cursor = p
                break
    print(f'main block located: {len(pos_of)}/{MAIN}', flush=True)
    by_entry_pos = sorted((int(str(rows[i].get('entry'))), pos_of[i]) for i in pos_of
                          if str(rows[i].get('entry', '')).isdigit())
    ent_nums = [e for e, _ in by_entry_pos]
    def predicted_pos(entry):
        j = bisect.bisect_left(ent_nums, entry)
        cands = [by_entry_pos[x][1] for x in (j - 1, j) if 0 <= x < len(by_entry_pos)]
        return sum(cands) / len(cands) if cands else None
    rec = 0
    for i in range(MAIN, len(rows)):
        done = False
        for k in keys_of(i):
            occ, start = [], 0
            while len(occ) < 10:
                p = book.find(k, start)
                if p < 0:
                    break
                occ.append(p)
                start = p + 1
            if occ:
                e = str(rows[i].get('entry', ''))
                pred = predicted_pos(int(e)) if e.isdigit() else None
                pos_of[i] = min(occ, key=lambda p: abs(p - pred)) if pred is not None else occ[0]
                rec += 1
                done = True
                break
    print(f'recovered located: {rec}/{len(rows) - MAIN} | TOTAL: {len(pos_of)}/{len(rows)}', flush=True)
    json.dump({str(k): v for k, v in pos_of.items()}, open('spans.json', 'w'))
else:
    print('spans.json exists — skipping stage A', flush=True)

# ---- stage B ----
pages = [json.loads(l) for l in open('tahdhib_pages.jsonl', encoding='utf-8')]
pages.sort(key=lambda p: p.get('sequence_num', 0))
book = norm(' '.join(p.get('body', '') for p in pages))
pos_of = {int(k): v for k, v in json.load(open('spans.json', encoding='utf-8')).items()}
for _fn in ('spans_repaired.json', 'spans_repaired2.json'):
    if os.path.exists(_fn):
        for _k, _v in json.load(open(_fn, encoding='utf-8')).items():
            if _v is not None:
                pos_of[int(_k)] = _v
print('spans after repair merge:', len(pos_of), flush=True)
starts = sorted(pos_of.values())
def span_of(i):
    p = pos_of.get(i)
    if p is None:
        return None
    j = bisect.bisect_right(starts, p)
    return book[p:starts[j] if j < len(starts) else len(book)]

done = set()
if os.path.exists('graph_uid3.jsonl') and '--fresh' not in sys.argv:
    for l in open('graph_uid3.jsonl', encoding='utf-8'):
        done.add(json.loads(l)['row'])
print(f'stage B resume: {len(done)} rows already done', flush=True)

TEACH = ('روي عن', 'روى عن')
STUD = ('روي عنه', 'روى عنه')
def zone(span, markers, cap, end_markers):
    best = None
    for m in markers:
        p = span.find(m)
        if p >= 0 and (best is None or p < best[0]):
            best = (p, p + len(m))
    if best is None:
        return None
    # header-block guard: the list marker must precede the span's first
    # verdict block (or sit within 12k chars) — hub entries carry long
    # teacher lists before their student marker, so an absolute guard
    # kills exactly the hubs; a marker buried past the verdicts means a
    # mislocated span.
    first_verdict = min([q for q in (span.find(v) for v in ('وقال', 'قال أبو حاتم', 'قال عبد الرحمن')) if q >= 0] or [10**9])
    if best[0] > 12000 and best[0] > first_verdict:
        return None
    seg = span[best[1]:best[1] + cap]
    cut = len(seg)
    for e in end_markers:
        q = seg.find(e)
        if 0 <= q < cut:
            cut = q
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
def era_of(r):
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)]
    if d:
        return sorted(d)[len(d) // 2]
    t = (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed')
    return ERA_MU.get(t)
ERAS = [era_of(r) for r in rows]
STOP = {'بن', 'ابن', 'ابو', 'ام', 'ال'}
def bind(name, owner_i, role):
    toks = {t for t in norm(name).split() if t not in STOP}
    if not toks:
        return None
    cand = set()
    for t in toks:
        cand |= tok2rows.get(t, set())
    # round-47 kunya-prefix guard: a bare single-ism query must not bind
    # to a compound head (ابو X / ام X / ابن X).
    if len(toks) == 1:
        x = next(iter(toks))
        cand = {ci for ci in cand
                if not (lambda ct: len(ct) >= 2 and ct[0] in ('ابو', 'ام', 'ابن') and ct[1] == x)(cores[ci].split())}
    oe = ERAS[owner_i]
    best, bs = None, 0.0
    for ci in cand:
        if ci == owner_i:
            continue
        ct = core_toks[ci] - STOP
        inter = len(toks & ct)
        if inter < min(2, len(toks)):
            continue
        score = inter / max(len(toks), 1)
        if toks <= (core_toks[ci]) or (core_toks[ci] - STOP) <= toks:
            score += 0.5
        ce = ERAS[ci]
        if oe and ce:
            gap = (oe - ce) if role == 'teacher' else (ce - oe)
            if -25 <= gap <= 75:
                score += 0.4
            elif gap < -60 or gap > 110:
                score -= 0.8
        if score > bs:
            best, bs = ci, score
    return best if bs >= 0.6 else None

todo = [i for i in range(len(rows)) if i in pos_of and i not in done]
print(f'stage B todo: {len(todo)}', flush=True)
with open('graph_uid3.jsonl', 'w' if '--fresh' in sys.argv else 'a', encoding='utf-8') as f:
    for n, i in enumerate(todo):
        sp = span_of(i)
        if sp is None:
            continue
        tnames = parse_list(zone(sp, TEACH, 6000, STUD + ('روي له', 'أخرج له', 'اخرج له')))
        snames = parse_list(zone(sp, STUD, 25000, ('روي له', 'أخرج له', 'اخرج له')))
        tb = sorted({b for b in (bind(nm, i, 'teacher') for nm in tnames) if b is not None})
        sb = sorted({b for b in (bind(nm, i, 'student') for nm in snames) if b is not None})
        f.write(json.dumps({'row': i, 'teachers': tb, 'students': sb,
                            'teacher_names': tnames, 'student_names': snames},
                           ensure_ascii=False) + '\n')
        if n % 400 == 399:
            f.flush()
            print(f'  chunk done: {n + 1}/{len(todo)}', flush=True)
print('stage B complete', flush=True)
