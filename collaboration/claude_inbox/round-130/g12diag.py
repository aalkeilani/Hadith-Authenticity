"""g12diag: like g5diag, on graph_rebuild_g12.py with the rules in G12_RULES. For each student:teacher
pair: both rows, the edge in the base and new edge files, and the list items that share the other's head
token, with prep() output, kin, candidates and the era gate.
Usage: G12_RULES=... python g12diag.py BASE_EDGES NEW_EDGES S:T [S:T ...]"""
import sys, json, os
base_f, new_f = sys.argv[1], sys.argv[2]
pairs = [tuple(int(x) for x in a.split(':')) for a in sys.argv[3:]]
os.environ.setdefault('G12_TAG', 'diag')
src = open('graph_rebuild_g12.py', encoding='utf-8').read().split('\nstats = collections.Counter()')[0]
exec(src)
def load(f):
    E = {}
    for l in open(f, encoding='utf-8'):
        o = json.loads(l); E[(o['student'], o['teacher'])] = o['prov']
    return E
EB, EN = load(base_f), load(new_f)
def show(r_):
    r = rows[r_]
    return f"{r_} core «{cores[r_]}» d={med(r)} b={birth(r)} era={ERAS[r_]} merged={r.get('merged_into')} lists={'yes' if r_ in raw_lists else 'NO'}"
def items_for(owner, other, key):
    if owner not in raw_lists: return ['  (no lists)']
    heads = set()
    for a in (ALIASES.get(other, [other]) if 'T' in RULES else [other]):
        ct = [t for t in cores[a].split() if t not in STOP]
        if ct: heads |= {na(ct[0]), ct[0], ct[0][2:] if ct[0].startswith('ال') else ct[0]}
    out = []
    role = 'teacher' if key == 't' else 'student'
    for idx, it in enumerate(raw_lists[owner][key]):
        toks = set(norm(it).split())
        toks |= {t[2:] for t in toks if t.startswith('ال')}
        if toks & heads:
            n, master, hn = prep(it, owner) if RULES & {'L', 'M', 'K'} else (it, None, None)
            cs = cand_set(owner, role, idx)[:4]
            kb = kin_bind(it, owner, role)
            out.append(f"  [{idx}] «{it}» -> «{n}» head «{hn}» master={master} kin={kb} cands={[(c, round(s, 2), cores[c][:28]) for c, s in cs]} era={era_strict(owner, other, role)}")
    return out or ['  (no item shares a head token)']
for s, t in pairs:
    print('=' * 100)
    print(f'edge {s} -> {t}: base = {EB.get((s, t), "-")} | new = {EN.get((s, t), "-")}')
    print(' student', show(s)); print(' teacher', show(t))
    print(" student's teacher list:"); print('\n'.join(items_for(s, t, 't')))
    print(" teacher's student list:"); print('\n'.join(items_for(t, s, 's')))
