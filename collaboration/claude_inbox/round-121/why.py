"""Decision 121: why a narrator moved under sigma_beta=1 — his mem verdicts, critic, beta_k."""
import json, sys
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
rows = [json.loads(l) for l in open(S + r'\g10D\tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
par = json.load(open(S + r'\fitcv\runs\ksc_fixed1.0_-1\fit_pass1_ent19_params.json', encoding='utf-8'))['mem']
LIST = 'ابن حبان [ثقات]'
def ck(g):
    if g['critic'] == 'ابن حبان':
        phr = ' '.join(g.get('phrases', []))
        if 'الثقات' in phr or g.get('semantics') == ['LISTING_POS']:
            return LIST
    return g['critic']
for e in sys.argv[1:]:
    i = next(i for i, r in enumerate(rows) if str(r.get('entry')) == e and r.get('merged_into') is None)
    r = rows[i]
    print('==', e, 'row', i, r['header'][:70].strip(), '|', (r.get('taqrib') or {}).get('grade_raw'))
    for g in r.get('groups', []):
        if not g.get('grm_eligible') or g.get('scope_kind') not in ('GLOBAL', 'GLOBAL_EXCEPT_PAIR'):
            continue
        y = g.get('obs_2d', [None, None])[1]
        if y is None:
            continue
        c = ck(g); p = par['critics'].get(c, {})
        print(f"   y {y}  beta {p.get('beta', float('nan')):+.2f} alpha {p.get('alpha', float('nan')):.2f}  {c[:24]:24} | {' / '.join(g.get('phrases', []))[:70]}")
