#!/usr/bin/env python3
"""Entity-ID linker v3 (round 20, issue 4) — local-first + first-token guard.

v2 produced a FALSE binding (Sufyan's Zuhri scope -> the brother, entry 3566)
because token containment ignored the first ism. v3:
  1. regenerates each entry's local teacher/student name lists (entry_lists.json)
  2. binds local-first: scope name must match an item of the narrator's own
     shuyukh list, then that item resolves globally
  3. first-token guard: candidate's first ism token must equal the scope
     name's first ism token (kills محمد -> عبد الله class errors)
  4. tabaqa feasibility as in v2
Starts from v21 rows (v22's bindings are discarded) -> tahdhib_merged_v23.jsonl,
sama_merged.jsonl, bt_merged.jsonl rewritten with v3 bindings.
"""
import json, re, sys
from collections import Counter

sys.path.insert(0, '.')
import extract12 as E

# --- regenerate local lists ---
chunks = E.load_book_hybrid('tahdhib_pages.jsonl', 'tahdhib_toc.jsonl')
lists = {}
for no, name, text, fn, is_xref in chunks:
    if is_xref:
        continue
    try:
        sec = E.split_sections(text)
        lists.setdefault(no, {'teachers': sec['teachers'], 'students': sec['students']})
    except Exception:
        pass
json.dump(lists, open('entry_lists.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('local lists regenerated for', len(lists), 'entries')

rows = [json.loads(l) for l in open('tahdhib_merged_v21.jsonl', encoding='utf-8')]
by_entry = {}
for i, r in enumerate(rows):
    by_entry.setdefault(r['entry'], []).append(i)

NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
CODES = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')

def name_core(header):
    h = NUM.sub('', (header or '').strip())
    h = CODES.sub('', h).strip().split('،')[0]
    return re.split(r'\s+(وهو|وكان|قال|حدث|روى)\s+', h)[0].strip()

def toks(s):
    if not s:
        return []
    s = re.sub(r'[،.:؛()]', ' ', s)
    return [t for t in s.split() if len(t) > 1 and t not in ('بن', 'ابن')]

def tabaqa_of(r):
    tq = r.get('taqrib') or {}
    t = tq.get('tabaqa')
    return t if isinstance(t, int) else None

HDR = {}
for e, idxs in by_entry.items():
    r = rows[idxs[0]]
    HDR[e] = (toks(name_core(r.get('header', ''))), tabaqa_of(r))

def resolve_global(name, narrator_entry, mode):
    nt = toks(name)
    if not nt:
        return None, 'EMPTY', []
    first = nt[0]
    nrow = rows[by_entry[narrator_entry][0]] if narrator_entry in by_entry else None
    ntq = tabaqa_of(nrow) if nrow else None
    scored = []
    for e, (ht, ct) in HDR.items():
        if e == narrator_entry or not ht:
            continue
        if ht[0] != first:                      # first-token guard
            continue
        inter = len(set(nt) & set(ht))
        if inter == 0:
            continue
        score = inter / len(set(nt))
        if score < 0.6:
            continue
        if ntq is not None and ct is not None:
            if mode == 'teacher' and not (ct < ntq and ntq - ct <= 4):
                continue
            if mode == 'peer' and abs(ct - ntq) > 1:
                continue
        scored.append((score, e))
    if not scored:
        return None, 'NO_CANDIDATE', []
    scored.sort(reverse=True)
    if len(scored) > 1 and scored[1][0] == scored[0][0]:
        return None, 'AMBIGUOUS', [e for s, e in scored if s == scored[0][0]][:6]
    return scored[0][1], 'EXACT' if scored[0][0] >= 0.99 else 'BEST_MATCH', []

def bind(name, narrator_entry, mode):
    # local-first for teachers: the scope name should match a shuyukh item
    if mode == 'teacher':
        loc = lists.get(narrator_entry, {}).get('teachers', [])
        nt = set(toks(name))
        best, best_score = None, 0.0
        for item in loc:
            it = set(toks(item))
            if not it or not nt:
                continue
            if toks(item)[0] != toks(name)[0]:
                continue
            sc = len(nt & it) / max(len(nt), 1)
            if sc > best_score:
                best, best_score = item, sc
        if best is not None and best_score >= 0.6:
            bid, how, cands = resolve_global(best, narrator_entry, mode)
            return bid, ('LOCAL_' + how) if bid else how, cands
    return resolve_global(name, narrator_entry, mode)

stats = Counter()
for r in rows:
    for g in r.get('groups', []):
        if g.get('scope_kind') in ('PAIR', 'GLOBAL_EXCEPT_PAIR'):
            name = g.get('scope_teacher') or g.get('scope_teacher_name')
            if name:
                bid, how, cands = bind(name, r['entry'], 'teacher')
                g['scope_teacher_id'] = bid
                g['bind'] = how
                if cands:
                    g['scope_teacher_candidates'] = cands
                stats['pair_' + how] += 1

sama = [json.loads(l) for l in open('sama_merged.jsonl', encoding='utf-8')]
for s in sama:
    if s.get('teacher_name'):
        bid, how, cands = bind(s['teacher_name'], s['entry'], 'teacher')
        s['teacher_id'] = bid
        s['bind'] = how
        stats['sama_' + how] += 1

bt = [json.loads(l) for l in open('bt_merged.jsonl', encoding='utf-8')]
for b in bt:
    if b.get('over_student_name'):
        bid, how, cands = bind(b['over_student_name'], b['entry'], 'peer')
        b['over_student_id'] = bid
        b['bind'] = how
        if cands:
            b['over_student_candidates'] = cands
        stats['bt_' + how] += 1

with open('tahdhib_merged_v23.jsonl', 'w', encoding='utf-8') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
with open('sama_merged.jsonl', 'w', encoding='utf-8') as f:
    for s in sama:
        f.write(json.dumps(s, ensure_ascii=False) + '\n')
with open('bt_merged.jsonl', 'w', encoding='utf-8') as f:
    for b in bt:
        f.write(json.dumps(b, ensure_ascii=False) + '\n')

print(dict(stats))
for l in open('tahdhib_merged_v23.jsonl', encoding='utf-8'):
    d = json.loads(l)
    if d['entry'] == '2399':
        for g in d.get('groups', []):
            if g.get('scope_kind') == 'PAIR':
                print('2399 PAIR:', g.get('scope_teacher'), '->', g.get('scope_teacher_id'), g.get('bind'))
        break
