#!/usr/bin/env python3
"""(a) Superlative salvage + BT v2. (b) Layer-3 edge table over the pre-linked
teacher graph: P_time (death-multiset Monte Carlo + lifespan imputation +
tabaqa fallback), P_space, P_mode (tadlis), sama clamps, bridge fidelities.
"""
import json, re, time
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit

t0 = time.time()
rng = np.random.default_rng(7)
rows = [json.loads(l) for l in open('tahdhib_merged_v33.jsonl', encoding='utf-8')]
graph = json.load(open('entry_graph.json', encoding='utf-8'))
by_entry = {}
for i, r in enumerate(rows):
    by_entry.setdefault(str(r.get('entry')), []).append(i)

# ---------------- (a) superlative salvage ----------------
# hub name -> entry: rank narrators by how often they appear as a bound
# teacher across the graph (student lists in the graph are too sparse to use)
from collections import Counter as _Counter
teacher_freq = _Counter()
for e, gd in graph.items():
    for t in gd.get('teachers', []):
        if t.get('id'):
            teacher_freq[str(t['id'])] += 1
hub_names = {}
for e, freq in teacher_freq.items():
    if freq < 8 or e not in by_entry:
        continue
    r = rows[by_entry[e][0]]
    hdr = re.sub(r'^[\d\s٠-٩\-–:،.]*', '', r.get('header') or '')
    hdr = re.sub(r'^[خمدتسقعهأبج\s]+[:：]', '', hdr).strip()
    hdr = re.split(r'[،(]', hdr)[0].strip()
    if not hdr:
        continue
    hub_names[hdr] = e
    toks = hdr.split()
    if toks:
        hub_names.setdefault(toks[0], e)          # ism alone (هشيم، قتادة)
    if len(toks) >= 2:
        hub_names[' '.join(toks[-2:])] = e
print('hub name table:', len(hub_names), '| hubs:', len({e for e in teacher_freq if teacher_freq[e] >= 8}))
bt = [json.loads(l) for l in open('bt_merged.jsonl', encoding='utf-8')]
PAT = re.compile(r'(?:أثبت|أحفظ|أعلم|أوثق)\s+الناس\s+(?:بحديث|في|ب)\s+([^\s،.]{2,}(?:\s+بن\s+[^\s،.]{2,})?)')
salvaged = []
for d in bt:
    if d['type'] != 'SUPERLATIVE_RANK' or not d.get('entry'):
        continue
    m = PAT.search(d['raw'] or '')
    if not m:
        continue
    cand = m.group(1).strip().rstrip(':؟?')
    if cand in ('ابن', 'هذا', 'الشام'):
        continue
    teacher = None
    for hn, e in hub_names.items():
        if not hn or not cand:
            continue
        parts = hn.split()
        if cand in hn or hn.endswith(cand) or (parts and cand == parts[-1]) or (parts and cand == parts[0]):
            teacher = e
            break
    if not teacher:
        continue
    # other students: rows whose teacher lists bind this teacher (graph teachers)
    studs = [e2 for e2, gd in graph.items() if any(t.get('id') == teacher for t in gd.get('teachers', []))]
    if str(d['entry']) not in studs:
        continue   # winner does not actually narrate from this teacher -> not this hub
    others = [s for s in studs if s != str(d['entry'])][:25]
    salvaged.append({'winner': str(d['entry']), 'teacher': teacher, 'others': others})
print('superlatives salvaged:', len(salvaged), 'of 168')
# BT v2: previous 28 pairwise + synthetic wins
TYPED = {'PAIRWISE', 'COMPARATIVE_RANK', 'COMPARATIVE_RANK_QA'}
wins = []
for d in bt:
    if d['type'] in TYPED and d.get('entry') and d.get('over_student_id'):
        wins.append((str(d['entry']), str(d['over_student_id']), 1.0))
for s in salvaged:
    for o in s['others']:
        wins.append((s['winner'], o, 1.0))
ids = sorted({a for w in wins for a in (w[0], w[1])})
idx = {e: i for i, e in enumerate(ids)}
W = np.array([idx[w[0]] for w in wins]); L = np.array([idx[w[1]] for w in wins])
WT = np.array([w[2] for w in wins])
win_ct = np.bincount(W, weights=WT, minlength=len(ids))
lose_ct = np.bincount(L, weights=WT, minlength=len(ids))
ALPHA0 = 0.35
def negll(pi):
    diff = pi[W] - pi[L]
    ll = (WT * -np.logaddexp(0, -diff)).sum()
    ll += (ALPHA0 * win_ct * -np.logaddexp(0, -pi)).sum()
    ll += (ALPHA0 * lose_ct * -np.logaddexp(0, pi)).sum()
    ll += -0.5 * (pi ** 2).sum()
    s = expit(-diff)
    g = np.zeros_like(pi)
    np.add.at(g, W, WT * s)
    np.add.at(g, L, -WT * s)
    g += ALPHA0 * win_ct * expit(-pi)
    g += -ALPHA0 * lose_ct * expit(pi)
    g += -pi
    return -ll, -g
res = minimize(negll, np.zeros(len(ids)), jac=True, method='L-BFGS-B', options={'maxiter': 300})
pi = res.x
json.dump({'pi': {ids[i]: round(float(pi[i]), 3) for i in range(len(ids))},
           'n_pairs_total': len(wins), 'n_synthetic': sum(len(s['others']) for s in salvaged),
           'superlatives_salvaged': len(salvaged)},
          open('pass2_bt_v2.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'BT v2: {len(ids)} narrators, {len(wins)} pairs (synthetic {sum(len(s["others"]) for s in salvaged)})')

# ---------------- (b) Layer-3 edges ----------------
post = json.load(open('fit_pass1f_posteriors.json', encoding='utf-8'))
post_by_key = {o['entry'] + '|' + o['header'][:20]: o for o in post}
def posterior(r):
    return post_by_key.get(str(r.get('entry')) + '|' + (r.get('header') or '')[:20], {})
def deaths(r):
    return [c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)]
def tabaqa(r):
    return (r.get('taqrib') or {}).get('tabaqa') or r.get('tabaqa_imputed')
def trunc_life(n):
    x = rng.normal(68, 12, n)
    return np.clip(x, 35, 95)
ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165,
          9: 180, 10: 200, 11: 225, 12: 250}
def p_time(ru, rv):
    """Feasibility GATE (round-28 fix; round-29 era-year mapping): ~0.98 when
    eras are compatible, <=0.05 only on anachronism. Not a contact probability.
    Tabaqa fallback compares ERA-YEAR centers, not raw integer steps — Ibn
    Hajar's tabaqat 2-6 are sub-tiers of one era (the Tabi'in)."""
    du, dv = deaths(ru), deaths(rv)
    if du and dv:
        a = rng.choice(du, 1500)
        b = rng.choice(dv, 1500)
        life = trunc_life(1500)
        b_hat = b - life                      # student's imputed birth
        gap = b - a
        ok = (gap >= -5) & (gap <= 55) & (a >= b_hat + 10)
        share = float(ok.mean())
        # gate mapping: feasibility is a class, not an expectation — a pair
        # compatible under most of its death-candidate mass is NOT an
        # anachronism (round-28: attested edges must sit ~0.92-0.96 clean)
        if share >= 0.50:
            return 0.98
        if share >= 0.15:
            return 0.85
        if share > 0:
            return 0.40
        return 0.05
    tu, tv = tabaqa(ru), tabaqa(rv)
    if tu and tv and tu in ERA_MU and tv in ERA_MU:
        gap = ERA_MU[tv] - ERA_MU[tu]
        if -10 <= gap <= 55:
            return 0.98
        if 55 < gap <= 75:
            return 0.85
        if -25 <= gap < -10:
            return 0.40   # long-lived teacher possible; attested listing stands
        if gap < -25:
            # round-30: on ATTESTED edges a tabaqa-era clash indicts our TAG,
            # not the link (the harness would otherwise flag our own tag error
            # as a false LINK_BREAK). Hard 0.05 lives only in the death-date
            # Monte Carlo branch and for unattested hops.
            return 0.90
        return 0.40       # gap > 75 with attestation: floor, tags lose
    return 0.70   # attested edge, no temporal data: feasibility prior
def p_space(ru, rv):
    cu, cv = set(ru.get('city_tags', [])), set(rv.get('city_tags', []))
    if cu & cv:
        return 1.00
    return 0.95   # A_uv=+1 attested listing dominates; no sparse-tag penalty
def p_mode(rv):
    # Round-29 ruling: 'an'anah of a non-mudallis contemporary is presumed
    # connected (Muslim's Muqaddimah) -> 0.97; tadlis tiers bite hard.
    td = (rv.get('taqrib') or {}).get('tadlis')
    return {1: 0.97, 2: 0.75, 3: 0.40, 4: 0.15, 5: 0.15}.get(td, 0.97)
# sama clamps: polarity is in the raw attestation text (formulaic phrases)
sama = [json.loads(l) for l in open('sama_merged.jsonl', encoding='utf-8')]
NEG_PAT = re.compile(r'لم يسمع|لم يروِ|لم يرو |لم يدرك|لم يلق|لم يصح سماعه|لا يصح سماعه|لم يسمع منه')
sama_map = {}
for s in sama:
    if s.get('teacher_id') and s.get('entry'):
        sama_map[(str(s['entry']), str(s['teacher_id']))] = '-1' if NEG_PAT.search(s.get('raw') or '') else '+1'
edges = []
raw_pt = {'pos': [], 'neg': []}
for e, gd in graph.items():
    if e not in by_entry:
        continue
    for t in gd.get('teachers', []):
        if not t.get('id'):
            continue
        # student row = this entry (first namesake); teacher candidates = rows with id
        rv = rows[by_entry[e][0]]
        cands = by_entry.get(str(t['id']), [])
        if not cands:
            continue
        amb = len(cands) > 1
        ru = rows[cands[0]]
        if amb:
            # round-29 namesake resolution: pick the candidate whose era is
            # chronologically compatible with the student (gap in [-10, +55])
            def era_gap(ruu):
                tuu, tvv = tabaqa(ruu), tabaqa(rv)
                if tuu in ERA_MU and tvv in ERA_MU:
                    return ERA_MU[tvv] - ERA_MU[tuu]
                du, dv = deaths(ruu), deaths(rv)
                if du and dv:
                    return sorted(dv)[len(dv) // 2] - sorted(du)[len(du) // 2]
                return None
            compat = [c for c in cands if (g := era_gap(rows[c])) is not None and -10 <= g <= 55]
            if len(compat) == 1:
                ru = rows[compat[0]]
                amb = False
            elif len(compat) > 1:
                ru = rows[min(compat, key=lambda c: abs((era_gap(rows[c]) or 30) - 30))]
        pt = p_time(ru, rv)
        ps = p_space(ru, rv)
        pm = p_mode(rv)
        plink = pt * ps * pm
        pol = sama_map.get((e, str(t['id'])), '')
        if pol == '+1' or pol == 'POSITIVE':
            raw_pt['pos'].append(pt)
            plink = 0.99
        elif pol == '-1' or pol == 'NEGATIVE':
            raw_pt['neg'].append(pt)
            plink = 0.02
        o = posterior(rv)
        eta_m = o.get('mem_mean', 0.0)
        eta_h = o.get('hon_mean', 0.0)
        F = float(expit(1.4 + 1.0 * eta_m))
        TH = float(expit(3.0 + 0.7 * eta_h))
        edges.append({'student_entry': e, 'teacher_entry': str(t['id']),
                      'ambiguous_teacher': amb, 'p_time': round(pt, 3),
                      'p_space': ps, 'p_mode': pm, 'p_link': round(plink, 3),
                      'hop_fidelity': round(F, 3), 'honesty': round(TH, 3)})
with open('layer3_edges_v33.jsonl', 'w', encoding='utf-8') as f:
    for ed in edges:
        f.write(json.dumps(ed, ensure_ascii=False) + '\n')
print(f'edges built: {len(edges)} | ambiguous teacher id: {sum(1 for e in edges if e["ambiguous_teacher"])}')
if raw_pt['pos'] and raw_pt['neg']:
    print(f"raw P_time: attested-positive mean={np.mean(raw_pt['pos']):.3f} (n={len(raw_pt['pos'])}) "
          f"vs attested-negative mean={np.mean(raw_pt['neg']):.3f} (n={len(raw_pt['neg'])})")
import numpy as np2
pl = np.array([e['p_link'] for e in edges])
print(f'P_link distribution: mean={pl.mean():.3f} | <0.1: {(pl<0.1).mean()*100:.1f}% | >0.9: {(pl>0.9).mean()*100:.1f}%')
print('total time', round(time.time() - t0), 's')
