"""Step 5: score the Six Books' isnads at scale.

Per-book unit splitters (recon 2026-11-15):
  bukhari   : bullet markers '-[N]' (Ta'sil ed.)
  muslim    : line-start 'N - (M) <verb>' units; 'H' chain switches
              split multi-chain units, longest chain scored
  abudawud / tirmidhi / nasai / ibnmajah:
              line-start 'N - <verb>' units (bab headers excluded)
Binder: Viterbi-lite sequence decoding with shuhrah tie-break and
network-presence stub suppression (Gemini round-62 ruling).
Scoring: Mode A hop-loss machinery (Layer-3 edges, sama' clamps via
layer3 build, delta pairs, posteriors).
Output: six_books_scores.json + printed table.
"""
import json, re, sys, time, unicodedata
import numpy as np
from scipy.special import expit
from collections import Counter, defaultdict

def devoc(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    return s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')

def norm(s):
    return re.sub(r'\s+', ' ', devoc(s)).strip()

BOOKS = {
    'bukhari': ('bukhari.txt', 'bullet'),
    'muslim': ('muslim.txt', 'numbered'),
    'abudawud': ('abudawud.txt', 'numbered'),
    'tirmidhi': ('tirmidhi.txt', 'numbered'),
    'nasai': ('nasai.txt', 'numbered'),
    'ibnmajah': ('ibnmajah.txt', 'numbered'),
}

def load_units(book):
    fn, kind = BOOKS[book]
    txt = open(fn, encoding='utf-8').read()
    txt = re.sub(r'--- \[صفحة \d+\] ---', '\n', txt)
    txt = re.sub(r'\(¬\d+\)', ' ', txt)
    txt = re.sub(r'\(\d+\)', ' ', txt)
    txt = devoc(txt)
    if kind == 'bullet':
        parts = re.split(r'•\s*\[(\d+|[٠-٩]+)\]', txt)
        return [(parts[i], parts[i + 1]) for i in range(1, len(parts) - 1, 2)]
    pat = re.compile(r'(?m)^\s*([٠-٩\d]+)\s*-\s+(?=\(?[٠-٩\d]*\)?\s*و?(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا))')
    ms = list(pat.finditer(txt))
    out = []
    for i, m in enumerate(ms):
        end = ms[i + 1].start() if i + 1 < len(ms) else len(txt)
        out.append((m.group(1), txt[m.end():end]))
    return out

VERBS = r'(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا|حدث|سمعت)'
CHAIN_RE = re.compile(
    r'(?:قال[:\s]*)?' + VERBS + r'\s+([^،.؛]{2,60}?)(?=\s*(?:،\s*)?(?:قال[:\s]*)?(?:' + VERBS + r'|عن\s|،\s*عن\s|ﷺ|رسول الله|النبي\s|قال[:\s]*["\u201c]|$))'
    r'|عن\s+([^،.؛]{2,60}?)(?=\s*(?:،\s*)?(?:قال[:\s]*)?(?:' + VERBS + r'|عن\s|ﷺ|رسول الله|قال[:\s]*["\u201c]|$))')

def extract_chain(body):
    body = norm(body)
    # Muslim-style chain switch: score the longest single chain
    segs = re.split(r'\sح\s+(?=و?(?:حدثنا|حدثني|اخبرنا))', body)
    best = []
    for seg in segs:
        mentions = []
        seg = seg[:1200]
        for m in CHAIN_RE.finditer(seg):
            name = (m.group(1) or m.group(2) or '').strip(' ،')
            name = re.sub(r'\s+', ' ', name)
            if len(name) >= 3 and not any(w in name for w in ('رسول', 'النبي', 'باب', 'كتاب')):
                mentions.append(name)
            if 'رسول الله' in seg[m.end():m.end() + 30] or 'ﷺ' in seg[m.start():m.end() + 30]:
                break
            if len(mentions) >= 12:
                break
        if len(mentions) > len(best):
            best = mentions
    return best

# ---------- shared machinery ----------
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
students_of = defaultdict(set)
for i, ts in teachers_of.items():
    for t in ts:
        students_of[t].add(i)
def net_degree(i):
    return len(teachers_of.get(i, ())) + len(students_of.get(i, ()))
ERA_MU = {1: 60, 2: 95, 3: 105, 4: 115, 5: 125, 6: 135, 7: 155, 8: 165, 9: 180, 10: 200, 11: 225, 12: 250}
def med_death(r):
    d = [c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)]
    return sorted(d)[len(d) // 2] if d else None
STOP = {'بن', 'ابن', 'ابو', 'ام', 'ال'}

def bind_chain(mentions):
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
                continue
            r_ = rows[ci]
            if (r_.get('teachers_n') or 0) + (r_.get('students_n') or 0) == 0 and not r_.get('groups'):
                continue  # stub suppression: no bibliographic presence
                # (a tamyiz stub can inherit graph edges from its
                # substantive namesake — degree alone does not clear it)
            ct = core_toks[ci] - STOP
            inter = len(toks & ct)
            if inter < min(2, len(toks)):
                continue
            s = inter / max(len(toks), 1)
            if toks <= core_toks[ci] or ct <= toks:
                s += 0.5
            s += 0.06 * np.log1p(net_degree(ci) + (rows[ci].get('students_n') or 0))
            scored.append((s, ci))
        scored.sort(reverse=True)
        cand_lists.append(scored[:4])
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
            prev_states = [(c, s) for s, c in cand_lists[j - 1]] + [(None, -0.7)]
            for pi, (pci, _pem) in enumerate(prev_states):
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
            if t in teachers_of.get(s, set()):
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

def run_book(book):
    units = load_units(book)
    t0 = time.time()
    out, bn = [], Counter()
    n_chain = n_full = 0
    scores = []
    for num, body in units:
        mentions = extract_chain(body)
        if len(mentions) < 2:
            continue
        n_chain += 1
        bound = bind_chain(mentions)
        hops = score_chain(bound)
        bh = sum(1 for h in hops if h['total'] is not None)
        if hops and bh == len(hops):
            n_full += 1
            tot = sum(h['total'] for h in hops)
            sc = float(np.exp(-tot))
            scores.append(sc)
            b = max(hops, key=lambda h: h['total'])
            bn[rows[bound[b['j']]].get('header', '')[:44]] += 1
            out.append({'num': num, 'mentions': mentions, 'bound': bound, 'score': sc,
                        'bottleneck_student': bound[b['j']], 'bottleneck_loss': b['total']})
        else:
            out.append({'num': num, 'mentions': mentions, 'bound': bound, 'score': None})
    dt = time.time() - t0
    summ = {'book': book, 'units': len(units), 'chains': n_chain, 'fully_bound': n_full,
            'bind_rate': round(n_full / max(n_chain, 1), 3), 'seconds': round(dt, 1),
            'score_p10': float(np.percentile(scores, 10)) if scores else None,
            'score_p50': float(np.percentile(scores, 50)) if scores else None,
            'score_p90': float(np.percentile(scores, 90)) if scores else None,
            'top_bottlenecks': bn.most_common(5)}
    return summ, out

if __name__ == '__main__':
    which = sys.argv[1:] or list(BOOKS)
    all_out = {}
    summaries = []
    for b in which:
        s, out = run_book(b)
        summaries.append(s)
        all_out[b] = out
        print(f"{b:10s} units {s['units']:6d} | chains {s['chains']:6d} | fully bound {s['fully_bound']:6d} ({s['bind_rate']:.1%}) | "
              f"p50 {s['score_p50']:.3f} | {s['seconds']}s")
        print('   bottlenecks:', [(h[:30], c) for h, c in s['top_bottlenecks'][:3]])
    json.dump({'summaries': summaries, 'chains': all_out}, open('six_books_scores.json', 'w', encoding='utf-8'), ensure_ascii=False)
