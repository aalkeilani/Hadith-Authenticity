#!/usr/bin/env python3
# layer3_links.py — Hadith Authenticity Engine
# Role: Layer 3: per-edge link model P_link = P_time x P_space x P_mode with sama' clamps, joined to frozen Pass-1 posteriors and Pass-2 deltas to produce per-hop fidelity and honesty terms for chain scoring.
# Inputs: tahdhib_merged_v35e.jsonl; graph_e2.jsonl; sama_e3.jsonl; fit_pass1_ent2_posteriors.json; pass2_delta_pair_ent2.jsonl.
# Outputs: layer3_edges_ent3.jsonl (per-edge p_link, hop_fidelity, honesty).
# Prototype origin: ~/workspace/hadith-library/prototype/layer3_build_ent3.py
#
"""Layer 3 on the rebuilt row_uid graph: edges from graph_uid union lists,
P_link = era/death gate x space x mode with sama_uid clamps; F and honesty
from frozen Pass-1f posteriors + uid delta_pair."""
import json
import numpy as np
from scipy.special import expit

rows = [json.loads(l) for l in open('tahdhib_merged_v35e.jsonl', encoding='utf-8')]
graph = {}
for l in open('graph_e2.jsonl', encoding='utf-8'):
    o = json.loads(l)
    graph[o['row']] = o
post = {}
for o in json.load(open('fit_pass1_ent2_posteriors.json', encoding='utf-8')):
    post[o['entry'] + '|' + o['header'][:20]] = o
def posterior(r):
    return post.get(str(r.get('entry')) + '|' + (r.get('header') or '')[:20], {})
deltas = {}
for l in open('pass2_delta_pair_ent2.jsonl', encoding='utf-8'):
    d = json.loads(l)
    if d.get('student_uid') is not None and d.get('teacher_uid') is not None:
        deltas[(d['student_uid'], d['teacher_uid'], d['axis'])] = d['delta_mean']
sama_pos, sama_neg = set(), set()
for l in open('sama_e3.jsonl', encoding='utf-8'):
    s = json.loads(l)
    if s.get('student_uid') is None or s.get('teacher_uid') is None:
        continue
    raw = s.get('raw') or ''
    if 'لم يسمع' in raw or 'لا يسمع' in raw or 'لم يدرك' in raw or 'لم يلق' in raw:
        sama_neg.add((s['student_uid'], s['teacher_uid']))
    else:
        sama_pos.add((s['student_uid'], s['teacher_uid']))
ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165, 9: 180, 10: 200, 11: 225, 12: 250}
def med_death(r):
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)]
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
def p_mode(r):
    td = (r.get('taqrib') or {}).get('tadlis')
    return {1: 0.97, 2: 0.75, 3: 0.40, 4: 0.15, 5: 0.15}.get(td, 0.97)

edges = set()
for i, v in graph.items():
    for t in v['teachers']:
        edges.add((i, t))
    for s in v['students']:
        edges.add((s, i))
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
with open('layer3_edges_ent3.jsonl', 'w', encoding='utf-8') as f:
    for e in out:
        f.write(json.dumps(e, ensure_ascii=False) + '\n')
print('layer3_edges_ent3.jsonl written')
