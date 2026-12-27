"""smp_that: random changed units between two binders whose text extraction may differ (decision 130, rule D).
Usage in the staged folder: python smp_that.py OLD_BINDER NEW_BINDER six|rest SEED N
Every unit whose text holds «هو» or «يعني» is extracted and bound with both binders; other units cannot change."""
import importlib.util,json,random,re,sys
from collections import Counter
OLD,NEW,PART,SEED,N=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]); sys.argv=['x']
def load(p,n):
    sp=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
A,B=load(OLD,'a'),load(NEW,'b'); W=re.compile('هو|يعني'); src=[]
if PART=='six':
    for bk in B.BOOKS:
        for num,body in B.load_units(bk):
            if W.search(body): src.append((bk,num,A.extract_all_chains(body),B.extract_all_chains(body)))
else:
    mus=load('musnad_fusion13.py','mus')
    for u in map(json.loads,open('musnad_units.jsonl',encoding='utf-8')):
        if W.search(u['body'][:3000]):
            t=mus.normalize_unit(u['body'][:3000])[0]; src.append(('ahmad',u['num'],A.extract_all_chains(t),B.extract_all_chains(t)))
    for bk in ('muwatta','darimi','ibn_khuzayma','ibn_hibban'):
        for u in map(json.loads,open(f'item6_units_{bk}_prod.jsonl',encoding='utf-8')):
            c=u.get('chains') or []
            if any(W.search(m) for q in c for m in q): src.append((bk,u.get('num'),c,c))
nm=lambda u:'∅' if u is None else f"{u} {re.sub('^[^:]*: *','',B.rows[u].get('header') or '')[:44]}"
D=[]; st=Counter()
for bk,num,ca,cb in src:
    x,y=[A.bind_chain(c) for c in ca],[B.bind_chain(c) for c in cb]
    if x==y: continue
    st['units']+=1; st[bk]+=1; st['extraction differs']+=ca!=cb
    for k,(c,b) in enumerate(zip(cb,y)):
        old=set(x[k]) if k<len(x) else set()
        for i,u in enumerate(b):
            if u not in old: D.append((bk,num,c,i,[nm(v) for v in (x[k] if k<len(x) else [])],nm(u)))
print(PART,dict(st),'| new bindings',len(D))
for bk,num,c,i,o,h in random.Random(SEED).sample(D,min(N,len(D))):
    print(bk,num,'|',' > '.join(f'**{m}**' if j==i else m for j,m in enumerate(c[:9])),'| old:',' ; '.join(q[:26] for q in o),'| new:',h)
