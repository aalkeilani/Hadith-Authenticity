"""Item 3: blind validation — al-Tirmidhi's own grades (never used
in fitting) vs engine scores on his units.
Ordinal scale (Gemini round-69 final approved table):
{صحيح}=5, {حسن,صحيح}=4, {صحيح,غريب}=4, {حسن}=3,
{حسن,صحيح,غريب}=3, {حسن,غريب}=2, {غريب}=1, {ضعيف/منكر}=0.
Sensitivity variant: {حسن,صحيح,غريب}=4 (his prose said "keep at 4"
while his final table says 3 — both computed; reported).
"""
import json, re
import numpy as np
from scipy.stats import spearmanr

def grade_ord(phrase, triple=3):
    head = phrase.split('من هذا الوجه')[0]
    words = set(re.findall(r'حسن|صحيح|غريب|ضعيف|منكر', head))
    if not words:
        return None
    if words & {'ضعيف', 'منكر'}:
        return 0
    if words == {'صحيح'}: return 5
    if words == {'حسن', 'صحيح'}: return 4
    if words == {'صحيح', 'غريب'}: return 4
    if words == {'حسن'}: return 3
    if words == {'حسن', 'صحيح', 'غريب'}: return triple
    if words == {'حسن', 'غريب'}: return 2
    if words == {'غريب'}: return 1
    return None

def main():
    grades = json.load(open('tirmidhi_grades.json', encoding='utf-8'))
    fused = json.load(open('six_books_fused_v47.json', encoding='utf-8'))
    units = {u['num']: u for u in fused['units']['tirmidhi']}
    rows = []
    unmapped = {}
    for num, phrase in grades.items():
        o = grade_ord(phrase)
        if o is None:
            unmapped[phrase] = unmapped.get(phrase, 0) + 1
            continue
        u = units.get(num)
        if u and u.get('fused') is not None:
            rows.append({'num': num, 'grade': o, 'phrase': phrase,
                         'fused': u['fused'], 'single': u.get('best_single')})
    print('graded units joined with scores:', len(rows))
    if unmapped:
        print('unmapped phrases:', unmapped)
    g = np.array([r['grade'] for r in rows], float)
    f = np.array([r['fused'] for r in rows], float)
    s = np.array([r['single'] if r['single'] is not None else np.nan for r in rows], float)
    rho_f, p_f = spearmanr(g, f)
    m = ~np.isnan(s)
    rho_s, p_s = spearmanr(g[m], s[m])
    print(f'Spearman grade vs FUSED score:  rho={rho_f:.3f} (n={len(rows)}, p={p_f:.2g})')
    print(f'Spearman grade vs SINGLE chain: rho={rho_s:.3f} (n={int(m.sum())}, p={p_s:.2g})')
    # sensitivity: triple=4
    g4 = np.array([grade_ord(r['phrase'], triple=4) for r in rows], float)
    rho_f4, _ = spearmanr(g4, f)
    print(f'sensitivity (hasan-sahih-gharib=4): fused rho={rho_f4:.3f}')
    print('\nper-grade fused medians:')
    for o in sorted(set(g)):
        vals = f[g == o]
        print(f'  grade {int(o)}: n={len(vals):5d}  median {np.median(vals):.3f}  p25 {np.percentile(vals,25):.3f}  p75 {np.percentile(vals,75):.3f}')
    json.dump({'n': len(rows), 'rho_fused': float(rho_f), 'rho_single': float(rho_s),
               'rho_fused_triple4': float(rho_f4),
               'per_grade': {int(o): {'n': int((g == o).sum()),
                                      'median': float(np.median(f[g == o]))} for o in sorted(set(g))}},
              open('tirmidhi_validation_v47.json', 'w', encoding='utf-8'), ensure_ascii=False)

if __name__ == '__main__':
    main()
