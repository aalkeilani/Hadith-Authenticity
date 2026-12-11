#!/usr/bin/env python3
# stage1_assemble_merge.py — Hadith Authenticity Engine
# Role: Assembly step: merges Stage-2 waves 1+2 onto the repaired Stage-1 (v24) dataset with the post-merge re-pooling reducer.
# Inputs: tahdhib_stage1_v24.jsonl; Stage-2 wave outputs; critic_whitelist.json.
# Outputs: tahdhib_merged_v2x.jsonl row dataset (pooled groups, obs_2d axis tags).
# Prototype origin: ~/workspace/hadith-library/prototype/merge_all.py
#
"""Merge Stage-2 waves 1+2 onto the repaired/finalized Stage-1 (v24).

Base rows: tahdhib_stage1_v24.jsonl (11,579 rows incl. 1,123 repaired entries,
already canon/remap/whitelist-finalized). Wave-1 inputs: stage2_deterministic
+ stage2_results/shard_*. Wave-2 inputs: stage2_wave2_results/shard_*.
Re-pools over the union per the round-18 lock. Writes tahdhib_merged_v25.jsonl
plus union stream files (*_all.jsonl). Known traps handled: entry may be int
in some shards; whitelist is a dict; duplicate entry numbers -> first row;
entry='' front matter segregated.
"""
import json, glob
from collections import Counter, defaultdict

wl = json.load(open('critic_whitelist.json', encoding='utf-8'))
WHITELIST = set(wl['whitelist']) if isinstance(wl, dict) else set(wl)

rows = [json.loads(l) for l in open('tahdhib_stage1_v24.jsonl', encoding='utf-8')]
first_row = {}
for i, r in enumerate(rows):
    first_row.setdefault(str(r['entry']), i)

def norm_txt(s):
    return ' '.join((s or '').split())

def token_for(phrase):
    import extract13 as X
    p = norm_txt(phrase)
    for lex_phrase, tok in sorted(X.SEMANTIC_DEFAULT.items(), key=lambda kv: -len(kv[0])):
        if lex_phrase in p:
            return tok
    return 'STAGE2_UNTAGGED'

stats = Counter()
new_obs = defaultdict(list)   # row_idx -> [obs dicts]
streams = {'bt': [], 'link': [], 'doctrinal': [], 'unresolved': [], 'frontmatter': []}

def ingest(res, src_tag):
    entry = str(res.get('entry', ''))
    cls = res.get('class', '')
    if entry == '' or entry == 'None':
        streams['frontmatter'].append(res)
        stats[src_tag + '_frontmatter'] += 1
        return
    if cls == 'BIOGRAPHICAL_NOISE':
        stats[src_tag + '_noise'] += 1
        return
    if cls == 'UNRESOLVED_RAW':
        streams['unresolved'].append(res)
        stats[src_tag + '_unresolved'] += 1
        return
    if res.get('critic_id') == 'UNRESOLVED_RAW':
        streams['unresolved'].append(res)
        stats[src_tag + '_unresolved'] += 1
        return
    if cls == 'COMPARATIVE_RANK':
        streams['bt'].append({'entry': entry, 'critic': res.get('critic_id', ''),
                              'type': res.get('type', ''), 'raw': res.get('phrase', '') or res.get('note', ''),
                              'over_student_name': res.get('over_student_name', ''),
                              'source': src_tag})
        stats[src_tag + '_bt'] += 1
        return
    if cls == 'LINK_ATTESTATION':
        streams['link'].append({'entry': entry, 'critic': res.get('critic_id', ''),
                                'teacher_name': None, 'raw': res.get('link', ''),
                                'source': src_tag})
        stats[src_tag + '_link'] += 1
        return
    if cls == 'DOCTRINAL_AFFILIATION':
        streams['doctrinal'].append(res)
        stats[src_tag + '_doctrinal'] += 1
        return
    if cls == 'SCOPED_VERDICT':
        critic = res.get('critic_id', '')
        if not critic or critic == 'UNRESOLVED_RAW':
            streams['unresolved'].append(res)
            stats[src_tag + '_unresolved'] += 1
            return
        if entry not in first_row:
            stats[src_tag + '_orphan_entry'] += 1
            return
        obs = {'critic': critic, 'via': '', 'phrase': res.get('phrase', ''),
               'token': token_for(res.get('phrase', '')),
               'scope_kind': res.get('scope_kind') or 'GLOBAL',
               'scope_teacher_name': res.get('scope_teacher_name', ''),
               'source': 'STAGE2'}
        if res.get('doctrinal_label'):
            obs['doctrinal_label'] = res['doctrinal_label']
        new_obs[first_row[entry]].append(obs)
        stats[src_tag + '_verdict'] += 1
        return
    stats[src_tag + '_unknown_class'] += 1

# wave 1 deterministic
for l in open('stage2_deterministic.jsonl', encoding='utf-8'):
    ingest(json.loads(l), 'w1det')
# wave 1 shards
for path in sorted(glob.glob('stage2_results/shard_*_results.jsonl')):
    for l in open(path, encoding='utf-8'):
        ingest(json.loads(l), 'w1')
# wave 2 shards
for path in sorted(glob.glob('stage2_wave2_results/shard_*_results.jsonl')):
    for l in open(path, encoding='utf-8'):
        ingest(json.loads(l), 'w2')

# re-pool: append obs to each row's pooled groups
groups_before = sum(len(r.get('groups', [])) for r in rows)
added_groups = 0
for idx, obs_list in new_obs.items():
    r = rows[idx]
    by_key = {}
    for g in r.get('groups', []):
        key = (g['critic'], g.get('scope_kind', 'GLOBAL'),
               g.get('scope_teacher') or g.get('scope_teacher_name', ''))
        by_key.setdefault(key, g)
    for o in obs_list:
        key = (o['critic'], o['scope_kind'], o['scope_teacher_name'])
        if key in by_key:
            g = by_key[key]
            g.setdefault('phrases', [])
            if o['phrase'] and o['phrase'] not in g['phrases']:
                g['phrases'].append(o['phrase'])
            g.setdefault('tokens', [])
            if o['token'] not in g['tokens']:
                g['tokens'].append(o['token'])
            g['n_obs'] = g.get('n_obs', 1) + 1
        else:
            g = {'critic': o['critic'], 'via': '', 'scope_kind': o['scope_kind'],
                 'phrases': [o['phrase']] if o['phrase'] else [],
                 'tokens': [o['token']], 'n_obs': 1, 'source': 'STAGE2',
                 'grm_eligible': o['critic'] in WHITELIST}
            if o['scope_teacher_name']:
                g['scope_teacher_name'] = o['scope_teacher_name']
            if o.get('doctrinal_label'):
                g['doctrinal_label'] = o['doctrinal_label']
            r.setdefault('groups', []).append(g)
            by_key[key] = g
            added_groups += 1

groups_after = sum(len(r.get('groups', [])) for r in rows)
elig = sum(1 for r in rows for g in r.get('groups', []) if g.get('grm_eligible'))
with open('tahdhib_merged_v25.jsonl', 'w', encoding='utf-8') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
for name, key in (('bt_all', 'bt'), ('link_all', 'link'),
                  ('doctrinal_all', 'doctrinal'), ('unresolved_all', 'unresolved'),
                  ('frontmatter_all', 'frontmatter')):
    with open(f'{name}.jsonl', 'w', encoding='utf-8') as f:
        for rec in streams[key]:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
print(dict(stats))
print(f'groups {groups_before} -> {groups_after} (+{added_groups} new) | GRM-eligible {elig}')
print('streams:', {k: len(v) for k, v in streams.items()})
