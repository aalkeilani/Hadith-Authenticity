"""Decision 139, man by man: the rating each narrator row had in use before (short key) and has now, with the number of units that use him.
Run in the build's work directory: python men_139.py REPO BEFORE_DIR. Writes men.jsonl; prints counts and the most used men that change by more than 0.3 in memory."""
import json, os, sys
from collections import Counter
REPO, C = os.path.abspath(sys.argv[1]), sys.argv[2]
L = lambda p: [json.loads(l) for l in open(p, encoding='utf-8')]; J = lambda p: json.load(open(p, encoding='utf-8'))
old, new = L(C + '/tahdhib_merged_v49ksc.jsonl'), L('tahdhib_merged_v49kt.jsonl')
key = lambda e, h: str(e) + '|' + (h or '')[:20]
k = {key(o['entry'], o['header']): o for o in J(C + '/fit_pass1_ent21_posteriors.json')}; n = {o['uid']: o for o in J('fit_pass1_ent22_posteriors.json')}
students = Counter()
for g in L('graph_v49g6.jsonl'): students[g['row']] = len(g['students'])
def foot(r, i, now):
    if r.get('is_sahabi'): return 0.0
    if now and i >= 9831 and not r.get('students_n') and not r.get('teachers_n'): return 0.25 if students[i] >= 5 else 0.0
    s = r.get('students_n') or 0
    return 0.25 if s >= 5 else -0.45 if s <= 1 else 0.0
use = Counter()
for f in ('six_books_fused_v71.json', 'musnad_ahmad_scored_v13.json', 'item6_books_fused_v12.json'):
    for us in J(f'{C}/{f}')['units'].values():
        for u in us: use.update({x for c in u.get('bound_chains') or [] for x in c if x is not None})
out, S = [], Counter()
for i, (a, b) in enumerate(zip(old, new)):
    if a.get('merged_into') is not None: continue
    o, p = k.get(key(a.get('entry'), a.get('header'))), n.get(i)
    kind = ('rated' if o else 'not rated') + ' -> ' + ('by his Tahdhib row' if p and 'rated_as' in p else 'rated' if p else 'not rated')
    x = (round(o.get('mem_mean', 0.0), 3), round(o.get('hon_mean', 0.0), 3)) if o else (foot(a, i, False), 0.0)
    y = (round(p.get('mem_mean', 0.0), 3), round(p.get('hon_mean', 0.0), 3)) if p else (foot(b, i, True), 0.0)
    wrong_key = bool(o and (o['header'] != a.get('header')))
    S[('recovered' if i >= 9831 else 'Tahdhib', kind)] += 1; S[('recovered' if i >= 9831 else 'Tahdhib', kind, 'uses')] += use[i]
    out.append({'uid': i, 'uses': use[i], 'kind': kind, 'other_mans_rating_before': wrong_key, 'before': x, 'now': y, 'rated_as': (p or {}).get('rated_as'), 'name': ' '.join((a.get('header') or '').split())[:90]})
for q in sorted(S, key=str): print(q, S[q])
with open('men.jsonl', 'w', encoding='utf-8') as f: f.writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in out)
big = sorted((r for r in out if abs(r['now'][0] - r['before'][0]) > .3 or abs(r['now'][1] - r['before'][1]) > .3), key=lambda r: -r['uses'])
print('men that move by more than 0.3 on an axis', len(big), 'uses', sum(r['uses'] for r in big))
for r in big[:70]: print(r['uid'], r['uses'], r['before'], r['now'], r['kind'] + (' (had another man\'s)' if r['other_mans_rating_before'] else ''), r['rated_as'] or '', r['name'][:60], sep=' | ')
