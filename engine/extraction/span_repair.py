# span_repair.py — Hadith Authenticity Engine
# Role: TOC-assisted re-location of biography spans for audit-suspect and unlocated rows (round 47, repair v1). Acceptance requires the new span to extract more names and pass the stored-count test.
# Inputs: tahdhib_pages.jsonl; tahdhib_toc.jsonl; span audit suspects.
# Outputs: spans_repaired.json (421 accepted relocations).
# Prototype origin: ~/workspace/hadith-library/prototype/span_repair.py
#
"""TOC-assisted span re-location for audit-suspect and unlocated rows.

Locates each target row's biography via the Shamela TOC (title + page),
searches the page window for the header's name sequence, validates the
candidate span by list-extraction counts vs stored Stage-1 counts, and
writes spans_repaired.json (row -> start offset in the normalized corpus
used by graph_rebuild3). Checkpointed: reruns skip finished rows.
"""
import json, re, sys, bisect, unicodedata
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    for a, b in {'إ': 'ا', 'أ': 'ا', 'آ': 'ا', 'ة': 'ه', 'ى': 'ي', 'ؤ': 'و', 'ئ': 'ي'}.items():
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()

pages = [json.loads(l) for l in open('tahdhib_pages.jsonl', encoding='utf-8')]
pages.sort(key=lambda p: p.get('sequence_num', 0))
# normalized corpus built page by page (offsets tracked per page_id)
parts, page_span = [], {}
pos = 0
for p in pages:
    t = norm(p.get('body', ''))
    page_span[p['page_id']] = (pos, pos + len(t))
    parts.append(t)
    pos += len(t) + 1
book = ' '.join(parts)
print('corpus chars:', len(book), flush=True)

rows = [json.loads(l) for l in open('tahdhib_merged_v33.jsonl', encoding='utf-8')]
spans = {int(k): v for k, v in json.load(open('spans.json', encoding='utf-8')).items()}
graph = {json.loads(l)['row']: json.loads(l) for l in open('graph_uid.jsonl', encoding='utf-8')}
suspects = {s['row'] for s in json.load(open('span_audit_suspects.json', encoding='utf-8'))}
targets = sorted(suspects | {i for i in range(len(rows)) if i not in spans})
print('targets:', len(targets), flush=True)

def header_core(h):
    h = re.sub(r'^\s*[٠-٩0-9]+\s*[-–]\s*', '', h or '')
    h = re.sub(r'^(خت|م|ع|خ|د|س|ق|ت|بخ|مد|قد|كن|تمييز|ر|ص|عس|فق|سي|ل|ط)\s+', '', h)
    return norm(h)

cores = [header_core(r.get('header')) for r in rows]

# TOC index: first-3-token key -> [(title_norm, page_id)]
toc = [json.loads(l) for l in open('tahdhib_toc.jsonl', encoding='utf-8')]
toc_by_key = defaultdict(list)
for t in toc:
    tt = norm(t['title_text'])
    toks = [x for x in tt.split() if x not in ('بن', 'ابن', 'ابو')]
    if len(toks) >= 2:
        toc_by_key[' '.join(toks[:2])].append((tt, t['page_id']))
print('TOC keys:', len(toc_by_key), flush=True)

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

def extracted_total(start, end):
    sp = book[start:end]
    tn = parse_list(zone(sp, TEACH, 6000, STUD + ('روي له', 'أخرج له', 'اخرج له')))
    sn = parse_list(zone(sp, STUD, 25000, ('روي له', 'أخرج له', 'اخرج له')))
    return len(tn) + len(sn)

starts_sorted = sorted(set(spans.values()))
def span_end(start):
    j = bisect.bisect_right(starts_sorted, start)
    return starts_sorted[j] if j < len(starts_sorted) else len(book)

done = {}
if __import__('os').path.exists('spans_repaired.json'):
    done = {int(k): v for k, v in json.load(open('spans_repaired.json', encoding='utf-8')).items()}
stats = {'toc_hit': 0, 'found': 0, 'accepted': 0, 'kept_old': 0}
for n, i in enumerate(targets):
    if i in done:
        continue
    r = rows[i]
    toks = [x for x in cores[i].split() if x not in ('بن', 'ابن', 'ابو')]
    if len(toks) < 2:
        done[i] = spans.get(i)
        continue
    cands = toc_by_key.get(' '.join(toks[:2]), [])
    # prefer TOC titles with maximal token overlap with the row core
    core_set = set(cores[i].split())
    cands = sorted(cands, key=lambda c: -len(core_set & set(c[0].split())))[:3]
    if not cands:
        done[i] = spans.get(i)
        stats['kept_old'] += 1
        continue
    stats['toc_hit'] += 1
    needle = ' '.join(cores[i].split()[:5])
    new_start = None
    for tt, pid in cands:
        if pid not in page_span:
            continue
        ps, pe = page_span[pid]
        w0 = max(0, ps - 30000)
        w1 = min(len(book), pe + 30000)
        q = book.find(needle, w0, w1)
        if q >= 0:
            new_start = q
            break
    if new_start is None:
        done[i] = spans.get(i)
        stats['kept_old'] += 1
        continue
    stats['found'] += 1
    stored = (r.get('teachers_n') or 0) + (r.get('students_n') or 0)
    old_tot = 0
    if i in spans:
        g = graph.get(i)
        old_tot = (len(g['teachers']) + len(g['students'])) if g else 0
    new_tot = extracted_total(new_start, span_end(new_start))
    accept = new_tot > old_tot and (stored < 10 or new_tot >= 0.45 * stored or old_tot < 0.45 * stored)
    if accept:
        done[i] = new_start
        stats['accepted'] += 1
    else:
        done[i] = spans.get(i)
        stats['kept_old'] += 1
    if n % 200 == 199:
        json.dump({str(k): v for k, v in done.items() if v is not None},
                  open('spans_repaired.json', 'w', encoding='utf-8'))
        print(f'  {n + 1}/{len(targets)}', stats, flush=True)
json.dump({str(k): v for k, v in done.items() if v is not None},
          open('spans_repaired.json', 'w', encoding='utf-8'))
print('DONE', stats, flush=True)
