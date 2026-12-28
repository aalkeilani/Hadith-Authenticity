"""Probe: Muslim's records without a number of their own. How many are glued to the unit before, and does that change its chains?"""
import importlib.util,json,re,sys,random
from collections import Counter
sp=importlib.util.spec_from_file_location('fus','fusion_v49e18.py');F=importlib.util.module_from_spec(sp);sys.argv=['x'];sp.loader.exec_module(F)
raw=open('muslim.txt',encoding='utf-8').read(); mark='\u0001'
P=re.split(r'(?m)^(#{5,} .*? #{5,}|--- \[صفحة \w+\] ---)$',raw)
src=re.sub(r'--- \[صفحة \d+\] ---','\n'+mark+'\n',raw); open('m2.txt','w',encoding='utf-8').write(src)
F.BOOKS['muslim']=('muslim.txt','numbered'); U=F.load_units('muslim'); F.BOOKS['muslim']=('m2.txt','numbered'); M=F.load_units('muslim'); F.BOOKS['muslim']=('muslim.txt','numbered')
print('units',len(U),len(M)); recs=Counter(len([p for p in b.split(mark) if p.strip()]) for _,b in M); print('records per unit',sorted(recs.items())[:12])
form=lambda t:('N - (S)' if re.match(r'\s*[٠-٩]+\s*-\s*\(',t) else '(S) -' if re.match(r'\s*\([٠-٩]+\)\s*-',t) else 'N - م' if re.match(r'\s*[٠-٩]+\s*-?\s*م',t) else 'bab' if re.match(r'\s*(?:\([٠-٩]+\)\s*)?باب|\s*[٠-٩]+\s*-?\s*كتاب',t) else 'other')
tail=[p for _,b in M for p in b.split(mark)[1:] if p.strip()]; print('glued records',len(tail),Counter(map(form,tail)))
fn=next((getattr(F,n) for n in ('extract_all_chains',) if hasattr(F,n)),None); print('extractor',fn)
dif=[];no=0;rn=0
for (n,b),(_,m) in zip(U,M):
    own=m.split(mark)[0]
    a,c=fn(b),fn(own)
    if a!=c: dif.append((n,a,c))
for t in tail:
    x=re.sub(r'^\s*(?:\([٠-٩]+\)\s*-|[٠-٩]+\s*-?\s*م?\s*-?\s*[٠-٩]*\s*-?\s*(?:\([٠-٩]+\))?)\s*','',t); rn+=bool(fn(x))
print('units whose chains change when cut to their own record',len(dif),'| glued records with a chain of their own',rn,'of',len(tail)); print('chains count old/new',sum(len(a) for _,a,_ in dif),sum(len(c) for *_,c in dif))
random.seed(133)
for n,a,c in random.sample(dif,min(8,len(dif))): print(n,'\n   glued',a,'\n   own  ',c)
for t in random.sample(tail,12): print('REC',form(t),t.strip()[:170].replace('\n',' / '))
