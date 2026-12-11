#!/usr/bin/env python3
"""Build the per-candidate census table Claude specified in audit round 4
(part b, first half): every KEPT candidate in tahdhib_merged_v49e4s.jsonl,
plus every zone-harvest candidate the sanitizer saw (kept or not), with
provenance and context, so the contamination census can separate comparison
passages / teacher-student notices / age-summation artifacts / slicer bleed /
kin notices / dated events about others / duplicate harvests.

Method: replicate death_sanitize.py's zone computation EXACTLY (same chunk
pooling guard, same zone start, same filters) but instrumented — every zone
match is re-derived with its offset via a verbatim copy of extract13's
death_candidates body. Kept candidates from v49e4s are then aligned to
(zone | old) records by (point value, normalized snippet prefix); unaligned
kept records are emitted flagged (alignment_note) instead of being dropped.

Also per member chunk: offsets of any OTHER entry's numbered header line
inside the chunk text (slicer-bleed screen), using a line-anchored regex
over Arabic-Indic + Western digit entry headers.

Outputs: census_candidates.jsonl (one record per candidate-instance),
census_chunks.jsonl (one record per member chunk used by a dated row),
census_build_stats.json.
"""
import json, re, sys, collections, statistics
sys.path.insert(0, '.')
import extract13 as ex

WINDOWS = {1: (1, 115), 2: (50, 125), 3: (75, 145), 4: (95, 165), 5: (115, 185),
           6: (135, 205), 7: (155, 225), 8: (175, 245), 9: (195, 265),
           10: (215, 285), 11: (235, 305), 12: (255, 330)}
CALIPHS = ex.CALIPHS
DEATH_RE = ex.DEATH_RE

clean = [json.loads(l) for l in open('tahdhib_merged_v49e4_clean.jsonl', encoding='utf-8')]
san = [json.loads(l) for l in open('tahdhib_merged_v49e4s.jsonl', encoding='utf-8')]
relink = {int(k): v for k, v in json.load(open('taqrib_relink_map.json', encoding='utf-8')).items()}
s13 = [json.loads(l) for l in open('tahdhib_stage1_v13_raw.jsonl', encoding='utf-8')]
chunks = list(ex.load_book_hybrid('tahdhib_pages.jsonl', 'tahdhib_toc.jsonl'))
assert len(chunks) == len(s13) == 10456

# --- sanitizer helpers, copied verbatim from death_sanitize.py ---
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

# --- instrumented copy of extract13.death_candidates (verbatim logic + offsets) ---
DEC_RE = re.compile(r'(مات|توفي)\s+(?:\S+\s+){0,4}?(بعد|في حدود|حدود|نحو|قبل)\s+(الثلاثين|الأربعين|الخمسين|الستين|السبعين|الثمانين|التسعين|العشرين)')
DECADES = {'العشرين': 20, 'الثلاثين': 30, 'الأربعين': 40, 'الخمسين': 50, 'الستين': 60,
           'السبعين': 70, 'الثمانين': 80, 'التسعين': 90}
KINSHIP = ('أبوه', 'أخوه', 'جده', 'ابنه', 'أمه', 'زوجته', 'أباه', 'أخاه', 'جدته', 'والده')

def death_candidates_inst(text):
    out = []
    for dm in DEC_RE.finditer(text):
        base = DECADES[dm.group(3)] + 100
        rel = dm.group(2)
        val = [base + 1, base + 9] if rel == 'بعد' else ([base - 9, base - 1] if rel == 'قبل' else [base - 2, base + 2])
        out.append({'value': val, 'source': None, 'snippet': dm.group(0)[:50],
                    'off': dm.start(), 'clause': dm.group(0), 'form': 'decade'})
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
                        'off': m.start(), 'clause': m.group(0), 'form': 'year'})
    return out

HDR_LINE = re.compile(r'(?m)^\s*[0-9٠-٩]{1,4}\s*[-–]\s*\S')

def foreign_headers(text, own_title):
    """Offsets of numbered entry-header lines inside a chunk whose leading
    name-core does not match the chunk's own TOC title core."""
    own = _ordered_core(_title_name(own_title or ''))[:2]
    hits = []
    for m in HDR_LINE.finditer(text):
        seg = text[m.start():m.start() + 60]
        core = _ordered_core(seg)[:2]
        if own and core and core != own:
            hits.append({'off': m.start(), 'text': seg.strip()[:60]})
    return hits

def snip_key(s):
    return re.sub(r'\s+', ' ', (s or '')).strip()[:24]

stats = collections.Counter()
out_c = open('census_candidates.jsonl', 'w', encoding='utf-8')
out_k = open('census_chunks.jsonl', 'w', encoding='utf-8')

for i, r in enumerate(san):
    kept = [c if isinstance(c, dict) else {'value': c} for c in (r.get('death_candidates') or [])]
    if not kept:
        continue
    crow = clean[i]
    crow = dict(crow)
    crow['taqrib'] = relink[i]['taqrib']
    tq = crow.get('taqrib') or {}
    tab, td = tq.get('tabaqa'), tq.get('death')
    members = [m for m in (crow.get('member_rows') or []) if isinstance(m, int) and 0 <= m < len(chunks)]
    own_n = _nasab2(_ordered_core(_title_name(crow.get('header') or '')))
    use = []
    for m in dict.fromkeys(members):
        tn = _nasab2(_ordered_core(_title_name(chunks[m][1] or '')))
        if own_n is None or own_n[1] is None or _nasab_match(own_n, tn):
            use.append(m)

    zone_recs = []   # every zone candidate the sanitizer's filters saw, pre-merge
    chunk_meta = {}
    for m in use:
        text = chunks[m][2]
        z = text.find('روى عنه')
        zoff = z if z >= 0 else 0
        zone = text[z:] if z >= 0 else text
        cm = {'row': i, 'chunk': m, 'chunk_title': chunks[m][1],
              'zone_start_in_chunk': zoff, 'zone_marker_found': z >= 0,
              'chunk_len': len(text),
              'foreign_headers': foreign_headers(text, chunks[m][1])}
        chunk_meta[m] = cm
        out_k.write(json.dumps(cm, ensure_ascii=False) + '\n')
        for c in death_candidates_inst(zone):
            p = point(c['value'])
            fate = 'kept_zone'
            if not isinstance(p, (int, float)):
                fate = 'dropped_nonpoint'
            elif p > 360:
                fate = 'dropped_ceiling'
            elif tab in WINDOWS and (p < WINDOWS[tab][0] - 40 or p > WINDOWS[tab][1] + 40):
                fate = 'dropped_era_window'
            zone_recs.append({'value': c['value'], 'source': c.get('source'),
                              'snippet': c['snippet'], 'clause': c['clause'],
                              'chunk': m, 'off_in_chunk': zoff + c['off'],
                              'off_in_zone': c['off'], 'fate_pre_merge': fate})
    zone_by_key = collections.defaultdict(list)
    for zr in zone_recs:
        zone_by_key[(point(zr['value']), snip_key(zr['snippet']))].append(zr)
    old_by_key = collections.defaultdict(list)
    for c in (crow.get('death_candidates') or []):
        c = c if isinstance(c, dict) else {'value': c}
        old_by_key[(point(c.get('value')), snip_key(c.get('snippet')))].append(c)

    for c in kept:
        pv = point(c.get('value'))
        key = (pv, snip_key(c.get('snippet')))
        rec = {'row': i, 'entry': r.get('entry'), 'header': (r.get('header') or '')[:70],
               'value': c.get('value'), 'point': pv, 'source': c.get('source'),
               'snippet': c.get('snippet'), 'med_death': r.get('med_death'),
               'taqrib_death': td, 'tabaqa': tab}
        if c.get('source') == 'taqrib':
            rec.update({'origin': 'taqrib', 'clause': c.get('snippet'),
                        'alignment_note': 'synthetic taqrib record written by the sanitizer'})
            stats['kept_taqrib'] += 1
            out_c.write(json.dumps(rec, ensure_ascii=False) + '\n')
            continue
        zlist = zone_by_key.get(key) or []
        if zlist:
            zr = zlist.pop(0)
            cm = chunk_meta[zr['chunk']]
            text = chunks[zr['chunk']][2]
            off = zr['off_in_chunk']
            rec.update({'origin': 'zone', 'clause': zr['clause'], 'chunk': zr['chunk'],
                        'chunk_title': cm['chunk_title'], 'off_in_chunk': off,
                        'zone_start_in_chunk': cm['zone_start_in_chunk'],
                        'ctx_before': text[max(0, off - 300):off],
                        'ctx_after': text[off + len(zr['clause']):off + len(zr['clause']) + 150],
                        'death_fix_rewrote': isinstance(pv, (int, float)) and pv <= 400 and
                            any(point(o.get('value')) == pv for o in old_by_key.get(key, [])) and
                            (pv in (104, 109, 111, 113, 115, 117, 119) or (100 <= pv <= 119)),
                        'alignment_note': 'aligned to instrumented zone harvest'})
            stats['kept_zone'] += 1
            out_c.write(json.dumps(rec, ensure_ascii=False) + '\n')
            continue
        olist = old_by_key.get(key) or []
        if olist:
            oc = olist.pop(0)
            rec.update({'origin': 'old', 'clause': oc.get('snippet'),
                        'death_fix_rewrote': isinstance(pv, (int, float)) and 100 <= pv <= 119,
                        'alignment_note': 'old-set candidate; chunk/offset not recoverable '
                                          'from stored data (stage-1 snippets carry no offsets)'})
            stats['kept_old'] += 1
            out_c.write(json.dumps(rec, ensure_ascii=False) + '\n')
            continue
        rec.update({'origin': 'unaligned', 'clause': c.get('snippet'),
                    'alignment_note': 'kept candidate matched neither the instrumented zone '
                                      'harvest nor the stored old set under (point, snippet-prefix)'})
        stats['kept_unaligned'] += 1
        out_c.write(json.dumps(rec, ensure_ascii=False) + '\n')
    # zone candidates that did NOT survive (for the dropped-side picture)
    for zlist in zone_by_key.values():
        for zr in zlist:
            stats['zone_unmatched_' + zr['fate_pre_merge']] += 1

out_c.close()
out_k.close()
json.dump(dict(stats), open('census_build_stats.json', 'w'), ensure_ascii=False)
print(dict(stats))
