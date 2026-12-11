#!/usr/bin/env python3
"""Round-23 fixes: (1) lexicon v3 — 3-level hon scale (0..2), bare ضعيف ->
(null,1); (2) group-level 2D reduction (min per axis, compounds atomic);
(3a) un-reject deaths on rows whose join changed in round 22;
(3b) sandwich-lite join pass over cleaned anchors; (4b) header city tags.
Input v28 -> output tahdhib_merged_v29.jsonl + lexicon_axis.json (v3).
"""
import json, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, '.')

# ---------- 1. lexicon v3 ----------
src13 = open('extract13.py', encoding='utf-8').read()
m = re.search(r'SEMANTIC_DEFAULT = \{(.*?)\n\}', src13, re.S)
pairs = re.findall(r"'([^']+)':\s*'([A-Z_]+)'", m.group(1))
m2 = re.search(r'SEMANTIC_OVERRIDE = \{(.*?)\n\}', src13, re.S)
ovr = re.findall(r"\('([^']+)',\s*'([^']+)'\):\s*'([A-Z_]+)'", m2.group(1))
# hon: 2 upright, 1 suspect (accusation class), 0 fabricator. mem: 0..4.
PHRASE_2D_V3 = {
    'صدوق يخطئ': (2, 2), 'يخطئ': (None, 2), 'ربما أخطأ': (None, 2),
    'يخطئ كثيرا': (None, 1), 'مضطرب': (None, 1), 'سيئ الحفظ': (None, 1),
    'لين الحديث': (None, 2), 'واهي الحديث': (None, 0), 'منكر الحديث': (None, 0),
    'ليس بذاك': (None, 2), 'ليس بالقوي': (None, 2), 'ليس بقوي': (None, 2),
    'ذاهب الحديث': (1, 0), 'ضعيف': (None, 1), 'يتكلمون فيه': (None, 2),
    'فيه نظر': (None, 1), 'في حديثه نظر': (None, 1),
    'يكتب حديثه': (None, 2), 'كذاب': (0, None),
}
TOKEN_2D_V3 = {
    'POS_STRONG': (2, 4), 'POS_MILD': (2, 3), 'POS_WEAK': (None, 2),
    'LISTING_POS': (2, 3), 'FIDELITY_NEG': (None, 1),
    'JARH_MILD': (None, 2), 'JARH': (None, 1), 'JARH_STRONG': (None, 1),
    'FATAL_JARH': (0, None),
}
EXEMPT = {'PEER', 'PEER_NEG', 'SHUDHUDH', 'TIME_FLAG', 'USAGE', 'LISTING_NEG'}
HONK = ('كذاب', 'كذب', 'وضاع', 'يضع', 'موضوع', 'متهم', 'يسرق', 'دجال')
MEMK = ('يخطئ', 'خطأ', 'حفظ', 'وهم', 'لين', 'مضطرب', 'غفل', 'نسي', 'اختلط', 'تغير', 'واهي', 'رديء', 'منكر')
def two_d_v3(phrase, token):
    if token in EXEMPT:
        return None, None, 'EXEMPT_' + token
    if phrase in PHRASE_2D_V3:
        h, mm = PHRASE_2D_V3[phrase]
        return h, mm, 'PHRASE_LEVEL'
    hon, mem = TOKEN_2D_V3.get(token, (None, None))
    has_hon = any(k in phrase for k in HONK)
    has_mem = any(k in phrase for k in MEMK)
    if token in ('JARH', 'JARH_STRONG', 'FATAL_JARH'):
        if has_hon and not has_mem:
            return (1 if 'متهم' in phrase or 'يسرق' in phrase else 0), None, ''
        if has_mem and not has_hon and token == 'FATAL_JARH':
            return None, 0, ''
    return hon, mem, ''
lex = []
for phrase, token in pairs:
    hon, mem, note = two_d_v3(phrase, token)
    lex.append({'phrase': phrase, 'token': token, 'hon_tier': hon, 'mem_tier': mem,
                'note': note, 'status': 'V3'})
for critic, phrase, token in ovr:
    if critic == 'البخاري' and token == 'FATAL_JARH':
        hon, mem, note = 1, 0, 'BUKHARI_IDIOM'
    else:
        hon, mem, note = two_d_v3(phrase, token)
    lex.append({'phrase': phrase, 'token': token, 'hon_tier': hon, 'mem_tier': mem,
                'override_for': critic, 'note': note, 'status': 'V3'})
json.dump(lex, open('lexicon_axis.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
LEX_BY_PHRASE = {r['phrase']: r for r in lex if 'override_for' not in r}
LEX_OVERRIDE = {(r['override_for'], r['phrase']): r for r in lex if 'override_for' in r}
print('lexicon v3 rows:', len(lex))

# ---------- load rows, taqrib ----------
rows = [json.loads(l) for l in open('tahdhib_merged_v28.jsonl', encoding='utf-8')]
rows27 = [json.loads(l) for l in open('tahdhib_merged_v27.jsonl', encoding='utf-8')]
taq = json.load(open('taqrib_parsed_v2.json', encoding='utf-8'))
taq_by_no = {t['no']: t for t in taq}
src5 = open('taqrib_join5.py', encoding='utf-8').read()
exec(src5[:src5.index('def main()')])  # WINDOWS

# ---------- 3a. un-reject deaths on changed joins ----------
changed = 0
restored_cands = 0
for r27, r in zip(rows27, rows):
    n27 = str((r27.get('taqrib') or {}).get('no'))
    n28 = str((r.get('taqrib') or {}).get('no'))
    if n27 == n28:
        continue
    changed += 1
    rej = r.get('death_rejected') or []
    if not rej:
        continue
    tab = (r.get('taqrib') or {}).get('tabaqa')
    keep_rej = []
    for c in rej:
        v = c.get('value')
        inside = True
        if tab and isinstance(v, int) and tab in WINDOWS:
            lo, hi = WINDOWS[tab]
            inside = lo - 15 <= v <= hi + 15
        if inside:
            c2 = dict(c)
            c2['restored_round23'] = True
            r.setdefault('death_candidates', []).append(c2)
            restored_cands += 1
        else:
            keep_rej.append(c)
    r['death_rejected'] = keep_rej
    vals = sorted({c['value'] for c in r.get('death_candidates', []) if isinstance(c.get('value'), int)})
    if vals:
        r['death'] = vals
print(f'death un-reject: {changed} rows with changed joins, {restored_cands} candidates restored')

# ---------- 3b. sandwich-lite ----------
NUM = re.compile(r'^[\d\s٠-٩\-–:،.]*')
CD = re.compile(r'^[خمدتسقعهأبج\s]+[:：]')
KH = ('أبو', 'أبا', 'أبي', 'أم')
def core(h):
    h = NUM.sub('', (h or '').strip())
    h = CD.sub('', h).strip().split('،')[0]
    return re.split(r'\s+(وهو|وكان|قال|حدث|روى)\s+', h)[0].strip()
def tk(s):
    s = re.sub(r'[،.:؛()]', ' ', str(s)).replace('ابن', 'بن')
    return [t for t in s.split() if len(t) > 1]
def ism_father(tokens):
    i = 0
    while i < len(tokens) and tokens[i] in KH:
        i += 2
    if i >= len(tokens):
        return None, None
    ism = tokens[i]
    father = None
    if i + 1 < len(tokens) and tokens[i + 1] == 'بن' and i + 2 < len(tokens):
        f = tokens[i + 2]
        if f not in KH and f != 'بن':
            father = f
    return ism, father
joined_idx = [i for i, r in enumerate(rows) if r.get('taqrib')]
joined_nos = {str(r['taqrib']['no']) for r in rows if r.get('taqrib')}
free = [t for t in taq if t['no'] not in joined_nos]
free_by_no = {int(t['no']): t for t in free if t['no'].isdigit()}
cand_pairs = []
for i, r in enumerate(rows):
    if r.get('taqrib'):
        continue
    prev_no = next_no = None
    for j in joined_idx:
        if j < i:
            prev_no = int(rows[j]['taqrib']['no'])
        if j > i and next_no is None:
            next_no = int(rows[j]['taqrib']['no'])
            break
    if prev_no is None or next_no is None or next_no - prev_no > 700:
        continue
    ht = tk(core(r['header']))
    if len(ht) < 2:
        continue
    hi, hf = ism_father(ht)
    for no in range(prev_no + 1, next_no):
        t = free_by_no.get(no)
        if not t:
            continue
        tt = tk(t['name'])
        if not tt or tt[0] != ht[0]:
            continue
        ti, tf = ism_father(tt)
        if hi and hf and ti and tf and (hi != ti or hf != tf):
            continue
        sc = min(len(set(ht) & set(tt)) / max(len(set(tt)), 1),
                 len(set(ht) & set(tt)) / max(len(set(ht)), 1))
        if sc >= 0.75:
            cand_pairs.append((sc, i, no))
cand_pairs.sort(reverse=True)
used_r, used_t = set(), set()
sand = 0
for sc, i, no in cand_pairs:
    if i in used_r or no in used_t:
        continue
    t = taq_by_no[str(no)]
    rows[i]['taqrib'] = {'no': t['no'], 'name': t['name'], 'tabaqa': t['tabaqa'],
                         'death': t['death'], 'tadlis': t['tadlis'],
                         'grade_raw': t['grade_raw'], 'codes': t['codes'],
                         'join_method': 'sandwich_lite_v9'}
    used_r.add(i)
    used_t.add(no)
    sand += 1
print('sandwich-lite joins:', sand, '| total joined:', sum(1 for r in rows if r.get('taqrib')))

# ---------- 2. group 2D reduction ----------
TOKEN_FALLBACK = dict(TOKEN_2D_V3)
red_stats = Counter()
for r in rows:
    for g in r.get('groups', []):
        hons, mems = [], []
        phrases = g.get('phrases', [])
        semantics = g.get('semantics', []) or g.get('tokens', [])
        for p in phrases:
            lr = LEX_OVERRIDE.get((g['critic'], p)) or LEX_BY_PHRASE.get(p)
            if lr:
                if lr['hon_tier'] is not None:
                    hons.append(lr['hon_tier'])
                if lr['mem_tier'] is not None:
                    mems.append(lr['mem_tier'])
        if not hons and not mems:
            for tok in semantics:
                if tok in TOKEN_FALLBACK:
                    h, mm = TOKEN_FALLBACK[tok]
                    if h is not None:
                        hons.append(h)
                    if mm is not None:
                        mems.append(mm)
        hon = min(hons) if hons else None
        mem = min(mems) if mems else None
        g['obs_2d'] = [hon, mem]
        g['obs_2d_conflict'] = bool((len(set(hons)) > 1) or (len(set(mems)) > 1))
        if hon is not None and mem is not None:
            red_stats['full'] += 1
        elif hon is not None or mem is not None:
            red_stats['partial'] += 1
        else:
            red_stats['none'] += 1
print('group obs_2d:', dict(red_stats))

# ---------- 4b. city tags ----------
CITY = {'البصري': 'basra', 'الكوفي': 'kufa', 'المدني': 'madina', 'المكي': 'makka',
        'الشامي': 'sham', 'الدمشقي': 'sham', 'المصري': 'misr', 'الخراساني': 'khurasan',
        'البغدادي': 'baghdad', 'الواسطي': 'wasit', 'اليمني': 'yemen', 'الأصبهاني': 'isfahan',
        'المروزي': 'khurasan', 'النيسابوري': 'khurasan', 'الحمصي': 'sham', 'الحلبي': 'sham'}
city_count = Counter()
for r in rows:
    tags = sorted({v for k, v in CITY.items() if k in (r.get('header') or '')})
    r['city_tags'] = tags
    for t in tags:
        city_count[t] += 1
print('city tags:', city_count.most_common())
bk = sum(1 for r in rows if 'basra' in r['city_tags'] or 'kufa' in r['city_tags'])
print('Basra/Kufa-tagged rows:', bk)

with open('tahdhib_merged_v29.jsonl', 'w', encoding='utf-8') as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('v29 written:', len(rows), 'rows')
