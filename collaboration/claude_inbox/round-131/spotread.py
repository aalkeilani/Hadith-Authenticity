"""spotread: compact reading sheet for sampled edges, under the rules in G12_RULES. For each S:T pair:
the two rows (core, era, header opening), then the list items that name the other row first (the
student's teacher items whose top candidate or kin bind is T, the teacher's student items whose top is S),
with the top 3 candidates.
Usage: G12_RULES=... python spotread.py PAIRFILE OUT"""
import sys, os
os.environ.setdefault('G12_TAG', 'diag')
src = open(os.environ.get('G12_SCRIPT', 'graph_rebuild_g12.py'), encoding='utf-8').read().split('\nstats = collections.Counter()')[0]
exec(src)
pairs = [tuple(int(x) for x in l.split(':')) for l in open(sys.argv[1], encoding='utf-8') if ':' in l]
out = open(sys.argv[2], 'w', encoding='utf-8')
def row(r):
    return f"{r} «{cores[r][:60]}» era={ERAS[r]} | {(rows[r].get('header') or '').replace(chr(10), ' ')[:150]}"
def items(owner, key, other):
    role = 'teacher' if key == 't' else 'student'
    res = []
    for idx, it in enumerate(raw_lists.get(owner, {}).get(key, [])):
        cs = cand_set(owner, role, idx)
        kb = kin_bind(it, owner, role)
        if (cs and cs[0][0] == other) or kb == other:
            res.append(f"    [{key}{idx}] «{it[:70]}» kin={kb} cands={[(c, round(s, 2), cores[c][:26]) for c, s in cs[:3]]}")
    return res
for n, (s, t) in enumerate(pairs, 1):
    print(f"#{n} {s} -> {t}", file=out)
    print('  S ' + row(s), file=out)
    print('  T ' + row(t), file=out)
    for l in items(s, 't', t) + items(t, 's', s): print(l, file=out)
out.close()
print('done', len(pairs))
