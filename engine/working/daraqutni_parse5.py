"""Rank 1, step 1c (v5): route-based templates.
T1 khalif-correct:  يرويه E0، عن HUB ... وخالفه LIST ... والقول قولهم/وهم اثبت
T2 dissenter errs:  حدث به عنه LIST كذلك (or sawab list) ... وخالفهم DISS ... ووهم
T3 sawab list:      على الصواب LIST ... وخالفهم DISS ... ووهم
Post-bind validation: bound entities must be clean person rows."""
import json, re
from collections import Counter
from daraq_bind import bind, rows, NAME_TOKS

cases = [json.loads(l) for l in open('daraqutni_cases.jsonl', encoding='utf-8')]
PROSE = {'كتب', 'بانتخابه', 'حدثنا', 'سمعت', 'حدثني', 'اخبرنا', 'قال', 'يقول'}
def clean_person(i):
    return i is not None and not (set(NAME_TOKS[i]) & PROSE) and 'حدثنا' not in (rows[i].get('header') or '')

NAME_SPLIT = re.compile(r'،|\s+و\s+|؛')
def split_names(span):
    out = []
    for p in NAME_SPLIT.split(span or ''):
        p = p.strip(' .،؛:و')
        if 3 <= len(p) <= 48 and not any(w in p for w in ('حديث', 'النبي', 'رسول', 'الصواب')):
            out.append(p)
    return out

def bind_list(span, hub=None, exclude=()):
    ents = []
    for nm in split_names(span):
        e, sc, _ = bind(nm, hub=hub)
        if clean_person(e) and e not in exclude and e not in ents: ents.append(e)
    return ents

T1_HEAD = re.compile(r'يرويه\s+([^،؛.\n]{3,50}?)\s*،?\s+عن\s+([^،؛.\n]{3,50})')
KHALIF = re.compile(r'وخالف(?:ه|هم)\s+([^؛.\n]{4,200})')
QAWL = re.compile(r'والقول قولهم|وهم اثبت|والقول قول')
WAHM = re.compile(r'ووهم|وهم فيه|وهم في|فاخطا|اخطا')
SAWAB_AFTER = re.compile(r'على الصواب[:\s]+([^؛\n]{5,300}?)(?:فرووه|فرواه|وخالف|؛)')
SAWAB_BEFORE = re.compile(r'(?:فرواه|فروي|رواه)\s+([^؛.\n]{5,220}?)على الصواب')
HADATHA_LIST = re.compile(r'حدث به عنه\s+([^؛.\n]{5,220}?)(?:كذلك|وخالف)')
CUT = re.compile(r'حدثنا |سمعت |##########')

stats = Counter(); out = []
for c in cases:
    a = c['answer']
    stats['total'] += 1
    z = CUT.search(a)
    zone = a[:z.start()] if z and z.start() > 200 else a
    mk = KHALIF.search(zone)
    if not mk: stats['no_khalif'] += 1; continue
    kh_seg = zone[mk.start():]
    rec = None
    # T1: first route from يرويه E0 عن HUB, khalif side correct
    m1 = T1_HEAD.search(zone)
    if m1 and QAWL.search(kh_seg):
        hub_e, _, _ = bind(m1.group(2).strip())
        e0, _, _ = bind(m1.group(1).strip(), hub=hub_e)
        correct = bind_list(mk.group(1), hub=hub_e, exclude=(hub_e, e0))
        if clean_person(hub_e) and clean_person(e0) and e0 != hub_e and correct:
            rec = ('T1', hub_e, e0, correct)
    # T2/T3: dissenter errs
    if rec is None and WAHM.search(kh_seg[:600]):
        diss = bind_list(mk.group(1), hub=None)
        diss_e = diss[0] if diss else None
        correct = []
        ms = SAWAB_AFTER.search(zone) or SAWAB_BEFORE.search(zone)
        if ms: correct = bind_list(ms.group(1), exclude=(diss_e,))
        if not correct:
            mh = HADATHA_LIST.search(zone)
            if mh: correct = bind_list(mh.group(1), exclude=(diss_e,))
        hub_e = None
        mh2 = re.search(r'(?:يرويه|رواه|حدث به)\s+([^،؛.\n]{3,50}?)(?:،|؛|\s+واختلف)', zone)
        if mh2:
            hub_e, _, _ = bind(mh2.group(1).strip())
        if clean_person(diss_e) and correct and clean_person(hub_e) and diss_e != hub_e:
            rec = ('T2' if not ms else 'T3', hub_e, diss_e, [e for e in correct if e != diss_e])
    if rec is None: stats['no_template'] += 1; continue
    tmpl, hub_e, err_e, corr = rec
    stats[tmpl] += 1
    out.append({'case': c['case'], 'hub': hub_e, 'erring': err_e, 'correct_side': corr,
                'template': tmpl, 'question': c['question'], 'answer': c['answer']})
print(stats)
with open('daraqutni_candidates.jsonl', 'w', encoding='utf-8') as f:
    for r in out: f.write(json.dumps(r, ensure_ascii=False) + '\n')
nm = lambda i: (rows[i].get('header') or '')[:42] if i is not None else None
for r in out[:6]:
    print(r['case'], r['template'], '| hub:', nm(r['hub']), '| erring:', nm(r['erring']), '| correct:', [nm(x) for x in r['correct_side']][:3])
