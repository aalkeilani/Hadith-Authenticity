"""dbg_dp.py BOOK NUM [NUM ...]: for each unit, every chain's mentions with the kept ten (and rescued)
candidates, their scores, and the graph links to the neighbours' bound rows; binder FZ (an e16 build,
staged in the working directory with its inputs)."""
import os, sys, importlib.util
spec = importlib.util.spec_from_file_location('fz', os.environ['FZ'])
fz = importlib.util.module_from_spec(spec); spec.loader.exec_module(fz)
rows, T = fz.rows, fz.teachers_of
lab = lambda u: 'None' if u is None else '%d%s %s' % (u, '*' if rows[u].get('is_sahabi') else '', (rows[u].get('header') or '')[:34].strip())
# _cands: _bind_dp up to its candidate lists (scoring, prune, rescue), returned before the ban and the DP
src = open(os.environ['FZ'], encoding='utf-8').read()
code = src[src.index('def _bind_dp('):]
code = code[:code.index('\n    if ban:\n')] + '\n    return cand_lists\n'
exec(code.replace('def _bind_dp(', 'def _cands(', 1), fz.__dict__)
book, want = sys.argv[1], set(sys.argv[2:])
for num, body in fz.load_units(book):
    if num not in want:
        continue
    for ch in fz.extract_all_chains(body):
        b = fz.bind_chain(ch)
        cl = fz._cands(ch)
        print('==', book, num, ' / '.join(ch))
        for j, (m, u) in enumerate(zip(ch, b)):
            print('  [%d] %s -> %s' % (j, m, lab(u)))
            for s, c in cl[j][:14]:
                lk = []
                if j > 0 and b[j - 1] is not None and c in T.get(b[j - 1], ()):
                    lk.append('teacher of prev')
                if j + 1 < len(b) and b[j + 1] is not None and b[j + 1] in T.get(c, ()):
                    lk.append('has next as student')
                print('        %6.3f %s %s' % (s, lab(c), ','.join(lk)))
