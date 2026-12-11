#!/usr/bin/env python3
"""Finalize a Stage-1 raw extraction into the artifact of record:
join (blocked/monotonic/global, gender-guarded) -> wild-jump purge ->
anchor sandwich -> plausibility-gated global -> critic canonicalization
(alias merge + joint-list split, provenance only) -> GRM whitelist w/ roles.
Usage: python3 pipeline_finalize.py <raw.jsonl> <out.jsonl>
"""
import json, re, sys, statistics, importlib.util
from collections import Counter, defaultdict

IN_PATH = sys.argv[1] if len(sys.argv) > 1 else 'tahdhib_stage1_v12_raw.jsonl'
OUT_PATH = sys.argv[2] if len(sys.argv) > 2 else 'tahdhib_stage1_final.jsonl'

spec = importlib.util.spec_from_file_location('j5', 'taqrib_join5.py')
j5 = importlib.util.module_from_spec(spec); sys.argv = ['finalize']
spec.loader.exec_module(j5)
spec2 = importlib.util.spec_from_file_location('e12', 'extract13.py')
e12 = importlib.util.module_from_spec(spec2); spec2.loader.exec_module(e12)

taq = j5.parse_taqrib('taqrib_pages.jsonl')
no2idx = {t['no']: i for i, t in enumerate(taq)}
WINDOWS = j5.WINDOWS
CODES = {'خ', 'م', 'د', 'ت', 'س', 'ق', 'ع', '٤', 'خت', 'بخ', 'مد', 'تم', 'سي', 'قي',
         'فق', 'ل', 'ز', 'عس', 'ر', 'قد', 'كن', 'صد', 'عخ', 'ف', 'أ'}

def header_codes(header):
    m = re.match(r'^[٠-٩0-9]+\s*-\s*([^:]{0,24}):', header or '')
    if not m:
        return set()
    return {t for t in re.split(r'[\s,،]+', m.group(1)) if t in CODES}

FEMALE_ISMS = {'أسماء', 'عائشة', 'حفصة', 'فاطمة', 'ميمونة', 'زينب', 'خديجة',
               'سودة', 'صفية', 'جويرية', 'رملة', 'هند', 'ليلى', 'سلمى', 'نائلة',
               'سكينة', 'فاختة', 'حميدة', 'رقيقة', 'عميرة', 'كبشة', 'أميمة',
               'جميلة', 'حبيبة', 'عاتكة', 'مارية', 'بريرة', 'ميمونة'}

def is_female(name):
    toks = (name or '').replace('،', ' ').split()
    if 'بنت' in toks or 'امرأة' in (name or ''):
        return True
    return bool(toks) and toks[0].strip('-:0123456789٠١٢٣٤٥٦٧٨٩ ') in FEMALE_ISMS

toc = {}
for l in open('tahdhib_toc.jsonl', encoding='utf-8'):
    d = json.loads(l)
    m = re.match(r'^\s*([0-9٠-٩]+)\s*-', d['title_text'])
    if m:
        toc[m.group(1).translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))] = d['title_text']
openings = {}
for no, t, text, fn, xr in e12.load_book_hybrid('tahdhib_pages.jsonl', 'tahdhib_toc.jsonl'):
    openings[str(no)] = text.split('روى عن')[0][:700]

rows = [json.loads(l) for l in open(IN_PATH, encoding='utf-8')]
taq_toks = [j5.name_tokens(t['name']) for t in taq]
taq_cores = [j5.core_tokens(t['name']) for t in taq]
taq_female = [is_female(t['name']) for t in taq]
used = set()
methods = Counter()
filtered = 0

def apply_join(r, tq):
    global filtered
    r['taqrib'] = tq
    if tq.get('tabaqa') == 1:
        r['is_sahabi'] = True
    if tq['tabaqa'] and r.get('death_candidates'):
        lo, hi = WINDOWS[tq['tabaqa']]
        lo, hi = lo - 20, hi + 20
        kept, rejected = [], []
        for c in r['death_candidates']:
            v = c['value']
            vlo, vhi = (v if isinstance(v, list) else [v, v])
            if vhi < lo or vlo > hi:
                rejected.append({**c, 'reason': 'outside tabaqa window'})
                filtered += 1
            else:
                kept.append(c)
        r['death_candidates'] = kept
        r['death_rejected'] = rejected
        if kept:
            pts = []
            for c in kept:
                pts.extend(c['value'] if isinstance(c['value'], list) else [c['value']])
            r['death'] = [min(pts), max(pts)] if min(pts) != max(pts) else pts[0]
        else:
            r['death'] = None

info = []
for r in rows:
    tname = j5.title_name(toc.get(str(r['entry'])) or r.get('header', ''))
    ttoks = j5.name_tokens(tname) | j5.name_tokens(openings.get(str(r['entry']), ''))
    info.append({'r': r, 'tname': tname, 'ttoks': ttoks,
                 'core': j5.core_tokens(tname), 'hcodes': header_codes(r.get('header', '')),
                 'female': is_female(tname)})

def score(k, inf):
    if taq_female[k] != inf['female']:
        return 0.0
    return max(j5.name_score(taq_toks[k], inf['ttoks']),
               j5.name_score(taq_cores[k], inf['core']))

# pass 1: blocked on (first letter, code set)
blocks = defaultdict(list)
for k, t in enumerate(taq):
    blocks[(t['name'].split()[0][:1] if t['name'].split() else '', frozenset(t['codes']))].append(k)
for inf in info:
    r = inf['r']
    if r.get('taqrib'):
        continue
    key = (inf['tname'].split()[0][:1] if inf['tname'].split() else '', frozenset(inf['hcodes']))
    best_k, best_sc = None, 0.0
    for k in blocks.get(key, []):
        if k in used:
            continue
        sc = score(k, inf)
        if sc > best_sc:
            best_k, best_sc = k, sc
    if best_k is not None and best_sc >= 1.0:
        used.add(best_k); methods['blocked'] += 1; apply_join(r, taq[best_k])

# pass 2: global over unused
for inf in info:
    r = inf['r']
    if r.get('taqrib'):
        continue
    best_k, best_sc = None, 0.0
    for k in range(len(taq)):
        if k in used:
            continue
        sc = score(k, inf)
        if sc > best_sc:
            best_k, best_sc = k, sc
    if best_k is not None and best_sc >= 1.0:
        used.add(best_k); methods['global'] += 1; apply_join(r, taq[best_k])

# pass 3: wild-jump purge (deviation from local anchor median)
joined = [(i, no2idx[r['taqrib']['no']]) for i, r in enumerate(rows)
          if r.get('taqrib') and r['taqrib']['no'] in no2idx]
tis = [t for _, t in joined]
purged = 0
for j, (ri, ti) in enumerate(joined):
    neigh = tis[max(0, j - 10):j] + tis[j + 1:j + 11]
    med = statistics.median(neigh) if neigh else ti
    if abs(ti - med) > 250:
        rows[ri]['taqrib_purged'] = rows[ri]['taqrib']
        rows[ri]['taqrib'] = None
        used.discard(ti)
        purged += 1
print(f'wild-jump purged: {purged}')

# pass 4: sandwich between surviving anchors
anchors = sorted([(i, no2idx[r['taqrib']['no']]) for i, r in enumerate(rows) if r.get('taqrib')])
for i, inf in enumerate(info):
    r = inf['r']
    if r.get('taqrib'):
        continue
    prev_a = max([a for a in anchors if a[0] < i], default=None)
    next_a = min([a for a in anchors if a[0] > i], default=None)
    if prev_a is None or next_a is None:
        continue
    lo_t, hi_t = prev_a[1] + 1, next_a[1] - 1
    if hi_t - lo_t > 8 or hi_t < lo_t:
        continue
    best_k, best_sc = None, 0.0
    for k in range(lo_t, hi_t + 1):
        if k in used:
            continue
        sc = score(k, inf)
        codematch = len(inf['hcodes'] & set(taq[k]['codes'])) >= 1 if inf['hcodes'] else False
        first_eq = (inf['tname'].split()[:1] == taq[k]['name'].split()[:1])
        if (sc >= 0.75) or (codematch and (sc >= 0.45 or first_eq)):
            if sc > best_sc:
                best_k, best_sc = k, sc
    if best_k is not None:
        used.add(best_k); methods['sandwich'] += 1
        apply_join(r, taq[best_k])
        anchors.append((i, best_k)); anchors.sort()

# pass 5: plausibility-gated global for leftovers
anchor_tis = [t for _, t in anchors]
for i, inf in enumerate(info):
    r = inf['r']
    if r.get('taqrib'):
        continue
    near = [t for (ai, t) in anchors if abs(ai - i) <= 12]
    if not near:
        continue
    med = statistics.median(near)
    best_k, best_sc = None, 0.0
    for k in range(len(taq)):
        if k in used or abs(k - med) > 250:
            continue
        sc = score(k, inf)
        if sc > best_sc:
            best_k, best_sc = k, sc
    if best_k is not None and best_sc >= 1.0:
        used.add(best_k); methods['global_gated'] += 1; apply_join(r, taq[best_k])

# critic canonicalization (alias merge + joint-list split; provenance only)
CANON = {'أبو حاتم الرازي': 'أبو حاتم', 'العجلي': 'أحمد بن عبد الله العجلي',
         'أبو عبيد الأجري': 'أبو عبيد الآجري', 'علي ابن المديني': 'علي بن المديني',
         'ابن خراش': 'عبد الرحمن بن يوسف بن خراش', 'النسائي في موضع آخر': 'النسائي',
         'أبي داود': 'أبو داود'}
JOINT_SPLIT = re.compile(r'^(.*?)،\s*و(.*)$')

def canon_groups(groups):
    out = []
    for g in groups:
        c = g['critic'] or ''
        m = JOINT_SPLIT.match(c)
        if m:
            for x in (m.group(1), m.group(2)):
                n = CANON.get(x.strip().lstrip('و').strip(' ،'), x.strip().lstrip('و').strip(' ،'))
                g2 = dict(g); g2['critic'] = n; g2['joint_list'] = True
                out.append(g2)
        else:
            g['critic'] = CANON.get(c, c)
            out.append(g)
    merged = {}
    for g in out:
        key = (g['critic'], g['scope_kind'], g.get('scope_target'))
        if key in merged:
            mm = merged[key]
            mm['phrases'] = list(dict.fromkeys(mm['phrases'] + g['phrases']))
            mm['semantics'] = list(dict.fromkeys(mm['semantics'] + g['semantics']))
            if 'segs' in mm and 'segs' in g:
                mm['segs'] = mm['segs'] + g['segs']
        else:
            merged[key] = g
    return list(merged.values())

for r in rows:
    if r.get('groups'):
        r['groups'] = canon_groups(r['groups'])

# Relator remapping (Round 19): single-principal relators rewrite to their
# principal and re-pool; multi-principal relators default-map when their
# corpus role is effectively single-principal, flagged remapped_default.
REMAP = {'عبد الله بن أحمد بن حنبل': 'أحمد بن حنبل', 'صالح بن أحمد بن حنبل': 'أحمد بن حنبل',
         'حنبل بن إسحاق': 'أحمد بن حنبل', 'أبو بكر المروذي': 'أحمد بن حنبل',
         'المروذي': 'أحمد بن حنبل', 'عبد الملك الميموني': 'أحمد بن حنبل',
         'الميموني': 'أحمد بن حنبل', 'أبو طالب': 'أحمد بن حنبل',
         'مهنا بن يحيى الشامي': 'أحمد بن حنبل', 'مهنا': 'أحمد بن حنبل',
         'إسحاق بن إبراهيم بن هانئ': 'أحمد بن حنبل', 'ابن هانئ': 'أحمد بن حنبل',
         'أبو بكر الأثرم': 'أحمد بن حنبل', 'الأثرم': 'أحمد بن حنبل',
         'عباس الدوري': 'يحيى بن معين', 'عباس بن محمد الدوري': 'يحيى بن معين',
         'الدوري': 'يحيى بن معين'}
for r in rows:
    if not r.get('groups'):
        continue
    changed = False
    for g in r['groups']:
        if g['critic'] in REMAP:
            g['remapped_from'] = g['critic']
            g['critic'] = REMAP[g['critic']]
            changed = True
    if changed:
        merged = {}
        for g in r['groups']:
            key = (g['critic'], g['scope_kind'], g.get('scope_target'))
            if key in merged:
                mm = merged[key]
                mm['phrases'] = list(dict.fromkeys(mm['phrases'] + g['phrases']))
                mm['semantics'] = list(dict.fromkeys(mm['semantics'] + g['semantics']))
                mm['n_obs'] = mm.get('n_obs', 1) + g.get('n_obs', 1)
            else:
                merged[key] = g
        r['groups'] = list(merged.values())

# GRM whitelist with roles
RELATOR_ONLY = {'أبو بكر المروذي', 'المروذي', 'أبو بكر الأثرم', 'الأثرم', 'أبو طالب',
                'مهنا بن يحيى الشامي', 'مهنا', 'صالح بن أحمد بن حنبل', 'عبد الله بن أحمد بن حنبل',
                'إسحاق بن منصور الكوسج', 'الكوسج', 'حنبل بن إسحاق', 'عبد الملك الميموني',
                'الميموني', 'إسحاق بن إبراهيم بن هانئ', 'ابن هانئ', 'عباس الدوري',
                'عباس بن محمد الدوري'}
BIO_ONLY = {'الواقدي', 'محمد بن إسحاق الواقدي', 'خليفة بن خياط', 'الهيثم بن عدي',
            'علي بن محمد المدائني', 'المدائني', 'أبو الحسن المدائني'}
# NOTE: Ibn Sa'd (محمد بن سعد) is a full CRITIC — his lexicon-matched groups are
# genuine grading verdicts (ثقة ثبت حجة / ضعيف...); his biographical statements
# are already diverted by the stage-1 bio router. (Round 19 correction.)
counts = Counter(g['critic'] for r in rows for g in r.get('groups', []))
whitelist = {n for n, k in counts.items() if k >= 5} | set(e12.CRITIC_REGISTRY)
elig = quar = 0
for r in rows:
    for g in r.get('groups', []):
        if g['critic'] in RELATOR_ONLY:
            g['critic_role'] = 'RELATOR_ONLY'
        elif g['critic'] in BIO_ONLY:
            g['critic_role'] = 'BIO_ONLY'
        else:
            g['critic_role'] = 'CRITIC'
        g['grm_eligible'] = g['critic'] in whitelist and g['critic_role'] == 'CRITIC'
        if g['grm_eligible']:
            elig += 1
        else:
            quar += 1
with open('critic_whitelist.json', 'w', encoding='utf-8') as fh:
    json.dump({'whitelist': sorted(whitelist),
               'relator_only': sorted(RELATOR_ONLY), 'bio_only': sorted(BIO_ONLY)},
              fh, ensure_ascii=False, indent=1)

with open(OUT_PATH, 'w', encoding='utf-8') as fh:
    for r in rows:
        fh.write(json.dumps(r, ensure_ascii=False) + '\n')
real = jr = tot = jt = 0
for r in rows:
    tot += 1; jt += 1 if r.get('taqrib') else 0
    if r.get('groups') or r.get('death_candidates'):
        real += 1; jr += 1 if r.get('taqrib') else 0
print(f'joined {jt}/{tot}; verdict-bearing {jr}/{real} = {100 * jr / real:.0f}%')
print('methods:', dict(methods), '| death filtered:', filtered)
print(f'GRM-eligible {elig} | quarantined {quar}')
