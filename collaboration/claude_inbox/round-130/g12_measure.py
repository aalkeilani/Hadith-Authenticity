"""g12_measure: compare graph edge files on label-free measures.
- chain attestation: bound-chain hops (student -> teacher) of the v60 six books + Musnad v3 (as g10's
  worklist) and of the e16 H stack (six books v66, Musnad, item6); an edge is attested when a hop uses it.
- era plausibility of dated edges (-5 <= d_student - d_teacher <= 80).
- reciprocal-provenance count, edges added / removed vs the first file, and named edges.
Usage: python g12_measure.py base_edges.jsonl other_edges.jsonl ..."""
import json, sys, collections, os
rows = [json.loads(l) for l in open('tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
def hops_of(paths):
    hop = collections.Counter()
    def eat(chains):
        for ch in chains:
            bb = [x for x in ch if x is not None]
            for k in range(len(bb) - 1): hop[(bb[k], bb[k + 1])] += 1
    for p in paths:
        if not os.path.exists(p): print('missing', p); continue
        d = json.load(open(p, encoding='utf-8'))
        units = d.get('units', d)
        if isinstance(units, dict):
            for us in units.values():
                for u in us: eat(u.get('bound_chains') or [])
        else:
            for u in units: eat(u.get('bound_chains') or [])
    return hop
H = {'v60': hops_of(['six_books_fused_v60.json', 'musnad_ahmad_scored_v3.json'])}
e16 = [p for p in ('six_books_fused_v66.json', 'musnad_ahmad_scored_v9.json', 'item6_books_fused_v6.json') if os.path.exists(p)]
if e16: H['e16'] = hops_of(e16)
NAMED = [(5837, 3482, 'Nafi -> Ibn Umar'), (4727, 5837, 'al-Layth -> Nafi'), (9811, 8647, 'Ata -> Jabir'),
         (9362, 2282, 'Abu Muawiya -> al-Amash'), (2282, 9059, 'al-Amash -> Talha b. Nafi'),
         (6593, 9722, 'Abu Burda -> Abu Musa'), (4327, 9114, 'Abu al-Ahwas -> Ibn Masud'),
         (9225, 2573, 'Abu Ishaq -> 2573 (wrong)'), (9811, 840, 'Ata -> Jabir b. Umayr 840'),
         (4727, 5832, 'al-Layth -> Nafi al-Jumahi 5832'), (5832, 2573, '5832 -> 2573'),
         (9459, 9437, 'Malik -> al-Zuhri'), (2432, 2398, 'Shuba -> Qatada'), (8883, 9437, 'Ibn Uyayna -> al-Zuhri'),
         (2156, 9437, 'Sufyan b. Husayn -> al-Zuhri'), (5613, 9437, 'Mamar -> al-Zuhri'),
         (8728, 2667, 'Dawud b. Abi Hind -> al-Shabi'), (6566, 6783, 'Abu al-Aswad -> Abu Dharr')]
base = None
for f in sys.argv[1:]:
    E = {}
    for l in open(f, encoding='utf-8'):
        o = json.loads(l); E[(o['student'], o['teacher'])] = o.get('prov')
    ok = bad = 0
    for s, t in E:
        ds, dt = rows[s].get('med_death'), rows[t].get('med_death')
        if ds and dt:
            if -5 <= ds - dt <= 80: ok += 1
            else: bad += 1
    pv = collections.Counter(E.values())
    print('=' * 100); print(f, '| edges', len(E), '| reciprocal', pv['reciprocal'], '| kin', pv['kin_resolved'],
          '| era', f'{ok}/{ok + bad} = {ok / max(ok + bad, 1):.4f}')
    for k, hop in H.items():
        tot = sum(hop.values())
        att = sum(1 for e in E if hop[e] > 0)
        cov = sum(c for e, c in hop.items() if e in E)
        f5 = sum(1 for e, c in hop.items() if c >= 5 and e in E); n5 = sum(1 for c in hop.values() if c >= 5)
        print(f'   [{k}] chain-attested {att} ({att / len(E):.3f}) | hop-instance coverage {cov / tot:.4f} | hops>=5 covered {f5}/{n5}')
    if base is None:
        base = E
    else:
        add = set(E) - set(base); rem = set(base) - set(E)
        for k, hop in H.items():
            print(f'   [{k}] added {len(add)} (attested {sum(1 for e in add if hop[e] > 0)}) | removed {len(rem)} (attested {sum(1 for e in rem if hop[e] > 0)})')
        okA = sum(1 for s, t in add if rows[s].get('med_death') and rows[t].get('med_death') and -5 <= rows[s]['med_death'] - rows[t]['med_death'] <= 80)
        dA = sum(1 for s, t in add if rows[s].get('med_death') and rows[t].get('med_death'))
        print(f'   added edges era-plausible {okA}/{dA}')
    print('   named:', '; '.join(f'{lab}={E.get((s, t), "-")}' for s, t, lab in NAMED))
