"""itemG_mc15 (decision 139): itemG_mc14 on fusion_v49e22, where every man has his own rating. Method unchanged.
Writes report_layer_intervals_v15.jsonl. itemG_mc14 header:

itemG_mc14 (decision 138): itemG_mc13 on fusion_v49e21, whose reader knows more second routes and more ways of introducing a man. Method unchanged.
Writes report_layer_intervals_v14.jsonl. itemG_mc13 header:
itemG_mc13 (decision 137): itemG_mc12 on the Item-6 chains of decision 137. Method unchanged.
Reads item6_books_fused_v11.json. Writes report_layer_intervals_v13.jsonl. itemG_mc12 header:

itemG_mc12 (decision 136): itemG_mc11 on the Item-6 chains of decision 136. Method unchanged. Reads item6_books_fused_v10.json. Writes report_layer_intervals_v12.jsonl. itemG_mc11 header:

itemG_mc11 (decision 135): itemG_mc10 on fusion_v49e20, which skips fewer narrators and keeps the last one of «أن عائشة قالت». The texts of the Muwatta, Darimi and
Ibn Khuzayma are those without chapter headings (decision 134). Method unchanged. Writes report_layer_intervals_v11.jsonl. itemG_mc10 header:

itemG_mc10 (decision 133): itemG_mc9 on fusion_v49e19, which reads Muslim's records one by one and attaches those without a number of
their own to the unit with their serial. Method unchanged.
Writes report_layer_intervals_v10.jsonl.
itemG_mc9 header:

itemG_mc9 (decision 132): itemG_mc8 with Ibn Hibban's units from his text in page order (engine/page_order_hibban.py). Method unchanged.
Reads item6_books_fused_v9.json. Writes report_layer_intervals_v9.jsonl.
itemG_mc8 header:

itemG_mc8 (decisions 130, 131): itemG_mc7 on fusion_v49e18, which reads «زيد، هو: ابن أسلم» as one man, and on the source texts in page
order. Method unchanged. Writes report_layer_intervals_v8.jsonl.
itemG_mc7 header:

itemG_mc7 (decision 129): itemG_mc6 on fusion_v49e17, i.e. with the names of decision 129 (a man headed «ليث» is also read as «الليث», and names cut at 120
characters get their nisba and kunya back from header_names_v2.jsonl, a new input).
Method unchanged. Output: report_layer_intervals_v7.jsonl.
itemG_mc6 header:

Item G v6 (decision 127): itemG_mc5 on the e16 outputs, importing fusion_v49e16. Method unchanged.
Output: report_layer_intervals_v6.jsonl. v5 header:

Item G v5 (decision 126): itemG_mc4 on the e15 outputs, importing fusion_v49e15. Method unchanged.
Output: report_layer_intervals_v5.jsonl. v4 header:

Item G v4 (decision 124 Q6): itemG_mc3 on the e14 outputs, importing fusion_v49e14. Method unchanged.
Output: report_layer_intervals_v4.jsonl.
Fix (found in review 124): the Variant-B source weight _src_w(v) = F_v * TH_v of a non-Companion
source is drawn like the hop factors (F_v = expit(1.4 + mem draw), TH_v = expit(3.0 + 0.7 * hon draw)).
itemG_mc3 left it at the posterior means, so such a source carried no uncertainty. Rows without a
posterior keep e14's footprint value, as in the hops. v3 header:

Item G v3 (ruling 123): itemG_mc2 on the e13 outputs, importing fusion_v49e13. Method unchanged.
Output: report_layer_intervals_v3.jsonl. v2 header:

Item G v2 (decision 122 run-order step 7): itemG_mc on the rescore outputs, importing
fusion_v49e12. Method unchanged. Changes: inputs six_books_fused_v62 / musnad v5 / item6 v2;
output report_layer_intervals_v2.jsonl; Six-Book units are keyed by pos (index in the book's
fused unit list), because printed nums repeat (5,185 of 5,315 fused Muslim units in v62 share a
num: v1's num-keyed sample dict silently kept one unit per num). Rows also carry num.
The posteriors are those staged under fit_pass1_ent19_posteriors.json (ent21 on the rescore
stack). v1 header follows.

Item G (report layer) v1: Monte Carlo credible intervals.

200 global realizations. Per realization, every narrator with an ent19
posterior is drawn ONCE (hon ~ N(hon_mean, hon_sd), mem ~ N(mem_mean, mem_sd))
and the draw is shared across all units. F/TH are recomputed from the drawn
values with the production formulas (verified exact against the frozen
Layer-3 edges: worst deviation 0.000 on 3,144 edges). plink stays at its
point value — intervals reflect narrator-parameter uncertainty only
(documented limitation). Narrators without posteriors keep production
fallbacks. Structural flags (Item D hops) are NOT part of the interval.

Sample: stratified 500/book x fused-score decile over all 11 books, plus
every Tirmidhi unit carrying a grade (calibration). Output per unit:
fused, mc_mean, S_05, S_50, S_95, n_draws.
"""
import json, sys, random, importlib.util
import numpy as np
sys.argv = ['x']
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e22.py')
fus = importlib.util.module_from_spec(spec); spec.loader.exec_module(fus)
from scipy.special import expit

orig_hop_params = fus.hop_params
DRAW = {'hon': {}, 'mem': {}}
def hop_params_mc(s, t):
    o = fus.post.get(s)
    if o is not None and s in DRAW['hon']:
        srow, trow = fus.rows[s], fus.rows[t]
        e = fus.edges.get((s, t))
        if e is not None:
            plink = float(e['p_link'])
        elif t in fus.teachers_of.get(s, set()):
            plink = fus.era_gate(srow, trow) * 0.95
        else:
            td = fus.tadlis.get(s, 0)
            factor = 0.30 if td >= 4 else 0.68 if td == 3 else 0.82 if td == 2 else 0.88
            plink = fus.era_gate(srow, trow) * factor
        F = float(expit(1.4 + DRAW['mem'][s] + fus.delta.get((s, t), 0.0)))
        TH = float(expit(3.0 + 0.7 * DRAW['hon'][s]))
        return plink, F, TH
    return orig_hop_params(s, t)

orig_src_w = fus._src_w
def src_w_mc(v):
    if fus.rows[v].get('is_sahabi'):
        return 1.0
    if fus.post.get(v) is not None and v in DRAW['hon']:
        return float(expit(1.4 + DRAW['mem'][v])) * float(expit(3.0 + 0.7 * DRAW['hon'][v]))
    return orig_src_w(v)

# ---------- sample ----------
rng = random.Random(112)
sample = {}  # (corpus, book, key) -> unit
def add(corpus, book, units, keyf):
    scored = [dict(u, pos=i) for i, u in enumerate(units) if u.get('fused') is not None and (u.get('bound_chains') or [])]
    scored.sort(key=lambda u: u['fused'])
    per = max(1, 500 // 10)
    for d in range(10):
        chunk = scored[d * len(scored) // 10:(d + 1) * len(scored) // 10]
        for u in rng.sample(chunk, min(per, len(chunk))):
            sample[(corpus, book, str(u[keyf]))] = u
f6 = json.load(open('six_books_fused_v72.json', encoding='utf-8'))
for b, us in f6['units'].items(): add('six', b, us, 'pos')
fa = json.load(open('musnad_ahmad_scored_v14.json', encoding='utf-8'))
add('ahmad', 'ahmad', fa['units']['ahmad'], 'num')
fN = json.load(open('item6_books_fused_v13.json', encoding='utf-8'))
for b, us in fN['units'].items(): add('item6', b, us, 'seq')
grades = json.load(open('tirmidhi_grades.json', encoding='utf-8'))
for i, u in enumerate(f6['units']['tirmidhi']):
    if grades.get(u['num']) and u.get('fused') is not None and (u.get('bound_chains') or []):
        sample[('six', 'tirmidhi', str(i))] = dict(u, pos=i)
units = list(sample.items())
print('sample units:', len(units), flush=True)

post_uids = list(fus.post.keys())
hon_mean = np.array([fus.post[u].get('hon_mean', 0.0) for u in post_uids])
hon_sd = np.array([fus.post[u].get('hon_sd', 1.0) or 1.0 for u in post_uids])
mem_mean = np.array([fus.post[u].get('mem_mean', 0.0) for u in post_uids])
mem_sd = np.array([fus.post[u].get('mem_sd', 1.0) or 1.0 for u in post_uids])

scores = {k: [] for k, _ in units}
np_rng = np.random.default_rng(20261123)
ND = 200
for draw in range(ND):
    DRAW['hon'] = dict(zip(post_uids, np_rng.normal(hon_mean, hon_sd)))
    DRAW['mem'] = dict(zip(post_uids, np_rng.normal(mem_mean, mem_sd)))
    fus.hop_params = hop_params_mc
    fus._src_w = src_w_mc
    for k, u in units:
        s, _b, _bn, _n = fus.fuse_unit(u['bound_chains'])
        if s is not None: scores[k].append(s)
    fus.hop_params = orig_hop_params
    fus._src_w = orig_src_w
    if (draw + 1) % 20 == 0: print('draw', draw + 1, '/', ND, flush=True)

with open('report_layer_intervals_v15.jsonl', 'w', encoding='utf-8') as f:
    for (corpus, book, key), u in units:
        ss = sorted(scores[(corpus, book, key)])
        if len(ss) < 100: continue
        a = np.array(ss)
        f.write(json.dumps({'corpus': corpus, 'book': book, 'key': key, 'num': u.get('num', u.get('seq')), 'fused': u['fused'],
                            'mc_mean': float(a.mean()), 'S_05': float(np.percentile(a, 5)),
                            'S_50': float(np.percentile(a, 50)), 'S_95': float(np.percentile(a, 95)),
                            'n_draws': len(ss)}, ensure_ascii=False) + '\n')
print('DONE', flush=True)
