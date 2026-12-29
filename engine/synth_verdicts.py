#!/usr/bin/env python3
"""Verdicts of the recovered narrator rows, matched to the man himself (decision 139).

Role: classb_triggers.py gave a row recovered from the Taqrib every verdict of seven critics' books whose man had the same own name and father's name («عبد الرحمن» counted as «عبد»), and
classb_build.py pooled them. Abu Bakr b. Abi Shayba got «يضع الحديث», said of Abd Allah b. Muhammad b. Abi Usama. This script builds the verdicts of those rows again from the same hits and keeps an entry only if
- own name and father agree in full, and no name further up the line disagrees;
- it shares something more with the Taqrib's name of the man: a grandfather, a kunya, a nisba or byname. A town or «الأنصاري», «القرشي» alone is too little;
- where that is one thing only, the nisbas of both do not disagree;
- no other man (narrator row, or Taqrib entry without a row) shares as much with it.
An entry that fails stays without a man: absence of a verdict is no verdict. The Taqrib's grade is not read.

Many of these men have an entry of their own in the Tahdhib as well (Hashim b. al-Qasim: 10912 and 5982). `same_man` names that row, by the same rule of names, when one entry of the
Tahdhib fits better than every other, and no other recovered row fits it as well. One generation may be missing in one of the two books if a kunya or byname agrees as well. Where the best entry already has a Taqrib record that fits it as well as this one does,
the man stays without an entry; the next best would be a namesake. fit_pass1_ent22 gives the recovered
row the rating of that entry. Rows are not merged and no name binds differently: `verdicts_withdrawn` counts the critics taken away, so that the binder still knows the row as a man
(it takes a row with no teachers, no students and no verdicts for a cross-reference).
Fields that change, on these rows only: `groups`, `stub`, `verdicts_withdrawn`, `same_man`.

Inputs (read from REPO): tahdhib_merged_v49ksc.jsonl from data/canonical/ or, once replaced, data/artifacts/canonical_pre155/; data/artifacts/ classb_trigger2.json, taqrib_unlinked.json, critic_whitelist.json, *_entries.jsonl and *_verdicts.jsonl of the seven books.
engine/extract13.py for the words of a verdict. Outputs (cwd): tahdhib_merged_v49kt.jsonl, synth_verdicts_kept.jsonl (every entry looked at, with the reason).
Usage: python synth_verdicts.py REPO [--as-before]   (--as-before keeps every hit; it must give back the old groups)
"""
import json,os,re,sys
from collections import defaultdict,Counter
REPO=os.path.abspath(sys.argv[1]); A=REPO+'/data/artifacts/'; T=next(p for p in (REPO+'/data/canonical/tahdhib_merged_v49ksc.jsonl',A+'canonical_pre155/tahdhib_merged_v49ksc.jsonl') if os.path.exists(p)); OLD='--as-before' in sys.argv
sys.path.insert(0,REPO+'/engine')
import extract13 as ex
rows=[json.loads(l) for l in open(T,encoding='utf-8')]
MARKS=re.compile('[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0640]')
def norm(s):
    s=MARKS.sub('',s or ''); s=re.sub('[أإآٱ]','ا',s).replace('ة','ه').replace('ى','ي').replace('ؤ','و').replace('ئ','ي')
    s=re.sub(r'\([^()]*\)|\[[^\[\]]*\]|[(){}\[\]¬\d٠-٩«»"]',' ',s)
    return s
STOPAT=re.compile(r'(?:^|\s)(?:روي|يروي|عن|سمع|حدث|حدثنا|قال|سكن|نا|وعنه|له|كان|وكان|مات|مر|اتي|ضعفه|وثقه)(?=\s|$)|[:.\n]')
GLOSS=set('بفتح بضم بكسر الموحده وسكون المهمله المهملتين بمهمله بمعجمه بمهملتين المعجمه وفتح وضم وكسر اوله ثانيه بعدها مصغر بالتصغير بالزاي بعد الف ثم نون تحتانيه مشدده خفيفه بتشديد الراء الزاي الدال اللام الميم النون الواو الياء العين الحاء الجيم القاف الكاف الهاء بموحده بنون بجيم وتشديد وتخفيف ويقال وقد وهو نزيل مولاهم مولي مشهور المعروف صاحب اخو والد الاصل ينسب شيخ ثقه صدوق لين كبير اخر معروف تمييز القاضي الامام الفقيه الحافظ جده الي في من قيل ايضا بن ابو بنت ام او و يكني يقال كنيته وقيل وربما نسب يعرف بابن لقبه يلقب ولقبه اصله'.split())
CITY=set('البصري الكوفي المدني المكي الشامي الدمشقي الحمصي المصري البغدادي الواسطي الخراساني اليماني الانصاري القرشي مدني بصري كوفي مكي شامي مصري دمشقي حمصي واسطي مدينه الكوفه البصره'.split())
def name(s):
    s=norm(s); m=STOPAT.search(s,4); s=s[:m.start()] if m else s
    w=[x.strip(' ،,؛;.-*') for x in s.split()]; w=[{'ابن':'بن','ابي':'ابو','ابا':'ابو','ابنه':'بنت'}.get(x,x) for x in w if x]
    i=0
    def one():  # one name: «عبد X», «ابو X» or a word
        nonlocal i
        if i>=len(w): return None
        if w[i] in('عبد','عبيد','ابو','ام') and i+1<len(w) and (w[i]!='عبيد' or w[i+1]=='الله') and w[i+1]!='بن':
            i+=2; return w[i-2]+' '+w[i-1]
        i+=1; return w[i-1]
    chain=[one()]
    while i<len(w) and w[i] in('بن','بنت'):
        i+=1; n=one()
        if n is None: break
        chain.append(n)
        if n.startswith('ابو ') and i<len(w) and w[i] not in('بن','بنت') and i+1<len(w) and w[i+1]=='بن' and w[i] not in GLOSS and not w[i].startswith('ال'):
            chain[-1]=n; i+=1; chain.append('?')  # «بن أبي شيبة إبراهيم بن عثمان»
    rest=w[i:]; kun=set(); tok=set(); j=0
    while j<len(rest):
        if rest[j]=='ابو' and j+1<len(rest):
            k=2+(rest[j+1]=='عبد' and j+2<len(rest)); kun.add(' '.join(rest[j+1:j+k])); j+=k; continue
        if rest[j]=='بن' : j+=2; continue
        if len(rest[j])>2 and rest[j] not in GLOSS: tok.add(rest[j])
        j+=1
    return chain,kun,tok
def evid(a,b):
    """None: not the same man; else the set of what they share beyond the names of the man and his father."""
    (c,k,t),(d,l,u)=a,b
    if len(c)<2 or len(d)<2 or c[:2]!=d[:2]: return None
    e=set(); n=0
    for x,y in zip(c[2:],d[2:]):
        if '?' in(x,y): break
        if x!=y: 
            return None
        e.add('جد:'+x); n+=1
    if k and l and not k&l and not e: return None
    e|={'كنيه:'+x for x in k&l}; e|={'لقب:'+x for x in (t&u)-CITY}; 
    cy={'بلد:'+x for x in t&u&CITY}
    e|=cy
    return e
NIS=lambda n:{x for x in n[2] if x.startswith('ال') and len(x)>4}
def strong(e,a,b):
    s=[x for x in e if not x.startswith('بلد')]
    if not s: return False
    return len(e)>1 or s[0].startswith('لقب') or not NIS(a) or not NIS(b)  # one shared kunya or grandfather, and nisbas that share nothing: another man
OWN=re.compile(r'^\W*[٠-٩\d]*\s*-?\s*(?:\(?(?:تمييز|[خمدتسقعبلفيصكنثط٤\s]{1,30})\)?\s*:)?[\s-]*')  # «٦٥٤٠ - ع: », «تمييز: »
START=re.compile(r'[٠-٩]{1,4}\s*-?\s*(?:\(?تمييز\)?\s*:?|[خمدتسقعبلفيصكنثط٤\s]{1,30}(?::|\s-))\s*')  # the number and book marks an entry opens with
def own_entry(r):
    """The name a row's header opens with, or None for a line of the index («X، هو: Y», several men in one line)."""
    h=r.get('header') or ''
    m=START.search(h)
    if m and m.start()>3: h='٠ - ع: '+h[m.end():]  # words of the page before stand in front: «حبان وحبان ١٠٦٤ ع: حبان بن هلال»
    if '•' in h or 'هو:' in h or 'هي:' in h: return None
    return name(OWN.sub('',norm(h).replace('\u0640',''),1) if not re.match(r'\s*[٠-٩\d]',h) else re.sub(r'^[^:]{0,60}:\s*','',norm(h)))
def skipped(a,b):
    """What two names share when one line leaves out a single generation the other has («معاذ بن معاذ بن نصر», «معاذ بن نصر»), else None. A kunya or byname must agree too."""
    (c,k,t),(d,l,u)=a,b
    if c[:2]!=d[:2] or (k and l and not k&l): return None
    x,y=c[2:],d[2:]; best=set()
    for p,o in ((x,y),(y,x)):
        for i in range(len(p)):
            s=p[:i]+p[i+1:]; z=list(zip(s,o))
            if z and all(v==w or '?' in(v,w) for v,w in z): best=max(best,{'جد:'+v for v,w in z if v==w},key=len)
    e={'كنيه:'+v for v in k&l}|{'لقب:'+v for v in (t&u)-CITY}
    return best|e if best and e else None
def twins(rows):
    """recovered row -> the Tahdhib row of the same man"""
    by=defaultdict(list)
    for j,q in enumerate(rows[:9831]):
        n=own_entry(q) if q.get('merged_into') is None else None
        if n and len(n[0])>1: by[tuple(n[0][:2])].append((j,n))
    claim=defaultdict(list); C=Counter()
    for i,r in enumerate(rows):
        if i<9831 or r.get('merged_into') is not None or not isinstance(r.get('taqrib'),dict): continue
        me=name(r['taqrib'].get('name') or r['header']); c=[]
        for j,n in by.get(tuple(me[0][:2]),()):
            e=evid(me,n); gap=e is None
            if gap: e=skipped(me,n)
            if e is None or not gap and not strong(e,me,n): continue
            q=(rows[j].get('taqrib') or {}).get('name'); f=evid(name(q),n) if q and str(rows[j]['taqrib'].get('no'))!=str(r['taqrib'].get('no')) else None
            if f is not None and len(f)>=len(e): c.append((len(e)-99*gap,j,True)); continue
            c.append((len(e)-99*gap,j,False))  # a line that leaves a name out counts only where no other fits
        c.sort(key=lambda x:(-x[0],x[1]))
        if not c: C['no entry']+=1
        elif len(c)>1 and c[0][0]==c[1][0]: C['two entries fit alike']+=1
        elif c[0][2]: C['the entry is another Taqrib man']+=1
        else: claim[c[0][1]].append((c[0][0],i))
    out={}
    for j,c in claim.items():
        c.sort(reverse=True)
        C['two rows for one entry']+=len(c)>1
        if len(c)==1 or c[0][0]>c[1][0]: out[c[0][1]]=j
    print('same man in the Tahdhib',len(out),dict(C)); return out
if __name__=='__main__':
    t2=json.load(open(A+'classb_trigger2.json',encoding='utf-8'))
    E={p:[json.loads(l) for l in open(A+p+'_entries.jsonl',encoding='utf-8')] for p in 'jarh mizan kamil uqayli lisan tarikh majruhin'.split()}
    men={}  # every man we know: rows and the Taqrib men without one
    for i,r in enumerate(rows):
        if r.get('merged_into') is None:
            h=re.sub(r'^[^:]{0,60}:\s*','',norm(r.get('header') or '')) if i<9831 else r.get('header')
            men[i]=[(own_entry(r) if i<9831 else None) or name(h)]
            tq=(r.get('taqrib') or {}).get('name') if isinstance(r.get('taqrib'),dict) else None
            if tq and i<9831: men[i].append(name(tq))
    have={str((r.get('taqrib') or {}).get('no')) for r in rows if isinstance(r.get('taqrib'),dict)}
    for t in json.load(open(A+'taqrib_unlinked.json',encoding='utf-8')):
        if str(t['no']) not in have: men['T%s'%t['no']]=[name(t['name'])]
    by=defaultdict(list)
    for i,ns in men.items():
        for n in ns:
            if len(n[0])>1: by[tuple(n[0][:2])].append((i,n))
    byno={str(r['taqrib']['no']):i for i,r in enumerate(rows) if i>=9831 and isinstance(r.get('taqrib'),dict) and r.get('merged_into') is None and r.get('recovery_source')=='taqrib_crossbook_recovery'}
    C=Counter(); keep=defaultdict(list); out=[]
    for no,v in t2.items():
        i=byno.get(no)
        if i is None: C['row gone']+=1; continue
        me=name(v['name']); seen=set()
        for h in v['hits']:
            k=(h['pool'],h['entry_idx'])
            if k in seen: continue
            seen.add(k); o=E[k[0]][k[1]]; assert o['idx']==k[1]
            n=name(' '.join(o['body'].split())[:260]); e=evid(me,n)
            if e is None: C['another man']+=1; continue
            if not strong(e,me,n): C['nothing shared but the father'+(' and a city' if e else '')]+=1; out.append(('weak',i,v['name'],o['body'],e)); continue
            riv=set()
            for j,m in by.get(tuple(n[0][:2]),()):
                if j!=i:
                    f=evid(m,n)
                    if f is not None and len(f)>=len(e): riv.add(j)
            if riv: C['a rival fits as well']+=1; out.append(('rival',i,v['name'],o['body'],(e,[(j,' '.join((rows[j]['header'] if isinstance(j,int) else j).split())[:60]) for j in sorted(riv,key=str)[:3]]))); continue
            C['kept']+=1; keep[i].append(k); out.append(('kept',i,v['name'],o['body'],e))
    print('entries',dict(C),'| men with a verdict entry',len(keep))
    W=set(json.load(open(A+'critic_whitelist.json',encoding='utf-8'))['whitelist']); V={}
    for p in E:
        V[p]=defaultdict(list)
        for l in open(A+p+'_verdicts.jsonl',encoding='utf-8'):
            v=json.loads(l); V[p][v['entry_idx']].append(v)
    PURE=dict.fromkeys(('ضعيف','منكر الحديث','ليس بالقوي','ليس بشيء','ليس بقوي','ليس بذاك','ضعيف الحديث','لين الحديث')); PURE['لا يكتب حديثه']=0  # workstream B1: weakness of memory is no top honesty
    def pooled(hits):  # as classb_build.py
        P={}; seen=set()
        for k in hits:
            if k in seen: continue
            seen.add(k)
            for v in V[k[0]].get(k[1],[]):
                c,ph=v.get('critic'),v.get('phrase')
                if not c or not ph: continue
                o=v.get('obs_2d') or [None,None]
                g=P.setdefault(c,{'critic':c,'scope_kind':'GLOBAL','scope_teacher':None,'feeds':'GLOBAL_VERDICT','phrases':[],'vias':[],'semantics':[],'n_obs':0,'_h':[],'_m':[]})
                if ph not in g['phrases']: g['phrases'].append(ph)
                for s in ex.semantic_tokens(c,[ph]):
                    if s not in g['semantics']: g['semantics'].append(s)
                g['n_obs']+=1
                if o[0] is not None: g['_h'].append(o[0])
                if len(o)>1 and o[1] is not None: g['_m'].append(o[1])
        for g in P.values():
            h,m=g.pop('_h'),g.pop('_m')
            if h and min(h)==2 and m and min(m)<=1 and all(x in PURE for x in g['phrases']): h=[0] if any(PURE[x]==0 for x in g['phrases']) else []
            g.update(obs_2d=[min(h) if h else None,min(m) if m else None],obs_spread=0,fit_weight=1.0,obs_2d_conflict=False,grm_eligible=g['critic'] in W,critic_role='CRITIC')
        return list(P.values())
    S=Counter(); new=list(rows)
    for no,v in t2.items():
        i=byno.get(no)
        if i is None: continue
        old=rows[i].get('groups') or []; allh=pooled([(h['pool'],h['entry_idx']) for h in v['hits']])
        same=lambda a,b:[(g['critic'],g['phrases'],g['obs_2d'],g['grm_eligible']) for g in a]==[(g['critic'],g['phrases'],g['obs_2d'],g['grm_eligible']) for g in b]
        S['old groups given back' if same(old,allh) else 'old groups differ from the hits']+=1
        if not same(old,allh): print('differs',i,v['name'][:50],len(old),len(allh))
        g=allh if OLD else pooled(keep.get(i,[]))
        S['rows that keep all' if same(old,g) else 'rows that keep some' if g else 'rows left without a verdict']+=1; S['groups before']+=len(old); S['groups after']+=len(g)
        S['rows with nothing left, once had']+=bool(old and not g)
        new[i]={**rows[i],'groups':g,**({'verdicts_withdrawn':len(old)-len(g)} if len(g)<len(old) else {}),'stub':not any(x['grm_eligible'] and any(o is not None for o in x['obs_2d']) for x in g)}
    if not OLD:
        for i,j in twins(rows).items(): new[i]={**new[i],'same_man':j}
    print(dict(S)); left=[i for i,r in enumerate(new) if i>=9831 and r.get('groups') and r.get('merged_into') is None and r.get('recovery_source')=='taqrib_crossbook_recovery' and str(r['taqrib']['no']) not in t2]
    print('recovered rows with verdicts from elsewhere',len(left),left[:10])
    with open('tahdhib_merged_v49kt.jsonl','w',encoding='utf-8',newline='\n') as f:
        for r in new: f.write(json.dumps(r,ensure_ascii=False)+'\n')
    with open('synth_verdicts_kept.jsonl','w',encoding='utf-8',newline='\n') as f:
        for k,i,a,b,e in out: f.write(json.dumps({'uid':i,'decision':k,'taqrib_name':a,'entry':' '.join(b.split())[:200],'shared':sorted(e[0] if k=='rival' else e),'rivals':[x[0] for x in e[1]] if k=='rival' else []},ensure_ascii=False)+'\n')
