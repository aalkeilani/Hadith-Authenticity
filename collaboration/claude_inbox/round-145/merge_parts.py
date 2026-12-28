import json,re,sys
from collections import Counter
P=[json.load(open(f'part{i}.json',encoding='utf-8')) for i in range(3)];o=sorted((u for p in P for u in p['o']),key=lambda u:u['k']); print(sum((Counter(p['stats']) for p in P),Counter()))
old=json.load(open('mus_C2.json',encoding='utf-8'))['o']; ks=[u.pop('k') for u in o]; json.dump({'o':o},open('mus_C.json','w',encoding='utf-8'),ensure_ascii=False)
print('own chains equal',all(a['bound_chains'][:a['n_own']]==b['bound_chains'][:b['n_own']] for a,b in zip(old,o)),len(old),len(o))
f=lambda u:{tuple(x['chain']) for x in u['attached']}
D=[(k,f(a)-f(b),f(b)-f(a),a['fused'],b['fused']) for k,a,b in zip(ks,old,o) if f(a)!=f(b)]; print('units changed',len(D))
for k,g,n,x,y in D[:22]: print(k,x,y); [print('   -',' < '.join(c)) for c in g]; [print('   +',' < '.join(c)) for c in n]
