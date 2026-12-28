import re,sys,json
sys.path.insert(0,r'C:\Hadith-Authenticity\engine'); import muslim_attach as A
raw=open('muslim.txt',encoding='utf-8').read(); R=A.read_records(raw); one=lambda t:re.sub(r'\s+',' ',t).strip()
K={u[0]:(r,u) for r in R for u in r.units}
for k in (189,1022,3197,4844,286):
    r,u=K[k]; print('\nUNIT',k,r.vol,r.page,'END',one(u[3])[-160:])
    for q in R:
        if q.vol==r.vol and q.page is not None and 0<=q.page-r.page<=1 and q.idx!=r.idx: print('   ',q.idx-r.idx,q.page,q.serials,[x[1] for x in q.units],one(q.text or q.units[0][3])[:90])
no=[r for r in R if not r.units and not r.serials]; H=re.compile(r'^\W*(?:\(?[٠-٩]+\)?\W*)?(?:باب|كتاب|بسم الله|مقدمه)')
rest=[r for r in no if not H.match(one(r.text))]; print('\nno serial',len(no),'not a heading',len(rest))
for r in rest: print(r.vol,r.page,'|',one(r.text)[:120])
f=[k for k,(r,u) in K.items() if re.search(r'(?:قال|يقول|قالت|فقال)\s*:?\s*["“]?$',one(u[3])) ]; print('units ending on «said»',len(f),f[:30])
G=[{(x['corpus'],x['book'],x['key']):x for x in map(json.loads,open(p,encoding='utf-8'))} for p in (r'C:/Hadith-Authenticity/data/canonical/report_layer_intervals_v9.jsonl','report_layer_intervals_v10.jsonl')]
print('G largest difference outside Muslim',max(abs(G[0][k][c]-G[1][k][c]) for k in G[0] if k[1]!='muslim' for c in ('mc_mean','S_05','S_50','S_95')), len(G[0]),len(G[1]))
