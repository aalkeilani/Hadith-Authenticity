#!/usr/bin/env python3
"""Round-21 completion: join repair for repaired rows + pre-linked shuyukh
graph + linker v4 (canonical-ism guard) + sama' antecedent lookback.

Steps:
 A. Join repair: repaired rows (and any row) still lacking a Taqrib match get
    a dedicated one-to-one pass against unjoined Taqrib entries (name
    containment + death-year proximity). Writes taqrib onto rows.
 B. Pre-link: every entry's teacher/student name lists -> node IDs
    (entry_graph.json), resolved via header index with the canonical-ism
    guard: conflict only when BOTH sides yield an ism and they differ.
 C. Linker v4: PAIR/GLOBAL_EXCEPT_PAIR scopes, sama teacher names and BT
    peers bind FIRST against the narrator's pre-linked teacher IDs, else
    global search with the ism guard + tabaqa filter.
 D. Sama antecedent: unnamed sama records search the preceding text window
    (in the full book text) for the narrator's teacher names; stage-2 link
    texts are searched for teacher names directly.
Output: tahdhib_merged_v26.jsonl, sama_merged.jsonl, bt_merged.jsonl.
"""
import json, re, sys
from collections import Counter
sys.path.insert(0, '.')
import extract12 as E

rows = [json.loads(l) for l in open('tahdhib_merged_v25.jsonl', encoding='utf-8')]
by_entry = {}
for i, r in enumerate(rows):
    by_entry.setdefault(str(r['entry']), []).append(i)

# ---------- shared name machinery ----------
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
HDR_CODES = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
KUNYA = ('أبو', 'أبا', 'أبي', 'أم', 'ابن', 'بن')

def name_core(header):
    h = NUM.sub('', (header or '').strip())
    h = HDR_CODES.sub('', h).strip().split('،')[0]
    return re.split(r'\s+(وهو|وكان|قال|حدث|روى)\s+', h)[0].strip()

def toks(s):
    if not s:
        return []
    s = re.sub(r'[،.:؛()]', ' ', str(s)).replace('ابن', 'بن')
    return [t for t in s.split() if len(t) > 1]

def ism_of(token_list):
    """Canonical ism: first token that is not a kunya head or patronymic."""
    i = 0
    while i < len(token_list):
        t = token_list[i]
        if t in ('أبو', 'أبا', 'أبي', 'أم'):
            i += 2  # skip kunya head + its noun
            continue
        if t in ('بن',):
            i += 1
            continue
        return t
    return None

def tabaqa_of(r):
    tq = r.get('taqrib') or {}
    t = tq.get('tabaqa')
    return t if isinstance(t, int) else None

HDRX = {}
for e, idxs in by_entry.items():
    r = rows[idxs[0]]
    HDRX[e] = (toks(name_core(r.get('header', ''))), tabaqa_of(r))

# ---------- A. join repair ----------
src = open('taqrib_join5.py', encoding='utf-8').read()
exec(src[:src.index('def main()')])
taq = parse_taqrib('taqrib_pages.jsonl')
joined_nos = {str((r.get('taqrib') or {}).get('no')) for r in rows if r.get('taqrib')}
free_taq = [t for t in taq if t['no'] not in joined_nos]
free_by_first = {}
for t in free_taq:
    tt = toks(t['name'])
    if tt:
        free_by_first.setdefault(tt[0], []).append(t)
join_fixed = 0
for r in rows:
    if r.get('taqrib'):
        continue
    ht = toks(name_core(r.get('header', '')))
    if not ht:
        continue
    cands = free_by_first.get(ht[0], [])
    best, best_score = None, 0.0
    for t in cands:
        tt = toks(t['name'])
        inter = len(set(ht) & set(tt))
        score = inter / max(len(set(tt)), 1)
        if score > best_score:
            best, best_score = t, score
    if best is not None and best_score >= 0.75:
        r['taqrib'] = {'no': best['no'], 'name': best['name'],
                       'tabaqa': best['tabaqa'], 'death': best['death'],
                       'tadlis': best['tadlis'], 'grade_raw': best['grade_raw'],
                       'codes': best['codes'], 'join_method': 'repair_v6'}
        free_by_first[ht[0]].remove(best)
        join_fixed += 1
print('join repair: +%d rows joined (total joined now %d)' %
      (join_fixed, sum(1 for r in rows if r.get('taqrib'))))
# refresh tabaqa after join repair
for e, idxs in by_entry.items():
    HDRX[e] = (HDRX[e][0], tabaqa_of(rows[idxs[0]]))

# inverted index over header token sets
HDRSETS = {e: set(v[0]) for e, v in HDRX.items()}
from collections import defaultdict as _dd
TOK2ENT = _dd(set)
for _e, _ts in HDRSETS.items():
    for _t in _ts:
        TOK2ENT[_t].add(_e)

# ---------- B. pre-link the graph ----------
lists = json.load(open('entry_lists.json', encoding='utf-8'))
rep = json.load(open('repaired_rows.json', encoding='utf-8'))
for r in rep:
    lists.setdefault(r['entry'], {'teachers': r.get('_teachers', []),
                                  'students': r.get('_students', [])})

def resolve_name(name, narrator_entry, mode):
    """Resolve a free name to an entry id via the token inverted index."""
    nt = toks(name)
    if not nt:
        return None, 'EMPTY'
    nism = ism_of(nt)
    nrow = rows[by_entry[narrator_entry][0]] if narrator_entry in by_entry else None
    ntq = tabaqa_of(nrow) if nrow else None
    cand = set()
    for t in set(nt):
        cand |= TOK2ENT.get(t, set())
    scored = []
    for e in cand:
        if e == narrator_entry:
            continue
        ht, ct = HDRX[e]
        cism = ism_of(ht)
        if nism and cism and nism != cism:
            continue
        inter = len(set(nt) & HDRSETS[e])
        if inter == 0:
            continue
        score = inter / len(set(nt))
        if score < 0.6:
            continue
        if ntq is not None and ct is not None:
            if mode == 'teacher' and not (ct < ntq and ntq - ct <= 4):
                continue
            if mode == 'student' and not (ct > ntq and ct - ntq <= 4):
                continue
            if mode == 'peer' and abs(ct - ntq) > 1:
                continue
        scored.append((score, e))
    if not scored:
        return None, 'NO_CANDIDATE'
    scored.sort(reverse=True)
    if len(scored) > 1 and scored[1][0] == scored[0][0]:
        return None, 'AMBIGUOUS'
    return scored[0][1], 'EXACT' if scored[0][0] >= 0.99 else 'BEST_MATCH'

graph = {}
gstats = Counter()
for e, ls in lists.items():
    g = {'teachers': [], 'students': []}
    for name in ls.get('teachers', []):
        bid, how = resolve_name(name, e, 'teacher')
        g['teachers'].append({'name': name, 'id': bid, 'bind': how})
        gstats['teacher_' + how] += 1
    for name in ls.get('students', []):
        bid, how = resolve_name(name, e, 'student')
        g['students'].append({'name': name, 'id': bid, 'bind': how})
        gstats['student_' + how] += 1
    graph[e] = g
    if len(graph) % 1000 == 0:
        json.dump(graph, open('entry_graph.json', 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(graph, open('entry_graph.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('pre-link:', dict(gstats))

# ---------- C. linker v4 ----------
def bind_v4(name, narrator_entry, mode):
    # first: the narrator's own pre-linked teacher list
    if mode == 'teacher':
        nt = set(toks(name))
        for t in graph.get(narrator_entry, {}).get('teachers', []):
            if not t['id']:
                continue
            it = set(toks(t['name']))
            if it and len(nt & it) / max(len(nt), 1) >= 0.6:
                if ism_of(toks(name)) and ism_of(toks(t['name'])) and \
                        ism_of(toks(name)) != ism_of(toks(t['name'])):
                    continue
                return t['id'], 'PRELINKED'
    return resolve_name(name, narrator_entry, mode)

stats = Counter()
for r in rows:
    for g in r.get('groups', []):
        if g.get('scope_kind') in ('PAIR', 'GLOBAL_EXCEPT_PAIR'):
            name = g.get('scope_teacher') or g.get('scope_teacher_name')
            if name:
                bid, how = bind_v4(name, str(r['entry']), 'teacher')
                g['scope_teacher_id'] = bid
                g['bind'] = how
                stats['pair_' + how] += 1

# rebuild union sama stream from v25 rows + link_all
sama = []
for r in rows:
    for s in r.get('sama_notes', []):
        sama.append({'entry': str(r['entry']), 'critic': s.get('critic', ''),
                     'teacher_name': s.get('teacher'), 'raw': s.get('raw', ''),
                     'source': 'stage1'})
for l in open('link_all.jsonl', encoding='utf-8'):
    sama.append(json.loads(l))
seen = set()
sama_d = []
for s in sama:
    k = (s['entry'], s.get('raw', ''))
    if k not in seen:
        seen.add(k)
        sama_d.append(s)
sama = sama_d
for s in sama:
    if s.get('teacher_name'):
        bid, how = bind_v4(s['teacher_name'], s['entry'], 'teacher')
        s['teacher_id'] = bid
        s['bind'] = how
        stats['sama_' + how] += 1

bt = []
for r in rows:
    for c in r.get('comparatives', []):
        bt.append({'entry': str(r['entry']), 'critic': c.get('critic', ''),
                   'type': c.get('type', ''), 'raw': c.get('raw', ''),
                   'over_student_name': c.get('match', ''), 'source': 'stage1'})
for l in open('bt_all.jsonl', encoding='utf-8'):
    bt.append(json.loads(l))
for b in bt:
    if b.get('over_student_name'):
        bid, how = bind_v4(b['over_student_name'], b['entry'], 'peer')
        b['over_student_id'] = bid
        b['bind'] = how
        stats['bt_' + how] += 1

# ---------- D. sama antecedent lookback ----------
pages = []
for line in open('tahdhib_pages.jsonl', encoding='utf-8'):
    line = line.strip()
    if line:
        pages.append(json.loads(line))
pages.sort(key=lambda p: p.get('sequence_num', 0))
full = '\n'.join(E.norm(p.get('body', '')) for p in pages)
ant = 0
for s in sama:
    if s.get('teacher_name') or not s.get('raw'):
        continue
    teachers = [t['name'] for t in graph.get(s['entry'], {}).get('teachers', [])]
    if not teachers:
        continue
    if s.get('source') == 'stage2' or s.get('source') == 'w1' or s.get('source') == 'w2':
        # search the link text itself for a teacher name
        hits = [t for t in teachers if t in s['raw'] or
                (len(toks(t)) >= 2 and toks(t)[-1] in s['raw'] and toks(t)[0] in s['raw'])]
        if len(hits) == 1:
            bid, how = bind_v4(hits[0], s['entry'], 'teacher')
            s['teacher_name'] = hits[0]
            s['teacher_id'] = bid
            s['bind'] = 'ANTECEDENT_TEXT_' + how
            ant += 1
        continue
    # stage-1: find the raw in the book text, look back 300 chars
    pos = full.find(s['raw'][:60])
    if pos < 0:
        continue
    window = full[max(0, pos - 300):pos]
    hits = [t for t in teachers if t in window]
    if len(hits) == 1:
        bid, how = bind_v4(hits[0], s['entry'], 'teacher')
        s['teacher_name'] = hits[0]
        s['teacher_id'] = bid
        s['bind'] = 'ANTECEDENT_' + how
        ant += 1
print('antecedent bindings:', ant)
print('linker v4:', dict(stats))

with open('tahdhib_merged_v26.jsonl', 'w', encoding='utf-8') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
with open('sama_merged.jsonl', 'w', encoding='utf-8') as f:
    for s in sama:
        f.write(json.dumps(s, ensure_ascii=False) + '\n')
with open('bt_merged.jsonl', 'w', encoding='utf-8') as f:
    for b in bt:
        f.write(json.dumps(b, ensure_ascii=False) + '\n')
print('sama total:', len(sama), '| named:', sum(1 for s in sama if s.get('teacher_name')),
      '| bt total:', len(bt))
for l in open('tahdhib_merged_v26.jsonl', encoding='utf-8'):
    d = json.loads(l)
    if d['entry'] == '5606':
        print('ZUHRI: taqrib', (d.get('taqrib') or {}).get('no'),
              '| tabaqa', (d.get('taqrib') or {}).get('tabaqa'),
              '| groups', len(d.get('groups', [])))
    if d['entry'] == '2399':
        for g in d.get('groups', []):
            if g.get('scope_kind') == 'PAIR':
                print('2399 PAIR:', g.get('scope_teacher'), '->', g.get('scope_teacher_id'), g.get('bind'))
