import json,sys
P=r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'; bk=sys.argv[1]
def load(f):
    g={'__name__':'x'}; exec(compile(open(f,encoding='utf-8').read(),f,'exec'),g); return g
O=load('fusion_v49e17c.py'); E=load('fusion_v49e17.py'); out=[]; n=t=0
new=set()
for i,(a,b) in enumerate(zip(O['full_toks'],E['full_toks'])): new|=b-a
new-=E['STOP']|{'عبد','الله'}
for u in O['load_units'](bk):
    for c in O['extract_all_chains'](u['body'] if isinstance(u,dict) else u[-1]):
        t+=1
        if not any(E['_acc_fold'](x) in new for m in c for x in E['norm'](m).split()): continue
        n+=1; a=O['bind_chain'](c); b=E['bind_chain'](c)
        out+=[[bk,list(c),i,x,y] for i,(x,y) in enumerate(zip(a,b)) if x!=y]
json.dump([t,n,out],open(P+rf'\e17a_{bk}.json','w',encoding='utf-8'),ensure_ascii=False)
