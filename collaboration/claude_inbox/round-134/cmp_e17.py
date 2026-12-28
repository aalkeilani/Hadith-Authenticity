import json,sys,collections
P=r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'; bk=sys.argv[1]
def load(f):
    g={'__name__':'x'}; exec(compile(open(f,encoding='utf-8').read(),f,'exec'),g); return g
O=load('fusion_v49e16.py'); E=load('fusion_v49e17.py'); out=[]; n=0
for u in O['load_units'](bk):
    for c in O['extract_all_chains'](u['body'] if isinstance(u,dict) else u[-1]):
        w=[[E['_acc_fold'](x) for x in E['norm'](m).split()] for m in c]
        if not any(x and x[0].startswith('ال') and x[0][2:] in E['ISM_ROWS'] for x in w): continue
        n+=1; a=O['bind_chain'](c); b=E['bind_chain'](c)
        out+=[[bk,list(c),i,x,y] for i,(x,y) in enumerate(zip(a,b)) if x!=y]
json.dump([n,out],open(P+rf'\e17_{bk}.json','w',encoding='utf-8'),ensure_ascii=False)
