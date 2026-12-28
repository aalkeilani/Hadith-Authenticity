import json,sys,re
from collections import Counter
import numpy as np
sys.argv=['x']; import fusion_v49e19 as F, fusion_v49e18 as E
C=r'C:/Hadith-Authenticity/data/canonical/'; J=lambda p:json.load(open(p,encoding='utf-8')); L=lambda p:[json.loads(l) for l in open(p,encoding='utf-8')]
new=J('six_books_fused_v69.json')['units']['muslim']; oi=[k for k,(n,b) in enumerate(E.load_units('muslim')) if E.extract_all_chains(b)]; ni={u['unit']:u for u in new}; pos=[u['unit'] for u in new]; U=F.load_units('muslim')
a={oi[r['pos']]:r for r in L(C+'a2_labels_v7.jsonl') if r['book']=='muslim' and r['corpus']=='six'}; b={pos[r['pos']]:r for r in L('a2_labels_v8.jsonl') if r['book']=='muslim' and r['corpus']=='six'}
D=[k for k in a if k in b and a[k]['label']!='UNRESOLVED' and b[k]['label']=='UNRESOLVED']
for k in D: 
    u=ni[k]; e=b[k]['evidence']; print(k,'own',u['n_own'],'att',len(u['attached']),'| old',a[k]['evidence']['reasons'],a[k]['evidence']['terminal_surface'],'| new',e['reasons'],e['terminal_surface'],e['terminal_uid'],[c[-1] for c in u['bound_chains']])
G=[{(r['corpus'],r['book'],r['key']):r for r in L(p)} for p in (C+'report_layer_intervals_v9.jsonl','report_layer_intervals_v10.jsonl')]
for b_ in sorted({k[1] for k in G[0]}):
    ks=[k for k in G[0] if k[1]==b_ and k in G[1]]; d=[abs(G[0][k]['S_50']-G[1][k]['S_50']) for k in ks]; print('G',b_,len(ks),'fused equal',sum(G[0][k]['fused']==G[1][k]['fused'] for k in ks),'S50 shift median/max',round(float(np.median(d)),4),round(max(d),4))
