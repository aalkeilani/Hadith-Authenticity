import json,random,re,collections
P=r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
rows=[json.loads(l) for l in open(r'C:\Hadith-Authenticity\data\canonical\tahdhib_merged_v49ksc.jsonl',encoding='utf-8')]
K={r['uid']:r['name'] for r in map(json.loads,open(P+r'\g5\header_names_v1.jsonl',encoding='utf-8'))}
def nm(u): return '∅' if u is None else f"{u} "+re.sub('[\u064b-\u0652]','',rows[u].get('header') or '')[:60]+(' ++'+K[u][:45] if u in K else '')
D=[json.load(open(P+rf'\e17a_{b}.json',encoding='utf-8')) for b in 'bukhari muslim abudawud tirmidhi nasai ibnmajah'.split()]
L=[x for d in D for x in d[2]]; print('chains',sum(d[0] for d in D),'read',sum(d[1] for d in D),'changed',len(L),'none->man',sum(x[3] is None for x in L),'man->none',sum(x[4] is None for x in L),'to 2863',sum(x[4]==2863 for x in L))
c=collections.Counter((x[1][x[2]],x[3],x[4]) for x in L)
for (m,x,y),v in c.most_common(25): print('  top',v,'«'+m[:40]+'»',nm(x)[:40],'=>',nm(y)[:80])
print('Bukhari 1:',[(x[1][x[2]],x[3],x[4]) for x in L if x[1][0]=='الحميدي عبد الله بن الزبير'])
L=[x for x in L if x[4]!=2863]; print('--- sample of',len(L),'without al-Humaydi'); random.seed(12908)
for x in random.sample(L,30): print(x[0],'|',' > '.join(('**'+m+'**') if i==x[2] else m for i,m in enumerate(x[1][:8])),'|',nm(x[3])[:55],'=>',nm(x[4]))

