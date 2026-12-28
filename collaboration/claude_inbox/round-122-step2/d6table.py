"""D6 decomposition table over fusion run dirs. For each dir: per book scored units and fused p50
(from summaries), plus whole-run: units whose every bound terminal is a Companion (E2 is_sahabi,
read from fuseC3's ksc table, uid-aligned), units scored only on <= 2-node chains, and bound
occurrences of al-Zuhri (9437) and Salih b. Kaysan/Kathir rows (2499). Usage: d6table.py label=dir ..."""
import sys, os, json, glob, statistics as st
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
T = [json.loads(l) for l in open(os.path.join(S, 'fuseC3', 'tahdhib_merged_v49ks.jsonl'), encoding='utf-8')]
sah = lambda u: u is not None and u < len(T) and bool(T[u].get('is_sahabi'))
BOOKS = ('bukhari', 'muslim', 'abudawud', 'tirmidhi', 'nasai', 'ibnmajah')
rows = []
for arg in sys.argv[1:]:
    lab, d = arg.split('=', 1)
    f = sorted(glob.glob(os.path.join(d, 'six_books_fused_v6*.json')), key=os.path.getmtime)[-1]
    o = json.load(open(f, encoding='utf-8'))
    sm = {s['book']: s for s in o['summaries']}
    comp = short = zuh = s2499 = tot = 0
    shortf = []
    for b in BOOKS:
        for u in o['units'][b]:
            if u.get('fused') is None:
                continue
            tot += 1
            bc = [c for c in (u.get('bound_chains') or []) if c]
            ts = [c[-1] for c in bc]
            comp += bool(ts) and all(sah(t) for t in ts)
            if bc and max(len(c) for c in bc) <= 2:
                short += 1; shortf.append(u['fused'])
            for c in bc:
                zuh += c.count(9437); s2499 += c.count(2499)
    rows.append((lab, sm, tot, comp, short, zuh, s2499, os.path.basename(f)))
print('scored units / fused p50 per book')
print('run'.ljust(9), ' '.join(b[:8].rjust(13) for b in BOOKS), 'total'.rjust(7), 'Comp-term'.rjust(10), '<=2only'.rjust(8), '9437'.rjust(6), '2499'.rjust(6))
for lab, sm, tot, comp, short, zuh, s2499, fn in rows:
    cells = [f"{sm[b]['scored_units']:5d}/{sm[b]['fused_p50']:.3f}".rjust(13) for b in BOOKS]
    print(lab.ljust(9), ' '.join(cells), str(tot).rjust(7), f'{comp / tot:.3f}'.rjust(10), str(short).rjust(8), str(zuh).rjust(6), str(s2499).rjust(6))
