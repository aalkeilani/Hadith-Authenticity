"""Exec fit_pass2_rank9.py definitions (up to the Pass-1 load) and trace one scope through the filters."""
import os, sys, json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
src = open('fit_pass2_rank9.py', encoding='utf-8').read()
src = src[:src.index("par = json.load(open('fit_pass1_ent21_params.json'")]
ns = {'__name__': 'trace'}
exec(src, ns)
for arg in sys.argv[1:]:
    st, scope = arg.split('|', 1)
    st = int(st)
    R = ns['rows']
    print('== student', st, R[st]['header'][:50], '| scope', scope)
    for u in [9760, 3380, 3828, 6241, 6240, 200, 6259]:
        print('   ', u, 'med', R[u].get('med_death'), 'tab', ns['_tab'](R[u]), 'anch', ns['_ANCH'][u], 'teach', u in ns['_teachers_of'].get(st, ()),
              'era_ok', ns['_era_ok'](st, u), 'NT', ' '.join(ns['_NT'][u][:9]))
    print('   student med', R[st].get('med_death'), 'tab', ns['_tab'](R[st]))
    print('   ->', ns['teacher_by_name'](scope, st, 'x'), ns['_RESOLUTIONS'][-1]['reason'])
