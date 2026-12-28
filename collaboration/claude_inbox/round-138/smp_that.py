"""smp_that: random new bindings between two binders whose text extraction may differ (decision 130).
Usage in the staged folder: python smp_that.py OLD_BINDER NEW_BINDER six|rest SEED N
Every unit is extracted with both binders and bound when its chains or cleaned names differ."""
import importlib.util,json,random,re,sys
from collections import Counter
OLD,NEW,PART,SEED,N=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]); sys.argv=['x']
def load(p,n):
    sp=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
A,B=load(OLD,'a'),load(NEW,'b'); src=[]; same=lambda x:x
def add(bk,num,ca,cb):
    f,g=getattr(A,'_that_name',same),getattr(B,'_that_name',same)
    if [[f(m) for m in c] for c in ca]!=[[g(m) for m in c] for c in cb]: src.append((bk,num,ca,cb))
if PART=='six':
    for bk in B.BOOKS:
        for num,body in B.load_units(bk): add(bk,num,A.extract_all_chains(body),B.extract_all_chains(body))
else:
    mus=load('musnad_fusion13.py','mus')
    for u in map(json.loads,open('musnad_units.jsonl',encoding='utf-8')):
        t=mus.normalize_unit(u['body'][:3000])[0]; add('ahmad',u['num'],A.extract_all_chains(t),B.extract_all_chains(t))
    for bk in ('muwatta','darimi','ibn_khuzayma','ibn_hibban'):
        for u in map(json.loads,open(f'item6_units_{bk}_prod.jsonl',encoding='utf-8')): add(bk,u.get('num'),u.get('chains') or [],u.get('chains') or [])
nm=lambda u:'∅' if u is None else f"{u} {re.sub('^[^:]*: *','',B.rows[u].get('header') or '')[:44]}"
D=[]; st=Counter()
for bk,num,ca,cb in src:
    x,y=[A.bind_chain(c) for c in ca],[B.bind_chain(c) for c in cb]
    st['fewer chains']+=len(cb)<len(ca); st['more chains']+=len(cb)>len(ca)
    if x==y: continue
    st['units']+=1; st[bk]+=1; allold={v for q in x for v in q}
    for c,b in zip(cb,y):
        k=max(range(len(ca)),key=lambda q:(ca[q]==c,len(set(ca[q])&set(c)))) if ca else None
        for i,u in enumerate(b):
            if u not in (set(x[k]) if k is not None else set()): D.append((bk,num,c,i,[nm(v) for v in (x[k] if k is not None else [])],nm(u),u in allold))
print(PART,dict(st),'| new bindings',len(D),'| of these on another chain of the unit before',sum(d[6] for d in D))
for bk,num,c,i,o,h,_ in random.Random(SEED).sample(D,min(N,len(D))):
    print(bk,num,'|',' > '.join(f'**{m}**' if j==i else m for j,m in enumerate(c[:9])),'| old:',' ; '.join(q[:26] for q in o),'| new:',h)
