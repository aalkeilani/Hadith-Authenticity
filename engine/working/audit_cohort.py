"""Step-0 audit, automated first pass (round 52 queue).

Cohort: the 151 narrators with the largest |residual| between their
fitted memory score (rank-normalized) and their held-out Taqrib grade
(rank-normalized) in the current entity fit. Each is triaged:
  FRAGMENT_SUSPECT  another entity shares the first two name-core tokens
  VERDICT_CONFLICT  pooled eligible verdicts point in opposite directions
  THIN              n_obs <= 1
  GENUINE_DISAGREEMENT?  none of the above
Triage flags are suspicion, not verdicts; the deep audit reads the
underlying verdict text for a sample. Output: audit_cohort151.json.
"""
import json, re, unicodedata
from collections import defaultdict

def norm(s):
    s = unicodedata.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    for a, b in {'إ': 'ا', 'أ': 'ا', 'آ': 'ا', 'ة': 'ه', 'ى': 'ي', 'ؤ': 'و', 'ئ': 'ي'}.items():
        s = s.replace(a, b)
    return re.sub(r'\s+', ' ', s).strip()

GRADE = [('ثقة ثبت', 6), ('ثقة', 5), ('صدوق', 4), ('مقبول', 3), ('لين', 2), ('ضعيف', 1), ('متروك', 0), ('كذاب', 0), ('وضاع', 0), ('مجهول', 2)]

def grade_ord(g):
    if not g:
        return None
    for k, v in GRADE:
        if k in g:
            return v
    return None

def core2(h):
    h = re.sub(r'^\s*[٠-٩0-9]+\s*[-–]\s*', '', h or '')
    h = re.sub(r'^\s*[أ-ي]{1,4}\s*:\s*', '', h)
    toks = [t for t in norm(h).split() if t not in ('بن', 'ابن', 'ابو', 'ام') and len(t) >= 2]
    return tuple(toks[:2])

def main():
    rows = [json.loads(l) for l in open('tahdhib_merged_v35e.jsonl', encoding='utf-8')]
    post = json.load(open('fit_pass1_ent2_posteriors.json', encoding='utf-8'))
    by_header = {(p.get('header') or '').strip(): p for p in post if p.get('mem_mean') is not None}
    scored = []
    for eid, r in enumerate(rows):
        p = by_header.get((r.get('header') or '').strip())
        if not p or p.get('listing_only'):
            continue
        go = grade_ord(p.get('grade_raw'))
        if go is None:
            continue
        scored.append((eid, p, go))
    scored.sort(key=lambda x: x[1]['mem_mean'])
    n = len(scored)
    rank = {eid: i / max(n - 1, 1) for i, (eid, _, _) in enumerate(scored)}
    cohort = sorted(((abs(rank[eid] - go / 6.0), eid, p, go) for eid, p, go in scored), reverse=True)[:151]
    core_count = defaultdict(int)
    for r in rows:
        core_count[core2(r.get('header'))] += 1
    classes, detail = defaultdict(int), []
    for resid, eid, p, go in cohort:
        r = rows[eid]
        flags = []
        if core_count[core2(r.get('header'))] > 1:
            flags.append('FRAGMENT_SUSPECT')
        signs = set()
        for g in [g for g in r.get('groups', []) if g.get('grm_eligible')]:
            o = g.get('obs_2d') or [None, None]
            v = o[1] if o[1] is not None else o[0]
            if v is not None:
                signs.add(1 if v >= 3 else (0 if v == 2 else -1))
        if len(signs) > 1:
            flags.append('VERDICT_CONFLICT')
        if p['n_obs'] <= 1:
            flags.append('THIN')
        classes[flags[0] if flags else 'GENUINE_DISAGREEMENT?'] += 1
        detail.append({'entity': eid, 'resid': round(resid, 3), 'flags': flags, 'n_obs': p['n_obs'],
                       'mem': p['mem_mean'], 'grade': p.get('grade_raw'), 'header': (r.get('header') or '')[:60]})
    print('classification:', dict(classes))
    json.dump(detail, open('audit_cohort151.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
