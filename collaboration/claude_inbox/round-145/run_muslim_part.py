import json,sys
sys.path.insert(0,r'C:\Hadith-Authenticity\engine'); i=int(sys.argv[1]); sys.argv=['x']
import fusion_v49e19 as F
f=F.load_units; U=f('muslim')
def g(b):
    u=f(b); [F.ROUTES.pop(k) for k in list(F.ROUTES) if k%3!=i]; return [(str(k),x[1]) if k%3==i else ('','') for k,x in enumerate(u)]
F.load_units=g; s,o=F.run_book('muslim')
for u in o: u['k']=int(u['num']); u['num']=U[u['k']][0]
json.dump({'stats':{k:n for k,n in F.E19_STATS.items() if not k.startswith('record ')},'o':o},open(f'part{i}.json','w',encoding='utf-8'),ensure_ascii=False); print('part',i,'ok',s['seconds'])
