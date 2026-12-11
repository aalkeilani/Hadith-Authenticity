"""Item 7C benchmark: collector-tier separation + position-0 trim.
Held-out labels: al-Tirmidhi's weak grades (ord<=1) never entered fitting.
AUC via Mann-Whitney. Position-0 trim: drop the collector's first hop
(chain[0]) for Ibn Khuzayma / Ibn Hibban and re-fuse."""
import json, sys
import importlib.util
import numpy as np
from scipy.stats import mannwhitneyu
sys.argv = ['x']
spec = importlib.util.spec_from_file_location('fus', 'fusion_v49e10.py')
fus = importlib.util.module_from_spec(spec); spec.loader.exec_module(fus)
spec2 = importlib.util.spec_from_file_location('tv', 'tirmidhi_validate_v60.py')
tv = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(tv)

def auc(a, b):
    a, b = np.array(a, float), np.array(b, float)
    U, _ = mannwhitneyu(a, b, alternative='greater')
    return round(float(U / (len(a) * len(b))), 3)

f61 = json.load(open('six_books_fused_v61.json', encoding='utf-8'))
fN = json.load(open('item6_books_fused.json', encoding='utf-8'))
grades = json.load(open('tirmidhi_grades.json', encoding='utf-8'))
weak = []
for u in f61['units']['tirmidhi']:
    o = tv.grade_ord(grades.get(u['num'], ''))
    if o is not None and o <= 1 and u.get('fused') is not None:
        weak.append(u['fused'])
print('weak strata (tirmidhi ord<=1):', len(weak))
def scored(f, book):
    return [u['fused'] for u in f['units'][book] if u.get('fused') is not None]
A1 = scored(f61, 'bukhari') + scored(f61, 'muslim') + scored(fN, 'muwatta')
print('tier A1 (sahihayn+muwatta) n=', len(A1), 'AUC vs weak:', auc(A1, weak))
for book in ('ibn_khuzayma', 'ibn_hibban'):
    raw = scored(fN, book)
    trimmed = []
    for u in fN['units'][book]:
        chs = [ch[1:] for ch in (u.get('bound_chains') or []) if len(ch) >= 3]
        if not chs: continue
        s, _s, _b, _n = fus.fuse_unit(chs)
        if s is not None: trimmed.append(s)
    print(book, 'raw n=', len(raw), 'median', round(float(np.median(raw)), 3), 'AUC vs weak:', auc(raw, weak),
          '| trimmed n=', len(trimmed), 'median', round(float(np.median(trimmed)), 3), 'AUC vs weak:', auc(trimmed, weak))
    json.dump({'raw_median': float(np.median(raw)), 'trim_median': float(np.median(trimmed))},
              open(f'item7c_trim_{book}.json', 'w', encoding='utf-8'))
