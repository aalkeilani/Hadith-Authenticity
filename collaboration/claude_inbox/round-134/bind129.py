"""bind129 <book>: rebind the chains that carry a mention touched by the restored names; e16 (O), restored names (A),
restored names + no subset bonus for a bare-ism core (B). Measurement only."""
import sys, json, collections, time
bk=sys.argv[1]; src=open('fusion_v49e16.py',encoding='utf-8').read()
def load(bare):
    t=src
    if bare:
        a="            if (toks <= core_toks[ci] or ct <= toks) and"
        assert t.count(a)==1
        t=t.replace(a,"            if (toks <= core_toks[ci] or (ct <= toks and not (len(ct - {'عبد', 'الله'}) == 0 and len(toks) > len(ct)))) and")
    g={'__name__':'x'}; exec(compile(t,'f','exec'),g); return g
O=load(False); A=load(False); B=load(True)
names={int(k):v for k,v in json.load(open('../fullnames129.json',encoding='utf-8')).items()}
new=collections.defaultdict(set)
for g in (A,B):
    for i,f in names.items():
        g['fulls'][i]=g['header_full'](f)
        w={g['_acc_fold'](x.strip('.,،؛:()[]')) for x in g['fulls'][i].split()}
        for x in w-set(g['full_toks'][i]): new[x].add(i); g['tok2ent'][x].add(i)
        g['full_toks'][i]=set(g['full_toks'][i])|w
new=set(new)-O['STOP']-{'بن','ابن','ابي','ابو','عبد','الله'}
t0=time.time(); tot=n=0; ch={'A':collections.Counter(),'B':collections.Counter()}; ex={'A':{},'B':{}}
for u in O['load_units'](bk):
    body=u['body'] if isinstance(u,dict) else u[-1]
    for c in O['extract_all_chains'](body):
        tot+=1
        tk=[{O['_acc_fold'](x) for x in O['norm'](m).split()} for m in c]
        hitA=any(x&new for x in tk); hitB=any({'عبد','الله'}<=x for x in tk)
        if not (hitA or hitB): continue
        n+=1; o=O['bind_chain'](c)
        for k,g,h in (('A',A,hitA),('B',B,True)):
            if not h: continue
            b=g['bind_chain'](c)
            for m,x,y in zip(c,o,b):
                if x!=y:
                    key=(m,x,y); ch[k][key]+=1; ex[k].setdefault(key,' > '.join(c[:6]))
json.dump({'tot':tot,'n':n,**{k:[[*a,v,ex[k][a]] for a,v in ch[k].most_common()] for k in ch}},open(f'../bind129_{bk}.json','w',encoding='utf-8'),ensure_ascii=False)
print(bk,'chains',tot,'touched',n,'changed hops A',sum(ch['A'].values()),'B',sum(ch['B'].values()),'sec',round(time.time()-t0))
