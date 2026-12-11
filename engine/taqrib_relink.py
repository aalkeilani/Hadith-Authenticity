#!/usr/bin/env python3
"""Phase 3 Item 1 Step 1A (Gemini round-95 ruling): re-link Taqrib al-Tahdhib
onto the v49e4 backbone BEFORE the death-date sanitization pass.

Matcher = taqrib_join5 name_tokens/name_score (accept >= 1.0) PLUS an ordered
prefix rule, because parse_taqrib's name field often carries a prose tail
(grade explanations / ضبط notes) that breaks set containment even for CORRECT
attachments (measured: 1,888 of 2,592 score-failures were polluted names, most
of them the right man). Identity rule: the Taqrib name's leading ordered core
(first 4 tokens, ابن->بن) must be a prefix of a row name core (own header or
any member stage1 header).

Precision rules: existing attachment kept iff score>=1.0 OR prefix match;
new attachment iff unique top candidate under either rule; ties unlinked.
Outputs relink map + unlinked-Taqrib manifest (class-(b) pool)."""
import json, re, sys, collections
sys.path.insert(0, '.')
import importlib.util as ilu
spec = ilu.spec_from_file_location('tj5', 'taqrib_join5.py')
tj5 = ilu.module_from_spec(spec); spec.loader.exec_module(tj5)

taq = tj5.parse_taqrib('taqrib_pages.jsonl')
# Phase-3 fix: parse_taqrib sums age clauses into death years, leaves
# elliptical fragments, and misreads tabaqa 12 as 2; override death+tabaqa
# with taqrib_deaths_fix.py output (taqrib_fixed.json).
_fixed = json.load(open('taqrib_fixed.json', encoding='utf-8'))
for t in taq:
    f = _fixed.get(str(t['no']))
    if f:
        t['death'] = f['death']
        t['tabaqa'] = f['tabaqa']
print('taqrib entries:', len(taq), '| with death:', sum(1 for t in taq if t['death']),
      '| with tabaqa:', sum(1 for t in taq if t['tabaqa']))
rows = [json.loads(l) for l in open('tahdhib_merged_v49e4_clean.jsonl', encoding='utf-8')]
s13 = [json.loads(l) for l in open('tahdhib_stage1_v13_raw.jsonl', encoding='utf-8')]

def ordered_core(name):
    toks = [w.strip(' ،:') for w in re.split(r'\s+', name or '')]
    out = []
    for w in toks:
        if len(w) <= 1 or any(c.isdigit() for c in w):
            continue
        w = 'بن' if w == 'ابن' else w
        w = {'أبي': 'أبو', 'أبا': 'أبو'}.get(w, w)
        out.append(w)
    return out

def row_cores(r):
    cores = [ordered_core(tj5.title_name(r.get('header') or ''))]
    for mi in (r.get('member_rows') or []):
        if isinstance(mi, int) and 0 <= mi < len(s13):
            cores.append(ordered_core(tj5.title_name(s13[mi].get('header') or '')))
    return [c for c in cores if c]

def row_tokens(r):
    toks = set()
    for c in row_cores(r):
        toks |= set(c)
    return toks

def nasab(toks):
    """(ism, father, grandfather) from an ordered token list: father is the
    token after the first بن/بنت following the ism; grandfather likewise.
    ضبط glosses between them are skipped naturally by the بن scan."""
    if len(toks) < 3:
        return None
    ism = toks[0]
    father = grandfather = None
    idxs = [j for j, t in enumerate(toks) if t in ('بن', 'بنت')]
    if idxs and idxs[0] <= 2 and idxs[0] + 1 < len(toks):
        father = toks[idxs[0] + 1]
        later = [j for j in idxs if j > idxs[0] + 1]
        if later and later[0] + 1 < len(toks):
            grandfather = toks[later[0] + 1]
    return (ism, father, grandfather)

def prefix_match(taq_name, cores):
    tn = nasab(ordered_core(taq_name))
    if not tn or not tn[1]:
        return False
    for c in cores:
        rn = nasab(c)
        if not rn or not rn[1]:
            continue
        if tn[0] == rn[0] and tn[1] == rn[1]:
            if tn[2] and rn[2] and tn[2] != rn[2]:
                continue
            return True
    return False

def nasab2(toks):
    """(ism, father, grandfather) with compound isms (عبد الرحمن, أبو بكر)."""
    if len(toks) < 3:
        return None
    n_ism = 2 if toks[0] in ('عبد', 'أبو', 'أبي', 'أم') else 1
    ism = ' '.join(toks[:n_ism])
    rest = toks[n_ism:]
    idxs = [j for j, t in enumerate(rest) if t in ('بن', 'بنت')]
    father = grandfather = None
    if idxs and idxs[0] <= 1 and idxs[0] + 1 < len(rest):
        father = rest[idxs[0] + 1]
        later = [j for j in idxs if j > idxs[0] + 1]
        if later and later[0] + 1 < len(rest):
            grandfather = rest[later[0] + 1]
    return (ism, father, grandfather)

def strict_attach(tn, own_nasab, member_nasabs):
    """New attachments must agree on (ism, father) with the row's OWN header
    nasab when it parses (blocks عبد الله بن عمرو attaching to عبد الرحمن بن
    عمرو's shell row on token overlap); otherwise with some member core."""
    if not tn or not tn[1]:
        return False
    pool = [own_nasab] if own_nasab and own_nasab[1] else member_nasabs
    for rn in pool:
        if rn and rn[1] and tn[0] == rn[0] and tn[1] == rn[1]:
            if tn[2] and rn[2] and tn[2] != rn[2]:
                continue
            return True
    return False

taq_toks = [tj5.name_tokens(t['name']) for t in taq]
taq_nasab = [nasab2(ordered_core(t['name'])) for t in taq]
taq_first = []
for t in taq:
    oc = ordered_core(t['name'])
    taq_first.append(oc[0] if oc else '')
by_first = collections.defaultdict(list)
for k, f in enumerate(taq_first):
    if f:
        by_first[f].append(k)

used = {}
decisions = {}
stats = collections.Counter()
ambiguous = []
for i, r in enumerate(rows):
    cores = row_cores(r)
    rtoks = set()
    for c in cores:
        rtoks |= set(c)
    cur = r.get('taqrib')
    if cur:
        sc = tj5.name_score(tj5.name_tokens(cur.get('name')), rtoks)
        if sc >= 1.0 or prefix_match(cur.get('name'), cores):
            for k, t in enumerate(taq):
                if k not in used and t['name'] == cur.get('name') and str(t['no']) == str(cur.get('no')):
                    used[k] = i
                    break
            cur = dict(cur)
            _f = _fixed.get(str(cur.get('no')))
            if _f:
                cur['death'] = _f['death']
                cur['tabaqa'] = _f['tabaqa']
            decisions[i] = {'taqrib': cur, 'action': 'kept', 'score': round(sc, 2)}
            stats['kept'] += 1
            continue
        stats['existing_misjoined'] += 1
    first = cores[0][0] if cores and cores[0] else ''
    own_nasab = nasab2(cores[0]) if cores and cores[0] else None
    member_nasabs = [nasab2(c) for c in cores]
    scored, prefixed = [], []
    for k in by_first.get(first, []):
        if k in used:
            continue
        if not strict_attach(taq_nasab[k], own_nasab, member_nasabs):
            continue
        sc = tj5.name_score(taq_toks[k], rtoks)
        if sc >= 1.0:
            scored.append((sc, k))
        elif prefix_match(taq[k]['name'], cores):
            prefixed.append(k)
    pick = None
    if scored:
        scored.sort(reverse=True)
        if len(scored) == 1 or scored[0][0] > scored[1][0]:
            pick = scored[0][1]
    if pick is None and len(prefixed) == 1:
        pick = prefixed[0]
    if pick is None and (len(scored) > 1 or len(prefixed) > 1):
        ambiguous.append({'row': i, 'header': (r.get('header') or '')[:50]})
        stats['ambiguous_unlinked'] += 1
        decisions[i] = {'taqrib': None, 'action': 'ambiguous'}
        continue
    if pick is not None:
        used[pick] = i
        nt = dict(taq[pick]); nt['codes'] = sorted(taq[pick]['codes']); nt['join_method'] = 'phase3_relink'
        decisions[i] = {'taqrib': nt, 'action': 'replaced' if cur else 'attached'}
        stats['replaced' if cur else 'attached'] += 1
    else:
        decisions[i] = {'taqrib': None, 'action': 'dropped_misjoin' if cur else 'unlinked'}
        stats['dropped_misjoin' if cur else 'unlinked'] += 1

json.dump({str(i): d for i, d in decisions.items()}, open('taqrib_relink_map.json', 'w'), ensure_ascii=False)
unlinked = [taq[k] for k in range(len(taq)) if k not in used]
json.dump(unlinked, open('taqrib_unlinked.json', 'w'), ensure_ascii=False)
json.dump(ambiguous, open('taqrib_relink_ambiguous.json', 'w'), ensure_ascii=False)
cov = lambda key: sum(1 for d in decisions.values() if d['taqrib'] and d['taqrib'].get(key))
print('decisions:', dict(stats))
print('rows with taqrib after relink:', sum(1 for d in decisions.values() if d['taqrib']),
      '| with death:', cov('death'), '| with tabaqa:', cov('tabaqa'))
print('taqrib entries never used (class-b pool):', len(unlinked))
print('ambiguous rows left unlinked:', len(ambiguous))
