"""Units whose last man under e19 is in no chain of e20: a false end that is gone, or a chain that stops too early. Run in a directory with both binders and their inputs."""
import sys,json; sys.path.insert(0,'.'); sys.argv=['x']
import fusion_v49e19 as A, fusion_v49e20 as B
from class_counts_units import units
key=lambda m:B.norm(m).replace('ابي','ابو').replace('ابا','ابو').strip(' -:,)(').split(' - ')[0]
T=[]
for b in 'bukhari muslim abudawud tirmidhi nasai ibnmajah ahmad'.split():
    n=0
    for i,(k,t) in enumerate(units(b)):
        o=A.extract_all_chains(t)
        if not o: continue
        v=B.extract_all_chains(t)
        if not v: T.append((b,k,i,o,v,t)); continue
        e=key(o[0][-1]).split()[:2]
        if not any(' '.join(e) in key(m) or key(m) in key(o[0][-1]) for c in v for m in c): T.append((b,k,i,o,v,t)); n+=1
    print(b,n)
print(len(T))
for b,k,i,o,v,t in T: print(b,k,'|',' < '.join(o[0][-3:]),'>>',' || '.join(' < '.join(c[-3:]) for c in v),'|',B.norm(t)[:260].replace('\n',' '))