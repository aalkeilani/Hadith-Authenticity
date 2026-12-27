import os, re, json, collections, random, time
t0=time.time()
os.environ['G12_TAG']='names'; os.environ.pop('G12_RULES',None)
src=open('graph_rebuild_g12.py',encoding='utf-8').read()
cut=src.index('raw_lists = {}') if 'raw_lists = {}' in src else src.index('def cut_seg(')
exec(compile(src[:cut],'g12_head','exec'))
print('loaded',round(time.time()-t0))
STOP_AT=re.compile(r'(?:^|\s)(?:روي عن|روت عن|روي له|روي عنه|روي عنها|عن:|سمع|راي|ادرك|له صحبه|قال|وقال|ذكره|وفد|حديثه|كان)(?=\s|:|$)')
def full_name(i):
    sp=span_of(i)
    if not sp: return None
    sp=sp[:1500]; m=STOP_AT.search(sp,12)
    return sp[:m.start()].strip() if m else sp[:400]
def T(x): return {w.strip('.,،؛:()[]«»-') for w in norm(x or '').split()}
out={}
for i in range(9831):
    if len(rows[i].get('header') or '')!=120: continue
    f=full_name(i); h=norm(rows[i]['header'])
    if f and len(f)>len(h) and f[:40]==h[-0:][:0]+f[:40]:
        out[i]=f[:len(h)+300]
json.dump(out,open('../fullnames129.json','w',encoding='utf-8'),ensure_ascii=False); print('names saved',len(out))