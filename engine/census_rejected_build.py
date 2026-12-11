#!/usr/bin/env python3
"""Part (b2) table extension, requested by Claude in audit round 5: every
REJECTED candidate stored in tahdhib_merged_v49e4s.jsonl rows' death_rejected
(with the sanitizer's reason), aligned to the instrumented zone harvest where
possible, so the census can count correct dates discarded by the zone-primary
merge and by the Taqrib conflict override.

Record fields: row, entry, header, value/point, source, snippet, reason,
origin (zone|old|unaligned|taqrib), chunk/offsets/context when zone-aligned,
the row's kept values, final med_death, taqrib_death, tabaqa.
Output: census_rejected.jsonl + census_rejected_stats.json.
"""
import json, re, sys, collections
sys.path.insert(0, '.')
import extract13 as ex

WINDOWS = {1: (1, 115), 2: (50, 125), 3: (75, 145), 4: (95, 165), 5: (115, 185),
           6: (135, 205), 7: (155, 225), 8: (175, 245), 9: (195, 265),
           10: (215, 285), 11: (235, 305), 12: (255, 330)}

clean = [json.loads(l) for l in open('tahdhib_merged_v49e4_clean.jsonl', encoding='utf-8')]
san = [json.loads(l) for l in open('tahdhib_merged_v49e4s.jsonl', encoding='utf-8')]
relink = {int(k): v for k, v in json.load(open('taqrib_relink_map.json', encoding='utf-8')).items()}
chunks = list(ex.load_book_hybrid('tahdhib_pages.jsonl', 'tahdhib_toc.jsonl'))

# reuse the instrumented harvest + sanitizer guards from the kept-table build
import importlib.util
spec = importlib.util.spec_from_file_location('ctb', 'census_table_build.py')
# (do NOT exec ctb — it runs the whole build; copy the small helpers instead)

def point(v):
    if isinstance(v, list):
        return (v[0] + v[-1]) / 2
    return v

def _ordered_core(name):
    toks = [w.strip(' ،:') for w in re.split(r'\s+', name or '')]
    out = []
    for w in toks:
        if len(w) <= 1 or any(c.isdigit() for c in w):
            continue
        w = 'بن' if w == 'ابن' else w
        w = {'أبي': 'أبو', 'أبا': 'أبو'}.get(w, w)
        out.append(w)
    return out

def _nasab2(toks):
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

def _title_name(title):
    toks = [w.strip(' :') for w in re.split(r'\s+', title or '')]
    CODES = {'خ', 'م', 'د', 'ت', 'س', 'ق', 'ع', 'خت', 'مق', 'تم', 'سي', 'قد', 'ل',
             'عس', 'ص', 'فق', 'ر', 'ز', 'مد', 'بخ', 'كد', 'كن', 'ف', 'ي'}
    while toks and (toks[0] in CODES or len(toks[0]) <= 1
                    or all(c.isdigit() or c in '٠١٢٣٤٥٦٧٨٩-' for c in toks[0])):
        toks.pop(0)
    return ' '.join(toks)

def _nasab_match(a, b):
    if not a or not b or not a[1] or not b[1]:
        return False
    if a[0] != b[0] or a[1] != b[1]:
        return False
    if a[2] and b[2] and a[2] != b[2]:
        return False
    return True

DEC_RE = re.compile(r'(مات|توفي)\s+(?:\S+\s+){0,4}?(بعد|في حدود|حدود|نحو|قبل)\s+(الثلاثين|الأربعين|الخمسين|الستين|السبعين|الثمانين|التسعين|العشرين)')
DECADES = {'العشرين': 20, 'الثلاثين': 30, 'الأربعين': 40, 'الخمسين': 50, 'الستين': 60,
           'السبعين': 70, 'الثمانين': 80, 'التسعين': 90}
KINSHIP = ('أبوه', 'أخوه', 'جده', 'ابنه', 'أمه', 'زوجته', 'أباه', 'أخاه', 'جدته', 'والده')
DEATH_RE = ex.DEATH_RE
CALIPHS = ex.CALIPHS

def death_candidates_inst(text):
    out = []
    for dm in DEC_RE.finditer(text):
        base = DECADES[dm.group(3)] + 100
        rel = dm.group(2)
        val = [base + 1, base + 9] if rel == 'بعد' else ([base - 9, base - 1] if rel == 'قبل' else [base - 2, base + 2])
        out.append({'value': val, 'source': None, 'snippet': dm.group(0)[:50],
                    'off': dm.start(), 'clause': dm.group(0)})
    for m in DEATH_RE.finditer(text):
        after_verb = text[m.end():m.end() + 18]
        if any(k in after_verb for k in KINSHIP) or 'قبله' in text[m.start():m.end() + 8]:
            continue
        kind, span = m.group(2), m.group(3)
        val = None
        if 'خلافة' in kind:
            for cal, iv in CALIPHS.items():
                if cal in span or cal in text[max(0, m.start() - 30):m.end() + 10]:
                    val = [iv[0], iv[1]]
                    break
        else:
            val = ex.parse_year(span)
        if val is not None:
            srcm = None
            back = text[max(0, m.start() - 160):m.start()]
            sm = list(re.finditer(r'(?:قال|وقال)\s+([^:،.]{2,40})', back))
            if sm:
                srcm = sm[-1].group(1).strip()
            out.append({'value': val, 'source': srcm, 'snippet': m.group(0)[:50],
                        'off': m.start(), 'clause': m.group(0)})
    return out

def snip_key(s):
    return re.sub(r'\s+', ' ', (s or '')).strip()[:24]

stats = collections.Counter()
out = open('census_rejected.jsonl', 'w', encoding='utf-8')
for i, r in enumerate(san):
    rejected = [c if isinstance(c, dict) else {'value': c} for c in (r.get('death_rejected') or [])]
    if not rejected:
        continue
    crow = dict(clean[i]); crow['taqrib'] = relink[i]['taqrib']
    tq = crow.get('taqrib') or {}
    tab, td = tq.get('tabaqa'), tq.get('death')
    kept_pts = [point(c.get('value')) if isinstance(c, dict) else point(c)
                for c in (r.get('death_candidates') or [])]
    members = [m for m in (crow.get('member_rows') or []) if isinstance(m, int) and 0 <= m < len(chunks)]
    own_n = _nasab2(_ordered_core(_title_name(crow.get('header') or '')))
    use = []
    for m in dict.fromkeys(members):
        tn = _nasab2(_ordered_core(_title_name(chunks[m][1] or '')))
        if own_n is None or own_n[1] is None or _nasab_match(own_n, tn):
            use.append(m)
    zone_by_key = collections.defaultdict(list)
    chunk_meta = {}
    for m in use:
        text = chunks[m][2]
        z = text.find('روى عنه')
        zoff = z if z >= 0 else 0
        zone = text[z:] if z >= 0 else text
        chunk_meta[m] = (text, zoff)
        for c in death_candidates_inst(zone):
            zone_by_key[(point(c['value']), snip_key(c['snippet']))].append((m, zoff, c))
    old_by_key = collections.defaultdict(list)
    for c in (crow.get('death_candidates') or []):
        c = c if isinstance(c, dict) else {'value': c}
        old_by_key[(point(c.get('value')), snip_key(c.get('snippet')))].append(c)
    for c in rejected:
        pv = point(c.get('value'))
        key = (pv, snip_key(c.get('snippet')))
        rec = {'row': i, 'entry': r.get('entry'), 'header': (r.get('header') or '')[:70],
               'value': c.get('value'), 'point': pv, 'source': c.get('source'),
               'snippet': c.get('snippet'), 'reason': c.get('reason'),
               'kept_points': kept_pts, 'med_death': r.get('med_death'),
               'taqrib_death': td, 'tabaqa': tab}
        zl = zone_by_key.get(key) or []
        if zl:
            m, zoff, zc = zl.pop(0)
            text = chunk_meta[m][0]
            off = zoff + zc['off']
            rec.update({'origin': 'zone', 'clause': zc['clause'], 'chunk': m,
                        'chunk_title': chunks[m][1], 'off_in_chunk': off,
                        'zone_start_in_chunk': zoff,
                        'ctx_before': text[max(0, off - 300):off],
                        'ctx_after': text[off + len(zc['clause']):off + len(zc['clause']) + 150]})
            stats['rej_zone'] += 1
        elif old_by_key.get(key):
            old_by_key[key].pop(0)
            rec.update({'origin': 'old', 'clause': c.get('snippet'),
                        'alignment_note': 'old-set candidate; no offsets in stored data'})
            stats['rej_old'] += 1
        else:
            rec.update({'origin': 'unaligned', 'clause': c.get('snippet'),
                        'alignment_note': 'matched neither zone harvest nor stored old set '
                                          '(expected for pre-sanitize-era rejections carried in death_rejected)'})
            stats['rej_unaligned'] += 1
        stats['reason_' + str(c.get('reason'))] += 1
        out.write(json.dumps(rec, ensure_ascii=False) + '\n')
out.close()
json.dump(dict(stats), open('census_rejected_stats.json', 'w'), ensure_ascii=False)
print(dict(stats))
