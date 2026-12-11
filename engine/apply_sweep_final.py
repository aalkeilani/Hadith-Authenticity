#!/usr/bin/env python3
"""Final sweep application: plan v2 + round-9 tokens -> tahdhib_merged_v49is.jsonl.
Usage: python3 apply_sweep_final.py [round9_tokens.jsonl]
Without the tokens file, runs in scaffold mode (tokens STAGE2_UNTAGGED)."""
import json, sys, collections, importlib.util
sys.path.insert(0, '.')
TOKENS_FILE = sys.argv[1] if len(sys.argv) > 1 else None
rows = [json.loads(l) for l in open('tahdhib_merged_v49hs.jsonl', encoding='utf-8')]
plan = json.load(open('sweep_plan2.json', encoding='utf-8'))
rec3 = json.load(open('seg_recovery3.json', encoding='utf-8'))['recovered']
rec2 = json.load(open('seg_recovery2.json', encoding='utf-8'))['recovered']
inp = [json.loads(l) for l in open('unresolved_all.jsonl', encoding='utf-8')]
prop = [json.loads(l) for l in open('/home/hatch/workspace/user/files/round8_critic_proposals.jsonl', encoding='utf-8')]
audit = {r['line']: dict(r) for r in plan['audit']}
spec = importlib.util.spec_from_file_location('rp', 'reduce_patched.py')
rp = importlib.util.module_from_spec(spec); spec.loader.exec_module(rp)
from merge_stage2 import tokens_for, role_of
whitelist = set(json.load(open('critic_whitelist.json', encoding='utf-8'))['whitelist'])
# round-9 tokens: line -> list of tokens aligned with the clauses file phrases
r9 = {}
if TOKENS_FILE:
    for l in open(TOKENS_FILE, encoding='utf-8'):
        d = json.loads(l); r9[d['line']] = d
clauses = {}
for l in open('sweep_clauses.jsonl', encoding='utf-8'):
    d = json.loads(l); clauses[d['line']] = d
VERIFIED_LOW_LINES = {51, 614, 131, 629, 721, 747, 65, 650}
# Pax adjudications on Claude's round-9 name flags (from the round-8 notes' own text):
LINE_CRITIC_FIX = {23: 'أبو نعيم الفضل بن دكين', 184: 'أبو نعيم الأصبهاني', 209: 'أبو سعيد الأشج',
                   258: 'محمد بن إسحاق بن يسار', 331: 'محمد بن إسحاق بن خزيمة', 376: 'محمد بن إسحاق بن خزيمة',
                   480: 'وهيب بن خالد', 570: 'أبو سعيد الحداد', 639: 'محمد بن إسحاق الصاغاني',
                   694: 'وهيب بن خالد', 772: 'وهيب بن خالد', 775: 'أبو سعيد الحداد',
                   783: 'سفيان الثوري', 138: 'ورقاء بن عمر اليشكري'}
# eligibility: critic verified if all its group records are high/medium or verified lows
critic_confs = collections.defaultdict(list)
for row_idx, critic, sk, st, phrases, ln in plan['plan_groups']:
    critic_confs[LINE_CRITIC_FIX.get(ln, critic)].append((ln, prop[ln-1].get('confidence')))
verified_critics = set()
for c, lst in critic_confs.items():
    if all(conf in ('high', 'medium') or ln in VERIFIED_LOW_LINES for ln, conf in lst):
        verified_critics.add(c)
def phrases_for(ln, planned):
    if planned: return planned, 'typed'
    if str(ln) in rec3: return rec3[str(ln)]['phrases'], 'raw_inherit_or_segkey'
    if str(ln) in rec2: return [rec2[str(ln)]['phrase']], 'raw_seg_slice'
    return [], 'none'
# pool plans: key (row, critic, scope_kind, scope_teacher) -> {phrases, tokens, lines}
pool = {}
for row_idx, critic, sk, st, planned, ln in plan['plan_groups']:
    critic = LINE_CRITIC_FIX.get(ln, critic)
    ph, src = phrases_for(ln, planned)
    toks = []
    if ln in clauses and ln in r9:
        ctoks = r9[ln].get('tokens') or []
        audit[ln]['r9_tokens'] = ctoks
        cph = clauses[ln]['phrases']
        if len(ctoks) == len(cph) and len(ph) == len(cph):
            pairs = [(p, t) for p, t in zip(ph, ctoks) if t != 'NONE']
            ph = [p for p, _ in pairs]; toks = [t for _, t in pairs]
    key = (row_idx, critic, sk, st)
    slot = pool.setdefault(key, {'phrases': [], 'tokens': [], 'lines': []})
    for p in ph:
        if p not in slot['phrases']: slot['phrases'].append(p)
    for t in toks:
        if t not in slot['tokens']: slot['tokens'].append(t)
    slot['lines'].append(ln)
    audit[ln]['phrase_source'] = src
def min_axis(stored, fresh):
    vals = [v for v in (stored, fresh) if v is not None]
    return min(vals) if vals else None
stats = collections.Counter(); new_whitelist = set()
for (row_idx, critic, sk, st), slot in sorted(pool.items()):
    if not slot['phrases']:
        for ln in slot['lines']: audit[ln]['apply'] = 'no_phrases_holdout'
        stats['pools_no_phrases'] += 1; continue
    row = rows[row_idx]
    role = role_of(critic)
    elig = (role == 'CRITIC') and (critic in whitelist or critic in verified_critics)
    if critic not in whitelist and critic in verified_critics: new_whitelist.add(critic)
    sem = tokens_for(critic, ' ؛ '.join(slot['phrases']))
    existing = None
    for g in row.get('groups', []):
        if g.get('critic') == critic and g.get('scope_kind', 'GLOBAL') == sk and (g.get('scope_teacher') or g.get('scope_teacher_name')) == st:
            existing = g; break
    if existing is not None:
        merged_ph = list(existing.get('phrases') or [])
        for p in slot['phrases']:
            if p not in merged_ph: merged_ph.append(p)
        merged_toks = list(existing.get('tokens') or [])
        for t in slot['tokens']:
            if t not in merged_toks: merged_toks.append(t)
        merged_sem = list(existing.get('semantics') or [])
        for t in slot['tokens']:
            if t not in merged_sem: merged_sem.append(t)
        if slot['tokens']: existing['semantics'] = merged_sem
        probe = {'critic': critic, 'phrases': merged_ph, 'tokens': merged_toks, 'semantics': existing.get('semantics') or sem}
        fresh_obs, spread = rp.reduce_group(probe)
        old = existing.get('obs_2d') or [None, None]
        existing['phrases'] = merged_ph
        if merged_toks: existing['tokens'] = merged_toks
        existing['obs_2d'] = [min_axis(old[0], fresh_obs[0]), min_axis(old[1], fresh_obs[1])]
        existing['obs_spread'] = spread
        existing['obs_2d_conflict'] = spread > 0
        existing['fit_weight'] = 1.0 / (1 + spread) if spread >= 2 else 1.0
        existing['n_obs'] = existing.get('n_obs', 1) + len(slot['lines'])
        srcs = existing.setdefault('sources', [])
        if 'sweep_r8' not in srcs: srcs.append('sweep_r8')
        stats['groups_merged'] += 1
        for ln in slot['lines']: audit[ln]['apply'] = 'merged_into_existing'
    else:
        g = {'critic': critic, 'phrases': sorted(slot['phrases']), 'scope_kind': sk,
             'scope_teacher': st, 'feeds': 'GLOBAL_VERDICT' if sk == 'GLOBAL' else 'GRM+DELTA',
             'vias': [], 'semantics': slot['tokens'] if slot['tokens'] else sem, 'tokens': slot['tokens'], 'n_obs': len(slot['lines']),
             'critic_role': role, 'grm_eligible': elig, 'sources': ['sweep_r8']}
        obs, spread = rp.reduce_group(g)
        g['obs_2d'] = obs; g['obs_spread'] = spread; g['obs_2d_conflict'] = spread > 0
        g['fit_weight'] = 1.0 / (1 + spread) if spread >= 2 else 1.0
        row.setdefault('groups', []).append(g)
        stats['groups_new'] += 1
        if obs != [None, None]: stats['groups_new_scored'] += 1
        for ln in slot['lines']: audit[ln]['apply'] = 'new_group'
print(dict(stats))
print('rows:', len(rows), '| total groups now:', sum(len(r.get('groups', [])) for r in rows))
if '--apply' in sys.argv:
    with open('tahdhib_merged_v49is.jsonl', 'w', encoding='utf-8') as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    json.dump({'audit': [audit[k] for k in sorted(audit)], 'stats': dict(stats),
               'whitelist_additions': sorted(new_whitelist)}, open('sweep_apply_audit.json', 'w', encoding='utf-8'), ensure_ascii=False)
    wl2 = sorted(whitelist | new_whitelist)
    json.dump({'whitelist': wl2}, open('critic_whitelist_v2.json', 'w', encoding='utf-8'), ensure_ascii=False)
    print('WROTE tahdhib_merged_v49is.jsonl + sweep_apply_audit.json + critic_whitelist_v2.json')
