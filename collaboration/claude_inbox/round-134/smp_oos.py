import json,random,re,glob
from collections import Counter
rows=[json.loads(l) for l in open('tahdhib_merged_v49ks.jsonl',encoding='utf-8')]
K={r['uid']:r['name'] for r in map(json.loads,open('header_names_v1.jsonl',encoding='utf-8'))}
nm=lambda u:'∅' if u is None else f"{u} {re.sub('[\u064b-\u0652]','',rows[u].get('header') or '')[:64]}"+(' ++'+K[u][:40] if u in K else '')
def L(f): return [json.loads(l) for l in open(f,encoding='utf-8')]
P=[]; miss=0
A=json.load(open('musnad_ahmad_scored_v9.json',encoding='utf-8'))['units']; B=json.load(open('musnad_ahmad_scored_v10.json',encoding='utf-8'))['units']
A,B=(list(x.values())[0] if isinstance(x,dict) else x for x in (A,B)); src={'ahmad':(A,B,L('musnad_units.jsonl'))}
A=json.load(open('item6_books_fused_v6.json',encoding='utf-8'))['units']; B=json.load(open('item6_books_fused_v7.json',encoding='utf-8'))['units']
for k in A: src[k]=(A[k],B[k],L(f'item6_units_{k}_prod.jsonl'))
print({k:(len(v[0]),len(v[2]),[x for x in v[0][0] if x not in('bound_chains',)][:9]) for k,v in src.items()})
for k,(a,b,u) in src.items():
    by={x.get('seq'):x for x in u}
    for i,(p,q) in enumerate(zip(a,b)):
        x,y=p.get('bound_chains') or [],q.get('bound_chains') or []
        if x==y: continue
        t=by.get(p.get('seq')) if p.get('seq') is not None else (u[i] if len(u)==len(a) else None)
        ch=(t or {}).get('chains') or []
        for j,(c,d) in enumerate(zip(x,y)):
            m=ch[j] if j<len(ch) and len(ch[j])==len(d)==len(c) else None
            if m is None: miss+=1; continue
            P+=[(k,m,z,g,h) for z,(g,h) in enumerate(zip(c,d)) if g!=h]
print('changed hops with text',len(P),'chains without aligned text',miss,'none->man',sum(x[3] is None for x in P),'man->none',sum(x[4] is None for x in P))
Q=[x for x in P if x[4] not in(4727,2863)]; print('sample from',len(Q),'(not al-Layth, not al-Humaydi)')
for k,m,z,g,h in random.Random(13401).sample(Q,30): print(k,'|',' > '.join('**'+n+'**' if i==z else n for i,n in enumerate(m[:8])),'|',nm(g)[:50],'=>',nm(h))
