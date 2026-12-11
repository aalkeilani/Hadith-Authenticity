#!/usr/bin/env python3
"""Item 2 Workstream B — apply Claude's round-8 residue-sweep proposals.
Pax-side binding/verification/application. DRY-RUN by default; --apply writes.
Dispositions per record: group / bt / link / doctrinal / drop_duplicate /
drop_noise / drop_noproposal / holdout (with reason)."""
import json, sys, re, bisect, collections
sys.path.insert(0, '.')
DRY = '--apply' not in sys.argv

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
# raw homing via rebound row_uid -> v34 member map
v34map = {}
for i, r in enumerate(rows):
    for m in r.get('member_rows', []): v34map[m] = i
reb = {}
for l in open('stage2_rebound.jsonl', encoding='utf-8'):
    r = json.loads(l); res = r.get('result') or {}
    if res.get('class') == 'UNRESOLVED_RAW':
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
# ---- twins: loser lines (typed copies), adjudicated ----
import csv
tsv = list(csv.DictReader(open('/home/hatch/workspace/user/files/round8_twin_candidates.tsv', encoding='utf-8'), delimiter='\t'))
losers = set()
for t in tsv: losers.add(int(t['typed_line']))
losers.discard(47)    # distinct Ibn Abbas verdict (Tamim b. Hudayr), not a twin of raw 613
losers.discard(153)   # false twin: al-Zuhri on al-A'mash at 2570 (only-typed-span), not raw 646's verdict
# raw 613 twins only typed 46 (47 kept); raw 646 twins only 159 (153 kept) — handled by discards above
WINNER_OF = {}
for t in tsv:
    tl = int(t['typed_line'])
    if tl in losers: WINNER_OF[tl] = int(t['raw_line'])
print('twin loser (typed) lines:', len(losers))
# ---- critic canonicalization ----
from merge_stage2 import canon_names, role_of
whitelist = set(json.load(open('critic_whitelist.json', encoding='utf-8'))['whitelist'])
vocab = collections.Counter()
for r in rows:
    for g in r.get('groups', []):
        if g.get('critic'): vocab[g['critic']] += 1
OVERRIDE = {'علي بن عمر الدارقطني': 'الدارقطني',
            'أبو أحمد عبد الله بن عدي الجرجاني': 'أبو أحمد بن عدي',
            'محمد بن إدريس الشافعي': 'الشافعي',
            'أبو حاتم محمد بن إدريس الرازي': 'أبو حاتم',
            'هشام العطار': 'هشام بن إسماعيل العطار'}
LINE_OVERRIDE = {131: 'محمد بن مسلم بن وارة', 629: 'أبو علي الحسين بن علي النيسابوري الحافظ',
                 218: None}  # 218: drop (joint preface, attribution uncertain)
def norm_toks(s):
    s = re.sub(r'[\u064B-\u0652]', '', s or '')
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه')
    return {t for t in re.split(r'[\s،,.]+', s) if t and t not in ('بن', 'ابن', 'ابو', 'أبي', 'ابي', 'ال')}
core = {c for c in vocab if vocab[c] >= 5} | whitelist
core_norm = {c: norm_toks(c) for c in core}
def canonical(name, line):
    if line in LINE_OVERRIDE: return LINE_OVERRIDE[line]
    if name in OVERRIDE: return OVERRIDE[name]
    cands = canon_names(name)
    n = cands[0] if cands else name
    if n in core: return n
    nt = norm_toks(n)
    best = []
    for c in core:
        ct = core_norm[c]
        if ct and ct <= nt and len(ct) >= 2: best.append((len(ct), vocab.get(c, 0), c))
    best.sort(reverse=True)
    if best and (len(best) == 1 or best[0][0] > best[1][0]): return best[0][2]
    return n
# ---- main disposition loop ----
audit = []
plan_groups = []   # (row_idx, critic, scope_kind, scope_teacher, phrases, line)
plan_bt, plan_link, plan_doc = [], [], []
for ln, (a, b) in enumerate(zip(inp, prop), 1):
    cls = b.get('class_proposed') if (b['class_check'] == 'reclassify' or a['class'] == 'UNRESOLVED_RAW') else a['class']
    rec = {'line': ln, 'entry': str(a['entry']), 'class_final': cls}
    if ln in losers:
        rec['action'] = 'drop_duplicate'; rec['twin_of_line'] = WINNER_OF.get(ln); audit.append(rec); continue
    if b['no_proposal']:
        rec['action'] = 'drop_noproposal'; audit.append(rec); continue
    if cls == 'BIOGRAPHICAL_NOISE':
        rec['action'] = 'drop_noise'; audit.append(rec); continue
    critic = canonical(b['critic_name'], ln)
    if critic is None:
        rec['action'] = 'holdout'; rec['reason'] = 'line override: attribution uncertain'; audit.append(rec); continue
    rec['critic'] = critic; rec['confidence'] = b.get('confidence')
    # homing
    if a['class'] == 'UNRESOLVED_RAW':
        uid = reb.get((str(a['entry']), a.get('note') or ''))
        row_idx = v34map.get(uid) if uid is not None else None
        if row_idx is None:
            rec['action'] = 'holdout'; rec['reason'] = 'raw row_uid unmapped'; audit.append(rec); continue
    else:
        homes = by_entry.get(str(a['entry']), [])
        occ = phrase_span_entries(a)
        e = str(a['entry'])
        if occ and e not in occ and len(occ) == 1:
            nxt = next(iter(occ))
            if nxt in by_entry: homes = by_entry[nxt]; rec['rehomed'] = f'{e}->{nxt}'
        if len(homes) == 1: row_idx = homes[0]
        elif len(homes) == 0:
            rec['action'] = 'holdout'; rec['reason'] = 'entry has no dataset row'; audit.append(rec); continue
        else:
            # disambiguate by header token overlap with span header of the phrase occurrence
            phs = phrases_of(a)
            pos = asm.find(phs[0].strip()) if phs and len(phs[0].strip()) >= 8 else -1
            if pos == -1:
                rec['action'] = 'holdout'; rec['reason'] = 'ambiguous entry, phrase unlocatable'; audit.append(rec); continue
            si = bisect.bisect_right(starts, pos) - 1
            hdr_txt = asm[sp[si][1]:sp[si][1] + 160]
            ht = norm_toks(hdr_txt)
            scored = sorted(((len(ht & norm_toks(rows[h].get('header') or '')), h) for h in homes), reverse=True)
            if len(scored) > 1 and scored[0][0] == scored[1][0]:
                rec['action'] = 'holdout'; rec['reason'] = 'ambiguous entry, header tie'; audit.append(rec); continue
            row_idx = scored[0][1]; rec['disambiguated'] = True
    rec['row'] = row_idx
    if cls == 'SCOPED_VERDICT':
        if a['class'] == 'UNRESOLVED_RAW':
            sk = a.get('scope_kind') or 'GLOBAL'; st = a.get('scope_teacher_name') or None
            rec['phrases_pending_seg'] = True
            plan_groups.append((row_idx, critic, 'PAIR' if st else sk, st, [], ln))
        else:
            sk = a.get('scope') or 'GLOBAL'; st = a.get('scope_target_name') if sk == 'PAIR' else None
            plan_groups.append((row_idx, critic, sk, st, phrases_of(a), ln))
        rec['action'] = 'group'
    elif cls == 'COMPARATIVE_RANK':
        plan_bt.append((row_idx, critic, a, b, ln)); rec['action'] = 'bt'
    elif cls == 'LINK_ATTESTATION':
        plan_link.append((row_idx, critic, a, b, ln)); rec['action'] = 'link'
    elif cls == 'DOCTRINAL_AFFILIATION':
        plan_doc.append((row_idx, critic, a, b, ln)); rec['action'] = 'doctrinal'
    else:
        rec['action'] = 'holdout'; rec['reason'] = f'unhandled class {cls}'
    audit.append(rec)
print(collections.Counter(r['action'] for r in audit))
print('group plans:', len(plan_groups), '| with phrases:', sum(1 for g in plan_groups if g[4]), '| pending seg:', sum(1 for g in plan_groups if not g[4]))
print('bt:', len(plan_bt), 'link:', len(plan_link), 'doctrinal:', len(plan_doc))
print('rehomed typed:', sum(1 for r in audit if 'rehomed' in r))
json.dump({'audit': audit, 'plan_groups': plan_groups, 'plan_bt': [(r, c, ln) for r, c, a, b, ln in plan_bt],
           'plan_link': [(r, c, ln) for r, c, a, b, ln in plan_link], 'plan_doc': [(r, c, ln) for r, c, a, b, ln in plan_doc]},
          open('/tmp/sweep_plan.json', 'w', encoding='utf-8'), ensure_ascii=False)
