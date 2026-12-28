import json
from collections import Counter
from difflib import SequenceMatcher
S=r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'+'\\'; T=Counter()
sc=lambda x:x.get('fused') is not None
ub=lambda L:sum(v is None for x in L for q in x.get('bound_chains') or [] for v in q)
mc=lambda L:sum(sc(x) and x.get('best_single') is not None and x['fused']>x['best_single']+1e-9 for x in L)
for f in ('six_books_fused_v67.json','musnad_ahmad_scored_v10.json','item6_books_fused_v7.json'):
    a,b=(json.load(open(S+x+f,encoding='utf-8'))['units'] for x in ('e16g6Y\\','e18b\\'))
    for k in b:
        X,Y=a[k],b[k]; nx,ny=[str(x['num']) for x in X],[str(x['num']) for x in Y]; g=l=ch=0; lost=[]
        pairs=list(zip(range(len(X)),range(len(Y)))) if nx==ny else [(m.a+i,m.b+i) for m in SequenceMatcher(None,nx,ny,False).get_matching_blocks() for i in range(m.size)]
        for i,j in pairs:
            p,q=sc(X[i]),sc(Y[j]); g+=q and not p; ch+=X[i].get('bound_chains')!=Y[j].get('bound_chains')
            if p and not q: l+=1; lost.append(X[i]['num'])
        used={j for _,j in pairs}; g+=sum(sc(y) for j,y in enumerate(Y) if j not in used); us={i for i,_ in pairs}; l+=sum(sc(x) for i,x in enumerate(X) if i not in us)
        r=(sum(map(sc,X)),sum(map(sc,Y)),g,l,ch); print(k,'scored %d %d +%d -%d changed %d'%r,'unbound',ub(X),ub(Y),'above best single',mc(X),mc(Y),lost if len(lost)<30 else len(lost)); T.update(a=r[0],b=r[1],g=g,l=l,ch=ch)
print(dict(T))
lab=lambda r:next(v for v in r.values() if isinstance(v,str) and (v.startswith('MARFU_') or v in('MAWQUF','MAQTU','UNRESOLVED')))
for x in ('e16g6Y\\','e18b\\'): L=[json.loads(q) for q in open(S+x+'a2_labels_v5.jsonl',encoding='utf-8')]; print(x,len(L),dict(Counter(map(lab,L))))
c=json.load(open(S+'e18b\\eleven_books_clusters_fused_stem12.json',encoding='utf-8')); print(type(c),list(c)[:6] if isinstance(c,dict) else c[0].keys())
