#!/usr/bin/env python3
"""Phase 3 Item 1 Step 1A v2: death-date sanitization on v49e4 (Gemini
round-95 guards), after the Taqrib re-link (with taqrib_fixed.json applied).
- Zone harvest: death candidates re-harvested from the entry's CLOSING ZONE
  (from the روى عنه marker; whole text when absent, flagged).
- MERGE RULE (v2, after the v1 audit caught zone-only replacement flipping
  corroborated medians on shell/merged rows — al-Awza'i 157 -> 224): the
  zone set is primary; an OLD candidate survives only if it agrees (+/-10y)
  with the zone median or with taqrib.death; the rest are rejected as
  superseded_by_zone. When the zone is empty the old set stands.
- Filters: ceiling 360 AH; tabaqa era-window (>40y outside WINDOWS band).
- Taqrib precedence: +/-2y confirmation (cluster kept at +/-10y); conflict
  -> audit + Taqrib wins; Taqrib alone -> gain.
- med_death recomputed from the sanitized set only. Same 9,831 rows/order."""
import json, sys, collections, statistics
sys.path.insert(0, '.')
import extract13 as ex

WINDOWS = {1: (1, 115), 2: (50, 125), 3: (75, 145), 4: (95, 165), 5: (115, 185),
           6: (135, 205), 7: (155, 225), 8: (175, 245), 9: (195, 265),
           10: (215, 285), 11: (235, 305), 12: (255, 330)}

rows = [json.loads(l) for l in open('tahdhib_merged_v49f_raw3.jsonl', encoding='utf-8')]
relink = {int(k): v for k, v in json.load(open('taqrib_relink_map_g.json', encoding='utf-8')).items()}
for i, r in enumerate(rows):
    r['taqrib'] = relink[i]['taqrib']

s13 = [json.loads(l) for l in open('tahdhib_stage1_v13_raw.jsonl', encoding='utf-8')]
chunks = list(ex.load_book_hybrid('tahdhib_pages.jsonl', 'tahdhib_toc.jsonl'))
assert len(chunks) == len(s13) == 10456

def point(v):
    if isinstance(v, list):
        return (v[0] + v[-1]) / 2
    return v

def med_of(cands):
    d = [point(c['value']) for c in cands if isinstance(point(c['value']), (int, float))]
    return sorted(d)[len(d) // 2] if d else None

def old_med(r):
    return med_of([c if isinstance(c, dict) else {'value': c} for c in (r.get('death_candidates') or [])])

import re as _re
HDR_CUT = _re.compile(r'\n\s*[٠-٩0-9]{1,4}\s*-\s*')
def ordered_core(name):
    toks = [w.strip(' ،:') for w in _re.split(r'\s+', name or '')]
    out = []
    for w in toks:
        if len(w) <= 1 or any(c.isdigit() for c in w):
            continue
        w = 'بن' if w == 'ابن' else w
        w = {'أبي': 'أبو', 'أبا': 'أبو'}.get(w, w)
        out.append(w)
    return out

def nasab2(toks):
    if len(toks) < 3:
        return None
    n_ism = 2 if toks[0] in ('عبد', 'أبو', 'أبي', 'أم') else 1
    ism = ' '.join(toks[:n_ism])
    rest = toks[n_ism:]
    idxs = [j for j, t in enumerate(rest) if t in ('بن', 'بنت')]
    father = grandfather = None
    def name_at(p):
        # compound names (عبد الله, أبو بكر) are a single name, not two tokens
        if p + 1 < len(rest) and rest[p] in ('عبد', 'أبو', 'أبي', 'أم'):
            return rest[p] + ' ' + rest[p + 1], p + 2
        return (rest[p] if p < len(rest) else None), p + 1
    if idxs and idxs[0] <= 1 and idxs[0] + 1 < len(rest):
        father, nxt = name_at(idxs[0] + 1)
        later = [j for j in idxs if j >= nxt]
        if later and later[0] + 1 < len(rest):
            grandfather, _ = name_at(later[0] + 1)
    return (ism, father, grandfather)

def title_name(title):
    toks = [w.strip(' :') for w in _re.split(r'\s+', title or '')]
    CODES = {'خ', 'م', 'د', 'ت', 'س', 'ق', 'ع', 'خت', 'مق', 'تم', 'سي', 'قد', 'ل',
             'عس', 'ص', 'فق', 'ر', 'ز', 'مد', 'بخ', 'كد', 'كن', 'ف', 'ي'}
    while toks and (toks[0] in CODES or len(toks[0]) <= 1
                    or all(c.isdigit() or c in '٠١٢٣٤٥٦٧٨٩-' for c in toks[0])):
        toks.pop(0)
    while toks and toks[0].strip(':') in ('تمييز',):
        toks.pop(0)
    return ' '.join(toks)

def nasab_match(a, b):
    if not a or not b or not a[1] or not b[1]:
        return False
    if a[0] != b[0] or a[1] != b[1]:
        return False
    if a[2] and b[2] and a[2] != b[2]:
        return False
    return True

stats = collections.Counter()
audit_conflicts, big_movers = [], []
out = open('tahdhib_merged_v49gs.jsonl', 'w', encoding='utf-8')
for i, r in enumerate(rows):
    om = old_med(r)
    members = [m for m in (r.get('member_rows') or []) if isinstance(m, int) and 0 <= m < len(chunks)]
    zone_cands = []
    if members:
        # v3 guard: pool zones only over member chunks whose TOC title nasab
        # matches the row's own header nasab (chunk 52's title is Ahmad ibn
        # Bashir while the row is Ahmad ibn Budayl — its zone is Bashir's).
        own_core = ordered_core(title_name(r.get('header') or ''))
        own_n = nasab2(own_core)
        use = []
        for m in dict.fromkeys(members):
            tcore = ordered_core(title_name(chunks[m][1] or ''))
            tn = nasab2(tcore)
            # pool on a full nasab match, or on exact name-core identity
            # (headers without a بن nasab — Jarhad, Arbada — can still be
            # identified when the chunk title is the same name string)
            if nasab_match(own_n, tn) or (own_core and tcore == own_core):
                use.append(m)
        if not use:
            stats['no_matching_chunk'] += 1
        if own_n is None or own_n[1] is None:
            stats['guard_no_own_nasab'] += 1
        for m in use:
            text = chunks[m][2]
            z = text.find('روى عنه')
            zone = text[z:] if z >= 0 else text
            if z < 0:
                stats['no_zone_marker'] += 1
            else:
                # A4 chunk-boundary discipline: the subject's entry ends at
                # the next entry header inside the chunk; everything past it
                # is a neighbor's text (the b1 census's bleed mechanism).
                hm = HDR_CUT.search(zone, 8)
                if hm:
                    zone = zone[:hm.start()]
                    stats['zone_header_cuts'] += 1
            zone_cands.extend(ex.death_candidates(zone))
    else:
        stats['no_text'] += 1
    tq = r.get('taqrib') or {}
    if tq.get('name'):
        # v4.2 misjoin guard: an attachment whose ism provably disagrees with
        # the row's own header is another man's record (row 199 carried Ishaq
        # ibn Umar's tabaqa for Ibrahim ibn Salim, era-erasing his true dates).
        # Ignore such attachments entirely; kunya-headed names are exempt
        # (their ism cannot be read off safely).
        h_ism = nasab2(ordered_core(title_name(r.get('header') or '')))
        t_ism = nasab2(ordered_core(title_name(tq.get('name') or '')))
        if (h_ism and t_ism and h_ism[0] and t_ism[0]
                and not h_ism[0].startswith(('أبو', 'أم')) and not t_ism[0].startswith(('أبو', 'أم'))
                and h_ism[0] != t_ism[0]):
            stats['taqrib_misjoin_ignored'] += 1
            tq = {}
    tab, td = tq.get('tabaqa'), tq.get('death')
    rejected = list(r.get('death_rejected') or [])

    def filt(cands, tag):
        kept = []
        for c in cands:
            c = c if isinstance(c, dict) else {'value': c}
            p = point(c['value'])
            if not isinstance(p, (int, float)):
                continue
            if p > 360:
                rejected.append({**c, 'reason': 'ceiling_san'})
                stats['ceiling_rejected'] += 1
                continue
            if tab in WINDOWS:
                lo, hi = WINDOWS[tab]
                if p < lo - 40 or p > hi + 40:
                    rejected.append({**c, 'reason': 'era_window_san'})
                    stats['era_rejected'] += 1
                    continue
            kept.append(c)
        return kept

    zone_cands = filt(zone_cands, 'zone')
    old_cands = filt(list(r.get('death_candidates') or []), 'old')
    if zone_cands:
        zm = med_of(zone_cands)
        base = list(zone_cands)
        for c in old_cands:
            p = point(c['value'])
            if abs(p - zm) <= 5 or (isinstance(td, int) and abs(p - td) <= 10):
                if all(point(b['value']) != p for b in base):
                    base.append(c)
            else:
                rejected.append({**c, 'reason': 'superseded_by_zone'})
                stats['superseded_by_zone'] += 1
    else:
        base = old_cands
    rule = 'span_only'
    if isinstance(td, int):
        confirmed = [c for c in base if abs(point(c['value']) - td) <= 2]
        if confirmed:
            final = [c for c in base if abs(point(c['value']) - td) <= 10]
            for c in base:
                if c not in final:
                    rejected.append({**c, 'reason': 'taqrib_unconfirmed'})
                    stats['taqrib_unconfirmed_rejected'] += 1
            base = final
            rule = 'taqrib_confirmed'
            stats['taqrib_confirmed'] += 1
        elif base:
            # v4 CORROBORATED OVERRIDE (Gemini rounds 99-100): a Taqrib value
            # may not blast away a Tahdhib set on a >2y conflict without
            # cross-source corroboration (a span/old candidate within +/-10y
            # of it). Corroborated: the value JOINS the set, nothing evicted.
            # Uncorroborated: the Tahdhib set stands, the value is rejected
            # and the conflict audited (the b2 census: 79 rows were silently
            # overridden by Taqrib parse errors under the v3 rule).
            pool = [point(c['value']) for c in base] + [point(c['value']) for c in old_cands] + [point(c['value']) for c in zone_cands]
            audit_conflicts.append({'row': i, 'header': (r.get('header') or '')[:60],
                                    'taqrib_death': td,
                                    'span_candidates': [point(c['value']) for c in base],
                                    'corroborated': any(abs(p - td) <= 10 for p in pool)})
            if audit_conflicts[-1]['corroborated']:
                base = base + [{'value': td, 'source': 'taqrib', 'snippet': 'taqrib death (corroborated conflict)'}]
                rule = 'taqrib_conflict_corroborated'
                stats['taqrib_conflicts_corroborated'] += 1
            else:
                rejected.append({'value': td, 'source': 'taqrib',
                                 'snippet': 'taqrib death (uncorroborated conflict)',
                                 'reason': 'taqrib_uncorroborated'})
                rule = 'taqrib_conflict_rejected'
                stats['taqrib_conflicts_rejected'] += 1
        else:
            base = [{'value': td, 'source': 'taqrib', 'snippet': 'taqrib death'}]
            rule = 'taqrib_gain'
            stats['taqrib_gains'] += 1
    pts = [point(c['value']) for c in base]
    med = None
    if pts:
        med = statistics.median(pts)
        if len(pts) >= 3:
            pts2 = [p for p in pts if abs(p - med) <= 25] or pts
            med = statistics.median(pts2)
        med = int(med) if float(med).is_integer() else med
    r['death_candidates'] = base
    r['death_rejected'] = rejected
    r['death'] = ([min(pts), max(pts)] if len(pts) > 1 and min(pts) != max(pts)
                  else (pts[0] if pts else None))
    r['med_death'] = med
    if om != med:
        stats['med_changed'] += 1
        if om is None:
            stats['gained_death'] += 1
        elif med is None:
            stats['lost_death'] += 1
        elif abs(om - med) > 10:
            stats['big_movers'] += 1
            big_movers.append({'row': i, 'header': (r.get('header') or '')[:50], 'old': om, 'new': med, 'rule': rule})
    out.write(json.dumps(r, ensure_ascii=False) + '\n')
out.close()
json.dump({'conflicts': audit_conflicts, 'big_movers': big_movers},
          open('death_audit_g.json', 'w'), ensure_ascii=False)
json.dump(dict(stats), open('death_sanitize_stats_g.json', 'w'), ensure_ascii=False)
print(dict(stats))
new = [json.loads(l) for l in open('tahdhib_merged_v49gs.jsonl', encoding='utf-8')]
for i, nm in ((200, "Ibrahim ibn Sa'd"), (5613, "Ma'mar"), (9760, "al-Awza'i"), (52, 'Ahmad ibn Budayl'), (2109, 'Ibn Tulayd'), (5972, 'al-Farawi')):
    print(nm, '| med:', new[i].get('med_death'), '| taq death:', (new[i].get('taqrib') or {}).get('death'))
print('rows with med_death now:', sum(1 for r in new if r.get('med_death') is not None))
