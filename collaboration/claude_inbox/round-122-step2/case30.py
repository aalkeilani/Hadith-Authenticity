import json, importlib.util, os, sys
os.chdir(sys.argv[1])
s = importlib.util.spec_from_file_location('f', 'fusion_v49e11.py'); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
u = [json.loads(l) for l in open('item6_units_ibn_hibban_prod.jsonl', encoding='utf-8')]
u = [x for x in u if x['seq'] == 5220][0]
for ch in u['chains']:
    b = m.bind_chain(ch)
    print([(x, y) for x, y in zip(ch, b)])
    if len(b) >= 2 and b[-2] is not None:
        st = b[-2]
        print('student', st, (m.rows[st].get('header') or '')[:80])
        print('  ism', m._ism_of(st), '| p1', m._patronymic(st, 1), '| p2', m._patronymic(st, 2), '| p3', m._patronymic(st, 3))
        print('  teachers', sorted(m.teachers_of.get(st, ())))
        for t in sorted(m.teachers_of.get(st, ())):
            print('    T', t, m._ism_of(t), '|', m._patronymic(t, 1), '|', (m.fulls[t])[:70])
        print('  resolve_father ->', m.resolve_father(st))
print('5914 ism', m._ism_of(5914), 'p1', m._patronymic(5914, 1), '| full:', m.fulls[5914][-120:])
