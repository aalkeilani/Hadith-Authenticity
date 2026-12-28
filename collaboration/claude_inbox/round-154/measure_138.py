"""Decision 138 against the stack before it. Run in the build's work directory:  python measure_138.py REPO [BEFORE_DIR]
BEFORE_DIR holds the files of the stack before (default data/canonical of REPO). Prints scores per book, A2 moves, items D and G, clusters; writes low.jsonl (units now below their best single chain), lost.jsonl
(units that lose their score), moved.jsonl (units that move by more than 0.15) and flips.jsonl (labels) with the text and the chains of both binders, for reading."""
import json, os, shutil, sys
from collections import Counter
REPO = os.path.abspath(sys.argv[1]); C = (sys.argv[2] if len(sys.argv) > 2 else REPO + '/data/canonical') + '/'
shutil.copyfile(REPO + '/engine/fusion_v49e20.py', 'fusion_v49e20.py'); sys.path.insert(0, '.'); sys.argv = ['x']
import fusion_v49e20 as A, fusion_v49e21 as B
import re
J = lambda p: json.load(open(p, encoding='utf-8')); L = lambda p: [json.loads(l) for l in open(p, encoding='utf-8')]
W = lambda p, rows: open(p, 'w', encoding='utf-8').writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in rows)
q = lambda v, p: round(sorted(v)[int(p * (len(v) - 1))], 3)
BOOKS6 = ('bukhari', 'muslim', 'abudawud', 'tirmidhi', 'nasai', 'ibnmajah')
so, sn = J(C + 'six_books_fused_v70.json')['units'], J('six_books_fused_v71.json')['units']
ao, an = J(C + 'musnad_ahmad_scored_v12.json')['units']['ahmad'], J('musnad_ahmad_scored_v13.json')['units']['ahmad']
src = open('musnad_fusion16.py', encoding='utf-8').read(); M = {}; exec('import re\n' + src[src.index('RE_QATII'):src.index('KIN = ')], M)

def rows(b):
    """(unit index, printed number, text, old row, new row); a unit without a chain has no row."""
    if b == 'ahmad':
        U = L('musnad_units.jsonl'); assert len(U) == len(ao) == len(an)
        return [(i, u['num'], '' if u.get('continuation') else M['normalize_unit'](u['body'][:3000])[0], o, n) for i, (u, o, n) in enumerate(zip(U, ao, an))]
    T = B.load_units(b); out = []
    for F, R in ((A, so[b]), (B, sn[b])):
        k = [u['unit'] for u in R] if b == 'muslim' else [i for i, (_, t) in enumerate(T) if F.extract_all_chains(t)]
        assert len(k) == len(R), (b, len(k), len(R)); out.append(dict(zip(k, R)))
    return [(i, *T[i], out[0].get(i), out[1].get(i)) for i in range(len(T))]

fused = lambda u: u and u['fused']; ends = lambda u: any(c and c[-1] is not None and B.rows[c[-1]].get('is_sahabi') for c in (u or {}).get('bound_chains') or [])
neg = lambda us: sum(fused(u) is not None and u.get('best_single') is not None and u['fused'] < u['best_single'] - 1e-9 for u in us)
low = []; lost, moved, TX, UO, UN = [], [], {}, {}, {}   # UO, UN: row of a file -> unit, since a unit that gains a chain shifts the rows after it
print('book | scored (gained, lost) | median | up, down, moved >0.15 | a chain ends at a Companion | fused below best single')
for b in (*BOOKS6, 'ahmad'):
    X = rows(b); UO[b], UN[b] = ([x[0] for x in X if x[c] is not None] for c in (3, 4)); g = l = up = dn = mv = 0
    for i, num, t, o, n in X:
        x, y = fused(o), fused(n); TX[b, i] = (num, t)
        if y is not None and n.get('best_single') is not None and y < n['best_single'] - 1e-9 and not (x is not None and x < o['best_single'] - 1e-9): low.append({'b': b, 'num': num, 'old': x, 'new': y, 'best': n['best_single'], 'chains_new': B.extract_all_chains(t), 'bound_new': n['bound_chains'], 'text': B.norm(t)[:420]})
        if x is None and y is not None: g += 1
        if x is None or x == y: continue
        r = {'b': b, 'unit': i, 'num': num, 'old': x, 'new': y, 'chains_old': A.extract_all_chains(t), 'chains_new': B.extract_all_chains(t), 'bound_old': o['bound_chains'], 'bound_new': (n or {}).get('bound_chains'), 'text': B.norm(t)[:420]}
        if y is None: l += 1; lost.append(r); continue
        up += y > x; dn += y < x
        if abs(y - x) > .15: mv += 1; moved.append(r)
    O, N = [x[3] for x in X if fused(x[3]) is not None], [x[4] for x in X if fused(x[4]) is not None]
    sh = lambda us: f'{100 * sum(map(ends, us)) / len(us):.1f}%'
    print(f"{b} | {len(O)} {len(N)} (+{g}, -{l}) | {q([u['fused'] for u in O], .5)} {q([u['fused'] for u in N], .5)} | {up}, {dn}, {mv} | {sh(O)} {sh(N)} | {neg(O)} {neg(N)}")
W('low.jsonl', low); W('lost.jsonl', lost); W('moved.jsonl', moved); print('lost', len(lost), 'moved', len(moved))
strip = lambda d: {b: d['units'][b] for b in d['units']}
print('Item-6 scores the same', strip(J(C + 'item6_books_fused_v11.json')) == strip(J('item6_books_fused_v12.json')))

unit = lambda U, b, i: (b, U[b][i]) if b in U else (b, i)
bs = {r['book'] for r in L('a2_labels_v12.jsonl')}; print('books', sorted(bs))
a, z = ({unit(U, r['book'], r['pos']): r for r in L(p)} for U, p in ((UO, C + 'a2_labels_v11.jsonl'), (UN, 'a2_labels_v12.jsonl')))
ca, cz = (Counter(r['label'] for r in x.values()) for x in (a, z)); print('A2 rows', len(a), len(z), {k: (ca[k], cz[k]) for k in sorted(ca | cz)})
lab = lambda x, k: x[k]['label'] if k in x else '-'; fl = [k for k in sorted(a.keys() | z.keys()) if lab(a, k) != lab(z, k)]
print('A2 moves', Counter((lab(a, k), lab(z, k)) for k in fl).most_common())
W('flips.jsonl', [{'b': b, 'pos': i, 'old': lab(a, (b, i)), 'new': lab(z, (b, i)), 'num': TX.get((b, i), ('', ''))[0], 'text': B.norm(TX.get((b, i), ('', ''))[1])[:420],
                   'chains_old': A.extract_all_chains(TX[b, i][1]) if (b, i) in TX else None, 'chains_new': B.extract_all_chains(TX[b, i][1]) if (b, i) in TX else None} for b, i in fl])

G = L('report_layer_intervals_v14.jsonl'); bad = [r for r in G if any(r[k] is None or r[k] != r[k] for k in ('S_05', 'S_50', 'S_95'))]; ok = [r for r in G if r not in bad]
print('D rows', len(L(C + 'tahdhib_core_columns_v13.jsonl')), len(L('tahdhib_core_columns_v14.jsonl')), json.dumps(J('itemD_stats_v14.json'))[:700])
w = [r['S_95'] - r['S_05'] for r in ok]; print('G rows', len(G), 'NaN', len(bad), 'inverted', sum(not r['S_05'] <= r['S_50'] <= r['S_95'] for r in ok), 'zero width', sum(x == 0 for x in w), 'width median, p90', q(w, .5), q(w, .9))
cl = lambda p, U: {c['cluster']: frozenset(unit(U, x['book'], x['pos']) for x in c['members']) for c in J(p)['clusters']}
co, cn = cl(C + 'eleven_books_clusters_stem18.json', UO), cl('eleven_books_clusters_stem19.json', UN); print('clusters', len(co), len(cn), 'same', len(set(co.values()) & set(cn.values())), 'largest', sorted(map(len, co.values()))[-4:], sorted(map(len, cn.values()))[-4:])
pairs = lambda S: {(x, y) for c in S.values() for x in c for y in c if x < y}
po, pn = pairs(co), pairs(cn); bm = lambda P: {p for p in P if {p[0][0], p[1][0]} == {'bukhari', 'muslim'}}
print('pairs', len(po), len(pn), 'gained', len(pn - po), 'lost', len(po - pn), '| Bukhari with Muslim', len(bm(po)), len(bm(pn)), 'gained', len(bm(pn - po)), 'lost', sorted(bm(po - pn)))
N = {}
for t, p, k in (('old', C + 'eleven_books_clusters_fused_stem18.json', co), ('new', 'eleven_books_clusters_fused_stem19.json', cn)):
    f = [c for c in J(p)['clusters'] if c['fused'] is not None]; d = [c['fused'] - c['best_single'] for c in f if c['best_single']]
    N[t] = {k[c['cluster']]: round(c['fused'] - c['best_single'], 4) for c in f if c['best_single'] and c['fused'] < c['best_single'] - 1e-9}; print(t, 'fused clusters', len(f), 'mean gain', round(sum(d) / len(d), 3), 'below the best single', len(N[t]))
for k, v in N['new'].items():
    if k not in N['old']: print('  new negative cluster', v, sorted(k)[:6])
