"""Rank 1, step 1d (v3): bind extracted Daraqutni records to v48e entities.
Hub resolution order: (1) direct bind of the hub mention; (2) STRUCTURAL —
the common graph teacher of the context-free bound erring/correct parties,
filtered to headers sharing the hub mention's tokens. Agreement required
when both fire with votes<3. Thiqa filter per Gemini's guardrail."""
import json, re, hashlib
from collections import Counter
from daraq_bind import bind, rows, graph, STUDENTS, DEATHS, toks, HDR_TOKS, NAME_TOKS, _bind_inner
import re as _re
def frag(i):
    h = rows[i].get('header') or ''
    return (not _re.match(r'\s*[٠-٩0-9]+\s*-', h)) and ('عن:' in h or 'حدثنا' in h or 'روى عنه' in h)
def bind_party(name, hub=None):
    e, sc, top = bind(name, hub=hub)
    if e is not None and frag(e):
        for s2, i2 in top:
            if not frag(i2): return i2
        _, _, top2 = _bind_inner(name, hub)
        for s2, i2 in top2:
            if not frag(i2): return i2
    return e

GE6 = {}
for l in open('graph_e6.jsonl', encoding='utf-8'):
    g = json.loads(l); GE6[g['row']] = g
L3TEACH = {}
for l in open('layer3_edges_ent12.jsonl', encoding='utf-8'):
    e = json.loads(l)
    u, v = e.get('student_uid'), e.get('teacher_uid')
    if u is not None and v is not None:
        L3TEACH.setdefault(u, set()).add(v)
cases = {c['case']: c for c in (json.loads(l) for l in open('daraqutni_cases.jsonl', encoding='utf-8'))}
extr = [json.loads(l) for l in open('daraqutni_extracted.jsonl', encoding='utf-8')]
post = json.load(open('fit_pass1_ent12_posteriors.json', encoding='utf-8'))
by_key = {(r.get('entry'), (r.get('header') or '')[:20]): i for i, r in enumerate(rows)}
POST = {}
for p in post:
    i = by_key.get((p.get('entry'), (p.get('header') or '')[:20]))
    if i is not None: POST[i] = p

GRADE_GOOD = ('ثقه', 'ثبت', 'حجه', 'صدوق', 'لا باس', 'امام', 'حافظ')
GRADE_BAD = ('ضعيف', 'متروك', 'كذاب', 'وضاع', 'متهم', 'منكر الحديث', 'واهي')
def thiqa_class(i):
    p = POST.get(i)
    if p and p.get('mem_mean') is not None:
        return p['mem_mean'] >= -0.5
    tq = (((rows[i].get('taqrib') or {}).get('name') or '')[:220]).replace('ة', 'ه')
    if any(g in tq for g in GRADE_BAD): return False
    return any(g in tq for g in GRADE_GOOD)

stats = Counter(); frozen = []
for r in extr:
    stats['extracted'] += 1
    # parties context-free
    err0 = bind_party(r['erring_name'])
    corr0 = []
    for nm in r['correct_names']:
        e = bind_party(nm)
        if e is not None and e not in corr0: corr0.append(e)
    parties = ([err0] if err0 is not None else []) + corr0
    # structural hub: union vote over graph_rank2 + graph_e6 + layer3 teachers
    hub_struct = None; votes = 0
    if parties:
        cnt = Counter()
        for e in parties:
            ts = set(graph.get(e, {}).get('teachers', [])) | set(GE6.get(e, {}).get('teachers', []))
            for t in ts: cnt[t] += 1
        core = [t for t in toks(r['hub_name']) if t not in ('بن', 'ابن', 'ابو', 'ام')]
        _, _, mtop = _bind_inner(r['hub_name'])
        mcands = {i for _, i in mtop}
        ranked = [(t, v) for t, v in cnt.most_common(8)
                  if any(tok in NAME_TOKS[t] for tok in core) and (t in mcands or v >= 3)]
        if ranked and ranked[0][1] >= 2:
            hub_struct, votes = ranked[0]
            stats['struct_votes_' + str(min(votes, 5))] += 1
    hub_direct, _, _ = bind(r['hub_name'])
    hub = None; hub_how = None
    if hub_direct is not None and hub_struct is not None and hub_direct != hub_struct:
        # adjudicate: does any party attest the direct candidate as teacher?
        dvotes = sum(1 for e in parties if hub_direct in set(graph.get(e, {}).get('teachers', [])) | set(GE6.get(e, {}).get('teachers', [])))
        if dvotes >= 1: hub, hub_how = hub_direct, 'direct_attested'
        elif votes >= 2: hub, hub_how = hub_struct, 'structural_over_direct'
        else: stats['hub_conflict'] += 1; continue
    elif hub_struct is not None and (hub_direct is None or hub_direct == hub_struct):
        hub, hub_how = hub_struct, ('agree' if hub_direct == hub_struct else 'structural')
    elif hub_direct is not None: hub, hub_how = hub_direct, 'direct'
    if hub is None: stats['hub_unbound'] += 1; continue
    stats['hub_' + hub_how] += 1
    # parties with hub context
    err = bind_party(r['erring_name'], hub=hub)
    if err is None: err = err0
    if err is None or err == hub: stats['err_unbound'] += 1; continue
    corr = []
    for nm in r['correct_names']:
        e = bind_party(nm, hub=hub)
        if e is None:
            e = next((x for x in corr0 if x not in corr), None)
        if e is not None and e != hub and e != err and e not in corr: corr.append(e)
    if not corr: stats['corr_unbound'] += 1; continue
    student = err in STUDENTS.get(hub, set())
    era = (DEATHS[err] and DEATHS[hub] and -10 <= DEATHS[err] - DEATHS[hub] <= 130)
    unverified = (not DEATHS[err] or not DEATHS[hub])
    if not (student or era or unverified): stats['err_not_student'] += 1; continue
    if not thiqa_class(err): stats['err_not_thiqa'] += 1; continue
    if not any(thiqa_class(e) for e in corr): stats['corr_not_thiqa'] += 1; continue
    stats['frozen'] += 1
    frozen.append({'case': r['case'], 'hub': hub, 'erring': err, 'correct_side': corr,
                   'hub_how': hub_how, 'hub_name': r['hub_name'], 'erring_name': r['erring_name'],
                   'correct_names': r['correct_names'], 'verdict_quote': r['verdict_quote'],
                   'question': cases[r['case']]['question'], 'answer': cases[r['case']]['answer']})
print(stats)
with open('daraqutni_eval_frozen.jsonl', 'w', encoding='utf-8') as f:
    for r in frozen: f.write(json.dumps(r, ensure_ascii=False) + '\n')
h = hashlib.sha256(open('daraqutni_eval_frozen.jsonl', 'rb').read()).hexdigest()
man = {'frozen_cases': len(frozen), 'sha256': h, 'pool': '779 classifier cases from 4059 segmented',
       'extracted': len(extr),
       'criteria': 'hub resolved (direct/structural/agreement), erring+>=1 correct bound, erring graph-student or era-plausible vs hub (or era unverifiable), erring thiqa-class (ent12 mem_mean >= -0.5 or Taqrib grade), >=1 correct thiqa-class',
       'note': 'Frozen BEFORE any variant-diffing code was written or tuned (Gemini round-82 guardrail 1).'}
json.dump(man, open('daraqutni_eval_manifest.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('manifest sha:', h[:16], 'cases:', len(frozen))
