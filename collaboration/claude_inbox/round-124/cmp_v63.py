"""Compare Six Books row R (e12, v62), R + B (e12 + variant B) and e13 (v63) unit by unit.
Units are aligned by text-order replay (load_units + extract_all_chains), never by printed num.
Run in fuseR14 (rescore stack staged). Writes cmp_v63.json."""
import json, importlib.util, statistics as st
from collections import Counter

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
E12 = load('e12', r'C:\Hadith-Authenticity\engine\fusion_v49e12.py')
E13 = load('e13', r'C:\Hadith-Authenticity\engine\fusion_v49e13.py')
R = json.load(open(S + r'\fuseR13\six_books_fused_v62.json', encoding='utf-8'))['units']
RB = json.load(open(S + r'\fuseR13B\six_books_fused_v62.json', encoding='utf-8'))['units']
BOOKS = ['bukhari', 'muslim', 'abudawud', 'tirmidhi', 'nasai', 'ibnmajah']
V = {b: json.load(open(f'v63_{b}.json', encoding='utf-8')) for b in BOOKS}

def seqs(M, book):
    units = M.load_units(book)
    return [(i, num) for i, (num, body) in enumerate(units) if M.extract_all_chains(body)], len(units)

def keyed(recs, sq):
    assert len(recs) == len(sq), (len(recs), len(sq))
    out = {}
    for r, (i, num) in zip(recs, sq):
        assert str(r['num']) == str(num), (r['num'], num)
        out[i] = r
    return out

rep = {}
tot = Counter()
for b in BOOKS:
    s12, n12 = seqs(E12, b)
    s13, n13 = seqs(E13, b)
    assert n12 == n13, (b, n12, n13)
    r = keyed(R[b], s12); rb = keyed(RB[b], s12); v = keyed(V[b]['units'], s13)
    sc = lambda d: {i: x['fused'] for i, x in d.items() if x.get('fused') is not None}
    R_, RB_, V_ = sc(r), sc(rb), sc(v)
    lost = set(R_) - set(V_); gained = set(V_) - set(R_); both = set(R_) & set(V_)
    chain_new = set(v) - set(r)          # units with no chain in e12 that have one in e13
    chain_lost = set(r) - set(v)
    dB = [V_[i] - RB_[i] for i in both if i in RB_]
    same_chains = [i for i in both if i in RB_ and v[i]['bound_chains'] == rb[i]['bound_chains']]
    d_same = [V_[i] - RB_[i] for i in same_chains]
    rep[b] = {'units': n13, 'chained_R': len(r), 'chained_e13': len(v), 'chain_new': len(chain_new),
              'chain_lost': len(chain_lost), 'scored_R': len(R_), 'scored_e13': len(V_),
              'lost_vs_R': len(lost), 'gained_vs_R': len(gained),
              'p50_R': round(st.median(R_.values()), 3), 'p50_RB': round(st.median(RB_.values()), 3),
              'p50_e13': round(st.median(V_.values()), 3),
              'both_vs_RB_median_delta': round(st.median(dB), 4) if dB else None,
              'same_bound_chains_vs_RB': len(same_chains),
              'same_chains_max_abs_delta': max((abs(x) for x in d_same), default=0.0),
              'changed_chains_vs_RB': len(both) - len(same_chains),
              'd12': V[b]['d12'], 'e13': V[b]['e13']}
    print(b, json.dumps(rep[b], ensure_ascii=False))
    for k in ('scored_R', 'scored_e13', 'lost_vs_R', 'gained_vs_R', 'chain_new', 'chain_lost'):
        tot[k] += rep[b][k]
print('total', dict(tot))
json.dump({'books': rep, 'total': dict(tot)}, open('cmp_v63.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
