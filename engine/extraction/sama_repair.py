# sama_repair.py — Hadith Authenticity Engine
# Role: Lookback re-extraction for teacher-less sama' (explicit-hearing) records (round 49): locates the record's snippet in the student's repaired span, scans back 300 chars for the nearest teacher name; kinship forms resolve via the student's patronymic.
# Inputs: sama_merged.jsonl; graph_uid3.jsonl; spans_merged.json; tahdhib_pages.jsonl.
# Outputs: sama_repaired.jsonl (28 of 837 teacher-less records recovered; the rest are structurally unrecoverable — see docs/BENCHMARKS.md and GOAL round 49).
# Prototype origin: ~/workspace/hadith-library/prototype/sama_repair.py
#
"""Lookback re-extraction for teacher-less sama' records.

For each sama record with an entry but no teacher_name: locate the raw
snippet inside the student's (repaired) span in the normalized corpus,
scan back 300 chars, and match the student's raw teacher-list names
(graph_uid3) in that window — nearest occurrence wins. Kinship forms
(عن أبيه) resolve through the student's patronymic. Validation: era
gap in [-5, +65]; binding prefers the student's bound graph teachers.
Output: sama_repaired.jsonl (row-space student_uid/teacher_uid added).
"""
import json, re, bisect, unicodedata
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
rows = [json.loads(l) for l in open('tahdhib_merged_v33f.jsonl', encoding='utf-8')]
spans = {int(k): v for k, v in json.load(open('spans_merged.json', encoding='utf-8')).items()}
starts = sorted(set(spans.values()))
def span_text(i):
    s = spans.get(i)
    if s is None:
        return None
    j = bisect.bisect_right(starts, s)
    return book[s:starts[j] if j < len(starts) else len(book)]

graph = {json.loads(l)['row']: json.loads(l) for l in open('graph_uid3.jsonl', encoding='utf-8')}
entry_rows = defaultdict(list)
for i, r in enumerate(rows):
    if r.get('entry'):
        entry_rows[str(r['entry'])].append(i)

ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165, 9: 180, 10: 200, 11: 225, 12: 250}
def era_of(r):
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)]
    if d:
        return sorted(d)[len(d) // 2]
    t = (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed')
    return ERA_MU.get(t)

def core_toks(h):
    h = re.sub(r'^\s*[٠-٩0-9]+\s*[-–]\s*', '', h or '')
    h = re.sub(r'^[أ-ي]{1,4}[:\s]+', '', h)
    return [t for t in norm(h).split() if t not in ('بن', 'ابن', 'ابو', 'ام') and len(t) >= 2]

sama = [json.loads(l) for l in open('sama_merged.jsonl', encoding='utf-8')]
out, stats = [], {'window': 0, 'kinship': 0, 'unlocated': 0, 'no_window_match': 0, 'era_reject': 0, 'no_entry': 0, 'already': 0}
for s in sama:
    rec = dict(s)
    if s.get('teacher_name'):
        stats['already'] += 1
        out.append(rec)
        continue
    entry = str(s.get('entry') or '')
    cand_rows = entry_rows.get(entry, [])
    if not cand_rows:
        stats['no_entry'] += 1
        out.append(rec)
        continue
    raw_n = norm(s.get('raw') or '')
    done = False
    for stu in cand_rows:
        sp = span_text(stu)
        if not sp or len(raw_n) < 8:
            continue
        q = sp.find(raw_n[:60])
        if q < 0:
            continue
        window = sp[max(0, q - 300):q]
        g = graph.get(stu, {})
        tnames = g.get('teacher_names', [])
        # nearest teacher-name occurrence in the lookback window
        best, best_end = None, -1
        for nm in tnames:
            nn = norm(nm)
            if len(nn) < 4:
                continue
            p = window.rfind(nn)
            if p >= 0 and p + len(nn) > best_end:
                best, best_end = nm, p + len(nn)
        teacher_row = None
        method = None
        if best is not None:
            bt = {t for t in core_toks(best)}
            cands = [t for t in g.get('teachers', []) if len(bt & set(core_toks(rows[t].get('header')))) >= min(2, len(bt))]
            if cands:
                teacher_row = cands[0]
                method = 'window'
        if teacher_row is None and ('ابيه' in raw_n or 'ابيه' in window):
            # kinship: father = second name in the student's own chain
            ct = core_toks(rows[stu].get('header'))
            if len(ct) >= 2:
                father_toks = set(ct[1:3])
                cands = [t for t in g.get('teachers', []) if len(father_toks & set(core_toks(rows[t].get('header')))) >= 1]
                if cands:
                    teacher_row = cands[0]
                    method = 'kinship'
        if teacher_row is None:
            stats['no_window_match'] += 1
            continue
        es, et = era_of(rows[stu]), era_of(rows[teacher_row])
        if es and et and not (-5 <= es - et <= 65):
            stats['era_reject'] += 1
            continue
        rec['teacher_name'] = best or 'أبيه'
        rec['student_uid'] = stu
        rec['teacher_uid'] = teacher_row
        rec['bind'] = 'LOOKBACK_' + method.upper()
        stats[method] += 1
        done = True
        break
    if not done and stats is not None:
        pass
    out.append(rec)
with open('sama_repaired.jsonl', 'w', encoding='utf-8') as f:
    for r in out:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('sama repair stats:', stats)
print('total records:', len(out), '| with teacher_uid:', sum(1 for r in out if r.get('teacher_uid') is not None))
