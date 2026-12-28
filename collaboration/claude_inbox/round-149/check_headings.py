import sys,json,importlib,random,re,os
R='C:/Hadith-Authenticity/'; sys.path.insert(0,R+'engine'); b=sys.argv[1]; O=sys.argv[2]
P=importlib.import_module('parse_'+b); raw=open(f'{R}data/texts/{b}_raw.txt',encoding='utf-8',newline='').read()
A=[json.loads(l) for l in open(f'{R}data/units/item6_units_{b}_prod.jsonl',encoding='utf-8')]; B=P.parse(raw)
assert B==P.parse(raw.replace('\r\n','\n').replace('\n','\r\n'))
print('==',b,len(A),len(B),'other fields equal',all({k:v for k,v in x.items() if k!='body'}=={k:v for k,v in y.items() if k!='body'} for x,y in zip(A,B)))
H=re.compile(r'^\W*(?:[٠-٩0-9]+\s*-\s*)?\W*(?:و?من |هذا )?(?:باب|كتاب|جماع|أبواب|ابواب|فصل)\b'); cut=[]; left=[]
for x,y in zip(A,B):
    lx,ly=x['body'].split('\n'),y['body'].split('\n')
    if x['body']!=y['body']:
        k=0
        for l in lx:
            if k<len(ly) and l.rstrip()==ly[k].rstrip(): k+=1
            elif l.strip(): cut.append((x['seq'],l.strip()))
    left+=[(y['seq'],l.strip()[:130]) for l in ly[1:] if H.match(P.strip_h(l).strip())]
print('units changed',sum(x['body']!=y['body'] for x,y in zip(A,B)),'lines cut',len(cut),'heading-like lines left',len(left),left[:6])
if b=='ibn_khuzayma': print('last unit',len(A[-1]['body']),len(B[-1]['body']))
random.seed(1341); st=[(q,P.strip_h(l)) for q,l in cut]
for q,l in random.sample(st,min(12,len(st))): print('  cut',q,len(l),l[:110])
for q,l in random.sample([z for z in st if len(z[1])>220],min(6,sum(len(z[1])>220 for z in st))): print('  LONG',q,len(l),l[:90],'…',l[-130:])
os.makedirs(O,exist_ok=True)
with open(f'{O}/item6_units_{b}_prod.jsonl','w',encoding='utf-8',newline='\n') as f:
    for y in B: f.write(json.dumps(y,ensure_ascii=False)+'\n')