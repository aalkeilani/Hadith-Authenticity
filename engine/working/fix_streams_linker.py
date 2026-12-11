#!/usr/bin/env python3
"""Round-20 fixes:
1) Union Stage-1 + Stage-2 side streams (sama_merged.jsonl, bt_merged.jsonl).
2) Extract the finite STAGE2_UNTAGGED phrase table (stage2_untagged_phrases.jsonl).
3) Entity-ID linker: bind PAIR scope names, BT peer names, and sama teacher
   names to tahdhib entry ids (shuhrah index + tabaqa filters).
   Writes tahdhib_merged_v21.jsonl (v20 rows + scope_teacher_id bindings).
4) Draft lexicon axis table (lexicon_axis.json) for review.
"""
import json, re
from collections import Counter, defaultdict

rows = [json.loads(l) for l in open('tahdhib_merged_v20.jsonl', encoding='utf-8')]
by_entry = {}
for i, r in enumerate(rows):
    by_entry.setdefault(r['entry'], []).append(i)

shuhrah = json.load(open('shuhrah_index.json', encoding='utf-8'))

def tabaqa_of(r):
    tq = r.get('taqrib') or {}
    t = tq.get('tabaqa')
    return t if isinstance(t, int) else None

def death_of(r):
    d = r.get('death')
    if isinstance(d, int):
        return d
    cands = r.get('death_candidates') or []
    ys = [c['year'] for c in cands if isinstance(c.get('year'), int)]
    return max(ys) if ys else None

def candidates_for(name):
    """Entry-id candidates for an alias string via the shuhrah index."""
    if not name:
        return []
    out = []
    for key in (name, name.replace(' بن ', ' '), name.split('،')[0]):
        if key in shuhrah:
            out.extend(shuhrah[key])
    # token fallback: rarest token of the name
    if not out:
        toks = [t for t in re.split(r'\s+', name) if len(t) > 2]
        best = None
        for t in toks:
            if t in shuhrah and (best is None or len(shuhrah[t]) < len(shuhrah[best])):
                best = t
        if best:
            out.extend(shuhrah[best])
    return sorted(set(str(x) for x in out))

def bind(name, narrator_entry, mode):
    """mode: 'teacher' (older) or 'peer' (|dtabaqa|<=1)."""
    cands = [c for c in candidates_for(name) if c != narrator_entry]
    if not cands:
        return None, [], 'NO_CANDIDATE'
    if len(cands) == 1:
        return cands[0], cands, 'UNIQUE'
    nrow = rows[by_entry[narrator_entry][0]] if narrator_entry in by_entry else None
    nt = tabaqa_of(nrow) if nrow else None
    kept = []
    for c in cands:
        if c not in by_entry:
            continue
        crow = rows[by_entry[c][0]]
        ct = tabaqa_of(crow)
        if nt is not None and ct is not None:
            if mode == 'teacher' and not (ct < nt and nt - ct <= 4):
                continue
            if mode == 'peer' and abs(ct - nt) > 1:
                continue
        kept.append(c)
    if len(kept) == 1:
        return kept[0], cands, 'FILTERED'
    return None, kept or cands, 'AMBIGUOUS'

stats = Counter()

# ---------- 1) union streams ----------
sama_out, seen = [], set()
for r in rows:
    for s in r.get('sama_notes', []):
        key = (r['entry'], s.get('raw', ''))
        if key in seen:
            continue
        seen.add(key)
        sama_out.append({'entry': r['entry'], 'critic': s.get('critic'),
                         'teacher_name': s.get('teacher'), 'raw': s.get('raw'),
                         'source': 'stage1'})
for l in open('link_stage2.jsonl', encoding='utf-8'):
    d = json.loads(l)
    key = (d['entry'], d.get('link', ''))
    if key in seen:
        continue
    seen.add(key)
    sama_out.append({'entry': d['entry'], 'critic': d.get('critic'),
                     'teacher_name': None, 'raw': d.get('link'),
                     'note': d.get('note'), 'source': 'stage2'})
stats['sama_total'] = len(sama_out)

bt_out = []
for r in rows:
    for c in r.get('comparatives', []):
        bt_out.append({'entry': r['entry'], 'critic': c.get('critic'),
                       'type': c.get('type'), 'raw': c.get('raw'),
                       'match': c.get('match'), 'via': c.get('via'),
                       'source': 'stage1'})
for l in open('bt_stage2.jsonl', encoding='utf-8'):
    d = json.loads(l)
    bt_out.append({'entry': d['entry'], 'critic': d.get('critic'),
                   'type': 'COMPARATIVE_RANK', 'raw': d.get('phrases'),
                   'over_student_name': d.get('over_student_name'),
                   'direction': d.get('direction'), 'source': 'stage2'})
stats['bt_total'] = len(bt_out)

# ---------- 3) linker ----------
for s in sama_out:
    if s.get('teacher_name'):
        bid, cands, how = bind(s['teacher_name'], s['entry'], 'teacher')
        s['teacher_id'] = bid
        s['bind'] = how
        stats['sama_bind_' + how] += 1
for b in bt_out:
    name = b.get('over_student_name')
    if name:
        bid, cands, how = bind(name, b['entry'], 'peer')
        b['over_student_id'] = bid
        b['bind'] = how
        stats['bt_bind_' + how] += 1

pair_stats = Counter()
for r in rows:
    for g in r.get('groups', []):
        if g.get('scope_kind') in ('PAIR', 'GLOBAL_EXCEPT_PAIR'):
            name = g.get('scope_teacher') or g.get('scope_teacher_name')
            if not name:
                pair_stats['NO_NAME'] += 1
                continue
            bid, cands, how = bind(name, r['entry'], 'teacher')
            g['scope_teacher_id'] = bid
            g['bind'] = how
            if how == 'AMBIGUOUS':
                g['scope_teacher_candidates'] = cands
            pair_stats[how] += 1
stats['pair_' + ''] = 0
for k, v in pair_stats.items():
    stats['pair_bind_' + k] = v

with open('sama_merged.jsonl', 'w', encoding='utf-8') as f:
    for s in sama_out:
        f.write(json.dumps(s, ensure_ascii=False) + '\n')
with open('bt_merged.jsonl', 'w', encoding='utf-8') as f:
    for b in bt_out:
        f.write(json.dumps(b, ensure_ascii=False) + '\n')
with open('tahdhib_merged_v21.jsonl', 'w', encoding='utf-8') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')

# ---------- 2) untagged phrase table ----------
uniq = Counter()
ex = {}
for r in rows:
    for g in r.get('groups', []):
        if 'STAGE2_UNTAGGED' in g.get('semantics', []):
            for p in g.get('phrases', []):
                uniq[p] += 1
                ex.setdefault(p, r['entry'])
with open('stage2_untagged_phrases.jsonl', 'w', encoding='utf-8') as f:
    for p, n in uniq.most_common():
        f.write(json.dumps({'phrase': p, 'count': n, 'example_entry': ex[p]},
                           ensure_ascii=False) + '\n')
stats['untagged_unique'] = len(uniq)

# ---------- 4) lexicon axis draft ----------
import extract12 as E
HON = ('كذاب', 'كذب', 'وضاع', 'يضع', 'موضوع', 'متهم', 'يسرق', 'سرق', 'دجال', 'زنديق')
MEM = ('يخطئ', 'خطأ', 'حفظ', 'وهم', 'لين', 'مضطرب', 'غفل', 'نسي', 'اختلط', 'تغير', 'ساء')
axis_rows = []
for phrase, tok in sorted(E.SEMANTIC_DEFAULT.items()):
    hon = any(k in phrase for k in HON)
    mem = any(k in phrase for k in MEM)
    axis = 'HON' if hon and not mem else 'MEM' if mem and not hon else \
           'BOTH' if hon and mem else 'GENERAL'
    axis_rows.append({'phrase': phrase, 'token': tok, 'axis_draft': axis})
for (critic, phrase), tok in sorted(E.SEMANTIC_OVERRIDE.items()):
    axis_rows.append({'phrase': phrase, 'token': tok, 'axis_draft': 'REVIEW',
                      'override_for': critic})
json.dump(axis_rows, open('lexicon_axis.json', 'w', encoding='utf-8'),
          ensure_ascii=False, indent=1)
stats['lexicon_phrases'] = len(axis_rows)

print(dict(stats))
EOF_MARKER_NOT_USED = None
