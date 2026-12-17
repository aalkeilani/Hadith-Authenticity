"""Terminal classes of the chains that fuse_unit actually uses, per fused run. fuse_unit gives a
source node (no teacher in the unit DAG) an incoming weight of 1.0: neither its own reliability
nor a link above it enters the score. That is right for a Companion terminal and generous for any
other. For each scored unit this classifies the bound terminal of every chain with >= 2 nodes:
  comp  = is_sahabi (ksc flags, uid-aligned for every run)
  early = not flagged, median death <= 110 AH (the e-series Companion-era proxy, cf. musnad clamp)
  late  = median death > 110 AH
  nodate= no death candidates
A unit is 'all-comp' if every used terminal is comp or early. Also reports fused p50 per unit
class and the <= 2-node counts. Usage: termclass.py label=dir ..."""
import sys, os, glob, json, statistics as st
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
T = [json.loads(l) for l in open(os.path.join(S, 'fuseC3', 'tahdhib_merged_v49ks.jsonl'), encoding='utf-8')]
def cls(u):
    r = T[u]
    if r.get('is_sahabi'): return 'comp'
    d = r.get('med_death')
    if d is None: return 'nodate'
    return 'early' if d <= 110 else 'late'
print('run'.ljust(8), 'scored', 'all-comp(p50)'.rjust(16), 'any-late(p50)'.rjust(16), 'nodate-only'.rjust(12),
      'term: comp early late nodate')
for arg in sys.argv[1:]:
    lab, d = arg.split('=', 1)
    f = sorted(glob.glob(os.path.join(d, 'six_books_fused_v6*.json')), key=os.path.getmtime)[-1]
    o = json.load(open(f, encoding='utf-8'))['units']
    cnt = {'comp': 0, 'early': 0, 'late': 0, 'nodate': 0}
    allc, anyl, nod = [], [], 0
    n = 0
    for b, us in o.items():
        for u in us:
            if u.get('fused') is None: continue
            n += 1
            ts = []
            for c in u.get('bound_chains') or []:
                bb = [x for x in c if x is not None]
                if len(bb) >= 2 and c[-1] is not None:
                    ts.append(cls(c[-1]))
            for t in ts: cnt[t] += 1
            if ts and all(t in ('comp', 'early') for t in ts): allc.append(u['fused'])
            elif 'late' in ts: anyl.append(u['fused'])
            elif ts: nod += 1
    p = lambda v: f'{len(v)}({st.median(v):.3f})' if v else '0'
    print(lab.ljust(8), str(n).rjust(6), p(allc).rjust(16), p(anyl).rjust(16), str(nod).rjust(12),
          ' ', cnt['comp'], cnt['early'], cnt['late'], cnt['nodate'])
