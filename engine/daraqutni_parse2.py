"""Rank 1, step 1c: full parse + binding of Daraqutni cases.
Emits candidate eval records: hub bound (question chain + teacher hint),
dissenter bound (hub context), >=1 mahfuz-side narrator bound, explicit
wahm verdict in the dissenter's segment."""
import json, re
from collections import Counter
from daraq_bind import bind, rows

cases = [json.loads(l) for l in open('daraqutni_cases.jsonl', encoding='utf-8')]

Q = re.compile(r'وسئل عن حديث\s+(.+?)\s+عن\s+(.+?)(?:\s+عن\s+|\s*[،.:]|\s+قال|\s+ان\s|\s+أن\s|$)')
HUBA = re.compile(r'(?:يرويه|رواه|حدث به|يحدث به)\s+([^،؛.\n]{3,60}?)(?:،|؛|\s+واختلف)')
SAWAB_LIST = re.compile(r'(?:فممن رواه عنه على الصواب|فرواه|فروي|رواه)\s+([^؛.\n]{5,220}?)على الصواب')
DISS = re.compile(r'(?:وخالفهم|وخالفه|وخالف|وحدث به بعضهم|حدث به)\s+([^،؛.\n]{3,60})')
WAHM = re.compile(r'ووهم|وهم فيه|وهم في|وهم|فاخطا|اخطا في|غلط')
NAME_SPLIT = re.compile(r'،|\s+و\s+|؛')

def split_names(span):
    out = []
    for p in NAME_SPLIT.split(span or ''):
        p = p.strip(' .،؛:و')
        if 3 <= len(p) <= 48 and not any(w in p for w in ('حديث', 'النبي', 'رسول')):
            out.append(p)
    return out

stats = Counter(); out = []
for c in cases:
    a, q = c['answer'], c['question']
    stats['total'] += 1
    # hub from question chain with teacher hint
    hub_ent = None; teacher_ent = None
    m = Q.search(q)
    if m:
        t_ent, _, _ = bind(m.group(2).strip())
        teacher_ent = t_ent
        h_ent, _, _ = bind(m.group(1).strip(), teacher_hint=t_ent)
        hub_ent = h_ent
    if hub_ent is None:
        mh = HUBA.search(a)
        if mh:
            h_ent, _, _ = bind(mh.group(1).strip(), teacher_hint=teacher_ent)
            hub_ent = h_ent
    if hub_ent is None:
        stats['no_hub'] += 1; continue
    stats['hub_bound'] += 1
    # dissenter segment: from the خلاف marker to the next sentence end
    diss_ent = None; diss_span = None
    for md in DISS.finditer(a):
        seg = a[md.start():md.start() + 400]
        if not WAHM.search(seg[:260]): continue
        cand_names = split_names(md.group(1))
        for nm in cand_names:
            e, sc, _ = bind(nm, hub=hub_ent)
            if e is not None and e != hub_ent:
                diss_ent, diss_span = e, nm; break
        if diss_ent: break
    if diss_ent is None:
        stats['no_diss'] += 1; continue
    stats['diss_bound'] += 1
    # mahfuz side
    mahfuz = []
    ms = SAWAB_LIST.search(a)
    if ms:
        for nm in split_names(ms.group(1)):
            e, sc, _ = bind(nm, hub=hub_ent)
            if e is not None and e != hub_ent and e != diss_ent and e not in mahfuz:
                mahfuz.append(e)
    if re.search(r'رواه الحفاظ|رواه الثقات', a) and not mahfuz:
        stats['huffaz_unnamed'] += 1
    if not mahfuz:
        stats['no_mahfuz'] += 1; continue
    stats['full_record'] += 1
    out.append({'case': c['case'], 'hub': hub_ent, 'dissenter': diss_ent,
                'dissenter_span': diss_span, 'mahfuz': mahfuz,
                'teacher': teacher_ent, 'question': q, 'answer': a})
print(stats)
with open('daraqutni_candidates.jsonl', 'w', encoding='utf-8') as f:
    for r in out: f.write(json.dumps(r, ensure_ascii=False) + '\n')
for r in out[:3]:
    nm = lambda i: (rows[i].get('header') or '')[:38] if i is not None else None
    print(r['case'], '| hub:', nm(r['hub']), '| diss:', nm(r['dissenter']), '| mahfuz:', [nm(x) for x in r['mahfuz']])
