import json,sys,time
sys.path.insert(0,r'C:\Hadith-Authenticity\engine'); mode=sys.argv[1]; sys.argv=['x']
import fusion_v49e19 as F
if mode=='A':
    f=F.load_units
    def g(b): u=f(b); F.ROUTES.clear(); return u
    F.load_units=g
s,o=F.run_book('muslim'); s['stats']=dict(F.E19_STATS); json.dump({'s':s,'o':o},open(f'mus_{mode}.json','w',encoding='utf-8'),ensure_ascii=False); print(mode,json.dumps(s,ensure_ascii=False,indent=1))
