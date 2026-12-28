import json,sys,random,re
from collections import Counter,defaultdict
sys.argv=['x']; import fusion_v49e19 as F, fusion_v49e18 as E
C=r'C:/Hadith-Authenticity/data/canonical/'; J=lambda p:json.load(open(p,encoding='utf-8')); L=lambda p:[json.loads(l) for l in open(p,encoding='utf-8')]
one=lambda t:re.sub(r'\s+',' ',t)
new=J('six_books_fused_v69.json')['units']; oldm=J(C+'six_books_fused_v68.json')['units']['muslim']
oi=[k for k,(n,b) in enumerate(E.load_units('muslim')) if E.extract_all_chains(b)]; ni=[u['unit'] for u in new['muslim']]
assert len(oi)==len(oldm)
O=lambda b,p:(b,oi[p]) if b=='muslim' else (b,p)
N=lambda b,p:(b,ni[p]) if b=='muslim' else (b,p)
U=F.load_units('muslim'); T={b:[x[1] for x in F.fused_units(b,new[b])] for b in ('bukhari',)}
# A2
a={(r['corpus'],)+O(r['book'],r['pos']):r['label'] for r in L(C+'a2_labels_v7.jsonl')}; b={(r['corpus'],)+N(r['book'],r['pos']):(r['label'],r['evidence']) for r in L('a2_labels_v8.jsonl')}
print('A2 rows',len(a),len(b),'non-muslim diffs',sum(a.get(k)!=b.get(k,(0,))[0] for k in a.keys()|b.keys() if k[1]!='muslim'))
tr=Counter((a.get(k,'-'),b.get(k,('-',))[0]) for k in a.keys()|b.keys() if k[1]=='muslim'); print({x:n for x,n in tr.items() if x[0]!=x[1]}); print('new totals',Counter(v[0] for v in b.values()))
random.seed(7); sh=[k for k in a.keys()&b.keys() if k[1]=='muslim' and a[k]!=b[k][0]]
for k in random.sample(sh,14): print('  A2',k[2],a[k],'->',b[k][0],b[k][1]['terminal_surface'],'|',one(U[k[2]][1])[:170])
# items D and G
for f,g,key in (('tahdhib_core_columns_v9.jsonl','tahdhib_core_columns_v10.jsonl','D'),('report_layer_intervals_v9.jsonl','report_layer_intervals_v10.jsonl','G')):
    x,y=[[l for l in open(p,encoding='utf-8') if json.loads(l).get('book')!='muslim'] for p in (C+f,g)]; print(key,'non-muslim rows equal',x==y,len(x),'muslim rows',sum(1 for l in open(g,encoding='utf-8'))-len(y))
R=L('report_layer_intervals_v10.jsonl'); print('G inverted',sum(not r['S_05']<=r['S_50']<=r['S_95'] for r in R),'zero width',sum(r['S_05']==r['S_95'] for r in R))
# clusters
cl=lambda p,m:[(frozenset(m(x['book'],x['pos']) for x in c['members']),c['cluster']) for c in J(p)['clusters']]
co,cn=cl(C+'eleven_books_clusters_stem14.json',O),cl('eleven_books_clusters_stem15.json',N); so,sn={c for c,_ in co},{c for c,_ in cn}
bm=lambda c:{'bukhari','muslim'}<={b for b,_ in c}
print('clusters',len(co),len(cn),'same',len(so&sn),'without muslim old/new only',sum(all(b!='muslim' for b,_ in c) for c in so-sn),sum(all(b!='muslim' for b,_ in c) for c in sn-so)); print('muslim units in clusters',len({x for c in so for x in c if x[0]=='muslim'}),len({x for c in sn for x in c if x[0]=='muslim'}))
pairs=lambda S:{(x,y) for c in S for x in c if x[0]=='bukhari' for y in c if y[0]=='muslim'}
po,pn=pairs(so),pairs(sn); print('B&M clusters',sum(map(bm,so)),sum(map(bm,sn)),'pairs',len(po),len(pn),'gained',len(pn-po),'lost',len(po-pn))
comp={x[0]:None for x in ()}
own=lambda x:F.norm(T['bukhari'][x[1]] if x[0]=='bukhari' else U[x[1]][1])
for t,S,n in (('GAIN',pn-po,16),('LOST',po-pn,14)):
    for x,y in random.sample(sorted(S),min(n,len(S))): print(t,'\n   B',own(x)[:260],'\n   M',own(y)[:260])
fo,fn=J(C+'eleven_books_clusters_fused_stem14.json')['clusters'],J('eleven_books_clusters_fused_stem15.json')['clusters']
for t,f,q in (('old',fo,dict((i,c) for c,i in co)),('new',fn,dict((i,c) for c,i in cn))):
    neg=[(round(c['fused']-c['best_single'],4),sorted(q[c['cluster']])[:8]) for c in f if c['fused'] is not None and c['best_single'] and c['fused']<c['best_single']-1e-9]; print(t,'negative',neg)
print('size of largest clusters',sorted(map(len,so))[-6:],sorted(map(len,sn))[-6:])
