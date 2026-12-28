"""Our own text and surface chains of seven books, for the comparison page. Run in the build directory."""
import json,sys; sys.argv=['x']; import fusion_v49e19 as F
S=json.load(open('six_books_fused_v69.json',encoding='utf-8'))['units']; OUT=sys.path[0] and r'''C:/Users/aalke/AppData/Local/Temp/claude/s/276866716673/scratchpad/audit1/www'''
for b in ('bukhari','muslim','abudawud','tirmidhi','nasai','ibnmajah'):
    o=[]
    for i,((n,body,ch),u) in enumerate(zip(F.fused_units(b,S[b]),S[b])):
        o.append([i,str(n),F.norm(body)[:2500],[list(c) for c in ch][:u.get('n_own',99)],u['fused']])
    json.dump(o,open(f'{OUT}/{b}.json','w',encoding='utf-8'),ensure_ascii=False); print(b,len(o),o[5][1],o[5][2][:120],o[5][3])
o=[]
for i,l in enumerate(open('C:/Hadith-Authenticity/data/units/item6_units_muwatta_prod.jsonl',encoding='utf-8')):
    x=json.loads(l); o.append([i,str(x['num']),F.norm(x['body'])[:2500],x['chains'],None])
json.dump(o,open(f'{OUT}/muwatta.json','w',encoding='utf-8'),ensure_ascii=False); print('muwatta',len(o),o[5][3])