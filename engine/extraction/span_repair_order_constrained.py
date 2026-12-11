# span_repair_order_constrained.py — Hadith Authenticity Engine
# Role: Span re-location v2 (round 47): order-constrained global header search between a row's nearest trusted located neighbours. The route that recovered Qatada's biography.
# Inputs: tahdhib_pages.jsonl (normalized corpus); spans.json; row headers.
# Outputs: spans_repaired2.json (988 accepted relocations).
# Prototype origin: ~/workspace/hadith-library/prototype/span_repair2.py
#
"""Span re-location v2: order-constrained global header search.

The Shamela TOC lacks entries for many biographies (no Qatada b. Di'ama
title exists), so v1's TOC route under-delivered. v2 searches the
normalized corpus directly for the row's name sequence (ism + father +
grandfather...), constrained to the corpus interval between the row's
nearest trusted neighbors (rows 0..10455 are in book order), and
validates by list-extraction counts vs stored Stage-1 counts.
"""
import json, re, os, bisect, unicodedata
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    for a, b in {'إ': 'ا', 'أ': 'ا', 'آ': 'ا', 'ة': 'ه', 'ى': 'ي', 'ؤ': 'و', 'ئ': 'ي'}.items():
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()

pages = [json.loads(l) for l in open('tahdhib_pages.jsonl', encoding='utf-8')]
pages.sort(key=lambda p: p.get('sequence_num', 0))
book = norm(' '.join(p.get('body', '') for p in pages))
print('corpus chars:', len(book), flush=True)

rows = [json.loads(l) for l in open('tahdhib_merged_v33.jsonl', encoding='utf-8')]
spans = {int(k): v for k, v in json.load(open('spans.json', encoding='utf-8')).items()}
if os.path.exists('spans_repaired.json'):
    for k, v in json.load(open('spans_repaired.json', encoding='utf-8')).items():
        spans[int(k)] = v
graph = {json.loads(l)['row']: json.loads(l) for l in open('graph_uid.jsonl', encoding='utf-8')}

def header_core(h):
    h = re.sub(r'^\s*[٠-٩0-9]+\s*[-–]\s*', '', h or '')
    h = re.sub(r'^[أ-ي]{1,4}[:\s]+', '', h)          # code prefix incl. colon form (ع:)
    h = re.sub(r'^(خت|م|ع|خ|د|س|ق|ت|بخ|مد|قد|كن|تمييز|ر|ص|عس|فق|سي|ل|ط)\s+', '', h)
    return norm(h)

cores = [header_core(r.get('header')) for r in rows]

# count-invariant suspects (recompute) + still-unlocated
targets = []
for i, r in enumerate(rows):
    stored = (r.get('teachers_n') or 0) + (r.get('students_n') or 0)
    g = graph.get(i)
    got = (len(g['teachers']) + len(g['students'])) if g else 0
    if i not in spans:
        targets.append(i)
    elif stored >= 10 and got < 0.45 * stored:
        targets.append(i)
print('targets:', len(targets), flush=True)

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

starts_sorted = sorted(set(spans.values()))
def span_end(start):
    j = bisect.bisect_right(starts_sorted, start)
    return starts_sorted[j] if j < len(starts_sorted) else len(book)

def extracted_total(start):
    sp = book[start:span_end(start)]
    tn = parse_list(zone(sp, TEACH, 6000, STUD + ('روي له', 'أخرج له', 'اخرج له')))
    sn = parse_list(zone(sp, STUD, 25000, ('روي له', 'أخرج له', 'اخرج له')))
    return len(tn) + len(sn)

# trusted neighbor bounds: rows in page order 0..10455; recovered tail
# rows (10456+) search globally.
ORDERED_MAX = 10455
located_sorted = sorted(i for i in spans if i <= ORDERED_MAX)
out = {}
if os.path.exists('spans_repaired2.json'):
    out = {int(k): v for k, v in json.load(open('spans_repaired2.json', encoding='utf-8')).items()}
stats = {'found': 0, 'accepted': 0, 'kept': 0}
for n, i in enumerate(targets):
    if i in out:
        continue
    toks = cores[i].split()
    if len(toks) < 3:
        out[i] = spans.get(i)
        stats['kept'] += 1
        continue
    if i <= ORDERED_MAX:
        prevs = [j for j in located_sorted if j < i]
        nexts = [j for j in located_sorted if j > i]
        lo = spans[prevs[-1]] if prevs else 0
        hi = spans[nexts[0]] if nexts else len(book)
    else:
        lo, hi = 0, len(book)
    found_at = None
    for k in (5, 4, 3):
        needle = ' '.join(toks[:k])
        q = book.find(needle, lo, hi)
        if q >= 0:
            found_at = q
            break
    if found_at is None:
        out[i] = spans.get(i)
        stats['kept'] += 1
        continue
    stats['found'] += 1
    r = rows[i]
    stored = (r.get('teachers_n') or 0) + (r.get('students_n') or 0)
    g = graph.get(i)
    old_tot = (len(g['teachers']) + len(g['students'])) if g else 0
    new_tot = extracted_total(found_at)
    if new_tot > old_tot and (stored < 10 or new_tot >= 0.45 * stored or old_tot < 0.45 * stored):
        out[i] = found_at
        stats['accepted'] += 1
    else:
        out[i] = spans.get(i)
        stats['kept'] += 1
    if n % 200 == 199:
        json.dump({str(k): v for k, v in out.items() if v is not None},
                  open('spans_repaired2.json', 'w', encoding='utf-8'))
        print(f'  {n + 1}/{len(targets)}', stats, flush=True)
json.dump({str(k): v for k, v in out.items() if v is not None},
          open('spans_repaired2.json', 'w', encoding='utf-8'))
print('DONE', stats, flush=True)
print('Qatada 5252 ->', out.get(5252), '| 2735 ->', out.get(2735), flush=True)
