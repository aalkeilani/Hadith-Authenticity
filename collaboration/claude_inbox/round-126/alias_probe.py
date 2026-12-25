"""alias_probe: FRAGMENT rows, FEMALE count and the ALIAS table of the staged fusion_v49e15. Read-only."""
import sys, importlib.util
sys.argv = ['x']
spec = importlib.util.spec_from_file_location('f15', 'fusion_v49e15.py')
F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
rows = F.rows
def nm(u):
    return 'None' if u is None else f"{u}{'*' if rows[u].get('is_sahabi') else ''} {(rows[u].get('header') or '')[:50].strip()}"
print('FEMALE', sum(F.FEMALE), '| FRAGMENT', len(F.FRAGMENT), '| ALIAS', len(F.ALIAS))
for a in sorted(F.FRAGMENT, key=lambda a: -len(F.students_of.get(a, ())) - len(F.teachers_of.get(a, ()))):
    print(f"{a:6d} s{len(F.students_of.get(a, ())):3d} t{len(F.teachers_of.get(a, ())):3d} «{F._alias_name(rows[a].get('header'))}» -> {nm(F.ALIAS.get(a))}")
