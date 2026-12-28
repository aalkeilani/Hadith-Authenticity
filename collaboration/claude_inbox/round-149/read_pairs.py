import sys; sys.argv=['x']
import json,random,itertools,importlib
J=lambda p:[json.loads(l) for l in open(p,encoding='utf-8')]
S={d:{(r['book'],r['pos']):r for r in J(d+'item7_cluster_units_v10.jsonl')} for d in ('../b133b/','')}
def prs(d): return {p for c in json.load(open(d+'eleven_books_clusters_stem15.json',encoding='utf-8'))['clusters'] for p in itertools.combinations(sorted((m['book'],m['pos']) for m in c['members']),2)}
p1,p2=prs('../b133b/'),prs(''); T={'muwatta','darimi','ibn_khuzayma'}
def show(p):
    x,y=p; r=[]
    for d in ('../b133b/',''):
        a,b=set(S[d][x]['sig']),set(S[d][y]['sig']); r.append(f'{len(a&b)}/{len(a|b)}={len(a&b)/max(1,len(a|b)):.2f}')
    a,b=S[''][x]['sig'],S[''][y]['sig']; print(x,y,r[0],'->',r[1],'|',' '.join(sorted(set(a)&set(b)))[:110],'|| only1:',' '.join(sorted(set(a)-set(b)))[:70],'|| only2:',' '.join(sorted(set(b)-set(a)))[:70])
print('LOST'); [show(p) for p in sorted(p1-p2)]
random.seed(1343); print('GAINED'); [show(p) for p in random.sample(sorted(p for p in p2-p1 if {q[0] for q in p}&T),16)]
o=sorted(p for p in p2-p1 if not {q[0] for q in p}&T); print('GAINED outside the three',len(o)); [show(p) for p in o[:6]]