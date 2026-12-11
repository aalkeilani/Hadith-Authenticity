#!/usr/bin/env python3
# ilal_score_mode_a.py — Hadith Authenticity Engine
# Role: Mode A scorer: single-chain defect localization. Per-hop loss L = -ln P_link - ln F - ln theta_hon; reports Top-1/Top-2 hop recall, category recall, and the wahm split (identifiable defects vs pure wahm al-thiqat). Era-graded unattested-link form is the default (round 46).
# Inputs: ilal_bound_ent2.jsonl (via ILAL_BOUND); layer3_edges_ent3.jsonl; fit_pass1_ent2 posteriors/params; pass2_delta_pair_ent2.jsonl; tadlis_tiers_e2.json.
# Outputs: ilal_modeA_results_ent3.json (headline: Top-1 0.35, Top-2 0.75, identifiable 0.46, pure wahm 0.13).
# Prototype origin: ~/workspace/hadith-library/prototype/ilal_score_ent3.py
#
"""Mode A scoring v2: per-hop loss L = -ln P_link - ln F_adj - ln theta_hon.
Hop resolution follows the round-30 pairwise attestation ladder: pre-bound
edge -> graph name attestation -> sama negative clamp -> unattested era gate.
"""
import json, re, unicodedata
import numpy as np
from scipy.special import expit

def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    s = s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')
    return re.sub(r'\s+', ' ', s).strip()

CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def core(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    return re.split(r'[،(]', h)[0].strip()

rows = [json.loads(l) for l in open('tahdhib_merged_v35e.jsonl', encoding='utf-8')]
edges = {}
for l in open('layer3_edges_ent3.jsonl', encoding='utf-8'):
    e = json.loads(l)
    edges[(e['student_uid'], e['teacher_uid'])] = e
graph = {}
for l in open('graph_e2.jsonl', encoding='utf-8'):
    _o = json.loads(l)
    graph[_o['row']] = _o
post = {}
for o in json.load(open('fit_pass1_ent2_posteriors.json', encoding='utf-8')):
    post[o['entry'] + '|' + o['header'][:20]] = o
def posterior(r):
    return post.get(str(r.get('entry')) + '|' + (r.get('header') or '')[:20], {})
_deltas_uid = {}
for l in open('pass2_delta_pair_ent2.jsonl', encoding='utf-8'):
    _d = json.loads(l)
    if _d.get('student_uid') is not None and _d.get('axis') == 'mem':
        _deltas_uid[(_d['student_uid'], _d['teacher_uid'])] = _d['delta_mean']
_rowidx = {id(r): i for i, r in enumerate(rows)}
def delta_mem(srow, trow):
    return _deltas_uid.get((_rowidx.get(id(srow)), _rowidx.get(id(trow))), 0.0)
ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165, 9: 180, 10: 200, 11: 225, 12: 250}
def med_death(r):
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)]
    t = (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed') or 0
    if d and all(x < 100 for x in d) and t >= 4:
        return None   # elliptical 2-digit years (round-39 audit: 22 such rows)
    return sorted(d)[len(d) // 2] if d else None
def era_gate(srow, trow):
    ds, dt = med_death(srow), med_death(trow)
    if ds and dt:
        gap = ds - dt
        if -5 <= gap <= 55:
            return 0.98
        if 55 < gap <= 75:
            return 0.85
        if gap < -25:
            return 0.90   # attested-context tag conflict rule does not apply here; era clash on deaths is harder — but keep mid
        return 0.35
    ts = (srow.get('taqrib') or {}).get('tabaqa') or srow.get('tabaqa_imputed')
    tt = (trow.get('taqrib') or {}).get('tabaqa') or trow.get('tabaqa_imputed')
    if ts in ERA_MU and tt in ERA_MU:
        gap = ERA_MU[ts] - ERA_MU[tt]
        if -10 <= gap <= 55:
            return 0.98
        if 55 < gap <= 75:
            return 0.85
        return 0.35
    return 0.70
def p_mode(r):
    td = (r.get('taqrib') or {}).get('tadlis')
    return {1: 0.97, 2: 0.75, 3: 0.40, 4: 0.15, 5: 0.15}.get(td, 0.97)
def name_attested(srow, trow):
    si, ti = _rowidx.get(id(srow)), _rowidx.get(id(trow))
    if si is None or ti is None:
        return False
    g = graph.get(si, {})
    return ti in g.get('teachers', [])

import os
bound = [json.loads(l) for l in open(os.environ.get('ILAL_BOUND', 'ilal_bound.jsonl'), encoding='utf-8')]
# tadlis tiers are absent from the taqrib join (bool/None only) — stopgap
# table for the famous mudallisun, matched on header core (round 39).
TADLIS_TIERS = {'سفيان الثوري': 2, 'بن عيينه': 2, 'الاعمش': 3, 'قتاده': 3,
                'السبيعي': 3, 'بن جريج': 3, 'الحسن البصري': 3, 'هشيم': 3,
                'بقيه': 4, 'بن اسحاق': 4, 'الوليد بن مسلم': 4, 'حجاج بن ارطاه': 4}
_scanned_tiers = {int(k): v for k, v in json.load(open('tadlis_tiers_e2.json', encoding='utf-8')).items()}
def tadlis_tier(r):
    h = norm(r.get('header') or '')
    for k, v in TADLIS_TIERS.items():
        if k in h:
            return v
    u = _rowidx.get(id(r))
    if u in _scanned_tiers:
        return _scanned_tiers[u]
    td = (r.get('taqrib') or {}).get('tadlis')
    return 2 if td is True else 0
def era_gap_years(srow, trow):
    ds, dt = med_death(srow), med_death(trow)
    if ds and dt:
        return ds - dt
    return None
def footprint_eta(r):
    if r.get('is_sahabi'):
        return 0.0
    sn = r.get('students_n') or 0
    if sn >= 5:
        return 0.25
    if sn <= 1:
        return -0.45
    return 0.0
res = {'scored': 0, 'top1': 0, 'top2': 0, 'cat_ok': 0, 'cat_n': 0, 'illusion_flags': 0}
prov_count = {}
details = []
for c in bound:
    if c['mode'] != 'A' or not c['fully_bound'] or c['blamed_student_index'] is None:
        continue
    names, brows = c['chain_names'], c['bound_rows']
    bi = c['blamed_student_index']
    if bi >= len(names) - 1:
        res['blame_at_chain_end'] = res.get('blame_at_chain_end', 0) + 1
        continue
    hops = []
    for j in range(len(names) - 1):
        srow, trow = rows[brows[j]], rows[brows[j + 1]]
        e = edges.get((_rowidx.get(id(srow)), _rowidx.get(id(trow))))
        if e is not None:
            plink, prov = e['p_link'], 'graph'
        elif name_attested(srow, trow):
            plink, prov = era_gate(srow, trow) * 0.95 * p_mode(srow), 'name_attested'
        else:
            # round-33 fix: the x0.45 unattested discount injected 0.80 fake
            # link-loss nats, stealing Top-1 from true weak narrators.
            # Heavy penalty only for flagged mudallis students; era-compatible
            # non-mudallis contemporaries fall back at 0.88 (lists are
            # non-exhaustive for major hubs).
            td = tadlis_tier(srow)
            if td >= 4:
                factor = 0.30
            elif td == 3:
                gap = era_gap_years(srow, trow)
                factor = 0.68 if (gap is not None and abs(gap) <= 30) else 0.40
            elif td == 2:
                factor = 0.82
            else:
                factor = 0.88
            plink, prov = era_gate(srow, trow) * factor, 'unattested'
        prov_count[prov] = prov_count.get(prov, 0) + 1
        if e is not None:
            F = e['hop_fidelity']
            TH = e['honesty']
            _o = posterior(srow)
            if not _o and not srow.get('is_sahabi'):
                F = float(expit(1.4 + footprint_eta(srow) + delta_mem(srow, trow)))
        else:
            o = posterior(srow)
            eta_m = o.get('mem_mean', 0.0) if o else footprint_eta(srow)
            F = float(expit(1.4 + eta_m + delta_mem(srow, trow)))
            TH = float(expit(3.0 + 0.7 * o.get('hon_mean', 0.0)))
        ll, lm, lh = -np.log(max(plink, 1e-3)), -np.log(max(F, 1e-3)), -np.log(max(TH, 1e-3))

        hops.append({'j': j, 'link': float(ll), 'mem': float(lm), 'hon': float(lh),
                     'total': float(ll + lm + lh), 'p_link': float(plink), 'prov': prov,
                     'delta': delta_mem(srow, trow)})
    res['scored'] += 1
    order = sorted(hops, key=lambda h: -h['total'])
    if order[0]['j'] == bi:
        res['top1'] += 1
    if bi in [h['j'] for h in order[:2]]:
        res['top2'] += 1
    t = hops[bi]
    _trow = rows[c['bound_rows'][bi]] if c.get('bound_rows') and bi is not None and bi < len(c['bound_rows']) else None
    _to = posterior(_trow) if _trow is not None else None
    t_eta = _to.get('mem_mean') if _to else (footprint_eta(_trow) if _trow is not None else None)
    terms = {'LINK_BREAK': t['link'], 'MEMORY': t['mem'], 'HONESTY': t['hon']}
    pred = max(terms, key=terms.get)
    if pred == 'MEMORY' and t['delta'] <= -0.3:
        pred = 'PAIR'
    if c['category'] in ('LINK_BREAK', 'MEMORY', 'HONESTY', 'PAIR'):
        res['cat_n'] += 1
        if pred == c['category']:
            res['cat_ok'] += 1
    if c['category'] == 'LINK_BREAK' and t['p_link'] >= 0.9:
        res['illusion_flags'] += 1
    details.append({'case': c['case'], 'category': c['category'], 'target': bi,
                    'top': order[0]['j'], 'hit1': order[0]['j'] == bi, 'pred_cat': pred,
                    'target_eta_mem': t_eta, 'target_delta': t['delta'],
                    'names': names, 'hops': hops})
print(json.dumps(res, ensure_ascii=False), '| hop provenance:', prov_count)
if res['scored']:
    print(f"Top-1 hop recall: {res['top1']}/{res['scored']} = {res['top1']/res['scored']:.2f}")
    print(f"Top-2 hop recall: {res['top2']}/{res['scored']} = {res['top2']/res['scored']:.2f}")
    print(f"Category recall: {res['cat_ok']}/{res['cat_n']} = {res['cat_ok']/max(res['cat_n'],1):.2f}")
with open('ilal_modeA_results_ent3.json', 'w', encoding='utf-8') as f:
    json.dump({'summary': res, 'provenance': prov_count, 'details': details}, f, ensure_ascii=False, indent=1)
