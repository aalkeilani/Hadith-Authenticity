#!/usr/bin/env python3
"""Layer 3, ent24 (decision 139): ent22 on tahdhib_merged_v49kt, graph g6, Pass 2 rank11 and fit_pass1_ent22, whose ratings are looked up by row (`uid`). Method unchanged.
Reads tahdhib_merged_v49kt.jsonl, graph_v49g6.jsonl, fit_pass1_ent22_posteriors.json, pass2_delta_pair_rank11.jsonl, sama_e4.jsonl. Writes layer3_edges_ent24.jsonl.
(ent23 is this script's predecessor ent22 run on g6.) ent22 header:

Layer 3, ent22: the combined-rescore Layer 3 (decision 122, ruling D1 (b); review 121c-122 §4).

Role: P_link per attested graph edge (era/death gate x 0.97 x attested-edge mode 0.97, with
majority sama' clamps), hop fidelity F = expit(1.4 + mem_mean + Delta_mem(pair)) and honesty
TH = expit(3.0 + 0.7*hon_mean).

Changes from ent21 (logic otherwise unchanged):
- D1 (b): the attested-edge mode is a flat 0.97. ent10 to ent21 carried a per-row tadlis lookup
  that never fired: `_ROWIDX = {}` emptied the row index, so the scanned tiers
  (tadlis_tiers_e4_flat.json) were never read. Its Taqrib fallback read `taqrib.tadlis`, which
  is a boolean, so `True == 1` gave 0.88 to 5 rows by accident. Both are removed.
  Tadlis tiers act only on unattested hops, in fusion, until D1 option (c) (per-hop sigha-gated
  tiers on graph edges) lands after the rescore.
- sama' votes are counted on live uids. Each (student, teacher) is mapped through chained
  tombstone redirects (merged_into, `is not None`) before the majority vote, and the clamps
  test the same live pairs. ent21 added (1419, 605) to the edge domain but tested the
  unmapped (1419, 791), so that pair lost its 0.99 clamp (pos-majority 245, clamps 244).
- Pass 2 is pass2_delta_pair_rank9.jsonl (ruling 122 Q5).
Inputs (cwd): tahdhib_merged_v49ksc.jsonl, graph_v49g4.jsonl, fit_pass1_ent21_posteriors.json,
pass2_delta_pair_rank9.jsonl, sama_e4.jsonl. Output (cwd): layer3_edges_ent22.jsonl.
"""
import json
import numpy as np
from scipy.special import expit
from collections import defaultdict

rows = [json.loads(l) for l in open('tahdhib_merged_v49kt.jsonl', encoding='utf-8')]
_merged = {i: r['merged_into'] for i, r in enumerate(rows) if r.get('merged_into') is not None}
def _um(i):
    seen = set()
    while i in _merged and i not in seen:      # follow tombstone chains to the live row
        seen.add(i); i = _merged[i]
    return i
graph = {}
for l in open('graph_v49g6.jsonl', encoding='utf-8'):
    o = json.loads(l)
    graph[o['row']] = o
post = {}
for o in json.load(open('fit_pass1_ent22_posteriors.json', encoding='utf-8')):
    post[o['uid']] = o
deltas = {}
for l in open('pass2_delta_pair_rank11.jsonl', encoding='utf-8'):
    d = json.loads(l)
    if d.get('student_uid') is not None and d.get('teacher_uid') is not None:
        deltas[(d['student_uid'], d['teacher_uid'], d['axis'])] = d['delta_mean']
# Rank 6 / round-91 contested-edge rule: per-pair record counts;
# clamp only on a strict majority; ties are contested -> no clamp. (ent22: live uids)
_pair_votes = defaultdict(lambda: [0, 0])
for l in open('sama_e4.jsonl', encoding='utf-8'):
    s = json.loads(l)
    if s.get('student_uid') is None or s.get('teacher_uid') is None:
        continue
    key = (_um(s['student_uid']), _um(s['teacher_uid']))
    if key[0] == key[1]:
        continue
    raw = s.get('raw') or ''
    if 'لم يسمع' in raw or 'لا يسمع' in raw or 'لم يدرك' in raw or 'لم يلق' in raw:
        _pair_votes[key][1] += 1
    else:
        _pair_votes[key][0] += 1
sama_pos = {p for p, (a, b) in _pair_votes.items() if a > b}
sama_neg = {p for p, (a, b) in _pair_votes.items() if b > a}
CONTESTED = {p for p, (a, b) in _pair_votes.items() if a == b and a > 0}
print('sama pairs (live uids):', len(_pair_votes), '| pos-majority:', len(sama_pos),
      '| neg-majority:', len(sama_neg), '| contested ties (no clamp):', len(CONTESTED))
ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165, 9: 180, 10: 200, 11: 225, 12: 250}
def med_death(r):
    d = [c['value'] if isinstance(c, dict) else c for c in r.get('death_candidates', []) if (isinstance(c, dict) and isinstance(c.get('value'), int)) or isinstance(c, int)]
    return sorted(d)[len(d) // 2] if d else None
def era_gate(srow, trow):
    ds, dt = med_death(srow), med_death(trow)
    if ds and dt:
        gap = ds - dt
        if -5 <= gap <= 55: return 0.98
        if 55 < gap <= 75: return 0.85
        if gap < -25: return 0.05
        return 0.40
    ts = (srow.get('taqrib') or {}).get('tabaqa') or srow.get('tabaqa_imputed')
    tt = (trow.get('taqrib') or {}).get('tabaqa') or trow.get('tabaqa_imputed')
    if ts in ERA_MU and tt in ERA_MU:
        gap = ERA_MU[ts] - ERA_MU[tt]
        if -10 <= gap <= 55: return 0.98
        if 55 < gap <= 75: return 0.85
        if gap < -25: return 0.90   # attested-context tag-conflict rule (round 30)
        return 0.40
    return 0.70
MODE_ATTESTED = 0.97    # D1 (b): flat attested-edge mode; tiers act on unattested hops in fusion

edges = set()
for i, v in graph.items():
    for t in v['teachers']:
        edges.add((i, t))
    for s in v['students']:
        edges.add((s, i))
# Step 5D (round 107): union every majority sama' pair into the edge domain
# so all pos / neg clamps stay active even when the pair has no graph edge
# (negative clamps target unattested/mursal links by design).
_before = len(edges)
edges |= sama_pos | sama_neg
print('sama union added', len(edges) - _before, 'non-graph edges')
out = []
stats = {'edges': 0, 'sama_pos_clamp': 0, 'sama_neg_clamp': 0}
for (s, t) in sorted(edges):
    srow, trow = rows[s], rows[t]
    if (s, t) in sama_neg:
        plink = 0.02
        stats['sama_neg_clamp'] += 1
    elif (s, t) in sama_pos:
        plink = 0.99
        stats['sama_pos_clamp'] += 1
    else:
        plink = era_gate(srow, trow) * 0.97 * MODE_ATTESTED
    o = post.get(s, {})
    F = float(expit(1.4 + o.get('mem_mean', 0.0) + deltas.get((s, t, 'mem'), 0.0)))
    TH = float(expit(3.0 + 0.7 * o.get('hon_mean', 0.0)))
    out.append({'student_uid': s, 'teacher_uid': t, 'p_link': round(float(plink), 4),
                'hop_fidelity': round(F, 4), 'honesty': round(TH, 4)})
    stats['edges'] += 1
print(stats)
print('P_link mean:', round(float(np.mean([e['p_link'] for e in out])), 3),
      '| <0.1 share:', round(float(np.mean([e['p_link'] < 0.1 for e in out])), 3))
with open('layer3_edges_ent24.jsonl', 'w', encoding='utf-8') as f:
    for e in out:
        f.write(json.dumps(e, ensure_ascii=False) + '\n')
print('layer3_edges_ent24.jsonl written')
