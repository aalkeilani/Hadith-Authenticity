"""Rank 1, step 1c (v4): hub resolved structurally.
Sawab names bind context-free (full names bind well); the hub is their
common graph teacher, verified against the answer's hub span. Dissenter
via template A (sawab + khalif + wahm) or tightened template B."""
import json, re
from collections import Counter
from daraq_bind import bind, rows, graph, _bind_inner

cases = [json.loads(l) for l in open('daraqutni_cases.jsonl', encoding='utf-8')]
HUBA = re.compile(r'(?:يرويه|رواه|حدث به|يحدث به)\s+([^،؛.\n]{3,60}?)(?:،|؛|\s+واختلف)')
SAWAB_AFTER = re.compile(r'على الصواب[:\s]+([^؛\n]{5,300}?)(?:فرووه|فرواه|وخالف|؛|وهو (?:الصحيح|الصواب))')
SAWAB_BEFORE = re.compile(r'(?:فرواه|فروي|رواه)\s+([^؛.\n]{5,220}?)على الصواب')
DISS = re.compile(r'(?:وخالفهم|وخالفه|وخالف)\s+([^،؛.\n]{3,60})')
WAHM = re.compile(r'ووهم|وهم فيه|وهم في|وهم|فاخطا|اخطا|غلط')
SAHIH = re.compile(r'وهو الصحيح|وهو الصواب|وهو المحفوظ|وهو اشبه')
NAME_SPLIT = re.compile(r'،|\s+و\s+|؛')
FRONT = re.compile(r'رسالتي|نشأته|المشرف على|تراجم لكل')

def split_names(span):
    out = []
    for p in NAME_SPLIT.split(span or ''):
        p = p.strip(' .،؛:و')
        if 3 <= len(p) <= 48 and not any(w in p for w in ('حديث', 'النبي', 'رسول', 'الصواب')):
            out.append(p)
    return out

stats = Counter(); out = []
for c in cases:
    a = c['answer']
    stats['total'] += 1
    if FRONT.search(a[:400]): stats['front_matter'] += 1; continue
    # 1) sawab names, context-free
    sawab_ents = []
    ms = SAWAB_AFTER.search(a) or SAWAB_BEFORE.search(a)
    if ms:
        for nm in split_names(ms.group(1)):
            e, sc, _ = bind(nm)
            if e is not None and e not in sawab_ents: sawab_ents.append(e)
    # 2) hub: common teacher of sawab narrators, verified vs hub span
    hub_ent = None
    mh = HUBA.search(a)
    span_cands = []
    if mh:
        _, _, top = _bind_inner(mh.group(1).strip())
        span_cands = [i for _, i in top]
        e0, _, _ = bind(mh.group(1).strip())
        if e0 is not None: hub_ent = e0
    if sawab_ents:
        cnt = Counter()
        for e in sawab_ents:
            for t in graph.get(e, {}).get('teachers', []): cnt[t] += 1
        if cnt:
            common, votes = cnt.most_common(1)[0]
            if votes >= 2 and (hub_ent is None or common in span_cands or votes >= 3):
                if hub_ent is not None and common != hub_ent and votes < 3:
                    stats['hub_conflict'] += 1
                else:
                    hub_ent = common
    if hub_ent is None: stats['no_hub'] += 1; continue
    stats['hub'] += 1
    sawab_ents = [e for e in sawab_ents if e != hub_ent]
    # rebind sawab single-token leftovers with hub context is skipped by design
    md = DISS.search(a)
    if not md: stats['no_diss'] += 1; continue
    diss_ent = None
    for nm in split_names(md.group(1)):
        e, sc, _ = bind(nm, hub=hub_ent)
        if e is not None and e != hub_ent: diss_ent = e; break
    if diss_ent is None: stats['diss_unbound'] += 1; continue
    seg = a[md.start():md.start() + 600]
    if WAHM.search(seg) and diss_ent not in sawab_ents:
        if not sawab_ents: stats['A_no_sawab'] += 1; continue
        out.append({'case': c['case'], 'hub': hub_ent, 'erring': diss_ent, 'correct_side': sawab_ents,
                    'template': 'A', 'question': c['question'], 'answer': a})
        stats['A'] += 1
    elif SAHIH.search(a[md.start():md.start() + 200]):
        pre = a[:md.start()]
        mf = list(re.finditer(r'(?:فرواه|فروي|رواه|حدث به)\s+([^،؛.\n]{3,60})', pre))
        fe = None
        if mf:
            for nm in split_names(mf[-1].group(1)):
                e, sc, _ = bind(nm, hub=hub_ent)
                if e is not None and e != hub_ent and e != diss_ent: fe = e; break
        if fe is None: stats['B_no_first'] += 1; continue
        out.append({'case': c['case'], 'hub': hub_ent, 'erring': fe, 'correct_side': [diss_ent],
                    'template': 'B', 'question': c['question'], 'answer': a})
        stats['B'] += 1
    else:
        stats['no_verdict'] += 1
print(stats)
with open('daraqutni_candidates.jsonl', 'w', encoding='utf-8') as f:
    for r in out: f.write(json.dumps(r, ensure_ascii=False) + '\n')
nm = lambda i: (rows[i].get('header') or '')[:40] if i is not None else None
for r in out[:5]:
    print(r['case'], r['template'], '| hub:', nm(r['hub']), '| erring:', nm(r['erring']), '| correct:', [nm(x) for x in r['correct_side']][:3])
