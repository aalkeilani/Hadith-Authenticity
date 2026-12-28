"""Kinds and printed order of the pieces inside one page: Muwatta, Darimi, Ibn Khuzayma (decision 134)."""
import sys,re
from collections import Counter,defaultdict
sys.dont_write_bytecode=True; sys.path.insert(0,'C:/Hadith-Authenticity/engine'); import page_order_hibban as P
T=str.maketrans('٠١٢٣٤٥٦٧٨٩','0123456789'); HEAD=re.compile(r'\[?(?:[٠-٩\d]+\s*-?\s*)?\(?(?:باب|كتاب|جماع|أبواب|ذكر|فصل)[\s ]'); N=re.compile(r'\s*\[?([٠-٩\d]+)\]?\s*[-–(/]')
for b in ('muwatta','darimi','ibn_khuzayma'):
    pc=[x for x in P.pieces(open(f'C:/Hadith-Authenticity/data/texts/{b}_raw.txt',encoding='utf-8').read().replace('\r\n','\n')) if P.LETTER.search(x[2])]
    pg=defaultdict(list); kinds=Counter()
    for v,p,t in pc:
        q=P.HARAKAT.sub('',t).strip(); k='heading' if HEAD.match(q) and len(q)<400 else 'number' if N.match(q) else 'other'; kinds[k]+=1
        m=N.match(q); pg[v,p].append((k,int(m[1].translate(T)) if m and k=='number' else None,q))
    inv=up=mixed=hf=nf=hl=0; bad=[]
    for key in sorted(pg):
        L=pg[key]; n=[x[1] for x in L if x[1] is not None]; d=sum(a>c for a,c in zip(n,n[1:])); inv+=d; up+=sum(a<c for a,c in zip(n,n[1:]))
        if d: bad.append((key,n))
        ks=[x[0] for x in L]
        if 'heading' in ks and 'number' in ks:
            mixed+=1; hf+=ks.index('heading')<ks.index('number') and max(i for i,k in enumerate(ks) if k=='heading')<ks.index('number'); nf+=max(i for i,k in enumerate(ks) if k=='number')<ks.index('heading')
    print('==',b,dict(kinds),'pages',len(pg),'| within a page numbers rise',up,'fall',inv,'| pages with both',mixed,'all headings first',hf,'all numbers first',nf); print('  ',bad[:5])
    for key in sorted(pg)[60:63]: print('  ',key,[(k,x[:45]) for k,_,x in pg[key]])
    print('   other:',[(k,x[2][:50]) for k in sorted(pg) for x in pg[k] if x[0]=='other'][20:24])
