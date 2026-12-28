import json,random
from collections import Counter
import itertools
O='../b133b/'; J=lambda p:[json.loads(l) for l in open(p,encoding='utf-8')]
a,b=J(O+'a2_labels_v8.jsonl'),J('a2_labels_v8.jsonl'); T={'muwatta','darimi','ibn_khuzayma'}
print('A2 rows',len(a),len(b),'other books equal',all(x==y for x,y in zip(a,b) if x['book'] not in T))
for x,y in zip(a,b):
    if x['label']!=y['label']: print('  label',x['book'],x['seq'],x['num'],x['label'],'->',y['label'])
def load(d):
    c=json.load(open(d+'eleven_books_clusters_stem15.json',encoding='utf-8'))['clusters']; f=json.load(open(d+'eleven_books_clusters_fused_stem15.json',encoding='utf-8')); return c,f
(c1,f1),(c2,f2)=load(O),load('')
print(type(c1[0]),str(c1[0])[:200]); print(type(f1),str(f1)[:300])
def mem(c): return [tuple(sorted((m['book'],m['pos']) if isinstance(m,dict) else tuple(m[:2]) for m in (x['members'] if isinstance(x,dict) else x))) for x in c]
m1,m2=mem(c1),mem(c2); P=lambda m:{p for x in m for p in itertools.combinations(x,2)}
p1,p2=P(m1),P(m2); print('clusters',len(m1),len(m2),'pairs gained',len(p2-p1),'lost',len(p1-p2),'pairs without the three books changed',sum(not({x[0] for x in p}&T) for p in p1^p2))
for b_ in sorted(T): print(' ',b_,'units in clusters',len({x for c in m1 for x in c if x[0]==b_}),'->',len({x for c in m2 for x in c if x[0]==b_}))
print('lost',sorted(p1-p2)[:12]); random.seed(1342); print('gained sample',random.sample(sorted(p2-p1),10))