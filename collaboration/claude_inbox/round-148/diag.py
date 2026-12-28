import json,sys; sys.argv=['x']; import fusion_v49e19 as F
import collections,re
S=json.load(open('six_books_fused_v69.json',encoding='utf-8'))['units']
N=[json.loads(l) for l in open('tahdhib_merged_v49ks.jsonl',encoding='utf-8')]
A={}
for l in open('a2_labels_v8.jsonl',encoding='utf-8'):
    x=json.loads(l)
    if x['corpus']=='six': A[x['book'],x['pos']]=x
R=[dict(json.loads(l),b=b) for b in ('bukhari','muslim') for l in open(f'skipped_{b}.jsonl',encoding='utf-8')]
nm=lambda k:None if k is None else f"{k}:{N[k]['entry'][:26]}{'(C)' if N[k]['is_sahabi'] else ''}"
E=[r for r in R if r['kind']=='end lost']; c=collections.Counter()
for r in E:
    u=S[r['b']][r['i']]; last=u['bound_chains'][0][-1] if u['bound_chains'] else None; a=A[r['b'],r['i']]
    c[r['b'],'last bound '+('none' if last is None else 'companion' if N[last]['is_sahabi'] else 'not companion'),'scored' if u['fused'] is not None else 'no score',a['label']]+=1
for k,v in c.most_common(16): print(v,k)
for num,b in (('٣٦٧٠','bukhari'),('٣٤٤٩','bukhari'),('٢٣٨١','bukhari'),('٥٧٩٠','bukhari'),('٥٥١٣','bukhari')):
    r=next((r for r in E if r['b']==b and r['num']==num),None)
    if r: u=S[b][r['i']]; print(num,r['chain'],'=>',[nm(x) for x in u['bound_chains'][0]],u['fused'],A[b,r['i']]['label'],A[b,r['i']]['evidence'].get('terminal_surface'),A[b,r['i']]['evidence'].get('an_subject_used'))
print('\nCHAIN_RE',F.CHAIN_RE.pattern[:1500])
T={'an':'حدثنا الليث، عن عقيل، عن ابن شهاب قال: اخبرني سعيد بن المسيب، ان ابا هريره قال: بينا نحن عند رسول الله',
'khaffaf':'حدثنا محمد بن عبد الله الرزي. حدثنا عبد الوهاب بن عطاء الخفاف عن سعيد، عن قتاده. حدثنا انس بن مالك ان نبي الله',
'shababa':'وحدثني زهير بن حرب. حدثنا شبابه. حدثني ورقاء عن ابي الزناد، عن الاعرج، عن ابي هريره عن النبي',
'malik':'حدثنا قتيبه بن سعيد عن مالك بن انس، فيما قرئ عليه، عن سمي مولي ابي بكر، عن ابي صالح السمان، عن ابي هريره؛ ان رسول الله'}
for k,t in T.items(): print(k,F.extract_all_chains(F.norm(t)))
for num,b in (('١٢٥','muslim'),('٣٤٥','muslim'),('٣٣','muslim'),('١٥٣','muslim'),('٣٦٧٠','bukhari')):
    for r in R:
        if r['b']==b and r['num']==num:
            body=F.fused_units(b,S[b])[r['i']][1]; print(num,r['kind'],r['words'],'|',repr(body[:260])); break