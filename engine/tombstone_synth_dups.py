#!/usr/bin/env python3
"""Step 5D part 2: tombstone confirmed synthesis duplicates (Gemini r107).
Input plan: dup_tombstone_plan.json 'strong' set (CONFIRMED + nasab
prefix >= 8), targets from dup_audit2.jsonl. Merges each duplicate's
verdict groups into its backbone target (re-pooled by critic/scope with
the min-per-axis rule), marks the duplicate merged_into, and writes
tahdhib_merged_v49ks.jsonl. Row count and indexing are preserved.
No Pass-1 refit (1874-tombstone precedent); ent19 posteriors stand.
"""
import json, collections

rows = [json.loads(l) for l in open('tahdhib_merged_v49js.jsonl', encoding='utf-8')]
plan = json.load(open('dup_tombstone_plan.json', encoding='utf-8'))['strong']
audit = {json.loads(l)['synth']: json.loads(l) for l in open('dup_audit2.jsonl', encoding='utf-8')}
pairs = []
for s in plan:
    t = audit[s]['targets'][0]['row']
    pairs.append((s, t))
print('tombstoning', len(pairs), 'synthesis duplicates')

def pool(groups):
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
            if v is not None and (m['obs_2d'][ax] is None or v < m['obs_2d'][ax]): m['obs_2d'][ax] = v
        m['grm_eligible'] = m['grm_eligible'] or bool(g.get('grm_eligible'))
        m['sources'] |= set(g.get('sources') or [])
    out = []
    for m in by.values():
        m['phrases'] = sorted(m['phrases']); m['sources'] = sorted(m['sources'])
        out.append(m)
    return out

manifest = []
for s, t in pairs:
    sg = rows[s].get('groups') or []
    tg = rows[t].get('groups') or []
    merged = pool(tg + sg)
    rows[t]['groups'] = merged
    rows[s]['groups'] = []
    rows[s]['merged_into'] = t
    manifest.append({'synth': s, 'target': t, 'groups_moved': len(sg),
                     'target_groups_before': len(tg), 'target_groups_after': len(merged)})
    print(f'  {s} -> {t}: moved {len(sg)} groups (target {len(tg)} -> {len(merged)})')

with open('tahdhib_merged_v49ks.jsonl', 'w', encoding='utf-8') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump(manifest, open('tombstone_manifest.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
tot = sum(len(r.get('groups') or []) for r in rows)
print('v49ks written: rows', len(rows), '| total groups', tot)
