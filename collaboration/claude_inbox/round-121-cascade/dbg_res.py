"""Trace rank8's teacher_by_name for given (student, scope) cases."""
import json, sys
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\ent21'
src = open(S + r'\fit_pass2_rank8.py', encoding='utf-8').read()
src = src[:src.index("par = json.load(open('fit_pass1_ent21_params.json'")]
ns = {'__name__': 'x'}
exec(src, ns)
rows, norm, NT, tok2ent, deg, nasab = ns['rows'], ns['_norm'], ns['_NT'], ns['_tok2ent'], ns['_deg'], ns['_nasab']
h = lambda u: ' '.join((rows[u].get('header') or '').split())[:40]
for s, name in [(8973, 'زيد بن ثابت'), (2286, 'همام بن الحارث'), (4072, 'عمر بن عبد العزيز'), (4420, 'محمد بن كعب القرظي'),
                (4301, 'الحجاج بن أرطاة'), (5183, 'محمد بن سعيد صاحب ابن عمر')]:
    nt = norm(name).split()
    toks = [t for t in nt if len(t) >= 3 and t not in ('بن', 'ابن', 'ابو', 'خاله', 'عمه')]
    cand = None
    for t in toks:
        st = tok2ent.get(t, set())
        cand = set(st) if cand is None else (cand & st or cand)
    print(s, name, 'toks', toks, 'cand', len(cand or []), 'want', nasab(nt)[:2])
    for u in sorted(cand or [], key=lambda u: -deg.get(u, 0))[:6]:
        print('    ', u, 'deg', deg.get(u, 0), 'nasab', nasab(NT[u])[:3], h(u))
    print('  ->', ns['teacher_by_name'](name, s), h(ns['teacher_by_name'](name, s)))
