"""Step 5 pilot: parse, bind and score isnads from Sahih al-Bukhari
(Ta'sil edition, book 1167). First N units only.

Chain score: per-hop loss L = -ln P_link - ln F - ln TH exactly as
the 'Ilal Mode A scorer (Layer-3 edge where present, attested /
unattested fallback ladder otherwise). Chain soundness = exp(-sum L);
bottleneck = argmax hop.
Metrics: binding yield, score/bottleneck distribution, latency.
"""
import json, re, sys, time, unicodedata
import numpy as np
from scipy.special import expit
from collections import Counter, defaultdict

N_UNITS = int(sys.argv[1]) if len(sys.argv) > 1 else 1000

def devoc(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    return s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')

def norm(s):
    return re.sub(r'\s+', ' ', devoc(s)).strip()

# ---------- load text, split units ----------
txt = open('bukhari.txt', encoding='utf-8').read()
txt = re.sub(r'--- \[صفحة \d+\] ---', '\n', txt)
txt = re.sub(r'\(¬\d+\)', ' ', txt)
txt = devoc(txt)
units = re.split(r'•\s*\[(\d+|[٠-٩]+)\]', txt)
# units: [pre, num, body, num, body, ...]
pairs = [(units[i], units[i + 1]) for i in range(1, len(units) - 1, 2)]
print('hadith units found:', len(pairs))
pairs = pairs[:N_UNITS]

# ---------- isnad extraction ----------
VERBS = r'(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا|حدث|اخبرني|سمعت)'
CHAIN_RE = re.compile(
    r'(?:قال[:\s]*)?' + VERBS + r'\s+([^،.؛]{2,60}?)(?=\s*(?:،\s*)?(?:قال[:\s]*)?(?:' + VERBS + r'|عن\s|،\s*عن\s|ﷺ|رسول الله|النبي\s|قال[:\s]*["\u201c]|$))'
    r'|عن\s+([^،.؛]{2,60}?)(?=\s*(?:،\s*)?(?:قال[:\s]*)?(?:' + VERBS + r'|عن\s|ﷺ|رسول الله|قال[:\s]*["\u201c]|$))')

def extract_chain(body):
    body = norm(body)[:1200]
    mentions = []
    for m in CHAIN_RE.finditer(body):
        name = (m.group(1) or m.group(2) or '').strip(' ،')
        name = re.sub(r'\s+', ' ', name)
        if len(name) >= 3 and not any(w in name for w in ('رسول', 'النبي', 'باب', 'كتاب')):
            mentions.append(name)
        if 'رسول الله' in body[m.end():m.end() + 30] or 'ﷺ' in body[m.start():m.end() + 30]:
            break
        if len(mentions) >= 12:
            break
    return mentions

# ---------- entity index + graph ----------
rows = [json.loads(l) for l in open('tahdhib_merged_v40e.jsonl', encoding='utf-8')]
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
def header_core(h):
    h = CD.sub('', NUM.sub('', norm(h))).strip()
    return re.split(r'[،(]', h)[0].strip()
cores = [header_core(r.get('header') or '') for r in rows]
tok2ent = defaultdict(set)
core_toks = []
for i, c in enumerate(cores):
    ct = set(c.split())
    core_toks.append(ct)
    for t in ct:
        tok2ent[t].add(i)
graph = {}
for l in open('graph_e3.jsonl', encoding='utf-8'):
    g = json.loads(l)
    graph[g['row']] = g
teachers_of = {i: set(g.get('teachers', [])) for i, g in graph.items()}
ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165, 9: 180, 10: 200, 11: 225, 12: 250}
def med_death(r):
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)]
    return sorted(d)[len(d) // 2] if d else None
STOP = {'بن', 'ابن', 'ابو', 'ام', 'ال'}

def bind_chain(mentions):
    """Sequence decoding (Viterbi-lite): per mention keep the top-4
    name candidates; choose the path maximizing name scores plus
    graph-adjacency bonuses between consecutive narrators, with a
    NULL state for unbindable mentions. Adjacency is what resolves
    bare names (Sufyan after al-Humaydi -> Ibn Uyayna)."""
    cand_lists = []
    for name in mentions:
        toks = {t for t in norm(name).split() if t not in STOP}
        if not toks:
            cand_lists.append([])
            continue
        cand = set()
        for t in toks:
            cand |= tok2ent.get(t, set())
        scored = []
        for ci in cand:
            hdr = rows[ci].get('header') or ''
            if 'هو:' in hdr[:16] or 'هي:' in hdr[:16]:
                continue  # cross-reference stub row, not a narrator
            ct = core_toks[ci] - STOP
            inter = len(toks & ct)
            if inter < min(2, len(toks)):
                continue
            s = inter / max(len(toks), 1)
            if toks <= core_toks[ci] or ct <= toks:
                s += 0.5
            # shuhrah prior: on name ties, the famous bearer of the
            # name wins (empirical base rate over unambiguous chains)
            deg = len(teachers_of.get(ci, ())) + (rows[ci].get('students_n') or 0)
            s += 0.06 * np.log1p(deg)
            scored.append((s, ci))
        scored.sort(reverse=True)
        cand_lists.append(scored[:4])
    # DP: states = candidate entities + None (NULL, emission -0.7)
    NEG = -1e9
    dp = []
    for j, cl in enumerate(cand_lists):
        states = [(ci, s) for s, ci in cl] + [(None, -0.7)]
        cur = []
        for ci, em in states:
            if j == 0:
                cur.append((em, None))
                continue
            best_prev, best_val = None, NEG
            for pi, (pci, _pem) in enumerate([(c, s) for s, c in cand_lists[j - 1]] + [(None, -0.7)]):
                pv = dp[j - 1][pi][0]
                if pv <= NEG / 2:
                    continue
                tr = 0.0
                if ci is not None and pci is not None:
                    if ci in teachers_of.get(pci, set()):
                        tr = 0.8
                    else:
                        ds, dt_ = med_death(rows[pci]), med_death(rows[ci])
                        if ds and dt_ and (ds - dt_ < -5 or ds - dt_ > 110):
                            tr = -0.6
                val = pv + tr
                if val > best_val:
                    best_val, best_prev = val, pi
            cur.append((best_val + em if best_val > NEG / 2 else NEG, best_prev))
        dp.append(cur)
    if not dp:
        return []
    last = max(range(len(dp[-1])), key=lambda i: dp[-1][i][0])
    path = []
    for j in range(len(mentions) - 1, -1, -1):
        states = [ci for _s, ci in cand_lists[j]] + [None]
        path.append(states[last])
        last = dp[j][last][1]
        if last is None:
            last = 0
    return list(reversed(path))

# ---------- scoring machinery (Mode A formulas) ----------
post = {i: o for i, o in enumerate(json.load(open('fit_pass1_ent6_posteriors.json', encoding='utf-8')))}
delta = {}
for l in open('pass2_delta_pair_ent5.jsonl', encoding='utf-8'):
    d = json.loads(l)
    if d['axis'] == 'mem':
        delta[(d['student_uid'], d['teacher_uid'])] = d['delta_mean']
edges = {}
for l in open('layer3_edges_ent6.jsonl', encoding='utf-8'):
    e = json.loads(l)
    edges[(e['student_uid'], e['teacher_uid'])] = e
tadlis = {}
try:
    tadlis = {int(k): v for k, v in json.load(open('tadlis_tiers_e2.json', encoding='utf-8')).items()} if False else {}
except Exception:
    pass
import os
if os.path.exists('tadlis_tiers_e2.json'):
    raw = json.load(open('tadlis_tiers_e2.json', encoding='utf-8'))
    if isinstance(raw, dict):
        tadlis = {int(k): v for k, v in raw.items()}

def era_gate(srow, trow):
    ds, dt = med_death(srow), med_death(trow)
    if ds is None or dt is None:
        return 0.85
    gap = ds - dt
    if gap < -5: return 0.02
    if gap < 15: return 0.45
    if gap <= 75: return 0.97
    if gap <= 110: return 0.75
    return 0.25

def footprint_eta(r):
    if r.get('is_sahabi'): return 0.0
    sn = r.get('students_n') or 0
    if sn >= 5: return 0.25
    if sn <= 1: return -0.45
    return 0.0

def score_chain(bound):
    hops = []
    for j in range(len(bound) - 1):
        s, t = bound[j], bound[j + 1]
        if s is None or t is None:
            hops.append({'j': j, 'total': None})
            continue
        srow, trow = rows[s], rows[t]
        e = edges.get((s, t))
        if e is not None:
            plink = e['p_link']; F = e['hop_fidelity']; TH = e['honesty']
            o = post.get(s)
            if not o and not srow.get('is_sahabi'):
                F = float(expit(1.4 + footprint_eta(srow) + delta.get((s, t), 0.0)))
        else:
            attested = t in teachers_of.get(s, set())
            if attested:
                plink = era_gate(srow, trow) * 0.95
            else:
                td = tadlis.get(s, 0)
                factor = 0.30 if td >= 4 else 0.68 if td == 3 else 0.82 if td == 2 else 0.88
                plink = era_gate(srow, trow) * factor
            o = post.get(s)
            eta_m = o.get('mem_mean', 0.0) if o else footprint_eta(srow)
            F = float(expit(1.4 + eta_m + delta.get((s, t), 0.0)))
            TH = float(expit(3.0 + 0.7 * (o.get('hon_mean', 0.0) if o else 0.0)))
        L = -np.log(max(plink, 1e-3)) - np.log(max(F, 1e-3)) - np.log(max(TH, 1e-3))
        hops.append({'j': j, 'total': float(L), 'p_link': float(plink)})
    return hops

t0 = time.time()
results = []
for num, body in pairs:
    mentions = extract_chain(body)
    if len(mentions) < 2:
        results.append({'num': num, 'status': 'no_chain', 'mentions': mentions})
        continue
    bound = bind_chain(mentions)
    hops = score_chain(bound)
    tot = sum(h['total'] for h in hops if h['total'] is not None)
    results.append({'num': num, 'status': 'ok', 'mentions': mentions, 'bound': bound,
                    'n_hops': len(hops), 'bound_hops': sum(1 for h in hops if h['total'] is not None),
                    'score': float(np.exp(-tot)) if hops else None,
                    'bottleneck': max((h for h in hops if h['total'] is not None), key=lambda h: h['total'], default=None),
                    'hops': hops})
dt = time.time() - t0
ok = [r for r in results if r['status'] == 'ok']
full = [r for r in ok if r['bound_hops'] == r['n_hops'] and r['n_hops'] > 0]
print(f'--- PILOT: {len(pairs)} units in {dt:.1f}s ({dt / max(len(pairs),1) * 1000:.0f}s per 1000)')
print('chains extracted (>=2 mentions):', len(ok))
print('fully bound chains:', len(full), f'({len(full) / max(len(ok),1):.1%})')
scores = [r['score'] for r in full if r['score'] is not None]
if scores:
    print('chain score percentiles: p10 %.3f p50 %.3f p90 %.3f' % tuple(np.percentile(scores, [10, 50, 90])))
bn = Counter()
for r in full:
    b = r['bottleneck']
    if b:
        bn[rows[r['bound'][b['j']]].get('header', '')[:40]] += 1
print('top bottleneck narrators:', bn.most_common(6))
json.dump(results, open('bukhari_pilot_results.json', 'w', encoding='utf-8'), ensure_ascii=False)
for r in ok[:5]:
    print(' ex', r['num'], [m[:22] for m in r['mentions']], '-> bound', r['bound_hops'], '/', r['n_hops'], 'score', None if r['score'] is None else round(r['score'], 3))
