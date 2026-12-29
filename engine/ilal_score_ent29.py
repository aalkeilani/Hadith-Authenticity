#!/usr/bin/env python3
"""ilal_score_ent29 (decision 139): ilal_score_ent28 with the ratings of fit_pass1_ent22, looked up by row. Method unchanged. ilal_score_ent28 header:
Mode A scoring v2: per-hop loss L = -ln P_link - ln F_adj - ln theta_hon.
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

rows = [json.loads(l) for l in open('tahdhib_merged_v49ks.jsonl', encoding='utf-8')]
edges = {}
for l in open('layer3_edges_ent20h.jsonl', encoding='utf-8'):
    e = json.loads(l)
    edges[(e['student_uid'], e['teacher_uid'])] = e
graph = {}
for l in open('graph_v49g2.jsonl', encoding='utf-8'):
    _o = json.loads(l)
    graph[_o['row']] = _o
post = {}
for o in json.load(open('fit_pass1_ent19_posteriors.json', encoding='utf-8')):
    post[o['uid']] = o
_uid = {id(r): i for i, r in enumerate(rows)}
def posterior(r):
    return post.get(_uid[id(r)], {})
_deltas_uid = {}
for l in open('pass2_delta_pair_ent6.jsonl', encoding='utf-8'):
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
    td = _scanned_tiers.get(_rowidx.get(id(r)))
    if td is None:
        td = (r.get('taqrib') or {}).get('tadlis')
    return {1: 0.88, 2: 0.85, 3: 0.40, 4: 0.15, 5: 0.15}.get(td, 0.97)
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
_scanned_tiers = {int(k): v for k, v in json.load(open('tadlis_tiers_e4_flat.json', encoding='utf-8')).items()}
def tadlis_tier(r):
    u0 = _rowidx.get(id(r))
    if u0 in _scanned_tiers:
        return _scanned_tiers[u0]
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

# ---- Item 3 (Step 3B): two-tier blame transfer on top of the ent24 hop losses ----
import collections
def hop_loss(srow, trow):
    e = edges.get((_rowidx.get(id(srow)), _rowidx.get(id(trow))))
    if e is not None:
        plink, prov = e['p_link'], 'graph'
    elif name_attested(srow, trow):
        plink, prov = era_gate(srow, trow) * 0.95 * p_mode(srow), 'name_attested'
    else:
        td = tadlis_tier(srow)
        if td >= 4: factor = 0.30
        elif td == 3:
            gap = era_gap_years(srow, trow)
            factor = 0.68 if (gap is not None and abs(gap) <= 30) else 0.40
        elif td == 2: factor = 0.82
        else: factor = 0.88
        plink, prov = era_gate(srow, trow) * factor, 'unattested'
    if e is not None:
        F = e['hop_fidelity']; TH = e['honesty']
        _o = posterior(srow)
        if not _o and not srow.get('is_sahabi'):
            F = float(expit(1.4 + footprint_eta(srow) + delta_mem(srow, trow)))
    else:
        o = posterior(srow)
        eta_m = o.get('mem_mean', 0.0) if o else footprint_eta(srow)
        F = float(expit(1.4 + eta_m + delta_mem(srow, trow)))
        TH = float(expit(3.0 + 0.7 * o.get('hon_mean', 0.0)))
    ll, lm, lh = -np.log(max(plink, 1e-3)), -np.log(max(F, 1e-3)), -np.log(max(TH, 1e-3))
    return {'link': float(ll), 'mem': float(lm), 'hon': float(lh), 'total': float(ll + lm + lh),
            'p_link': float(plink), 'prov': prov, 'delta': delta_mem(srow, trow)}
_hl_cache = {}
def HL(si, ti):
    if (si, ti) not in _hl_cache: _hl_cache[(si, ti)] = hop_loss(rows[si], rows[ti])
    return _hl_cache[(si, ti)]
def eta_mem(r):
    o = posterior(r)
    return o.get('mem_mean', 0.0) if o else footprint_eta(r)
# same-Companion peer branch table: (comp, hub) -> {student: Counter(teacher)}
f60 = json.load(open('six_books_fused_v60.json', encoding='utf-8'))
fA = json.load(open('musnad_ahmad_scored_v3.json', encoding='utf-8'))
peer_tab = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
def _eat(chains):
    for ch in chains:
        bb = [x for x in ch if x is not None]
        if len(bb) < 3: continue
        comp = bb[-1]
        for k in range(1, len(bb) - 1):
            peer_tab[(comp, bb[k])][bb[k - 1]][bb[k + 1]] += 1
for _book, _units in f60['units'].items():
    for _u in _units: _eat(_u.get('bound_chains') or [])
for _u in fA['units']['ahmad']: _eat(_u.get('bound_chains') or [])
# Tier-2 alternatives: hub -> Layer-3 teachers (era-compatible losses computed lazily)
alt_tab = collections.defaultdict(list)
for (s, t) in edges.keys(): alt_tab[s].append(t)

bound = [json.loads(l) for l in open(os.environ.get('ILAL_BOUND', 'ilal_bound_ent3.jsonl'), encoding='utf-8')]
cases = []
for c in bound:
    if c['mode'] != 'A' or not c['fully_bound'] or c['blamed_student_index'] is None: continue
    if c['blamed_student_index'] >= len(c['chain_names']) - 1: continue
    cases.append(c)
print('Mode A cases:', len(cases))

def evaluate(tau, lam, collect=False):
    res = {'scored': 0, 'top1': 0, 'top2': 0, 'cat_ok': 0, 'cat_n': 0, 'fired': 0, 'tier1': 0, 'flips_in': 0, 'flips_out': 0}
    details = []
    for c in cases:
        brows = c['bound_rows']; bi = c['blamed_student_index']
        hops = [dict(HL(brows[j], brows[j + 1])) for j in range(len(brows) - 1)]
        for h in hops: h['adj'] = h['total']
        comp = brows[-1]
        fired_here = False
        for k in range(1, len(brows) - 1):
            S, H, T = brows[k - 1], brows[k], brows[k + 1]
            etaH, etaS = eta_mem(rows[H]), eta_mem(rows[S])
            if not (etaH > tau and etaS < etaH): continue
            Lk = hops[k]['total']
            deficit = None
            peers = peer_tab.get((comp, H), {})
            pc = collections.Counter()
            for s, cnt in peers.items():
                if s != S: pc.update(cnt)
            if sum(pc.values()) >= 2:
                tstar, nstar = pc.most_common(1)[0]
                if tstar != T and nstar >= 2:
                    deficit = max(0.0, Lk - HL(H, tstar)['total'])
                    if deficit > 0: res['tier1'] += 1
            if deficit is None:
                alts = [t for t in alt_tab.get(H, []) if t != T and era_gate(rows[H], rows[t]) >= 0.85]
                if len(alts) >= 2:
                    med = float(np.median([HL(H, t)['total'] for t in alts]))
                    deficit = max(0.0, Lk - med)
            if deficit and deficit > 0:
                hops[k - 1]['adj'] += lam * deficit
                hops[k]['adj'] -= lam * deficit
                fired_here = True
        res['fired'] += int(fired_here)
        res['scored'] += 1
        base_order = sorted(range(len(hops)), key=lambda j: -hops[j]['total'])
        adj_order = sorted(range(len(hops)), key=lambda j: -hops[j]['adj'])
        if adj_order[0] == bi: res['top1'] += 1
        if bi in adj_order[:2]: res['top2'] += 1
        if base_order[0] != bi and adj_order[0] == bi: res['flips_in'] += 1
        if base_order[0] == bi and adj_order[0] != bi: res['flips_out'] += 1
        t = hops[bi]
        terms = {'LINK_BREAK': t['link'], 'MEMORY': t['mem'], 'HONESTY': t['hon']}
        pred = max(terms, key=terms.get)
        if pred == 'MEMORY' and t['delta'] <= -0.3: pred = 'PAIR'
        if c['category'] in ('LINK_BREAK', 'MEMORY', 'HONESTY', 'PAIR'):
            res['cat_n'] += 1
            res['cat_ok'] += int(pred == c['category'])
        if collect: details.append({'case': c['case'], 'target': bi, 'top_adj': adj_order[0], 'hit1': adj_order[0] == bi})
    return res, details

print('grid (tau_hub, lambda) -> Top1 Top2 Cat | fired tier1 flips_in flips_out')
best = None
for tau in (-0.5, 0.0, 0.5, 1.0):
    for lam in (0.0, 0.25, 0.5, 0.75, 1.0):
        r, _ = evaluate(tau, lam)
        print(f"tau={tau:+.1f} lam={lam:.2f} -> {r['top1']:3d} {r['top2']:3d} {r['cat_ok']:3d}/{r['cat_n']} | fired {r['fired']} tier1 {r['tier1']} +{r['flips_in']} -{r['flips_out']}")
        key = (r['top1'], r['top2'], -lam)
        if best is None or key > best[0]: best = (key, tau, lam, r)
print('BEST:', best[1], best[2], best[3])
r, det = evaluate(best[1], best[2], collect=True)
json.dump({'tau': best[1], 'lambda': best[2], 'summary': r, 'details': det},
          open('item5d_modeA_grid.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
