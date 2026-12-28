import sys,time,re,ast
from collections import Counter
sys.path.insert(0,r'C:\Hadith-Authenticity\engine'); import muslim_attach as A
# e18's load_units alone, without loading the narrator table
src=open('fusion_v49e18.py',encoding='utf-8').read(); tree=ast.parse(src); ns={}
keep=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom)) or (isinstance(n,ast.FunctionDef) and n.name in('devoc','norm','load_units')) or (isinstance(n,ast.Assign) and getattr(n.targets[0],'id','')=='BOOKS')]
exec(compile(ast.Module(keep,[]),'e18','exec'),ns); old=ns['load_units']('muslim')
t=time.time(); raw=open('muslim.txt',encoding='utf-8',newline='').read(); units,routes,st=A.units_and_routes(raw); print('sec',round(time.time()-t,1),dict(st),'sum',sum(st.values()))
print('units',len(old),len(units),'nums equal',[a[0] for a in old]==[a[0] for a in units])
sp=lambda x:re.sub(r'\s+',' ',x).strip(); bad=[(i,sp(o[1])[:80],sp(n[1])[:80]) for i,(o,n) in enumerate(zip(old,units)) if not sp(o[1]).startswith(sp(n[1]))]; print('own text not the start of the old text',len(bad),bad[:4])
recs=A.read_records(raw); us=[u for r in recs for u in r.units]; print('unit serials missing',[(u[0],u[1],u[3][:40]) for u in us if not u[2]][:8],'distinct',len({s for u in us for s in u[2]}))
at=A.attach(recs); f=lambda r:'N-m' if r.repeat else 'S' if r.serials and not r.num else 'N(S)' if r.serials else 'none'
for k,n in sorted(Counter((f(r),w) for r,_,w in at).items()): print(k,n)
for r,k,w in at:
    if w in('far',) : print('FAR',r.vol,r.page,r.num,r.serials,r.text[:60].replace('\n',' '))
ds=[(abs(r.page-next(q.page for q in recs if any(u[0]==k for u in q.units))),r.serials) for r,k,w in at if k is not None and w=='other']; print('page distance of other',sorted(Counter(d for d,_ in ds).items()))
lf=raw.replace('\r\n','\n'); assert A.units_and_routes(lf)[0]==units and A.units_and_routes(lf.replace('\n','\r\n'))[2]==st; print('CR/LF equal')
