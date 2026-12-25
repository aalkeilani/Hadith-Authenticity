"""b0_probe: feasibility probe for B0 (bare Companion-count proxy), on the e13 rescore outputs.
Not a deliverable. No constant is tuned: Jaccard 0.55 and the stem signatures are cluster_stem8's.

For each Tirmidhi unit in item7_cluster_units_v3.jsonl:
  C = number of distinct Companions (unit 'companion' uids) among all 11-book units whose stem
      signature has Jaccard >= 0.55 with this unit's (itself included).
Chapter split: Tirmidhi «أبواب» headings, in text order; even-indexed chapters = half A, odd = B.
Reports, per half: Spearman rho(C, grade), strong/weak AUC of C, and the gharib label echo
(share of «غريب» grades among C == 1 vs C >= 2). Also rho(fused, grade) for reference.
Inputs (cwd): item7_cluster_units_v3.jsonl, tirmidhi_grades.json, tirmidhi.txt,
fusion_v49e13.py (devoc), tirmidhi_validate_v62.py (grade_ord).
"""
import json, re, sys, importlib.util
from collections import defaultdict, Counter
import numpy as np
from scipy.stats import spearmanr

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

sys.argv = ['x']
TV = load('tv', r'C:\Hadith-Authenticity\engine\tirmidhi_validate_v62.py')
devoc = load('e13', r'C:\Hadith-Authenticity\engine\fusion_v49e13.py').devoc

# chapter of each printed num
chap_of, chap = {}, -1
heads = []
UNIT = re.compile(r'^\s*([٠-٩\d]+)\s*-\s+\(?[٠-٩\d]*\)?\s*و?(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا)')
for line in open('tirmidhi.txt', encoding='utf-8'):
    d = devoc(line)
    if re.match(r'^\s*ابواب\s', d):
        chap += 1; heads.append(d.strip()[:40]); continue
    m = UNIT.match(d)
    if m and chap >= 0:
        chap_of.setdefault(m.group(1), chap)
print('chapters', len(heads), '| nums with a chapter', len(chap_of))

units = [json.loads(l) for l in open('item7_cluster_units_v3.jsonl', encoding='utf-8')]
sig = [frozenset(u.get('sig') or []) for u in units]
df = Counter(t for s in sig for t in s)
inv = defaultdict(list)
for i, s in enumerate(sig):
    for t in s:
        if df[t] <= 400:
            inv[t].append(i)

def jac(a, b):
    return len(a & b) / len(a | b) if a and b else 0.0

grades = json.load(open('tirmidhi_grades.json', encoding='utf-8'))
rows = []
for i, u in enumerate(units):
    if u['book'] != 'tirmidhi' or not sig[i] or u.get('companion') is None:
        continue
    g = grades.get(u['num'])
    if g is None:
        continue
    go = TV.grade_ord(g)
    if go is None:
        continue
    cand = set()
    for t in sig[i]:
        cand.update(inv.get(t, ()))
    comps = {u['companion']}
    books = {u['book']}
    for j in cand:
        if j != i and units[j].get('companion') is not None and jac(sig[i], sig[j]) >= 0.55:
            comps.add(units[j]['companion']); books.add(units[j]['book'])
    rows.append((u['num'], chap_of.get(u['num']), go, len(comps), len(books), u.get('fused'), 'غريب' in g))
print('graded Tirmidhi units with a signature and a Companion:', len(rows),
      '| no chapter:', sum(1 for r in rows if r[1] is None))

def auc(pos, neg):
    pos, neg = np.asarray(pos, float), np.asarray(neg, float)
    if not len(pos) or not len(neg):
        return None
    gt = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
    return round(float(gt) / (len(pos) * len(neg)), 3)

for name, sel in (('all', lambda r: True), ('A (even chapters)', lambda r: r[1] is not None and r[1] % 2 == 0),
                  ('B (odd chapters)', lambda r: r[1] is not None and r[1] % 2 == 1)):
    R = [r for r in rows if sel(r)]
    g = np.array([r[2] for r in R]); C = np.array([r[3] for r in R]); B = np.array([r[4] for r in R])
    F = np.array([r[5] if r[5] is not None else np.nan for r in R])
    ok = ~np.isnan(F)
    print(f'== {name}: n {len(R)} | C dist {dict(sorted(Counter(C.tolist()).items())[:6])}')
    print('   rho(C, grade) %.3f | rho(books, grade) %.3f | rho(fused, grade) %.3f (n %d)' % (
        spearmanr(C, g)[0], spearmanr(B, g)[0], spearmanr(F[ok], g[ok])[0], ok.sum()))
    print('   strata AUC (grade>=3 vs <=1): C %s | fused %s' % (
        auc(C[g >= 3], C[g <= 1]), auc(F[ok & (g >= 3)], F[ok & (g <= 1)])))
    gh = np.array([r[6] for r in R])
    print('   gharib share: C==1 %.3f (n %d) | C>=2 %.3f (n %d)' % (
        gh[C == 1].mean(), (C == 1).sum(), gh[C >= 2].mean() if (C >= 2).any() else float('nan'), (C >= 2).sum()))
    ng = ~gh
    if ng.sum() > 30:
        print('   non-gharib grades only: rho(C, grade) %.3f (n %d)' % (spearmanr(C[ng], g[ng])[0], ng.sum()))
