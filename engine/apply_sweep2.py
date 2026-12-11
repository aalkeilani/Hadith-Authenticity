#!/usr/bin/env python3
"""Sweep application plan v2: rebound-primary homing, span re-homing for typed
OFF_+1, ordered-token critic canonicalization. Dry-run: writes plan v2."""
import json, re, bisect, collections, csv, sys
sys.path.insert(0, '.')
rows = [json.loads(l) for l in open('tahdhib_merged_v49hs.jsonl', encoding='utf-8')]
inp = [json.loads(l) for l in open('unresolved_all.jsonl', encoding='utf-8')]
prop = [json.loads(l) for l in open('/home/hatch/workspace/user/files/round8_critic_proposals.jsonl', encoding='utf-8')]
asm = open('/tmp/asm.txt', encoding='utf-8').read()
sp = json.load(open('/tmp/spans.json'))['spans']
starts = [s[1] for s in sp]
def containing(pos):
    i = bisect.bisect_right(starts, pos) - 1
    return sp[i][0] if i >= 0 else None
by_entry = collections.defaultdict(list)
for i, r in enumerate(rows):
    if r.get('entry') is not None: by_entry[str(r['entry'])].append(i)
v34map = {}
for i, r in enumerate(rows):
    for m in r.get('member_rows', []): v34map[m] = i
reb = {}
for l in open('stage2_rebound.jsonl', encoding='utf-8'):
    r = json.loads(l); res = r.get('result') or {}
    reb[(str(res.get('entry')), res.get('note') or '')] = r['row_uid']
def phrases_of(a):
    ph = a.get('phrases', a.get('phrase'))
    if isinstance(ph, list): return [p for p in ph if p]
    return [ph] if ph else []
def phrase_span_entries(a):
    occ = set()
    for ph in phrases_of(a):
        ph = ph.strip()
        if len(ph) < 8: continue
        i = asm.find(ph)
        while i != -1:
            occ.add(containing(i)); i = asm.find(ph, i + 1)
    return occ
tsv = list(csv.DictReader(open('/home/hatch/workspace/user/files/round8_twin_candidates.tsv', encoding='utf-8'), delimiter='\t'))
losers = {int(t['typed_line']) for t in tsv}
losers.discard(47); losers.discard(153)
WINNER_OF = {int(t['typed_line']): int(t['raw_line']) for t in tsv if int(t['typed_line']) in losers}
from merge_stage2 import canon_names
whitelist = set(json.load(open('critic_whitelist.json', encoding='utf-8'))['whitelist'])
vocab = collections.Counter()
for r in rows:
    for g in r.get('groups', []):
        if g.get('critic'): vocab[g['critic']] += 1
OVERRIDE = {'علي بن عمر الدارقطني': 'الدارقطني', 'أبو أحمد عبد الله بن عدي الجرجاني': 'أبو أحمد بن عدي',
            'محمد بن إدريس الشافعي': 'الشافعي', 'أبو حاتم محمد بن إدريس الرازي': 'أبو حاتم',
            'هشام العطار': 'هشام بن إسماعيل العطار'}
LINE_OVERRIDE = {131: 'محمد بن مسلم بن وارة', 629: 'أبو علي الحسين بن علي النيسابوري الحافظ', 218: None}
BARE = {'عبد الله', 'أحمد', 'محمد', 'يحيى', 'علي', 'مسلم', 'إبراهيم', 'الحسن', 'سعيد', 'عمر'}
def otoks(s):
    s = re.sub(r'[\u064B-\u0652]', '', s or '')
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    return [t for t in re.split(r'[\s،,.]+', s) if t and t not in ('بن', 'ابن')]
core = {c for c in vocab if vocab[c] >= 5} | whitelist
core_ot = {c: otoks(c) for c in core}
def is_subseq(small, big):
    it = iter(big)
    return all(any(x == y for y in it) for x in small)
def canonical(name, line):
    if line in LINE_OVERRIDE: return LINE_OVERRIDE[line]
    if name in OVERRIDE: return OVERRIDE[name]
    cands = canon_names(name)
    n = cands[0] if cands else name
    if n in core: return n
    nt = otoks(n)
    if len(nt) >= 2:
        best = []
        for c in core:
            ct = core_ot[c]
            if c in BARE or len(ct) < 2: continue
            if is_subseq(ct, nt) and ct[0] == nt[0] and ct[1] == nt[1]: best.append((len(ct), vocab.get(c, 0), c))
        best.sort(reverse=True)
        if best and (len(best) == 1 or best[0][0] > best[1][0]): return best[0][2]
    return n
audit, plan_groups, plan_bt, plan_link, plan_doc = [], [], [], [], []
for ln, (a, b) in enumerate(zip(inp, prop), 1):
    cls = b.get('class_proposed') if (b['class_check'] == 'reclassify' or a['class'] == 'UNRESOLVED_RAW') else a['class']
    rec = {'line': ln, 'entry': str(a['entry']), 'class_final': cls}
    if ln in losers:
        rec.update(action='drop_duplicate', twin_of_line=WINNER_OF.get(ln)); audit.append(rec); continue
    if ln == 76:
        rec.update(action='drop_duplicate', reason='phrase already in dataset under Ibn Mahdi (relayed verdict)'); audit.append(rec); continue
    if b['no_proposal']:
        rec.update(action='drop_noproposal'); audit.append(rec); continue
    if cls == 'BIOGRAPHICAL_NOISE':
        rec.update(action='drop_noise'); audit.append(rec); continue
    critic = canonical(b['critic_name'], ln)
    if critic is None:
        rec.update(action='holdout', reason='attribution uncertain (joint preface)'); audit.append(rec); continue
    rec.update(critic=critic, confidence=b.get('confidence'))
    uid = reb.get((str(a['entry']), a.get('note') or ''))
    reb_row = v34map.get(uid) if uid is not None else None
    entry_homes = by_entry.get(str(a['entry']), [])
    row_idx = None
    if a['class'] != 'UNRESOLVED_RAW':
        occ = phrase_span_entries(a)
        e = str(a['entry'])
        if occ and e not in occ and len(occ) == 1 and next(iter(occ)) in by_entry:
            row_idx = by_entry[next(iter(occ))][0]; rec['rehomed'] = f'{e}->{next(iter(occ))} (span)'
    if row_idx is None:
        if len(entry_homes) == 1: row_idx = entry_homes[0]
        elif reb_row is not None: row_idx = reb_row; rec['homed_by'] = 'rebound'
        elif len(entry_homes) > 1:
            rec.update(action='holdout', reason='ambiguous entry, no rebound'); audit.append(rec); continue
        else:
            rec.update(action='holdout', reason='no row'); audit.append(rec); continue
    if reb_row is not None and reb_row != row_idx and 'rehomed' not in rec:
        rec['rebound_disagrees'] = reb_row
    rec['row'] = row_idx
    if cls == 'SCOPED_VERDICT':
        if a['class'] == 'UNRESOLVED_RAW':
            st = a.get('scope_teacher_name') or None
            plan_groups.append((row_idx, critic, 'PAIR' if st else (a.get('scope_kind') or 'GLOBAL'), st, [], ln))
            rec['phrases_pending_seg'] = True
        else:
            sk = a.get('scope') or 'GLOBAL'; st = a.get('scope_target_name') if sk == 'PAIR' else None
            plan_groups.append((row_idx, critic, sk, st, phrases_of(a), ln))
        rec['action'] = 'group'
    elif cls == 'COMPARATIVE_RANK': plan_bt.append((row_idx, critic, ln)); rec['action'] = 'bt'
    elif cls == 'LINK_ATTESTATION': plan_link.append((row_idx, critic, ln)); rec['action'] = 'link'
    elif cls == 'DOCTRINAL_AFFILIATION': plan_doc.append((row_idx, critic, ln)); rec['action'] = 'doctrinal'
    else: rec.update(action='holdout', reason=f'class {cls}')
    audit.append(rec)
print(collections.Counter(r['action'] for r in audit))
print('groups:', len(plan_groups), '| pending seg:', sum(1 for g in plan_groups if not g[4]), '| bt:', len(plan_bt), 'link:', len(plan_link), 'doc:', len(plan_doc))
print('rehomed:', sum(1 for r in audit if 'rehomed' in r), '| rebound disagreements:', [(r['line'], r.get('rebound_disagrees')) for r in audit if 'rebound_disagrees' in r])
print('holdouts:', [(r['line'], r.get('reason')) for r in audit if r['action'] == 'holdout'])
cc = collections.Counter(c for _, c, *_ in plan_groups)
print('top canonical critics:', cc.most_common(8))
json.dump({'audit': audit, 'plan_groups': plan_groups, 'plan_bt': plan_bt, 'plan_link': plan_link, 'plan_doc': plan_doc},
          open('/tmp/sweep_plan2.json', 'w', encoding='utf-8'), ensure_ascii=False)
