"""Scale of 'one person on two rows' (E3, deferred) in graph space: live synthesis rows (uid >= 9831)
whose name key (ism, first patronymic, kunya-case normalized) matches exactly one live anchored
backbone row whose own nasab is a prefix of the synthesis row's (or vice versa). Counts g4 edges on
such twins and the edges the backbone row lacks. Uses fusion_v49e11's key functions verbatim."""
import os, sys, json, importlib.util, collections
d = sys.argv[1]; os.chdir(d)
spec = importlib.util.spec_from_file_location('F', os.path.join(d, 'fusion_v49e12.py'))
F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
N = len(F.rows)
live = [i for i in range(N) if F.rows[i].get('merged_into') is None]
def nasab(u):
    return [F._ism_of(u)] + [p for p in (F._patronymic(u, k) for k in (1, 2, 3, 4)) if p]
bb = collections.defaultdict(list)
for u in live:
    if u < 9831:
        n = nasab(u)
        if len(n) >= 2 and n[0]:
            bb[(n[0], n[1])].append(u)
twins = {}
for v in live:
    if v < 9831: continue
    n = nasab(v)
    if len(n) < 2 or not n[0]: continue
    c = [u for u in bb.get((n[0], n[1]), ()) if (lambda a, b: a[:len(b)] == b or b[:len(a)] == a)(nasab(u), n)]
    if len(c) == 1:
        twins[v] = c[0]
T, S_ = F.teachers_of, F.students_of
ev = eb = miss = 0
for v, u in twins.items():
    for t in T.get(v, ()):
        ev += 1; miss += t not in T.get(u, ())
    for s in S_.get(v, ()):
        ev += 1; miss += v not in () and u not in T.get(s, ())
print('live synthesis rows:', sum(1 for v in live if v >= 9831), '| with a unique prefix-compatible backbone twin:', len(twins))
print('g-edges on those twins:', ev, '| of which the backbone twin lacks:', miss)
print('3260 twin(s):', [v for v, u in twins.items() if u == 3260], '| 10387 ->', twins.get(10387))
print('sample:', [(v, u, F.cores[v][:30], F.cores[u][:30]) for v, u in list(twins.items())[:6]])
