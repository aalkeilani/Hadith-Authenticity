"""Which narrators does a chain skip or lose at its end? Reads each unit's own text between two neighbours of its chain.
python skipped.py BOOK  -> skipped_BOOK.jsonl {i,num,kind,left,right,words,chain,text}"""
import json,re,sys
b=sys.argv[1]; sys.argv=['x']; import fusion_v49e19 as F
from collections import Counter
VERB=r'(?:و?(?:حدثنا|حدثني|حدثناه|حدثنيه|حدثه|حدثهم|حدثته|حدثتني|حدثتنا|اخبرنا|اخبرني|اخبره|اخبرهم|اخبرته|اخبرتني|انبانا|انباني|انباه|نا|انا|ثنا|عن|سمعت|سمع|سمعه|ان|قال|قالت|قراءه علي|قرات علي))'
STOP=set('قال قالا قالوا قالت يقول تقول انه انها ان يعني وهو هو كان كلهم كلاهما جميعا يحدث يخبر حدث ذكر رضي الله عنه عنها عنهما عنهم واللفظ له وقال فقال ح هذا بهذا لفظ في و عليه سمع سمعت سمعه عن حدثنا حدثني اخبرنا اخبرني حدثه اخبره حدثهم اخبرهم انبانا نا انا ثنا رجل ابيه ابي امه جده عمه'.split())
W=lambda t:re.sub(r'[^\u0621-\u064a]+',' ',F.norm(t)).strip()
PROPHET=re.compile(r' (?:ان |عن |قال |سمعت |سمع |نبي |يا |الي |علي |مع |كان |وكان |راي |رايت )*(?:رسول الله|النبي|نبي الله) ')
if b in ('bukhari','muslim','abudawud','tirmidhi','nasai','ibnmajah'):
    S=json.load(open('six_books_fused_v69.json',encoding='utf-8'))['units'][b]
    U=[(i,n,body,list(ch)[:s.get('n_own',99)],s['fused']) for i,((n,body,ch),s) in enumerate(zip(F.fused_units(b,S),S))]
elif b.startswith('ahmad'):
    L=[json.loads(l) for l in open('musnad_units.jsonl',encoding='utf-8')]; k=int(b[-1])
    U=[(i,x['num'],x['body'],F.extract_all_chains(x['body']),None) for i,x in enumerate(L) if i%4==k]
else: U=[(i,x['num'],x['body'],x['chains'],None) for i,x in enumerate(map(json.loads,open(f'C:/Hadith-Authenticity/data/units/item6_units_{b}_prod.jsonl',encoding='utf-8')))]
c=Counter(); out=open(f'skipped_{b}.jsonl','w',encoding='utf-8')
for i,n,body,ch,f in U:
    T=' '+W(body[:3000])+' '; names=[[W(x) for x in q] for q in ch if len(q)>1]; allw=set(w for q in names for x in q for w in x.split()); seen=set(); c['units']+=1; c['chains']+=len(names); hit=False
    for q,raw in zip(names,ch):
        p=0; prev=-1
        for j,x in enumerate(q):
            k=T.find(' '+x+' ',max(0,p-1))
            if k<0: prev=-1; c['name not located']+=1; continue
            if prev>=0:
                g=T[prev:k+1]
                for m in re.finditer(' '+VERB+r' ((?:(?!'+VERB+r' )\S+ ){1,9})',g):
                    r=[w for w in m[1].split() if w not in STOP and w not in allw and w.lstrip('و') not in allw]
                    if r and (q[j-1],m[1]) not in seen:
                        seen.add((q[j-1],m[1])); hit=True; c['skipped']+=1
                        out.write(json.dumps({'i':i,'num':n,'kind':'skipped','left':q[j-1],'right':x,'words':m[1].strip(),'f':f,'chain':' < '.join(q),'text':T[max(0,prev-60):k+60]},ensure_ascii=False)+'\n')
            p=prev=k+len(x)+1
        if prev>=0:
            m=PROPHET.search(T,prev); g=T[prev:m.start()+1] if m and m.start()-prev<90 else ''
            for v in re.finditer(' (?:عن|سمعت|سمع|حدثني|اخبرني|حدثنا|ان|حدثه|اخبره) ((?:(?!'+VERB+r' )\S+ ){1,8})',g):
                r=[w for w in v[1].split() if w not in STOP and w not in allw]
                if r and re.match(r'(?:ابي|ابا|ابن|بن|ام|عبد|\S+ (?:بن|ابن|بنت) )',v[1]+' ') and ('end',v[1]) not in seen:
                    seen.add(('end',v[1])); hit=True; c['end lost']+=1
                    out.write(json.dumps({'i':i,'num':n,'kind':'end lost','left':q[-1],'right':'','words':v[1].strip(),'f':f,'chain':' < '.join(q),'text':T[max(0,prev-60):prev+110]},ensure_ascii=False)+'\n')
                    break
    c['units with a hit']+=hit
print(b,dict(c))