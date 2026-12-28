"""Probe e12 binding of given 'Ilal cases: per position, the bound uid and the token-candidate set size;
also find rows by a header substring. usage: probe4.py <dir> case:<n> ... | find:<text>"""
import os, sys, json, importlib.util
d = sys.argv[1]; os.chdir(d)
spec = importlib.util.spec_from_file_location('F', os.path.join(d, 'fusion_v49e12.py'))
F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
cases = {json.loads(l)['case']: json.loads(l) for l in open('ilal_bound_ent3.jsonl', encoding='utf-8')}
def H(u): return (F.rows[u].get('header') or '')[:60].strip() if u is not None else ''
for a in sys.argv[2:]:
    k, v = a.split(':', 1)
    if k == 'find':
        n = F.norm(v)
        hits = [i for i, r in enumerate(F.rows) if n in F.norm(r.get('header') or '')[:120]]
        print('find', v, '->', [(i, H(i)[:45], len(F.teachers_of.get(i, ())), len(F.students_of.get(i, ()))) for i in hits[:12]])
        continue
    c = cases[int(v)]
    m = [F.norm(n).rstrip(' ح') for n in c['chain_names']]
    b = F.bind_chain(m)
    print('== case', v)
    for j, (x, u) in enumerate(zip(m, b)):
        nxt = b[j + 1] if j + 1 < len(b) else None
        att = (nxt in F.teachers_of.get(u, ())) if (u is not None and nxt is not None) else None
        print(f'  [{j}] {x[:26]:26} -> {u} {H(u)[:46]:46} | edge->next {att}')
