"""who: for chosen Tahdhib rows, the chain mentions a staged fusion_v49e15 binds to them in one book, with
the bound previous narrator. Read-only. Usage (from the staging dir): who.py BOOK ROW[,ROW...] > out.txt"""
import sys, importlib.util
from collections import Counter
book, targets = sys.argv[1], {int(x) for x in sys.argv[2].split(',')}
sys.argv = ['x']
spec = importlib.util.spec_from_file_location('f15', 'fusion_v49e15.py')
F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
rows = F.rows
def nm(u):
    return 'None' if u is None else f"{u}{'*' if rows[u].get('is_sahabi') else ''} {(rows[u].get('header') or '')[:30].strip()}"
hits = Counter()
for num, body in F.load_units(book):
    for m in F.extract_all_chains(body) or []:
        b = F.bind_chain(m)
        for k, u in enumerate(b):
            if u in targets:
                hits[(u, m[k], 'last' if k == len(m) - 1 else str(k), nm(b[k - 1]) if k else '-')] += 1
for (u, men, pos, prev), c in hits.most_common(60):
    print(f'{c:4d} {u} «{men}» pos {pos} | prev {prev}')
