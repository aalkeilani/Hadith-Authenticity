"""Rank 1, step 1c (v3): corrected case model.
Hub = the narrator the ANSWER disputes over (يرويه X، واختلف عنه).
Hub's downstream teacher (from the answer's own route) disambiguates the hub.
Erring party determined by where the verdict lands:
  template A: sawab list named + وخالفهم DISS + wahm in DISS segment -> DISS errs
  template B: وخالفه DISS + الصحيح/الصواب in DISS segment -> first-route narrator errs
Emits (hub, erring, correct_side) triples."""
import json, re
from collections import Counter
from daraq_bind import bind, rows

cases = [json.loads(l) for l in open('daraqutni_cases.jsonl', encoding='utf-8')]
HUBA = re.compile(r'(?:يرويه|رواه|حدث به|يحدث به)\s+([^،؛.\n]{3,60}?)(?:،|؛|\s+واختلف)')
ROUTE_AFTER_HUB = re.compile(r'عن\s+([^،؛.\n]{3,60}?)\s+عن\s+([^،؛.\n]{3,60})')
SAWAB_AFTER = re.compile(r'على الصواب[:\s]+([^؛\n]{5,260}?)(?:فرووه|فرواه|وخالف|؛|وهو (?:الصحيح|الصواب))')
SAWAB_BEFORE = re.compile(r'(?:فرواه|فروي|رواه)\s+([^؛.\n]{5,220}?)على الصواب')
DISS = re.compile(r'(?:وخالفهم|وخالفه|وخالف)\s+([^،؛.\n]{3,60})')
FIRST_ROUTE = re.compile(r'(?:فرواه|فروي|رواه|حدث به)\s+([^،؛.\n]{3,60})')
WAHM = re.compile(r'ووهم|وهم فيه|وهم في|وهم|فاخطا|اخطا|غلط')
SAHIH = re.compile(r'وهو الصحيح|وهو الصواب|والمحفوظ|وهو المحفوظ|اشبه بالصواب|وهو اشبه')
NAME_SPLIT = re.compile(r'،|\s+و\s+|؛')

def split_names(span):
    out = []
    for p in NAME_SPLIT.split(span or ''):
        p = p.strip(' .،؛:و')
        if 3 <= len(p) <= 48 and not any(w in p for w in ('حديث', 'النبي', 'رسول', 'الصواب')):
            out.append(p)
    return out

def bind_first(names, hub):
    for nm in names:
        e, sc, _ = bind(nm, hub=hub)
        if e is not None and e != hub: return e, nm
    return None, None

stats = Counter(); out = []
for c in cases:
    a = c['answer']
    stats['total'] += 1
    mh = HUBA.search(a)
    if not mh: stats['no_hub_span'] += 1; continue
    hub_span = mh.group(1).strip()
    # downstream teacher hint from a route sentence: «عن <hub-ish>، عن <T>»
    hint = None
    mr = ROUTE_AFTER_HUB.search(a)
    if mr and (hub_span.split()[0] in mr.group(1) or mr.group(1).split()[0] in hub_span):
        hint, _, _ = bind(mr.group(2).strip())
    hub_ent, _, _ = bind(hub_span, teacher_hint=hint)
    if hub_ent is None: stats['hub_unbound'] += 1; continue
    stats['hub_bound'] += 1
    # correct-side (sawab) list
    sawab_ents = []
    ms = SAWAB_AFTER.search(a) or SAWAB_BEFORE.search(a)
    if ms:
        for nm in split_names(ms.group(1)):
            e, sc, _ = bind(nm, hub=hub_ent)
            if e is not None and e != hub_ent and e not in sawab_ents: sawab_ents.append(e)
    if re.search(r'رواه الحفاظ|رواه الثقات', a): stats['huffaz_unnamed'] += 1
    # dissenter
    md = DISS.search(a)
    if not md: stats['no_diss_span'] += 1; continue
    diss_ent, diss_nm = bind_first(split_names(md.group(1)), hub_ent)
    if diss_ent is None: stats['diss_unbound'] += 1; continue
    seg = a[md.start():md.start() + 600]
    if WAHM.search(seg) and diss_ent not in sawab_ents:
        erring, correct, tmpl = diss_ent, sawab_ents, 'A_dissenter_errs'
    elif SAHIH.search(seg) or (sawab_ents and diss_ent in sawab_ents):
        # khalif side is the correct one; the first route errs
        mf = FIRST_ROUTE.search(a)
        fe, _ = bind_first(split_names(mf.group(1)), hub_ent) if mf else (None, None)
        if fe is None or fe == diss_ent: stats['inverted_no_first'] += 1; continue
        erring, correct, tmpl = fe, [diss_ent] + [e for e in sawab_ents if e != fe], 'B_first_route_errs'
    else:
        stats['no_verdict'] += 1; continue
    if not correct: stats['no_correct_side'] += 1; continue
    stats['records'] += 1
    out.append({'case': c['case'], 'hub': hub_ent, 'erring': erring, 'correct_side': correct,
                'template': tmpl, 'question': c['question'], 'answer': a})
print(stats)
with open('daraqutni_candidates.jsonl', 'w', encoding='utf-8') as f:
    for r in out: f.write(json.dumps(r, ensure_ascii=False) + '\n')
nm = lambda i: (rows[i].get('header') or '')[:40] if i is not None else None
for r in out[:4]:
    print(r['case'], r['template'], '| hub:', nm(r['hub']), '| erring:', nm(r['erring']), '| correct:', [nm(x) for x in r['correct_side']])
