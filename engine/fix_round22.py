#!/usr/bin/env python3
"""Round-22 fixes: (2) (ism, father) join audit + rematch, (3) Taqrib
tabaqa/death backfill from Tahdhib death multisets, (4) reciprocal edge
intersection for ambiguous graph links, then re-bind PAIR/sama/BT.
Input: tahdhib_merged_v27.jsonl + entry_graph.json + taqrib_parsed_v2.json.
Output: tahdhib_merged_v28.jsonl, entry_graph.json (updated), streams.
"""
import json, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, '.')
import extract12 as E

rows = [json.loads(l) for l in open('tahdhib_merged_v27.jsonl', encoding='utf-8')]
taq = json.load(open('taqrib_parsed_v2.json', encoding='utf-8'))
taq_by_no = {t['no']: t for t in taq}
graph = json.load(open('entry_graph.json', encoding='utf-8'))

NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
KUNYA_HEADS = ('أبو', 'أبا', 'أبي', 'أم')

def core(h):
    h = NUM.sub('', (h or '').strip())
    h = CD.sub('', h).strip().split('،')[0]
    return re.split(r'\s+(وهو|وكان|قال|حدث|روى)\s+', h)[0].strip()

def tk_list(s):
    s = re.sub(r'[،.:؛()]', ' ', str(s)).replace('ابن', 'بن')
    return [t for t in s.split() if len(t) > 1]

def ism_father(tokens):
    i = 0
    while i < len(tokens) and tokens[i] in KUNYA_HEADS:
        i += 2
    if i >= len(tokens):
        return None, None
    ism = tokens[i]
    father = None
    if i + 2 < len(tokens) + 1 and i + 1 < len(tokens) and tokens[i + 1] == 'بن' and i + 2 < len(tokens):
        f = tokens[i + 2]
        if f not in KUNYA_HEADS and f != 'بن':
            father = f
    return ism, father

def tabaqa_of(r):
    tq = r.get('taqrib') or {}
    t = tq.get('tabaqa')
    return t if isinstance(t, int) else None

# ---------- issue 2: join audit ----------
by_entry = {}
for i, r in enumerate(rows):
    by_entry.setdefault(str(r['entry']), []).append(i)
auditable = conflicts = 0
purged = []
for r in rows:
    tq = r.get('taqrib')
    if not tq:
        continue
    t = taq_by_no.get(str(tq['no']))
    if not t:
        continue
    hi, hf = ism_father(tk_list(core(r['header'])))
    ti, tf = ism_father(tk_list(t['name']))
    if hi and hf and ti and tf:
        auditable += 1
        if hi != ti or hf != tf:
            conflicts += 1
            purged.append((r['entry'], tq['no'], (hi, hf), (ti, tf)))
            r['taqrib'] = None
print(f'join audit: {auditable} auditable pairs, {conflicts} conflicts purged')
for p in purged[:10]:
    print('  purged:', p)
# double-claims: keep higher prefix score
holders = defaultdict(list)
for r in rows:
    if r.get('taqrib'):
        holders[str(r['taqrib']['no'])].append(r)
for no, rs in holders.items():
    if len(rs) > 1:
        t = taq_by_no[no]
        def score(r):
            a, b = tk_list(core(r['header'])), tk_list(t['name'])
            return len(set(a) & set(b)) / max(len(set(b)), 1)
        rs.sort(key=score, reverse=True)
        for loser in rs[1:]:
            loser['taqrib'] = None
        print(f'double-claim {no}: kept {rs[0]["entry"]}, freed {[x["entry"] for x in rs[1:]]}')
# rematch: global greedy by both-ways containment
joined_nos = {str(r['taqrib']['no']) for r in rows if r.get('taqrib')}
free = [t for t in taq if t['no'] not in joined_nos]
pairs = []
for r in rows:
    if r.get('taqrib'):
        continue
    ht = tk_list(core(r['header']))
    if len(ht) < 2:
        continue
    for t in free:
        tt = tk_list(t['name'])
        if not tt or tt[0] != ht[0]:
            continue
        sc = min(len(set(ht) & set(tt)) / max(len(set(tt)), 1),
                 len(set(ht) & set(tt)) / max(len(set(ht)), 1))
        if sc >= 0.8:
            pairs.append((sc, r['entry'], t['no']))
pairs.sort(reverse=True)
used_r, used_t = set(), set()
rematched = 0
row_by_entry = {}
for r in rows:
    row_by_entry.setdefault(str(r['entry']), r)
for sc, e, no in pairs:
    if e in used_r or no in used_t:
        continue
    r = row_by_entry[e]
    if r.get('taqrib'):
        continue
    t = taq_by_no[no]
    r['taqrib'] = {'no': t['no'], 'name': t['name'], 'tabaqa': t['tabaqa'],
                   'death': t['death'], 'tadlis': t['tadlis'],
                   'grade_raw': t['grade_raw'], 'codes': t['codes'],
                   'join_method': 'audit_rematch_v8'}
    used_r.add(e)
    used_t.add(no)
    rematched += 1
print('rematched:', rematched, '| total joined:', sum(1 for r in rows if r.get('taqrib')))

# ---------- issue 3: refresh + backfill ----------
src = open('taqrib_join5.py', encoding='utf-8').read()
exec(src[:src.index('def main()')])  # provides WINDOWS
refreshed = back_tab = back_death = 0
for r in rows:
    tq = r.get('taqrib')
    if not tq:
        continue
    t = taq_by_no.get(str(tq['no']))
    if not t:
        continue
    if t['tabaqa'] is not None and tq.get('tabaqa') != t['tabaqa']:
        tq['tabaqa'] = t['tabaqa']
        refreshed += 1
    if t['death'] is not None and (tq.get('death') is None or (isinstance(tq.get('death'), int) and tq['death'] < 100)):
        tq['death'] = t['death']
        refreshed += 1
    cands = sorted(c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int))
    median = cands[len(cands) // 2] if cands else None
    if tq.get('tabaqa') is None:
        if r.get('is_sahabi'):
            tq['tabaqa'] = 1
            tq['tabaqa_backfilled'] = 'sahabi'
            back_tab += 1
        elif median:
            best_tab, best_dist = None, 1e9
            for tab, (lo, hi) in WINDOWS.items():
                d = 0 if lo <= median <= hi else min(abs(median - lo), abs(median - hi))
                if d < best_dist:
                    best_tab, best_dist = tab, d
            if best_dist == 0:
                tq['tabaqa'] = best_tab
                tq['tabaqa_backfilled'] = 'death_median'
                back_tab += 1
    if (tq.get('death') is None or (isinstance(tq.get('death'), int) and tq['death'] < 100)) and median:
        tq['death'] = median
        tq['death_backfilled'] = 'tahdhib_median'
        back_death += 1
print(f'backfill: refreshed {refreshed}, tabaqa backfilled {back_tab}, death backfilled {back_death}')

# ---------- issue 4: reciprocal resolution ----------
HDRX = {}
for e, idxs in by_entry.items():
    HDRX[e] = (tk_list(core(rows[idxs[0]].get('header', ''))), tabaqa_of(rows[idxs[0]]))
HDRSETS = {e: set(v[0]) for e, v in HDRX.items()}
TOK2ENT = defaultdict(set)
for e, ts in HDRSETS.items():
    for t in ts:
        TOK2ENT[t].add(e)

def ism_of(tokens):
    i = 0
    while i < len(tokens):
        if tokens[i] in KUNYA_HEADS:
            i += 2
            continue
        if tokens[i] == 'بن':
            i += 1
            continue
        return tokens[i]
    return None

def candidates(name, narrator_entry, mode):
    nt = tk_list(name)
    if not nt:
        return []
    nism = ism_of(nt)
    ntq = HDRX.get(narrator_entry, ([], None))[1]
    cand = set()
    for t in set(nt):
        cand |= TOK2ENT.get(t, set())
    out = []
    for e in cand:
        if e == narrator_entry:
            continue
        ht, ct = HDRX[e]
        cism = ism_of(ht)
        if nism and cism and nism != cism:
            continue
        inter = len(set(nt) & HDRSETS[e])
        if inter == 0 or inter / len(set(nt)) < 0.6:
            continue
        if ntq is not None and ct is not None:
            if mode == 'teacher' and not (ct < ntq and ntq - ct <= 4):
                continue
            if mode == 'student' and not (ct > ntq and ct - ntq <= 4):
                continue
        out.append(e)
    return out

def name_matches_entry(name, entry):
    nt = set(tk_list(name))
    ht = HDRSETS.get(entry, set())
    return nt and len(nt & ht) / len(nt) >= 0.6

recip = 0
checked = 0
for e, g in graph.items():
    for item in g.get('teachers', []):
        if item.get('bind') != 'AMBIGUOUS':
            continue
        checked += 1
        cands = candidates(item['name'], e, 'teacher')
        survivors = []
        for u in cands:
            ug = graph.get(u, {})
            for s in ug.get('students', []):
                if s.get('id') == e or (s.get('id') is None and name_matches_entry(s['name'], e)):
                    survivors.append(u)
                    break
        if len(survivors) == 1:
            item['id'] = survivors[0]
            item['bind'] = 'RECIPROCAL'
            recip += 1
    for item in g.get('students', []):
        if item.get('bind') != 'AMBIGUOUS':
            continue
        checked += 1
        cands = candidates(item['name'], e, 'student')
        survivors = []
        for u in cands:
            ug = graph.get(u, {})
            for t in ug.get('teachers', []):
                if t.get('id') == e or (t.get('id') is None and name_matches_entry(t['name'], e)):
                    survivors.append(u)
                    break
        if len(survivors) == 1:
            item['id'] = survivors[0]
            item['bind'] = 'RECIPROCAL'
            recip += 1
print(f'reciprocal: checked {checked} ambiguous items, resolved {recip}')
json.dump(graph, open('entry_graph.json', 'w', encoding='utf-8'), ensure_ascii=False)

# ---------- re-bind PAIR / sama / BT with the improved graph ----------
def bind_v4(name, narrator_entry, mode):
    if mode == 'teacher':
        nt = set(tk_list(name))
        for t in graph.get(narrator_entry, {}).get('teachers', []):
            if not t.get('id'):
                continue
            it = set(tk_list(t['name']))
            if it and len(nt & it) / max(len(nt), 1) >= 0.6:
                a, b = ism_of(tk_list(name)), ism_of(tk_list(t['name']))
                if a and b and a != b:
                    continue
                return t['id'], 'PRELINKED'
    cands = candidates(name, narrator_entry, mode if mode != 'teacher' else 'teacher')
    if not cands:
        return None, 'NO_CANDIDATE'
    if len(cands) > 1:
        return None, 'AMBIGUOUS'
    return cands[0], 'EXACT'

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
sama = [json.loads(l) for l in open('sama_merged.jsonl', encoding='utf-8')]
for s in sama:
    if s.get('teacher_name'):
        bid, how = bind_v4(s['teacher_name'], s['entry'], 'teacher')
        s['teacher_id'] = bid
        if not str(s.get('bind', '')).startswith('ANTECEDENT'):
            s['bind'] = how
        stats['sama_' + how] += 1
bt = [json.loads(l) for l in open('bt_merged.jsonl', encoding='utf-8')]
for b in bt:
    if b.get('over_student_name'):
        bid, how = bind_v4(b['over_student_name'], b['entry'], 'peer')
        b['over_student_id'] = bid
        b['bind'] = how
        stats['bt_' + how] += 1
print('rebind:', dict(stats))
with open('tahdhib_merged_v28.jsonl', 'w', encoding='utf-8') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
with open('sama_merged.jsonl', 'w', encoding='utf-8') as f:
    for s in sama:
        f.write(json.dumps(s, ensure_ascii=False) + '\n')
with open('bt_merged.jsonl', 'w', encoding='utf-8') as f:
    for b in bt:
        f.write(json.dumps(b, ensure_ascii=False) + '\n')
zuh = [r for r in rows if r['entry'] == '5606'][0]
print('ZUHRI v28: taq', (zuh.get('taqrib') or {}).get('no'), '| tabaqa',
      (zuh.get('taqrib') or {}).get('tabaqa'), '| death', (zuh.get('taqrib') or {}).get('death'))
for r in rows:
    if r['entry'] == '2399':
        for g in r.get('groups', []):
            if g.get('scope_kind') == 'PAIR':
                print('2399 PAIR ->', g.get('scope_teacher_id'), g.get('bind'))
                break
        break
