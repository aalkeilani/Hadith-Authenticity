#!/usr/bin/env python3
"""Layer 3, ent21: the ent20h build re-pointed at the combined-rescore stack (decision 121, gate 2).

Role: P_link per attested graph edge (era/death gate x 0.97 x mode, with majority sama' clamps),
hop fidelity F = expit(1.4 + mem_mean + Delta_mem(pair)) and honesty TH = expit(3.0 + 0.7*hon_mean).
Logic unchanged from ent20h. Inputs changed:
- tahdhib_merged_v49ksc.jsonl (E2) for v49ks; graph_v49g4.jsonl (E2, 69,030 edges) for graph_v49g2;
- fit_pass1_ent21_posteriors.json (beta = 0, ruling 121) for ent19;
- pass2_delta_pair_rank8.jsonl (full refit) for rank5b.
Also unchanged, on purpose: the `_ROWIDX = {}` reset below. It disables the scanned tadlis tiers
(tadlis_tiers_e4_flat.json) in Layer 3, and has done so since ent10. Ruling 121 asks that this be
tracked apart (decision 122, D1, open); until it is ruled, tiers act only in fusion, on unattested hops.
Inputs (cwd): the four above + sama_e4.jsonl + tadlis_tiers_e4_flat.json.
Output (cwd): layer3_edges_ent21.jsonl.
"""
import json
import numpy as np
from scipy.special import expit

rows = [json.loads(l) for l in open('tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
_ROWIDX = {id(r): i for i, r in enumerate(rows)}
graph = {}
for l in open('graph_v49g4.jsonl', encoding='utf-8'):
    o = json.loads(l)
    graph[o['row']] = o
post = {}
for o in json.load(open('fit_pass1_ent21_posteriors.json', encoding='utf-8')):
    post[o['entry'] + '|' + o['header'][:20]] = o
def posterior(r):
    return post.get(str(r.get('entry')) + '|' + (r.get('header') or '')[:20], {})
deltas = {}
for l in open('pass2_delta_pair_rank8.jsonl', encoding='utf-8'):
    d = json.loads(l)
    if d.get('student_uid') is not None and d.get('teacher_uid') is not None:
        deltas[(d['student_uid'], d['teacher_uid'], d['axis'])] = d['delta_mean']
# Rank 6 / round-91 contested-edge rule: per-pair record counts;
# clamp only on a strict majority; ties are contested -> no clamp.
from collections import defaultdict as _dd
_pair_votes = _dd(lambda: [0, 0])
for l in open('sama_e4.jsonl', encoding='utf-8'):
    s = json.loads(l)
    if s.get('student_uid') is None or s.get('teacher_uid') is None:
        continue
    raw = s.get('raw') or ''
    if 'لم يسمع' in raw or 'لا يسمع' in raw or 'لم يدرك' in raw or 'لم يلق' in raw:
        _pair_votes[(s['student_uid'], s['teacher_uid'])][1] += 1
    else:
        _pair_votes[(s['student_uid'], s['teacher_uid'])][0] += 1
sama_pos = {p for p, (a, b) in _pair_votes.items() if a > b}
sama_neg = {p for p, (a, b) in _pair_votes.items() if b > a}
CONTESTED = {p for p, (a, b) in _pair_votes.items() if a == b and a > 0}
print('sama pairs:', len(_pair_votes), '| pos-majority:', len(sama_pos),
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
_E3_TIERS = {int(k): v for k, v in json.load(open('tadlis_tiers_e4_flat.json', encoding='utf-8')).items()}
_ROWIDX = {}
def p_mode(r):
    td = _E3_TIERS.get(_ROWIDX.get(id(r)))
    if td is None:
        td = (r.get('taqrib') or {}).get('tadlis')
    return {1: 0.88, 2: 0.85, 3: 0.40, 4: 0.15, 5: 0.15}.get(td, 0.97)

edges = set()
for i, v in graph.items():
    for t in v['teachers']:
        edges.add((i, t))
    for s in v['students']:
        edges.add((s, i))
# Step 5D (round 107): union every majority sama' pair into the edge domain
# so all 151 pos / 68 neg clamps stay active even when the pair has no
# graph edge (negative clamps target unattested/mursal links by design).
_merged = {i: r['merged_into'] for i, r in enumerate(rows) if r.get('merged_into')}
def _um(i): return _merged.get(i, i)
_before = len(edges)
edges |= {(_um(s), _um(t)) for (s, t) in sama_pos | sama_neg}
print('sama union added', len(edges) - _before, 'non-graph edges')
out = []
stats = {'edges': 0, 'sama_pos_clamp': 0, 'sama_neg_clamp': 0}
for (s, t) in edges:
    srow, trow = rows[s], rows[t]
    if (s, t) in sama_neg:
        plink = 0.02
        stats['sama_neg_clamp'] += 1
    elif (s, t) in sama_pos:
        plink = 0.99
        stats['sama_pos_clamp'] += 1
    else:
        plink = era_gate(srow, trow) * 0.97 * p_mode(srow)
    o = posterior(srow)
    F = float(expit(1.4 + o.get('mem_mean', 0.0) + deltas.get((s, t, 'mem'), 0.0)))
    TH = float(expit(3.0 + 0.7 * o.get('hon_mean', 0.0)))
    out.append({'student_uid': s, 'teacher_uid': t, 'p_link': round(float(plink), 4),
                'hop_fidelity': round(F, 4), 'honesty': round(TH, 4)})
    stats['edges'] += 1
print(stats)
print('P_link mean:', round(float(np.mean([e['p_link'] for e in out])), 3),
      '| <0.1 share:', round(float(np.mean([e['p_link'] < 0.1 for e in out])), 3))
with open('layer3_edges_ent21.jsonl', 'w', encoding='utf-8') as f:
    for e in out:
        f.write(json.dumps(e, ensure_ascii=False) + '\n')
print('layer3_edges_ent21.jsonl written')
