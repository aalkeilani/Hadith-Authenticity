"""Decision 121: eta scale and movers, canonical ent19 vs refits on v49ksc (free, sigma_beta=1, box)."""
import json, statistics as st
from scipy.stats import spearmanr
S = r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
def P(fn):
    return {o['entry'] + '|' + o['header'][:20]: o for o in json.load(open(fn, encoding='utf-8'))}
pc = P(r'C:\Hadith-Authenticity\data\canonical\fit_pass1_ent19_posteriors.json')
V = {v: P(S + rf'\fitcv\runs\ksc_{v}_-1\fit_pass1_ent19_posteriors.json') for v in ('free', 'fixed1.0', 'box')}
for ax in ('mem', 'hon'):
    print(f'[{ax}] canon mean {st.mean(o[ax+"_mean"] for o in pc.values() if ax+"_mean" in o):+.3f} sd {st.pstdev([o[ax+"_mean"] for o in pc.values() if ax+"_mean" in o]):.3f}')
    for v, p in V.items():
        ks = [k for k in p if ax + '_mean' in p[k] and ax + '_mean' in pc.get(k, {})]
        a = [pc[k][ax + '_mean'] for k in ks]; b = [p[k][ax + '_mean'] for k in ks]
        nb = [p[k][ax + '_mean'] for k in ks if p[k].get('n_obs', 0) >= 3]
        print(f'   {v:9} mean {st.mean(b):+.3f} sd {st.pstdev(b):.3f} (n>=3 sd {st.pstdev(nb):.3f}) | rank corr with canon {spearmanr(a, b).statistic:.3f} n {len(ks)}'
              f' | mean post sd {st.mean(p[k][ax + "_sd"] for k in ks):.3f} vs canon {st.mean(pc[k][ax + "_sd"] for k in ks):.3f}')
p = V['fixed1.0']
ks = [k for k in p if 'mem_mean' in p[k] and 'mem_mean' in pc.get(k, {}) and p[k].get('n_obs', 0) >= 5]
# standardize both to z so the scale change does not masquerade as movement
ma, sa = st.mean(pc[k]['mem_mean'] for k in ks), st.pstdev([pc[k]['mem_mean'] for k in ks])
mb, sb = st.mean(p[k]['mem_mean'] for k in ks), st.pstdev([p[k]['mem_mean'] for k in ks])
mv = sorted(ks, key=lambda k: ((p[k]['mem_mean'] - mb) / sb) - ((pc[k]['mem_mean'] - ma) / sa))
print('largest z-movers (n_obs >= 5): down')
for k in mv[:12]:
    print(f"  {(p[k]['mem_mean']-mb)/sb - (pc[k]['mem_mean']-ma)/sa:+.2f}  n {p[k]['n_obs']:3}  {k[:40]:40} | {p[k].get('grade_raw')}")
print('up')
for k in mv[-12:]:
    print(f"  {(p[k]['mem_mean']-mb)/sb - (pc[k]['mem_mean']-ma)/sa:+.2f}  n {p[k]['n_obs']:3}  {k[:40]:40} | {p[k].get('grade_raw')}")
