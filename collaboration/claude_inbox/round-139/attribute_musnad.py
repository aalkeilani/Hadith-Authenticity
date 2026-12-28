"""Musnad changes by cause, text or clamp (decision 131). Run in the staged build, after count_units.py."""
import json, sys
from collections import Counter
sys.argv=['x']; S=r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
import musnad_fusion13 as M; F=M.fus
rd=lambda p:[json.loads(x) for x in open(p,encoding='utf-8')]
o,n=rd(S+r'\e18b\musnad_units.jsonl'),rd('musnad_units.jsonl'); c=Counter(); ex=[]
E=lambda u:F.extract_all_chains(M.normalize_unit(u['body'][:3000])[0])
for k,i,j,num,a,b,fa,fb in json.load(open('changed_units.json',encoding='utf-8')):
    if k!='ahmad': continue
    t='text' if E(o[i])!=E(n[j]) else 'clamp'
    c[t]+=1; c[t+(' won' if fa is None and fb is not None else ' lost' if fa is not None and fb is None else ' other')]+=1
print(dict(c))
nn=lambda r:r is not None
print('sections resolved: old',sum(nn(M.resolve_section(x)) for x in {u['section'] for u in o}),'new',sum(nn(M.resolve_section(x)) for x in {u['section'] for u in n}))
C={}; g=lambda x:C.setdefault(x,M.resolve_section(x)); print('hadiths under a resolved section: old',sum(nn(g(u['section'])) for u in o),'new',sum(nn(g(u['section'])) for u in n)); C.clear()
