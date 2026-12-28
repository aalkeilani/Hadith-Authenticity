import json,random,re,collections
P=r'C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad'
rows=[json.loads(l) for l in open(r'C:\Hadith-Authenticity\data\canonical\tahdhib_merged_v49ksc.jsonl',encoding='utf-8')]
def nm(u): return '∅' if u is None else f"{u} "+re.sub('[\u064b-\u0652]','',rows[u].get('header') or '')[:75]
A=[]; n=0
for b in 'bukhari muslim abudawud tirmidhi nasai ibnmajah'.split():
    k,o=json.load(open(P+rf'\e17_{b}.json',encoding='utf-8')); n+=k; A+=o
c=collections.Counter((x[3],x[4]) for x in A)
print('chains read',n,'hops changed',len(A),'to 4727',sum(x[4]==4727 for x in A),'none->man',sum(x[3] is None for x in A),'man->none',sum(x[4] is None for x in A),'535 lost',sum(x[3]==535 for x in A))
B=[x for x in A if x[4]!=4727]; print('not al-Layth',len(B)); random.seed(12902)
for x in random.sample(B,30): print(x[0],'|',' > '.join(('**'+m+'**') if i==x[2] else m for i,m in enumerate(x[1][:8])),'|',nm(x[3]),'=>',nm(x[4]))
