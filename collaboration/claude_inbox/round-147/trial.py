"""Trial: the page rule of decision 132, unchanged, on the Muwatta, Darimi and Ibn Khuzayma. python trial.py BOOK"""
import sys,json,re
from collections import Counter,defaultdict
E='C:/Hadith-Authenticity/'; sys.path.insert(0,E+'engine'); sys.dont_write_bytecode=True
import importlib, page_order_hibban as P
b=sys.argv[1]; mod=importlib.import_module('parse_'+b)
raw=open(f'{E}data/texts/{b}_raw.txt',encoding='utf-8').read()
new,st=P.order(raw); print('==',b,{k:(v if isinstance(v,int) else len(v)) for k,v in st.items()})
A=mod.parse(raw); B=mod.parse(new)
prod=[json.loads(l) for l in open(f'{E}data/units/item6_units_{b}_prod.jsonl',encoding='utf-8')]
print('old text gives the stored units:',[ (u['num'],u['body'],u['chains'],u['section']) for u in A]==[(u['num'],u['body'],u['chains'],u['section']) for u in prod],'| units',len(A),'->',len(B),'| chains',sum(len(u['chains']) for u in A),'->',sum(len(u['chains']) for u in B))
key=lambda u:re.sub(r'\W+',' ',P.HARAKAT.sub('',u['body']))[:90]
da,db=defaultdict(list),defaultdict(list)
for u in A: da[key(u)].append(u)
for u in B: db[key(u)].append(u)
pairs=[(da[k][i],db[k][i]) for k in da for i in range(min(len(da[k]),len(db.get(k,[]))))]
c=Counter(); ex=defaultdict(list)
for x,y in pairs:
    for n,t in (('section',x['section']!=y['section']),('chains',x['chains']!=y['chains']),('body',x['body']!=y['body'])):
        if t: c[n]+=1; ex[n].append((x,y))
    if x['body']!=y['body']: c['longer' if len(y['body'])>len(x['body']) else 'shorter']+=1
print('matched',len(pairs),'only old',len(A)-len(pairs),'only new',len(B)-len(pairs),dict(c))
end=lambda U:sum(not P.ENDS.search(P.HARAKAT.sub('',u['body']).strip()) for u in U); print('bodies that stop in mid-sentence',end(A),'->',end(B))
num=lambda U:[int(m[0]) for u in U for m in [re.match(r'\d+',str(u['num'] or '').translate(str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789')))] if m]
for n,U in (('old',A),('new',B)): q=num(U); print(n,'number does not follow the one before',sum(z!=y+1 for y,z in zip(q,q[1:])))
for x,y in ex['section'][:3]: print(' SEC',x['num'],'|',str(x['section'])[:90],'=>',str(y['section'])[:90])
for x,y in ex['chains'][:3]: print(' CH',x['num'],x['chains'],'=>',y['chains'])
for x,y in ex['body'][:3]: print(' BODY',x['num'],len(x['body']),len(y['body']),'| old end:',x['body'][-70:].replace('\n',' '),'| new end:',y['body'][-70:].replace('\n',' '))

