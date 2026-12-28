"""cands: the top candidates g12 gives a list item under G12_RULES, with the cores of the rows.
Usage: python cands.py OWNER t|s IDX_OR_TEXT [...]   (a number is an index into the owner's list)"""
import sys, os
os.environ.setdefault('G12_TAG', 'diag')
src = open('graph_rebuild_g12.py', encoding='utf-8').read().split('\nstats = collections.Counter()')[0]
exec(src)
args = sys.argv[1:]
while args:
    owner, key, x = int(args[0]), args[1], args[2]; args = args[3:]
    role = 'teacher' if key == 't' else 'student'
    lst = raw_lists.get(owner, {}).get(key, [])
    if x.isdigit():
        idx = int(x); it = lst[idx]; cs = cand_set(owner, role, idx)
    else:
        it = x; n, master, hn = prep(x, owner) if RULES & {'L', 'M', 'K', 'H'} else (x, None, None); cs = candidates(n, owner, role, hn)
    print(f'{owner} {key} «{it}» kin={kin_bind(it, owner, role)}')
    for c, s in cs[:5]: print(f'   {c} {s:.2f} «{cores[c][:70]}»')
