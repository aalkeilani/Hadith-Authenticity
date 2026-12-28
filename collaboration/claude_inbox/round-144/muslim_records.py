import re,random,importlib.util,sys
from collections import Counter
sp=importlib.util.spec_from_file_location('fus','fusion_v49e18.py');F=importlib.util.module_from_spec(sp);sys.argv=['x'];sp.loader.exec_module(F); fn=F.extract_all_chains
raw=open('muslim.txt',encoding='utf-8').read()
P=re.split(r'(?m)^(#{5,} .*? #{5,}|--- \[صفحة \w+\] ---)$',raw); D=str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')
recs=[];v=None
for a,b in zip(P[1::2],P[2::2]):
    if a[0]=='#': v=int(re.search(r'\d+',a)[0]) if re.search(r'\d+',a) else a; continue
    pg=re.search(r'\[صفحة (\w+)\]',a)[1]; t=F.devoc(re.sub(r'⦗[^⦘]{0,16}⦘',' ',re.sub(r'\(¬\d+\)',' ',b))).strip()
    if t: recs.append((v,pg,t))
UN=re.compile(r'(?m)^\s*([٠-٩\d]+)\s*-\s+(?=\(?[٠-٩\d]*\)?\s*و?(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا))')
SER=re.compile(r'(?m)^\s*(?:([٠-٩]+)\s*-?\s*(م)?[\s\-٠-٩]*)?\(([٠-٩]+)\)\s*-?')
FORM=Counter(); cur=None; rows=[]
for v,p,t in recs:
    m=SER.search(t); ser=int(m[3].translate(D)) if m else None
    k='unit' if UN.search(t) else 'serial only' if m and not m[1] else 'N-م' if m and m[2] else 'other with serial' if m else 'none'
    FORM[k]+=1
    if k=='unit': cur=(v,p,ser,t)
    elif cur: rows.append((k,cur,(v,p,ser,t)))
print('records',len(recs),FORM)
c=Counter(); ex={}
for k,u,r in rows:
    rel='same serial' if r[2] is not None and r[2]==u[2] else 'no serial' if r[2] is None else 'other serial'
    ch=bool(fn(r[3])); c[k,rel,'chain' if ch else 'no chain']+=1; ex.setdefault((k,rel),[]).append((u,r))
for x,n in sorted(c.items(),key=lambda z:-z[1]): print(n,x)
S=Counter(); [S.update([(m)]) for m in {}]
have={ (SER.search(t) and int(SER.search(t)[3].translate(D))) for v,p,t in recs if UN.search(t)}
o=[r for k,u,r in rows if r[2] is not None and r[2]!=u[2]]; print('other-serial records whose serial has a unit elsewhere',sum(r[2] in have for r in o),'of',len(o))
random.seed(5)
for k in ex:
    for u,r in random.sample(ex[k],min(4,len(ex[k]))): print(k,'| unit',u[:3],u[3][:40].replace('\n',' / '),'| rec',r[:3],r[3][:110].replace('\n',' / '))
