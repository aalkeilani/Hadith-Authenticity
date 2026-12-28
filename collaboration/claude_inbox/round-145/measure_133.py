import json,sys,random,re
import numpy as np
from collections import Counter
sys.path.insert(0,r'C:\Hadith-Authenticity\engine'); sys.argv=['x']
import fusion_v49e19 as F, fusion_v49e18 as E
N=F.load_units('muslim'); R=dict(F.ROUTES); O=E.load_units('muslim')
def idx(units,out,own):  # unit index of every output row
    m={}; j=0
    for k,(num,b) in enumerate(units):
        if own(k,b): m[k]=out[j]; assert out[j]['num']==num; j+=1
    assert j==len(out),(j,len(out)); return m
v=idx(O,json.load(open('six_books_fused_v68.json',encoding='utf-8'))['units']['muslim'],lambda k,b:bool(E.extract_all_chains(b)))
A=idx(N,json.load(open('mus_A.json',encoding='utf-8'))['o'],lambda k,b:bool(F.extract_all_chains(b)))
co=json.load(open('mus_C.json',encoding='utf-8'))['o']; own={k:len(F.extract_all_chains(b)) for k,(n,b) in enumerate(N)}
C={}; j=0
for k,(num,b) in enumerate(N):
    if j<len(co) and co[j]['num']==num and co[j]['n_own']==own[k] and (own[k] or k in R): C[k]=co[j]; j+=1
print('C aligned',j,len(co))
sc=lambda M:{k:u['fused'] for k,u in M.items() if u['fused'] is not None}
S={n:sc(M) for n,M in (('v68',v),('A',A),('C',C))}
for n,M in (('v68',v),('A',A),('C',C)):
    x=list(S[n].values()); fb=[(u['best_single']-u['fused'],k) for k,u in M.items() if u.get('best_single') and u['fused']<u['best_single']-1e-9]
    print(n,'chained',len(M),'scored',len(x),'p10/50/90',np.round(np.percentile(x,[10,50,90]),4),'multi',sum(u['n_chains']>1 and u['fused'] is not None for u in M.values()),'fused<single',len(fb),max(fb,default=0))
for a in('v68','A'):
    p,q=S[a],S['C']; d={k:q[k]-p[k] for k in p if k in q}; w=np.array(list(d.values())); print('C vs',a,'gained',len(q.keys()-p),'lost',len(p.keys()-q),'up',(w>1e-9).sum(),'down',(w<-1e-9).sum(),'>.1/.3/.5',[(abs(w)>t).sum() for t in(.1,.3,.5)],'median change of changed',np.median(w[abs(w)>1e-9]))
how=Counter(x['how'] for u in co for x in u['attached']); print(how)
src=0
for k,u in C.items():
    b=u['bound_chains']; t=[c[-1] for c in b]; no=u['n_own']
    src+=sum(1 for c in b[no:] if c[-1] is not None and not F.rows[c[-1]].get('is_sahabi') and c[-1] not in {x for y in b[:no] for x in y})
print('attached chains whose end is neither a Companion nor in the unit',src)
one=lambda t:re.sub(r'\s+',' ',t)
def show(k,x,y): print(f"u{k} N{N[k][0]} {x:.3f} -> {y:.3f} old {v[k]['n_chains'] if k in v else 0} own {own[k]} now {C[k]['n_chains']} | {one(N[k][1])[:100]}")
D=sorted((S['C'][k]-S['v68'][k],k) for k in S['C'] if k in S['v68'])
print('TOP FALLS'); [show(k,S['v68'][k],S['C'][k]) for _,k in D[:15]]
print('TOP RISES'); [show(k,S['v68'][k],S['C'][k]) for _,k in D[-15:]]
print('DOWN vs A'); [show(k,S['A'][k],S['C'][k]) for k in S['A'] if S['C'][k]<S['A'][k]-1e-9]
for _,k in D[-6:]: print('\n RISE',k); [print('   ',' < '.join(c),b) for c,b in zip([x['chain'] for x in C[k]['attached']],C[k]['bound_chains'][own[k]:])]
print('\nLOST'); print(sorted(S['v68'].keys()-S['C'].keys()))
random.seed(977); pool=[(k,x) for k,u in C.items() for x in u['attached']]
for h,n in(('ihala joined',24),('joined',8)):
    P=[p for p in pool if p[1]['how']==h]
    for k,x in random.sample(P,min(n,len(P))):
        r=next(r for r in R[k] if r.page==x['page'] and list(r.serials)==x['serials'] ) ; cand=[r for r in R[k] if r.page==x['page'] and x['chain'][0][:12] in F.norm(r.text)]; r=(cand or [r])[0]
        print(f"\n{h} u{k} N{N[k][0]} p{x['page']} {x['serials']}\n  UNIT {one(N[k][1])[:130]}\n  REC  {one(r.text)[:190]}\n  ->   {' < '.join(x['chain'])}")
