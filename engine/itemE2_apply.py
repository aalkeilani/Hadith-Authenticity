"""Item E, round E2: apply the Taqrib-join / Companion-flag / synthesis-twin repairs of
decision 119 (ruled by Antigravity, 2026-12-17) — Claude Code.

Usage:  python itemE2_apply.py [--only swap,purge,home,deaths,twins,e1,sahabi,pointers] [--edges FILE]
Reads (cwd):  tahdhib_merged_v49ksb.jsonl     (E1 output: births sanitized)
              itemE2_taqrib_audit.jsonl        (itemE2_taqrib_audit.py, ruling-119 version)
              itemE2_sahabi_audit.jsonl        (itemE2_sahabi_audit.py, v2b)
              itemE2_pointer_audit.jsonl       (itemE2_pointer_audit.py; step 'pointers', decision 120)
              graph edges for rule 8(b) (default graph_v49g4_edges.jsonl, else graph_v49g3_edges.jsonl)
Writes:       tahdhib_merged_v49ksc.jsonl      (same 11,047 rows, same order)
              itemE2_changes.jsonl             (row-level manifest: every change and its rule)
              itemE2_summary.json              (before/after counts per category)
Every repair is by rule from the audits; no record is edited by hand.

Order (ruling 119, option 5 guard 4): swap -> purge -> home -> deaths (preliminary) -> twins
-> e1 -> sahabi -> deaths (final) -> pointers.
 swap    mutual SWAP pairs of the audit (cross fits >= 2.5, strictly unique in the bucket):
         the two rows exchange `taqrib`.
 purge   CONFLICT_NAME joins: `taqrib` -> None; the object is kept as `taqrib_misjoin`.
 home    a purged entry moves to its UNIQUE backbone home (true nisbas) when the home holds no
         entry after swap/purge and no other purged entry claims that home (inverse
         uniqueness; a home move also blocks any twin onto that row).
 twins   SYN_UNIQUE synthesis rows (Mubhamat excluded by the audit): the backbone twin takes
         the synthesis row's `taqrib`; the synthesis row is tombstoned (`merged_into`, verdict
         groups pooled into the twin with tombstone_synth_dups.pool). Held when: the twin holds
         an entry after the steps above or is claimed by a `home` move; another SYN_UNIQUE row
         names the same twin; both are dated and |Δ med_death| > 10 (after the preliminary
         death pass); the synthesis row has graph edges and fails rule 8(b) (>= 2 shared
         neighbours, or >= 1 shared neighbour of degree < 20).
 e1      the 5 synthesis tombstones ruled in round E1 (10019->1014, 10187->2252, 10347->3086,
         10508->3639, 10669->4629) that the twin step did not already make; the target takes the
         synthesis row's `taqrib` where its own number differs (the E1 ruling: 1014, 3086, 4629
         hold a homonym's entry with the same ism and father).
 deaths  rows whose `taqrib` changed: Taqrib-caused rejections are restored (era_window_san,
         outside tabaqa window, taqrib_unconfirmed, taqrib_conflict; never
         manual_override_r101), candidates sourced 'taqrib' (the old entry's death) are
         dropped, then death_sanitize_g's Step-1A v4 rules run with the NEW entry: ceiling 360;
         era window ±40 y of the new tabaqa (else tabaqa 1 for a v2b Companion, else
         tabaqa_imputed, else none; with none, a restored candidate must fit >= 1 dated graph
         teacher, -5 <= d - dt <= 85, else era_teachers_e2 — decision 120 E2-d); Taqrib precedence
         (±2 y confirmation keeps ±10 y; an
         uncorroborated conflict > 2 y is rejected as taqrib_uncorroborated, a corroborated
         one joins; Taqrib alone is a gain); med_death = median, trimmed to ±25 y with >= 3
         points. The v2b Companion flag is applied before the final pass (it sets the window
         of rows left without an entry).
 sahabi  `is_sahabi` := v2b text rule where the entry text was found (old flag kept as
         `is_sahabi_v1` on changed rows); rows without text keep their flag. Taqrib tabaqa is
         never an input (ruling 119, option 4(b) rejected).
 pointers (decision 120) a cross-reference row («… هو: X، يأتي», «اسمه: X») whose pointer
         resolves to one backbone row is tombstoned into it (groups pooled).
Invariant (asserted): no live row whose Taqrib entry E2 introduced or changed shares that number
with another live row (pre-existing duplicates among untouched joins are counted, not asserted).
stdlib only.
"""
import json, sys, os, collections, statistics

ONLY = None
if '--only' in sys.argv:
    ONLY = set(sys.argv[sys.argv.index('--only') + 1].split(','))
def on(step):
    return ONLY is None or step in ONLY
EDGES = (sys.argv[sys.argv.index('--edges') + 1] if '--edges' in sys.argv
         else 'graph_v49g4_edges.jsonl' if os.path.exists('graph_v49g4_edges.jsonl') else 'graph_v49g3_edges.jsonl')

WINDOWS = {1: (1, 115), 2: (50, 125), 3: (75, 145), 4: (95, 165), 5: (115, 185),
           6: (135, 205), 7: (155, 225), 8: (175, 245), 9: (195, 265),
           10: (215, 285), 11: (235, 305), 12: (255, 330)}
RESTORE = {'era_window_san', 'outside tabaqa window', 'taqrib_unconfirmed', 'taqrib_conflict', 'era_window_e2',
           'era_teachers_e2'}   # E2-d rejections are re-tested in the final pass (review E2, fix 3)

rows = [json.loads(l) for l in open('tahdhib_merged_v49ksb.jsonl', encoding='utf-8')]
N = len(rows)
before_live = sum(1 for r in rows if r.get('merged_into') is None)
before_tq = sum(1 for r in rows if r.get('merged_into') is None and r.get('taqrib'))
audit = {}
for l in open('itemE2_taqrib_audit.jsonl', encoding='utf-8'):
    o = json.loads(l); audit[o['row']] = o
sah = {}
for l in open('itemE2_sahabi_audit.jsonl', encoding='utf-8'):
    o = json.loads(l); sah[o['row']] = o
nb = collections.defaultdict(set)
teachers_of = collections.defaultdict(set)
for l in open(EDGES, encoding='utf-8'):
    o = json.loads(l); nb[o['student']].add(o['teacher']); nb[o['teacher']].add(o['student'])
    teachers_of[o['student']].add(o['teacher'])
deg = {k: len(v) for k, v in nb.items()}

log = collections.defaultdict(list)
tq_changed = set()
counts = collections.Counter()
def tqno(i):
    return (rows[i].get('taqrib') or {}).get('no')

# ---------------------------------------------------------------- swap
if on('swap'):
    done = set()
    for i, a in sorted(audit.items()):
        if a.get('verdict') != 'SWAP' or i in done:
            continue
        j = a['swap_with']
        if audit.get(j, {}).get('swap_with') != i:
            continue
        rows[i]['taqrib'], rows[j]['taqrib'] = rows[j]['taqrib'], rows[i]['taqrib']
        for x, y in ((i, j), (j, i)):
            log[x].append({'step': 'swap', 'with': y, 'taqrib_no': tqno(x)})
            tq_changed.add(x)
        done |= {i, j}
        counts['swap_pairs'] += 1

# ---------------------------------------------------------------- purge
purged = {}
if on('purge'):
    for i, a in sorted(audit.items()):
        if a.get('verdict') == 'CONFLICT_NAME' and rows[i].get('taqrib') and i not in tq_changed:
            purged[i] = rows[i]['taqrib']
            rows[i]['taqrib_misjoin'] = rows[i]['taqrib']
            rows[i]['taqrib'] = None
            log[i].append({'step': 'purge', 'taqrib_no': purged[i].get('no'), 'conflict_pos': a.get('pos')})
            tq_changed.add(i)
            counts['purged'] += 1

# ---------------------------------------------------------------- home (inverse-unique)
syn_targets = collections.Counter()
for s, a in audit.items():
    if a.get('verdict') == 'SYN_UNIQUE' and rows[s].get('merged_into') is None:
        syn_targets[a['candidates'][0]['row']] += 1
home_claims = collections.defaultdict(list)
for i in purged:
    homes = audit[i].get('home_candidates') or []
    if len(homes) == 1:
        home_claims[homes[0]['row']].append(i)
homed = {}
if on('home'):
    for h, claimants in sorted(home_claims.items()):
        if len(claimants) != 1:
            counts['home_held_two_claims'] += len(claimants); continue
        i = claimants[0]
        if rows[h].get('taqrib') or rows[h].get('merged_into') is not None:
            counts['home_held_target_has_entry'] += 1; continue
        rows[h]['taqrib'] = purged[i]
        rows[h]['taqrib_moved_from'] = i
        log[h].append({'step': 'home', 'from': i, 'taqrib_no': purged[i].get('no')})
        log[i].append({'step': 'home_out', 'to': h})
        tq_changed.add(h); homed[i] = h
        counts['homed'] += 1
unhomed = sorted(set(purged) - set(homed))

# ---------------------------------------------------------------- deaths (Step-1A v4)
def point(v):
    return (v[0] + v[-1]) / 2 if isinstance(v, list) else v

def rederive(i, tag):
    r = rows[i]
    tq = r.get('taqrib') or {}
    rej_in = list(r.get('death_rejected') or [])
    restored = [{k: v for k, v in c.items() if k != 'reason'} for c in rej_in
                if c.get('reason') in RESTORE and c.get('source') != 'taqrib']
    rejected = [c for c in rej_in if c.get('reason') not in RESTORE
                and not (c.get('reason') == 'taqrib_uncorroborated' and c.get('source') == 'taqrib')]
    cands = [c for c in (r.get('death_candidates') or []) if c.get('source') != 'taqrib'] + restored
    if tq.get('tabaqa') is not None:
        tab = tq.get('tabaqa')
    elif r.get('is_sahabi'):
        tab = 1
    else:
        tab = r.get('tabaqa_imputed')
    td = tq.get('death')
    # E2-d: with no window, a RESTORED candidate (one an earlier, now-void window had rejected)
    # must fit at least one dated graph teacher of the row (-5 <= d - dt <= 85, graph era_strict's
    # widest bound); a row with no dated teacher is not tested (absence is neutral).
    # Row 4902 (teacher Abu Umama d. 86) otherwise took d. 230 from another man's sentence.
    tds = [d for d in (point(rows[t].get('med_death')) for t in teachers_of.get(i, ()))
           if isinstance(d, (int, float))]
    restored_ids = {id(c) for c in restored}
    base = []
    for c in cands:
        p = point(c.get('value'))
        if not isinstance(p, (int, float)):
            continue
        if p > 360:
            rejected.append({**c, 'reason': 'ceiling_san'}); continue
        if tab in WINDOWS:
            lo, hi = WINDOWS[tab]
            if p < lo - 40 or p > hi + 40:
                rejected.append({**c, 'reason': 'era_window_e2'}); continue
        elif id(c) in restored_ids and tds and not any(-5 <= p - d <= 85 for d in tds):
            rejected.append({**c, 'reason': 'era_teachers_e2'}); continue
        base.append(c)
    rule = 'span_only'
    if isinstance(td, int):
        confirmed = [c for c in base if abs(point(c['value']) - td) <= 2]
        if confirmed:
            final = [c for c in base if abs(point(c['value']) - td) <= 10]
            for c in base:
                if c not in final:
                    rejected.append({**c, 'reason': 'taqrib_unconfirmed'})
            base, rule = final, 'taqrib_confirmed'
        elif base:
            if any(abs(point(c['value']) - td) <= 10 for c in base):
                base = base + [{'value': td, 'source': 'taqrib', 'snippet': 'taqrib death (corroborated conflict)'}]
                rule = 'taqrib_conflict_corroborated'
            else:
                rejected.append({'value': td, 'source': 'taqrib', 'snippet': 'taqrib death (uncorroborated conflict)',
                                 'reason': 'taqrib_uncorroborated'})
                rule = 'taqrib_conflict_rejected'
        else:
            base, rule = [{'value': td, 'source': 'taqrib', 'snippet': 'taqrib death'}], 'taqrib_gain'
    pts = [point(c['value']) for c in base]
    med = None
    if pts:
        med = statistics.median(pts)
        if len(pts) >= 3:
            med = statistics.median([p for p in pts if abs(p - med) <= 25] or pts)
        med = int(med) if float(med).is_integer() else med
    old = r.get('med_death')
    r['death_candidates'] = base
    r['death_rejected'] = rejected
    r['death'] = [min(pts), max(pts)] if len(pts) > 1 and min(pts) != max(pts) else (pts[0] if pts else None)
    r['med_death'] = med
    if old != med:
        log[i].append({'step': 'deaths_' + tag, 'med_from': old, 'med_to': med, 'rule': rule, 'window_tabaqa': tab,
                       'manual_override_r101': any(c.get('reason') == 'manual_override_r101' for c in rej_in)})
        counts['deaths_changed_' + tag] += 1

if on('deaths'):
    for i in sorted(tq_changed):
        if rows[i].get('merged_into') is None:
            rederive(i, 'prelim')

# ---------------------------------------------------------------- twins
def pool(groups):
    """tombstone_synth_dups.pool: re-pool by (critic, scope_kind, scope_teacher), min per axis."""
    by = {}
    for g in groups:
        key = (g.get('critic'), g.get('scope_kind'), g.get('scope_teacher'))
        if key not in by:
            by[key] = {'critic': g.get('critic'), 'phrases': set(), 'obs_2d': [None, None],
                       'scope_kind': g.get('scope_kind'), 'scope_teacher': g.get('scope_teacher'),
                       'critic_role': g.get('critic_role', 'CRITIC'),
                       'grm_eligible': bool(g.get('grm_eligible')), 'sources': set()}
        m = by[key]
        m['phrases'] |= set(g.get('phrases') or [])
        for ax in (0, 1):
            v = (g.get('obs_2d') or [None, None])[ax]
            if v is not None and (m['obs_2d'][ax] is None or v < m['obs_2d'][ax]):
                m['obs_2d'][ax] = v
        m['grm_eligible'] = m['grm_eligible'] or bool(g.get('grm_eligible'))
        m['sources'] |= set(g.get('sources') or [])
    out = []
    for m in by.values():
        m['phrases'] = sorted(m['phrases']); m['sources'] = sorted(m['sources'])
        out.append(m)
    return out

def tombstone(s, t, step, extra):
    sg, tg = rows[s].get('groups') or [], rows[t].get('groups') or []
    rows[t]['groups'] = pool(tg + sg)
    rows[s]['groups'] = []
    rows[s]['merged_into'] = t
    log[s].append({'step': step + '_tombstone', 'into': t, 'degree': deg.get(s, 0), **extra})
    log[t].append({'step': step + '_target', 'from': s, 'groups_moved': len(sg),
                   'groups_before': len(tg), 'groups_after': len(rows[t]['groups'])})

if on('twins'):
    for s, a in sorted(audit.items()):
        if a.get('verdict') != 'SYN_UNIQUE' or rows[s].get('merged_into') is not None:
            continue
        t = a['candidates'][0]['row']
        why = None
        if syn_targets[t] > 1:
            why = 'collision'
        elif t in home_claims:
            why = 'home_claim'
        elif rows[t].get('taqrib') or rows[t].get('merged_into') is not None:
            why = 'target_has_entry'
        else:
            d1, d2 = rows[s].get('med_death'), rows[t].get('med_death')
            if d1 is not None and d2 is not None and abs(d1 - d2) > 10:
                why = 'death_conflict'
            elif deg.get(s, 0) > 0:
                shared = nb[s] & nb[t]
                if not (len(shared) >= 2 or any(deg.get(x, 0) < 20 for x in shared)):
                    why = 'rule_8b'
        if why:
            counts['twin_held_' + why] += 1
            continue
        rows[t]['taqrib'] = rows[s]['taqrib']
        rows[t]['taqrib_from_twin'] = s
        tombstone(s, t, 'twin', {'taqrib_no': tqno(t)})
        tq_changed.add(t)
        counts['twins'] += 1

# ---------------------------------------------------------------- e1 (ruled round-E1 tombstones)
# Antigravity, collaboration/reviews/E1-antigravity.md §2.2: accept these 5, reject 10417->3370;
# "carry the synthesis row's Taqrib # where the target's is wrong" (1014, 3086, 4629 hold a homonym's
# entry that E2's nasab test cannot see: same ism and father).
E1_RULED = {10019: 1014, 10187: 2252, 10347: 3086, 10508: 3639, 10669: 4629}
if on('e1'):
    for s, t in sorted(E1_RULED.items()):
        if rows[s].get('merged_into') is not None:
            counts['e1_already_' + ('same_target' if rows[s]['merged_into'] == t else 'other_target')] += 1
            continue
        if rows[t].get('merged_into') is not None:
            counts['e1_held_target_merged'] += 1; continue
        if rows[s].get('taqrib') and tqno(s) != tqno(t):
            if rows[t].get('taqrib'):
                rows[t]['taqrib_misjoin'] = rows[t]['taqrib']
            rows[t]['taqrib'] = rows[s]['taqrib']
            rows[t]['taqrib_from_twin'] = s
            tq_changed.add(t)
        tombstone(s, t, 'e1', {'taqrib_no': tqno(t)})
        counts['e1_tombstones'] += 1

# ---------------------------------------------------------------- sahabi
if on('sahabi'):
    for i, o in sorted(sah.items()):
        old = bool(rows[i].get('is_sahabi'))
        if o['new'] != old:
            rows[i]['is_sahabi_v1'] = old
            rows[i]['is_sahabi'] = o['new']
            log[i].append({'step': 'sahabi', 'from': old, 'to': o['new'], 'formula': o.get('formula'), 'neg': o.get('neg')})
            counts['sahabi_to_true' if o['new'] else 'sahabi_to_false'] += 1

if on('deaths'):
    for i in sorted(tq_changed):
        if rows[i].get('merged_into') is None:
            rederive(i, 'final')

# ---------------------------------------------------------------- pointers (decision 120)
if on('pointers') and os.path.exists('itemE2_pointer_audit.jsonl'):
    for l in open('itemE2_pointer_audit.jsonl', encoding='utf-8'):
        o = json.loads(l)
        if o.get('verdict') != 'RESOLVED':
            continue
        p, t = o['row'], o['target']
        if rows[p].get('merged_into') is not None or rows[t].get('merged_into') is not None:
            counts['pointer_held_merged'] += 1; continue
        tombstone(p, t, 'pointer', {'pointer_text': o.get('pointer_text')})
        counts['pointers'] += 1

# ---------------------------------------------------------------- invariant + outputs
touched = {i for i in tq_changed if rows[i].get('merged_into') is None}   # rows whose entry E2 introduced or changed
live_no = collections.defaultdict(list)
for i, r in enumerate(rows):
    if r.get('merged_into') is None and tqno(i):
        live_no[tqno(i)].append(i)
dups = {no: rs for no, rs in live_no.items() if len(rs) > 1 and touched & set(rs)}
assert not dups, f'duplicate live Taqrib numbers on E2-touched rows: {list(dups.items())[:10]}'
assert len(rows) == N

with open('tahdhib_merged_v49ksc.jsonl', 'w', encoding='utf-8', newline='\n') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
with open('itemE2_changes.jsonl', 'w', encoding='utf-8', newline='\n') as f:
    for i in sorted(log):
        f.write(json.dumps({'row': i, 'header': (rows[i].get('header') or '')[:90], 'changes': log[i]},
                           ensure_ascii=False) + '\n')
summary = {'rows': N, 'live_before': before_live, 'live_after': sum(1 for r in rows if r.get('merged_into') is None),
           'changed_rows': len(log), 'counts': dict(sorted(counts.items())), 'edges_for_8b': EDGES,
           'purged_not_homed': len(unhomed),
           'live_with_taqrib_before': before_tq,
           'live_with_taqrib_after': sum(1 for r in rows if r.get('merged_into') is None and r.get('taqrib')),
           'live_is_sahabi_after': sum(1 for r in rows if r.get('merged_into') is None and r.get('is_sahabi')),
           'pre_existing_duplicate_taqrib_numbers_untouched': sum(1 for rs in live_no.values() if len(rs) > 1)}
json.dump(summary, open('itemE2_summary.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(summary, ensure_ascii=False))
