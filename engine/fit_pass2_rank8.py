#!/usr/bin/env python3
"""Pass 2, rank8: Delta_pair residuals against the frozen Pass-1 posterior: the full refit
for the combined rescore (decision 121, gate 2; decision 122).

Role: one Delta per (student, teacher, axis) from the critics' PAIR-scoped verdicts
(«ثقة في غير الزهري», ...). eta_eff = eta + Delta with Delta ~ N(0, 1). eta is integrated over the
student's Pass-1 posterior. Each verdict's likelihood uses that critic's Pass-1 alpha and beta and the
cutpoints, under the same epsilon-contaminated GRM as Pass 1.

Changes from rank7 (which ran on v44e_clean + graph_e3 + ent19, selectively merged into rank5b):
- table tahdhib_merged_v49ksc.jsonl (E2). Row index = uid. v44e_clean is a row-for-row prefix of it,
  so uids keep their meaning. Tombstoned rows (merged_into) are skipped as students and redirected
  as teachers.
- graph_v49g4.jsonl replaces graph_e3.jsonl (rows, teachers and students as uids).
- Pass 1 is fit_pass1_ent21: beta = 0 for every critic (ruling 121).
- entity_map_v5 is dropped. On v49ksc no PAIR group carries a scope_teacher_id, so a teacher is
  resolved by name: the alias token index over live headers, the round-49 relational-qualifier
  guard, and graph adjacency (+3 if the candidate is one of the student's g4 teachers). On the
  1,053 Taqrib-joined rows and the glossary / pointer / chunk rows, rank7's matcher misbound often.
  A hand audit of the changed (student, axis) resolutions against rank5b led to six rule repairs:
  (i) Only the NAME part of a header is matched. Entry numbers, leading sigla and «تمييز» are
  dropped, and the header is cut at the first «عن / روى / أخو / أخي / والد / قال / يقال / له ...».
  Before this, «يحيى بن سعيد الأنصاري» bound to his brother Sa'd (10146, «... أخو يحيى»).
  (ii) A «X بن Y» scope keeps only the candidates whose own name opens with the same ism and
  father («عبد الله», «أبي كثير» count as one name), when any candidate does. Before this,
  «محمد بن مسلم بن شهاب» bound to al-Zuhri's nephew, and «جابر بن سمرة» to Junada b. Salm.
  This filter replaces rank7's head-sequence bonus, which compared 3 raw tokens and so never
  fired on a numbered backbone header. An ism + nisba / laqab scope («سليمان الأعمش») is not filtered.
  (iii) Identity-anchored rows come first: a row with a Tahdhib entry number or a Taqrib join.
  An unanchored glossary, pointer or «X. عن: رجل» chunk row is kept only when no candidate is
  anchored. Before this, «يحيى بن أبي كثير» bound to «يحيى بن أبي كثير أيضا. حدثني رجل ...».
  (iv) Attested rows (any g4 edge) come next, in the same way.
  (v) Leading relational words in the scope («أبيه», «مولاه», «جده», ...) are dropped.
  (vi) Ties go to the better-attested row (g4 degree), then the lowest uid. rank7 took set order.
  Measured: rank5b binds 19 (student, teacher) pairs onto unanchored rows and rank8 binds 3. On
  «X بن Y» scopes the ism + father agreement is 74/113 for rank5b and 122/135 for rank8. Repair (ii)
  enforces part of that metric, so the hand audit (decision 122, D7) is the evidence. Known
  residual: an article mismatch («الحجاج بن أرطاة» vs a header «حجاج») is not bridged.
- Full refit: every pair is re-estimated, and no rank5 records are carried over.
- The Bradley-Terry comparatives stay frozen at rank5. pass2_bt_rank5.json has no downstream
  reader (only bt_bind_rank5.py writes it).
Inputs (cwd): tahdhib_merged_v49ksc.jsonl, graph_v49g4.jsonl, fit_pass1_ent21_params.json,
fit_pass1_ent21_posteriors.json. Output (cwd): pass2_delta_pair_rank8.jsonl.
Canaries printed (CONTRIBUTING.md): Sufyan ibn Husayn (2156) -> al-Zuhri, Ma'mar -> al-Zuhri, and
Qatada's scoped table.
"""
import json, time
import numpy as np
from scipy.special import expit

t0 = time.time()
rows = [json.loads(l) for l in open('tahdhib_merged_v49ksc.jsonl', encoding='utf-8')]
_merged = {i: r['merged_into'] for i, r in enumerate(rows) if r.get('merged_into') is not None}
def _um(i):
    seen = set()
    while i in _merged and i not in seen:
        seen.add(i); i = _merged[i]
    return i
_n_digit = [0]
def teacher_entity(tkey):
    """A numeric scope id is a uid on v49ksc (none occur on this table; counted)."""
    _n_digit[0] += 1
    t = int(tkey)
    return _um(t) if 0 <= t < len(rows) else None
# scope teachers are NAMES in the groups: resolve via alias index over
# live entity rows, preferring the student's graph teachers.
import re as _re, unicodedata as _ud
def _norm(s):
    s = _ud.normalize('NFKD', s or '')
    s = ''.join(c for c in s if not _ud.combining(c))
    for a, b in {'إ':'ا','أ':'ا','آ':'ا','ة':'ه','ى':'ي','ؤ':'و','ئ':'ي'}.items(): s = s.replace(a, b)
    return _re.sub(r'\s+', ' ', _re.sub(r'[^\w\s]', ' ', s)).strip()
# Name part of a header (rank8). Headers carry more than the name: the entry number,
# «تمييز», «عن: ...» lists and relational tails («أخو يحيى», «ابن أخت سعيد بن جبير»). Matching on
# those bound «يحيى بن سعيد الأنصاري» to his brother Sa'd (10146) and «سعيد بن جبير» to a
# chapter chunk (604). Keep only the tokens before the first relational / list word;
# drop digit-bearing tokens and «تمييز».
_CUT = {'عن', 'روي', 'اخو', 'اخي', 'اخت', 'والد', 'زوج', 'قال', 'وقال', 'يقال', 'ويقال', 'له', 'راي', 'غير'}
def _name_toks(h):
    out = []
    for t in _norm(h).split():
        if any(c.isdigit() for c in t) or t == 'تمييز':
            continue
        if not out and len(t) <= 2 and t != 'ام':     # leading sigla «ع», «خ م د», «قد», «خت»
            continue
        if t in _CUT:
            break
        out.append(t)
    return out
_NT = [_name_toks(_r.get('header') or '') for _r in rows]
_tok2ent = {}
for _i, _r in enumerate(rows):
    if _i in _merged:
        continue
    for _t in set(_NT[_i]):
        if len(_t) >= 3 and _t not in ('بن', 'ابن', 'ابو'):
            _tok2ent.setdefault(_t, set()).add(_i)
_teachers_of, _deg = {}, {}
for l in open('graph_v49g4.jsonl', encoding='utf-8'):
    g = json.loads(l)
    _teachers_of[g['row']] = set(g['teachers'])
    _deg[g['row']] = len(g['teachers']) + len(g['students'])
_ANCH = [bool(str(_r.get('entry') or '').strip()) or bool((_r.get('taqrib') or {}).get('no')) for _r in rows]
_REL_LEAD = {'ابيه', 'مولاه', 'جده', 'اخيه', 'امه', 'خاله', 'عمه'}
_COMP = {'عبد', 'عبيد', 'ابي', 'ابو', 'ام'}
def _nasab(tt):
    """ism, father, ...: 'عبد/عبيد/أبي/أبو/أم' joined to the next token; بن / ابن dropped."""
    out, i = [], 0
    while i < len(tt):
        t = tt[i]
        if t in ('بن', 'ابن'):
            i += 1; continue
        if t in _COMP and i + 1 < len(tt):
            out.append(t + ' ' + tt[i + 1]); i += 2; continue
        out.append(t); i += 1
    return out
def teacher_by_name(name, student_ent):
    nt = _norm(name).split()
    while nt and nt[0] in _REL_LEAD:           # «أبيه زياد بن أنعم», «مولاه القاسم ...» (rank8)
        nt = nt[1:]
    toks = [t for t in nt if len(t) >= 3 and t not in ('بن', 'ابن', 'ابو', 'خاله', 'عمه')]
    if not toks:
        return None
    cand = None
    for t in toks:
        s = _tok2ent.get(t, set())
        cand = set(s) if cand is None else (cand & s or cand)
    if not cand:
        return None
    # rank8 (b): «X بن Y» names an ism and a father. Keep the candidates whose own name
    # opens with the same ism and father (compounds «عبد الله», «أبي كثير» joined), when any does.
    # An ism + nisba / laqab scope («سليمان الأعمش») gets no such filter.
    if len(nt) >= 3 and nt[1] in ('بن', 'ابن') or (len(nt) >= 4 and nt[0] in _COMP and nt[2] in ('بن', 'ابن')):
        want = _nasab(nt)[:2]
        fm = {u for u in cand if _nasab(_NT[u])[:2] == want}
        if fm:
            cand = fm
    # rank8 (a): identity-anchored, attested narrators first. A row with neither a Tahdhib entry
    # number nor a Taqrib join (a glossary, pointer or «X. عن: رجل» chunk) is kept only when no
    # candidate is anchored. Then a row with no g4 edge is kept only when no candidate has one.
    anc = {u for u in cand if _ANCH[u]}
    if anc:
        cand = anc
    att = {u for u in cand if _deg.get(u, 0) > 0}
    if att:
        cand = att
    teach = _teachers_of.get(student_ent, set())
    def sc(u):
        return (3.0 if u in teach else 0.0) + len(set(_NT[u]) & set(toks))
    # round-49 (Ma'mar audit): relational-qualifier guard. A scope like
    # 'Abd Allah b. Muslim b. Shihab, brother of al-Zuhri' must bind the brother
    # (entity exists), never the famous relative named in the qualifier.
    name_toks = _norm(name).split()
    if 'اخي' in name_toks or 'اخو' in name_toks:
        first2 = [t for t in toks if len(t) >= 3][:2]
        cand = {u for u in cand
                if [t for t in _NT[u] if len(t) >= 3 and t not in ('بن', 'ابن', 'ابو')][:2] == first2}
        if not cand:
            return None
    # rank7's head-sequence bonus is replaced by filter (b). Ties go to the better-attested
    # row (g4 degree), then to the lowest uid.
    return min(cand, key=lambda u: (-sc(u), -_deg.get(u, 0), u))
par = json.load(open('fit_pass1_ent21_params.json', encoding='utf-8'))
post = json.load(open('fit_pass1_ent21_posteriors.json', encoding='utf-8'))
post_by_key = {o['entry'] + '|' + o['header'][:20]: o for o in post}
EPS = 0.05
DG = np.arange(-4.0, 4.01, 0.1)

def delta_axis(axis, name):
    P = par[name]
    cut = P['cutpoints']
    crits = P['critics']
    n_levels = len(cut) + 1
    cuts_ext = np.concatenate([[-np.inf], cut, [np.inf]])
    results = []
    skipped = 0
    for ei, r in enumerate(rows):
        if ei in _merged:
            continue
        key = str(r.get('entry')) + '|' + (r.get('header') or '')[:20]
        o = post_by_key.get(key)
        if o is None or f'{name}_mean' not in o:
            continue
        mu, sd = o[f'{name}_mean'], max(o[f'{name}_sd'], 0.15)
        eta_grid = np.arange(mu - 3 * sd, mu + 3 * sd + 1e-9, 0.1)
        eta_w = np.exp(-0.5 * ((eta_grid - mu) / sd) ** 2)
        eta_w /= eta_w.sum()
        by_teacher = {}
        for g in r.get('groups', []):
            if g.get('scope_kind') != 'PAIR' or not g.get('grm_eligible'):
                continue
            y = g.get('obs_2d', [None, None])[axis]
            if y is None or g['critic'] not in crits:
                continue
            tkey = g.get('scope_teacher_id') or g.get('scope_teacher')
            te = teacher_entity(tkey) if tkey and str(tkey).isdigit() else None
            if te is None and tkey:
                te = teacher_by_name(str(tkey), ei)
            if te is None:
                skipped += 1
                continue
            by_teacher.setdefault(te, []).append((g['critic'], int(y), float(g.get('fit_weight', 1.0))))
        for te, obs in sorted(by_teacher.items()):
            # posterior over Delta: eta_eff = eta + Delta ; integrate eta by its grid weights
            loglik = np.zeros(len(DG))
            for ck, y, w in obs:
                cp = crits[ck]
                a, b = cp['alpha'], cp['beta']
                eff = eta_grid[None, :] + DG[:, None]          # D x E
                A = cuts_ext[y + 1] - b - a * eff
                Bm = cuts_ext[y] - b - a * eff
                Pr = np.clip(expit(A) - expit(Bm), 0.0, 1.0)
                Prob = (1 - EPS) * Pr + EPS / n_levels
                loglik += w * (np.log(Prob) * eta_w[None, :]).sum(axis=1)
            logpost = loglik - 0.5 * DG ** 2                    # Delta ~ N(0, 1)
            pw = np.exp(logpost - logpost.max())
            pw /= pw.sum()
            dmean = float((pw * DG).sum())
            dsd = float(np.sqrt((pw * (DG - dmean) ** 2).sum()))
            results.append({'entry': str(r.get('entry')), 'header': r.get('header'),
                            'student_uid': ei, 'teacher_uid': int(te),
                            'teacher': str(te), 'axis': name, 'n_obs': len(obs),
                            'delta_mean': round(dmean, 3), 'delta_sd': round(dsd, 3)})
    return results, skipped

dres = []
for axis, name in ((0, 'hon'), (1, 'mem')):
    rr, sk = delta_axis(axis, name)
    dres += rr
    print(f'[delta {name}] pairs fitted: {len(rr)} (skipped unbound: {sk})')
print('numeric scope ids seen:', _n_digit[0])
with open('pass2_delta_pair_rank8.jsonl', 'w', encoding='utf-8') as f:
    for d in dres:
        f.write(json.dumps(d, ensure_ascii=False) + '\n')
def hdr(u): return (rows[u].get('header') or '')[:34]
zuhri = [i for i, r in enumerate(rows) if i not in _merged and 'محمد بن مسلم بن عبيد الله بن عبد الله بن شهاب' in (r.get('header') or '')]
print('al-Zuhri uid(s):', zuhri)
for d in dres:
    if d['student_uid'] == 2156 or (d['teacher_uid'] in zuhri and 'معمر بن راشد' in (d['header'] or '')):
        print('CANARY', d['student_uid'], hdr(d['student_uid']), '->', d['teacher_uid'], hdr(d['teacher_uid']), d['axis'], d['delta_mean'], d['delta_sd'], d['n_obs'])
qat = [i for i, r in enumerate(rows) if i not in _merged and 'قتادة بن دعامة' in (r.get('header') or '')[:40]]
print('Qatada uid(s):', qat)
for d in sorted((d for d in dres if d['teacher_uid'] in qat and d['axis'] == 'mem'), key=lambda d: -d['delta_mean']):
    print('QATADA', d['student_uid'], hdr(d['student_uid']), d['delta_mean'], d['delta_sd'], d['n_obs'])
neg = sorted(dres, key=lambda d: d['delta_mean'])[:5]
print('most negative deltas:', [(d['header'][:24], hdr(d['teacher_uid'])[:18], d['axis'], d['delta_mean']) for d in neg])
print('total time', round(time.time() - t0), 's')
