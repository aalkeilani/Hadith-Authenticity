"""itemG_calibrate15 (decision 139): itemG_calibrate14 on fusion_v49e22, where every man has his own rating. Method unchanged.
Reads report_layer_intervals_v15.jsonl and tahdhib_core_columns_v15.jsonl. Writes nothing (prints). itemG_calibrate14 header:

itemG_calibrate14 (decision 138): itemG_calibrate13 on fusion_v49e21, whose reader knows more second routes and more ways of introducing a man. Method unchanged.
Reads report_layer_intervals_v14.jsonl and tahdhib_core_columns_v14.jsonl. Writes nothing (prints). itemG_calibrate13 header:
itemG_calibrate13 (decision 137): itemG_calibrate12 on the outputs of decision 137. Method unchanged.
Reads report_layer_intervals_v13.jsonl and tahdhib_core_columns_v13.jsonl. Writes nothing (prints). itemG_calibrate12 header:

itemG_calibrate12 (decision 136): itemG_calibrate11 on the outputs of decision 136. Method unchanged. Reads report_layer_intervals_v12.jsonl and tahdhib_core_columns_v12.jsonl. itemG_calibrate11 header:

itemG_calibrate11 (decision 135): itemG_calibrate10 on fusion_v49e20, which skips fewer narrators and keeps the last one of «أن عائشة قالت». The texts of the Muwatta, Darimi and
Ibn Khuzayma are those without chapter headings (decision 134). Method unchanged. Writes nothing (prints). itemG_calibrate10 header:

itemG_calibrate10 (decision 133): itemG_calibrate9 on fusion_v49e19, which reads Muslim's records one by one and attaches those without a number of
their own to the unit with their serial. Method unchanged.
Reads report_layer_intervals_v10.jsonl and tahdhib_core_columns_v10.jsonl.
itemG_calibrate9 header:

itemG_calibrate9 (decision 132): itemG_calibrate8 with Ibn Hibban's units from his text in page order (engine/page_order_hibban.py). Method unchanged.
Reads report_layer_intervals_v9.jsonl and tahdhib_core_columns_v9.jsonl.
itemG_calibrate8 header:

itemG_calibrate8 (decisions 130, 131): itemG_calibrate7 on fusion_v49e18, which reads «زيد، هو: ابن أسلم» as one man, and on the source texts in page
order. Method unchanged. Reads report_layer_intervals_v8 and tahdhib_core_columns_v8.
itemG_calibrate7 header:

itemG_calibrate7 (decision 129): itemG_calibrate6 on fusion_v49e17, i.e. with the names of decision 129 (a man headed «ليث» is also read as «الليث», and names cut at 120
characters get their nisba and kunya back from header_names_v2.jsonl, a new input).
Method unchanged. Reads report_layer_intervals_v7 and tahdhib_core_columns_v7.
itemG_calibrate6 header:

Item G calibration v6 (decision 127): itemG_calibrate5 on report_layer_intervals_v6 /
tahdhib_core_columns_v6. v5 header:

Item G calibration v5 (decision 126): itemG_calibrate4 on report_layer_intervals_v5 /
tahdhib_core_columns_v5. v4 header:

Item G calibration v4 (decision 124 Q6): itemG_calibrate3 on report_layer_intervals_v4 /
tahdhib_core_columns_v4. v3 header:

Item G calibration v3 (ruling 123): itemG_calibrate2 on report_layer_intervals_v3 /
tahdhib_core_columns_v3. v2 header:

Item G calibration v2: itemG_calibrate on report_layer_intervals_v2 / tahdhib_core_columns_v2,
with tirmidhi_validate_v62's grade reader. Six-Book rows are keyed by pos, so the Tirmidhi grade
is looked up by the row's num. v1 header follows.

Item G calibration: do the MC intervals behave against held-out labels?
1) Tirmidhi strata: AUC of S_50 vs production fused (should track closely);
   separation check — weak units' S_95 vs strong units' S_05.
2) Consistency: |S_50 - fused| distribution.
3) Width structure: median width by book and by Item-D post-horizon hops
   (kept as a separate structural flag, never inside the interval).
No sahih/da'if labels are produced.
"""
import json, sys, importlib.util
import numpy as np
from scipy.stats import mannwhitneyu
sys.argv = ['x']
spec = importlib.util.spec_from_file_location('tv', 'tirmidhi_validate_v62.py')
tv = importlib.util.module_from_spec(spec); spec.loader.exec_module(tv)

rows = [json.loads(l) for l in open('report_layer_intervals_v15.jsonl', encoding='utf-8')]
print('interval rows:', len(rows))
d = np.array([abs(r['S_50'] - r['fused']) for r in rows])
print('|S50 - fused|: median', round(float(np.median(d)), 4), 'p95', round(float(np.percentile(d, 95)), 4))
w = np.array([r['S_95'] - r['S_05'] for r in rows])
print('interval width: median', round(float(np.median(w)), 3), 'p90', round(float(np.percentile(w, 90)), 3))

grades = json.load(open('tirmidhi_grades.json', encoding='utf-8'))
def auc(a, b):
    a, b = np.array(a, float), np.array(b, float)
    if not len(a) or not len(b): return None
    U, _ = mannwhitneyu(a, b, alternative='greater')
    return round(float(U / (len(a) * len(b))), 3)
def ord_of(r):
    o = tv.grade_ord(grades.get(str(r['num']), ''))
    return o
strong_f, weak_f, strong_s, weak_s, strong_lo, weak_hi = [], [], [], [], [], []
for r in rows:
    if r['book'] != 'tirmidhi': continue
    o = ord_of(r)
    if o is None: continue
    if o >= 3:
        strong_f.append(r['fused']); strong_s.append(r['S_50']); strong_lo.append(r['S_05'])
    elif o <= 1:
        weak_f.append(r['fused']); weak_s.append(r['S_50']); weak_hi.append(r['S_95'])
print('tirmidhi AUC fused:', auc(strong_f, weak_f), '| S_50:', auc(strong_s, weak_s),
      f'(strong n={len(strong_f)}, weak n={len(weak_f)})')
if weak_hi and strong_lo:
    s_med = float(np.median(strong_lo))
    print('weak units with S_95 below strong S_05 median:', sum(1 for x in weak_hi if x < s_med), '/', len(weak_hi))

core = {}
for l in open('tahdhib_core_columns_v15.jsonl', encoding='utf-8'):
    c = json.loads(l)
    core[(c['corpus'], c['book'], str(c['key']))] = c['n_post_horizon_hops']
by_hops = {}
for r in rows:
    h = core.get((r['corpus'], r['book'], r['key']))
    if h is not None: by_hops.setdefault(min(h, 3), []).append(r['S_95'] - r['S_05'])
for h in sorted(by_hops):
    print(f'width by hops {h}: median', round(float(np.median(by_hops[h])), 3), 'n=', len(by_hops[h]))
print('DONE')
