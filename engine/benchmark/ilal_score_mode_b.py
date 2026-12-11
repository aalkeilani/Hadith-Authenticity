#!/usr/bin/env python3
# ilal_score_mode_b.py — Hadith Authenticity Engine
# Role: Mode B scorer: hub-divergence disputes — a challenger's lone transmission vs the hub's other students. Specialist score with signed BT pi terms (1.5 scoped + 0.75 global), pair deltas, collective-consensus synthetic peers, attestation bonus, and per-case signal-coverage logging.
# Inputs: ilal_bound_ent2.jsonl (via ILAL_BOUND); Mode B enrichment files; pass2_bt_ent2.json; layer3_edges_ent3.jsonl; sama_e3.jsonl.
# Outputs: ilal_modeB_results_ent3.json (headline: 0.69 branch-side accuracy, n=89).
# Prototype origin: ~/workspace/hadith-library/prototype/ilal_score_b_ent3.py
#
"""Mode B scoring: at each case's hub, compare the challenger branch against
the critic's preferred rival branch(es) with the specialist score
S(u->v) = mu0 + (eta_v + delta_pair + gamma*max(0, pi_v)) + ln P_link(u->v),
aggregating rivals by softplus (round-31/32 locks). gamma = 1.0.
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
cores = [core(r.get('header') or '') for r in rows]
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
_btv3 = json.load(open('pass2_bt_ent2.json', encoding='utf-8'))
bt_global = _btv3['pi_global']
bt_scoped = _btv3['pi_scoped']
_deltas_uid = {}
for l in open('pass2_delta_pair_ent2.jsonl', encoding='utf-8'):
    _d = json.loads(l)
    if _d.get('student_uid') is not None and _d.get('axis') == 'mem':
        _deltas_uid[(_d['student_uid'], _d['teacher_uid'])] = _d['delta_mean']
def delta_mem(srow, trow):
    return _deltas_uid.get((_row_index.get(id(srow)), _row_index.get(id(trow))), 0.0)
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
        return 0.35
    ts = (srow.get('taqrib') or {}).get('tabaqa') or srow.get('tabaqa_imputed')
    tt = (trow.get('taqrib') or {}).get('tabaqa') or trow.get('tabaqa_imputed')
    if ts in ERA_MU and tt in ERA_MU:
        gap = ERA_MU[ts] - ERA_MU[tt]
        if -10 <= gap <= 55: return 0.98
        if 55 < gap <= 75: return 0.85
        return 0.35
    return 0.70
def p_mode(r):
    td = (r.get('taqrib') or {}).get('tadlis')
    return {1: 0.97, 2: 0.75, 3: 0.40, 4: 0.15, 5: 0.15}.get(td, 0.97)
def name_attested(srow, trow):
    si, ti = _row_index.get(id(srow)), _row_index.get(id(trow))
    if si is None or ti is None:
        return False
    return ti in graph.get(si, {}).get('teachers', [])
def p_link(srow, trow):
    e = edges.get((_row_index.get(id(srow)), _row_index.get(id(trow))))
    if e is not None:
        return e['p_link']
    if name_attested(srow, trow):
        return era_gate(srow, trow) * 0.95 * p_mode(srow)
    return era_gate(srow, trow) * 0.45
def bind_name(name, prefer_rows=None):
    n = norm(name)
    toks = set(n.split())
    if prefer_rows:
        for i in prefer_rows:
            if i is not None and toks & set(cores[i].split()):
                if toks <= set(cores[i].split()) or len(toks & set(cores[i].split())) >= 2:
                    return i
    best, bs = None, 0
    for i, c in enumerate(cores):
        if not str(rows[i].get('entry')):
            continue
        ct = set(c.split())
        inter = len(toks & ct)
        if inter and (toks <= ct or inter >= min(len(toks), 2)) and inter > bs:
            best, bs = i, inter
    return best
# round-33 de-shrinkage: raw grade-mean eta from obs_2d tiers via fitted
# cutpoints (no prior pull), used when a narrator has >=2 graded groups —
# counters the verdict-count bias that favors famous generalists in Mode B.
_par = json.load(open('fit_pass1_ent2_params.json', encoding='utf-8'))['mem']
_tau, _abar = _par['cutpoints'], _par['abar']
def tier_score(t):
    lo = _tau[t - 1] if t > 0 else _tau[0] - 1.0
    hi = _tau[t] if t < len(_tau) else _tau[-1] + 1.0
    return ((lo + hi) / 2.0) / _abar
_rows33 = [json.loads(l) for l in open('tahdhib_merged_v35e.jsonl', encoding='utf-8')]
_raw_eta = {}
for _i, _r in enumerate(_rows33):
    _vals = []
    for _g in _r.get('groups', []):
        if _g.get('grm_eligible') and _g.get('scope_kind', 'GLOBAL') == 'GLOBAL':
            _m = (_g.get('obs_2d') or [None, None])[1]
            if _m is not None:
                _vals.append(tier_score(_m))
    if len(_vals) >= 2:
        _raw_eta[_i] = float(np.mean(_vals))
_row_index = {id(r): i for i, r in enumerate(rows)}
import os
_NO_DESHRINK = os.environ.get('MB_NO_DESHRINK')
_NO_BALADI = os.environ.get('MB_NO_BALADI')
_NO_CONS = os.environ.get('MB_NO_CONS')
try:
    _weak = {int(k): v for k, v in json.load(open('weak_eta.json', encoding='utf-8')).items()}
except FileNotFoundError:
    _weak = {}
def eta_for(stu_row):
    i = _row_index.get(id(stu_row))
    if _NO_DESHRINK:
        return posterior(stu_row).get('mem_mean', 0.0)
    if os.environ.get('MB_TIERMEAN') and i is not None and i in _raw_eta:
        return _raw_eta[i]
    if i is not None and i in _weak and 'mem' in _weak[i]:
        return _weak[i]['mem']
    return posterior(stu_row).get('mem_mean', 0.0)
# city tagger v2 (round 34): 8+ centers from header nisbas + hardcoded
# tribal-nisba hubs (city_tags v1 covered Basra/Kufa only, which is why the
# baladi term never fired).
CITY_NISBAS = {'المدني': 'Madinah', 'المكي': 'Makkah', 'البصري': 'Basra',
               'الكوفي': 'Kufa', 'الواسطي': 'Wasit', 'الشامي': 'Sham',
               'الدمشقي': 'Sham', 'الحمصي': 'Sham', 'البغدادي': 'Baghdad',
               'المصري': 'Egypt', 'الصنعاني': 'Yemen', 'اليمني': 'Yemen',
               'الخراساني': 'Khurasan', 'اليمامي': 'Yamamah', 'الحجازي': 'Hijaz'}
HUB_CITIES = {'الزهري': {'Madinah', 'Sham'}, 'قتاده': {'Basra'}, 'ثابت البناني': {'Basra'},
              'الاعمش': {'Kufa'}, 'السبيعي': {'Kufa'}, 'شعبه': {'Wasit', 'Basra'},
              'مالك بن انس': {'Madinah'}, 'بن ابي كثير': {'Yamamah'},
              'سفيان الثوري': {'Kufa'}, 'بن عيينه': {'Makkah'}, 'حماد بن زيد': {'Basra'},
              'حماد بن سلمه': {'Basra'}, 'السختياني': {'Basra'}, 'الدستوائي': {'Basra'},
              'معمر بن راشد': {'Yemen'}, 'عبد الرزاق': {'Yemen'}, 'بن جريج': {'Makkah'},
              'الليث بن سعد': {'Egypt'}, 'الاوزاعي': {'Sham'}, 'مكحول': {'Sham'},
              'منصور بن المعتمر': {'Kufa'}, 'الحكم بن عتيبه': {'Kufa'}}
def city_of(r):
    i = _row_index.get(id(r))
    if i is None:
        return set()
    out = set()
    for tok in cores[i].split():
        if tok in CITY_NISBAS:
            out.add(CITY_NISBAS[tok])
    for k, v in HUB_CITIES.items():
        if k in cores[i]:
            out |= v
    for t in r.get('city_tags', []):
        out.add({'basra': 'Basra', 'kufa': 'Kufa'}.get(t, t))
    return out
_sama_neg = set()
for _l in open('sama_e3.jsonl', encoding='utf-8'):
    _s = json.loads(_l)
    if _s.get('student_uid') is not None and _s.get('teacher_uid') is not None:
        _raw = _s.get('raw') or ''
        if 'لم يسمع' in _raw or 'لا يسمع' in _raw or 'لم يدرك' in _raw or 'لم يلق' in _raw:
            _sama_neg.add((_s['student_uid'], _s['teacher_uid']))
def S(hub_row, stu_row):
    _su = _row_index.get(id(stu_row))
    _hu = _row_index.get(id(hub_row))
    pi_g = bt_global.get(str(_su), 0.0)
    pi_s = bt_scoped.get(str(_hu), {}).get(str(_su))
    # round-40: signed pi in Mode B — scoped hub term + global term
    bt_term = 0.75 * pi_g + (1.5 * pi_s if pi_s is not None else 0.0)
    baladi = 0.0 if _NO_BALADI else (0.35 if city_of(stu_row) & city_of(hub_row) else 0.0)
    # round-39: Mode B branches are stipulated students of the hub — the
    # ln P_link term is 0 unless a negative sama' clamp or a hard
    # chronological clash applies (unattested-link noise was swamping S).
    si, hi = _row_index.get(id(stu_row)), _row_index.get(id(hub_row))
    # round-44: explicit graph attestation breaks plateau ties on
    # long-tail hubs (+0.25 when al-Mizzi records the student under the hub)
    attest_bonus = 0.25 if si in graph.get(hi, {}).get('students', []) else 0.0
    if (si, hi) in _sama_neg:
        link_term = float(np.log(0.02))
    elif era_gate(stu_row, hub_row) <= 0.05:
        link_term = float(np.log(max(p_link(stu_row, hub_row), 1e-3)))
    else:
        link_term = 0.0
    return (1.4 + eta_for(stu_row) + delta_mem(stu_row, hub_row) + baladi
            + bt_term + link_term + attest_bonus)
CONSENSUS_TOKENS = ('الناس', 'اصحابه', 'أصحابه', 'جماعة', 'غير واحد', 'الحفاظ')
_stage1 = {json.loads(l)['case']: json.loads(l) for l in open('ilal_cases_stage1.jsonl', encoding='utf-8')}
S_SYNTH = 1.4 + 1.15 + float(np.log(0.93))
def softplus(x):
    return float(np.logaddexp(0.0, x))

import os
bound = {json.loads(l)['case']: json.loads(l) for l in open(os.environ.get('ILAL_BOUND', 'ilal_bound.jsonl'), encoding='utf-8')}
enriched = [json.loads(l) for l in open('ilal_modeb_enriched.jsonl', encoding='utf-8')]
import glob as _g
for _fn in sorted(_g.glob('ilal_modeb_enriched_b*.jsonl')):
    enriched += [json.loads(l) for l in open(_fn, encoding='utf-8')]
res = {'scored': 0, 'correct_side': 0, 'form_only': 0, 'unbound': 0, 'no_rivals_bound': 0}
details = []
for e in enriched:
    if e.get('form_only') or not e.get('rival_peer_names'):
        res['form_only'] += 1
        continue
    b = bound.get(e['case'])
    chain_rows = (b['bound_rows'] if b and b.get('bound_rows') else [])
    hub = bind_name(e['hub_name'] or '', prefer_rows=chain_rows)
    # round-37 hub-neighborhood binding: challenger and rivals are sought
    # first among the hub's own bound students in the uid graph.
    hub_students = graph.get(hub, {}).get('students', []) if hub is not None else []
    chall = bind_name(e['challenger_name'] or '', prefer_rows=hub_students + chain_rows)
    if hub is None or chall is None:
        res['unbound'] += 1
        continue
    rivals = [bind_name(rn, prefer_rows=hub_students + chain_rows) for rn in e['rival_peer_names']
              if not rn.startswith('أصحاب')]
    rivals = [r for r in rivals if r is not None]
    if not rivals:
        res['no_rivals_bound'] += 1
        continue
    # round-42 coverage log: does any fitted comparative signal fire?
    _parts = [chall] + rivals
    _sig = {'pi_scoped': any(str(hub) in bt_scoped and abs(bt_scoped[str(hub)].get(str(p), 0.0)) > 0.01 for p in _parts),
            'pi_global': any(abs(bt_global.get(str(p), 0.0)) > 0.01 for p in _parts),
            'delta': any(abs(delta_mem(rows[p], rows[hub])) > 0.01 for p in _parts)}
    res.setdefault('cov_cases', []).append({'case': e['case'], **_sig})
    s_chall = S(rows[hub], rows[chall])
    w_peers = sum(softplus(S(rows[hub], rows[r])) for r in rivals)
    vt = _stage1.get(e['case'], {}).get('verdict_text', '')
    if not _NO_CONS and any(tok in vt for tok in CONSENSUS_TOKENS):
        w_peers += 2 * softplus(S_SYNTH)   # collective consensus: K=2 synthetic peers
        res['consensus_cases'] = res.get('consensus_cases', 0) + 1
    ok = w_peers > softplus(s_chall)
    res['scored'] += 1
    res['correct_side'] += int(ok)
    details.append({'case': e['case'], 'hub': e['hub_name'], 'hub_id': hub, 'chall_id': chall,
                    'rival_ids': rivals,
                    'sig': _sig,
                    'rivals': e['rival_peer_names'], 'S_chall': round(float(s_chall), 3),
                    'W_peers': round(w_peers, 3), 'correct': ok})
print(json.dumps(res, ensure_ascii=False))
if res['scored']:
    print(f"Mode B branch-side accuracy: {res['correct_side']}/{res['scored']} = {res['correct_side']/res['scored']:.2f}")
with open('ilal_modeB_results_ent3.json', 'w', encoding='utf-8') as f:
    json.dump({'summary': res, 'details': details}, f, ensure_ascii=False, indent=1)
