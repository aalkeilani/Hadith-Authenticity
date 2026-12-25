"""Hand-read aid: Mode A cases that flip Top-1 between canonical and sigma_beta=1 posteriors."""
import json, sys
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
rows = [json.loads(l) for l in open(S + r'\g10D\tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
def P(fn):
    return {o['entry'] + '|' + o['header'][:20]: o for o in json.load(open(fn, encoding='utf-8'))}
pc = P(r'C:\Hadith-Authenticity\data\canonical\fit_pass1_ent19_posteriors.json')
ps = P(S + r'\fitcv\runs\ksc_fixed1.0_-1\fit_pass1_ent19_posteriors.json')
def g(p, i):
    r = rows[i]
    o = p.get(str(r.get('entry')) + '|' + (r.get('header') or '')[:20], {})
    return o.get('mem_mean'), o.get('n_obs'), (r.get('taqrib') or {}).get('grade_raw')
B = {}
for l in open(S + r'\dq8canon\ilal_bound_ent3.jsonl', encoding='utf-8'):
    c = json.loads(l); B[c['case']] = c
for k in map(int, sys.argv[1:]):
    c = B[k]
    print('== case', k, c['category'], 'blamed hop', c['blamed_student_index'], '->', c['blamed_student_index'] + 1)
    for j, (nm, ri) in enumerate(zip(c['chain_names'], c['bound_rows'])):
        a, b = g(pc, ri), g(ps, ri)
        h = rows[ri]['header'][:40].strip()
        print(f'   {j} {nm[:26]:26} row {ri:5} {h:40} | canon {a[0]} sb1 {b[0]} n {a[1]} | {a[2]}')
