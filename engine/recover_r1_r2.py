#!/usr/bin/env python3
"""Phase 3 Item 1 Step 1B: R1 + R2 recovery (round-95 Q2 protocol).
R1: census-verified absent Tahdhib entries (census_absent_verified.json minus
adjudicated prose artifacts) — slice from assembly (c) at the census offset,
Stage-1 extract (extract13), pool + reduce (B32.reduce_group), stub iff
<2 grm-eligible groups or span <300 chars. Host chunks get a hard eviction:
the host stage1 row is re-extracted from the chunk text with all R1 slices
in it cut out (replacement recorded for the v49f build).
R2: the 9 merge-lost entries — rebuilt from their stage1 rows via the
build_entity_dataset3 pooling transform + reduce.
Taqrib attach: strict nasab / tj5 matcher (taqrib_relink rules), never
stealing an entry already attached to an existing row.
Outputs: recovery_new_rows.json, recovery_host_updates.json, recovery_audit.json
"""
import json, re, sys, collections
sys.path.insert(0, '.')
import extract13 as ex
import taqrib_join5 as tj5

# build_v32_final's reduce_group + lexicon deps, without its pipeline main
_b32src = open('build_v32_final.py', encoding='utf-8').read()
B32 = type(sys)('b32')
exec(_b32src[:_b32src.index('stats = Counter()')], B32.__dict__)
WHITELIST = set(json.load(open('critic_whitelist.json', encoding='utf-8'))['whitelist'])

# ---------- assembly (c) + chunk spans (census4 logic) ----------
pages = []
for line in open('tahdhib_pages.jsonl', encoding='utf-8'):
    line = line.strip()
    if line:
        pages.append(json.loads(line))
pages.sort(key=lambda p: p.get('sequence_num', 0))
asm = '\n'.join(ex.norm(p.get('body', '')) for p in pages)
assert len(asm) == 13337945, len(asm)
chunks = ex.load_book_hybrid('tahdhib_pages.jsonl', 'tahdhib_toc.jsonl')
spans = []
for ci, (no, title, text, fn, x) in enumerate(chunks):
    start = -1
    for probe_len in (120, 60, 40):
        probe = text[:probe_len]
        if not probe:
            break
        j = asm.find(probe)
        if j >= 0:
            start = j
            break
    spans.append([start, start + len(text)] if start >= 0 else None)
order = sorted((spans[ci][0], ci) for ci in range(len(chunks)) if spans[ci] is not None)
for k, (s0, ci) in enumerate(order):
    nxt = order[k + 1][0] if k + 1 < len(order) else len(asm)
    spans[ci][1] = min(spans[ci][0] + len(chunks[ci][2]), nxt)

def chunk_at(off):
    for ci, sp in enumerate(spans):
        if sp and sp[0] <= off < sp[1]:
            return ci
    return None

# ---------- event boundaries ----------
c4 = json.load(open('census4.json', encoding='utf-8'))
c5 = json.load(open('census5.json', encoding='utf-8'))
all_offs = set()
for v in c4['own'].values():
    all_offs.add(v['off'])
for s in c4['swallowed']:
    all_offs.add(s['off'])
for e in c5['b_events']:
    all_offs.add(e['off'])
for e in c5['c_events']:
    all_offs.add(e['off'])
all_offs = sorted(all_offs)

def next_off(off):
    import bisect
    i = bisect.bisect_right(all_offs, off)
    return all_offs[i] if i < len(all_offs) else len(asm)

# ---------- helpers ----------
CITY = [('البصري', 'basra'), ('الكوفي', 'kufa'), ('الحمصي', 'homs'), ('الشامي', 'sham'),
        ('الدمشقي', 'damascus'), ('المكي', 'makka'), ('المدني', 'madina'), ('البغدادي', 'baghdad')]
def city_tags(header):
    return [c for ar, c in CITY if ar in (header or '')]

def stage1_row(entry_no, text, footnotes):
    sec, tuples, comps, sama, failures, bio, usage = ex.extract_entry(text)
    death, birth, dcands = ex.extract_dates(text)
    return {'entry': entry_no, 'is_sahabi': bool(ex.SAHABI_RE.search(text[:2000])),
            'header': sec['header'][:120], 'death': death, 'birth': birth,
            'death_candidates': dcands, 'teachers_n': len(sec['teachers']),
            'students_n': len(sec['students']), 'groups': ex.pool(tuples),
            'comparatives': comps, 'sama_notes': sama,
            'cross_book_refs': ex.cross_refs(footnotes or []),
            'canonical_usage': usage, 'failures_n': len(failures),
            '_teachers': sec['teachers'], '_students': sec['students']}

def pool_reduce(stage_rows):
    """build_entity_dataset3 pooling (min-per-axis) over B32-reduced groups."""
    pooled = {}
    for r in stage_rows:
        for g in r.get('groups', []):
            g = dict(g)
            obs, spread = B32.reduce_group(g)
            g['obs_2d'] = obs
            g['obs_spread'] = spread
            g['fit_weight'] = 1.0 / (1 + spread) if spread >= 2 else 1.0
            g['obs_2d_conflict'] = spread > 0
            g['grm_eligible'] = g.get('critic') in WHITELIST
            g.setdefault('critic_role', 'CRITIC')
            key = (g.get('critic'), g.get('scope'), g.get('scope_kind'), g.get('scope_teacher'))
            o = g.get('obs_2d') or {}
            if isinstance(o, list):
                o = {'hon': o[0] if len(o) > 0 else None, 'mem': o[1] if len(o) > 1 else None}
            if key not in pooled:
                ng = dict(g); ng['obs_2d'] = o
                pooled[key] = ng
            else:
                cur = pooled[key].setdefault('obs_2d', {})
                if isinstance(cur, list):
                    cur = {'hon': cur[0] if len(cur) > 0 else None, 'mem': cur[1] if len(cur) > 1 else None}
                    pooled[key]['obs_2d'] = cur
                for ax in ('hon', 'mem'):
                    vals = [x for x in (cur.get(ax), o.get(ax)) if x is not None]
                    if vals:
                        cur[ax] = min(vals)
    out = []
    for g in pooled.values():
        o = g.get('obs_2d')
        if isinstance(o, dict):
            g['obs_2d'] = [o.get('hon'), o.get('mem')]
        out.append(g)
    return out

def merge_entity(stage_rows, entry_no, source):
    ms = sorted(stage_rows, key=lambda r: -(len(r.get('groups', [])) * 10 + (r.get('teachers_n') or 0) + (r.get('students_n') or 0)))
    prim = ms[0]
    dc = {}
    for r in ms:
        for c in r.get('death_candidates', []):
            if isinstance(c, dict) and isinstance(c.get('value'), int):
                dc[c['value']] = c
    teachers = prim.get('_teachers') or []
    students = prim.get('_students') or []
    for r in ms[1:]:
        for t in (r.get('_teachers') or []):
            if t not in teachers: teachers.append(t)
        for t in (r.get('_students') or []):
            if t not in students: students.append(t)
    return {'entry': entry_no, 'entries': [entry_no] if entry_no else [],
            'header': prim.get('header'), 'is_sahabi': any(r.get('is_sahabi') for r in ms),
            'death': prim.get('death'), 'birth': prim.get('birth'),
            'death_candidates': list(dc.values()),
            'teachers_n': max((r.get('teachers_n') or 0) for r in ms),
            'students_n': max((r.get('students_n') or 0) for r in ms),
            'groups': pool_reduce(ms),
            'comparatives': [c for r in ms for c in (r.get('comparatives') or [])],
            'sama_notes': [s for r in ms for s in (r.get('sama_notes') or [])],
            'cross_book_refs': [x for r in ms for x in (r.get('cross_book_refs') or [])],
            'canonical_usage': [u for r in ms for u in (r.get('canonical_usage') or [])],
            'failures_n': sum(r.get('failures_n') or 0 for r in ms),
            'taqrib': None, 'taqrib_purged': False, 'member_rows': [],
            'city_tags': city_tags(prim.get('header')), 'recovery_source': source,
            '_teachers': teachers, '_students': students}

# ---------- taqrib matcher (taqrib_relink rules) ----------
def ordered_core(name):
    toks = [w.strip(' ،:') for w in re.split(r'\s+', ex.norm(name or ''))]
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
    if idxs and idxs[0] <= 1 and idxs[0] + 1 < len(rest):
        father = rest[idxs[0] + 1]
        later = [j for j in idxs if j > idxs[0] + 1]
        if later and later[0] + 1 < len(rest):
            grandfather = rest[later[0] + 1]
    return (ism, father, grandfather)

def title_name(h):
    toks = [w.strip(' :') for w in re.split(r'\s+', h or '')]
    CODES = {'خ', 'م', 'د', 'ت', 'س', 'ق', 'ع', 'خت', 'مق', 'تم', 'سي', 'قد', 'ل',
             'عس', 'ص', 'فق', 'ر', 'ز', 'مد', 'بخ', 'كد', 'كن', 'ف', 'ي'}
    while toks and (toks[0] in CODES or len(toks[0]) <= 1
                    or all(c.isdigit() or c in '٠١٢٣٤٥٦٧٨٩-' for c in toks[0])):
        toks.pop(0)
    return ' '.join(toks)

taq = json.load(open('taqrib_parsed_v2.json', encoding='utf-8'))
tfix = json.load(open('taqrib_fixed.json', encoding='utf-8'))
for t in taq:
    f = tfix.get(str(t['no']))
    if f:
        t['death'], t['tabaqa'] = f['death'], f['tabaqa']
taq_nasab = [nasab2(ordered_core(t['name'])) for t in taq]
taq_toks = [tj5.name_tokens(t['name']) for t in taq]
by_first = collections.defaultdict(list)
for k, t in enumerate(taq):
    toks = ordered_core(t['name'])
    if toks:
        by_first[toks[0]].append(k)
rows_now = [json.loads(l) for l in open('tahdhib_merged_v49e4s.jsonl', encoding='utf-8')]
used_taq = {r['taqrib']['no'] for r in rows_now if r.get('taqrib')}

def taqrib_attach(header):
    core = ordered_core(title_name(header or ''))
    if not core:
        return None, 'no_core'
    own = nasab2(core)
    cands = []
    for k in by_first.get(core[0], []):
        if k in used_taq:
            continue
        tn = taq_nasab[k]
        ok = False
        if own and tn and own[1] and tn[1] and own[0] == tn[0] and own[1] == tn[1] \
           and not (own[2] and tn[2] and own[2] != tn[2]):
            ok = True
        if not ok:
            try:
                if tj5.name_score(tj5.name_tokens(header), taq_toks[k]) >= 1.0:
                    ok = True
            except Exception:
                pass
        if ok:
            cands.append(k)
    if len(cands) == 1:
        t = taq[cands[0]]
        return {'no': t['no'], 'name': t['name'], 'tabaqa': t['tabaqa'],
                'death': t['death'], 'tadlis': t.get('tadlis'),
                'grade_raw': t.get('grade_raw'), 'codes': t.get('codes')}, 'attached'
    return None, ('ambiguous_%d' % len(cands) if cands else 'no_match')

# ---------- R1 ----------
PROSE = {5, 1970, 3068, 3576, 5408}
events = json.load(open('census_absent_verified.json', encoding='utf-8'))
new_rows, audit, host_slices = [], [], collections.defaultdict(list)
for e in events:
    if e['num'] in PROSE:
        continue
    off = e['off']
    end = min(next_off(off), off + 6000)
    sl = asm[off:end]
    host = e.get('chunk')
    if host is None:
        host = chunk_at(off)
    if host is not None:
        host_slices[host].append((off, end))
    fn = chunks[host][3] if host is not None else []
    sr = stage1_row(e['num'], sl, fn)
    ent = merge_entity([sr], e['num'], 'phase3_r1_slice')
    ent['member_rows'] = []
    linkable = sum(1 for g in ent['groups'] if g.get('grm_eligible')
                   and ((g.get('obs_2d') or [None, None])[0] is not None
                        or (g.get('obs_2d') or [None, None])[1] is not None))
    stub = linkable < 2 or len(sl) < 300
    tq, tq_note = taqrib_attach(ent['header'])
    ent['taqrib'] = tq
    if tq:
        used_taq.add(tq['no'])
    ent['stub'] = stub
    new_rows.append(ent)
    audit.append({'class': 'R1', 'num': e['num'], 'kind': e['kind'], 'off': off,
                  'span': len(sl), 'header': ent['header'], 'groups': len(ent['groups']),
                  'linkable': linkable, 'stub': stub, 'host_chunk': host,
                  'taqrib': tq_note if not tq else tq['no'],
                  'teachers_n': ent['teachers_n'], 'students_n': ent['students_n']})

# ---------- host evictions ----------
host_updates = {}
member_of = {}
for i, r in enumerate(rows_now):
    for m in (r.get('member_rows') or []):
        if isinstance(m, int):
            member_of[m] = i
for host, cuts in host_slices.items():
    sp = spans[host]
    if sp is None:
        continue
    text = asm[sp[0]:sp[1]]
    rel = sorted((a - sp[0], b - sp[0]) for a, b in cuts)
    pieces, pos = [], 0
    for a, b in rel:
        pieces.append(text[pos:a])
        pos = max(pos, b)
    pieces.append(text[pos:])
    remainder = ''.join(pieces)
    # No skip: chunks 678/1611/8846 verified by hand — each chunk IS the
    # recovered entry's own text inside a group shell whose real content
    # lives in other member chunks; a tiny remainder is the truthful
    # post-eviction contribution of the chunk.
    sr = stage1_row(chunks[host][0], remainder, chunks[host][3])
    drow = member_of.get(host)
    host_updates.setdefault(str(drow), {})[str(host)] = sr
    audit.append({'class': 'HOST_EVICT', 'chunk': host, 'dataset_row': drow,
                  'old_groups': None, 'new_groups': len(sr['groups']),
                  'remainder': len(remainder)})

# ---------- R2 ----------
s13 = [json.loads(l) for l in open('tahdhib_stage1_v13_raw.jsonl', encoding='utf-8')]
R2 = {2113: [2199, 2200, 2201, 2202], 3480: [3431], 3755: [4238], 3860: [4335],
      3955: [4422], 4233: [4670], 5475: [5825], 6123: [6454, 6455], 7868: [10224]}
for num, idxs in R2.items():
    srs = []
    for ix in idxs:
        r = dict(s13[ix])
        sec = ex.split_sections(chunks[ix][2])
        r['_teachers'] = sec['teachers']
        r['_students'] = sec['students']
        srs.append(r)
    ent = merge_entity(srs, num, 'phase3_r2_stage1')
    ent['member_rows'] = idxs
    linkable = sum(1 for g in ent['groups'] if g.get('grm_eligible')
                   and ((g.get('obs_2d') or [None, None])[0] is not None
                        or (g.get('obs_2d') or [None, None])[1] is not None))
    tq, tq_note = taqrib_attach(ent['header'])
    ent['taqrib'] = tq
    if tq:
        used_taq.add(tq['no'])
    ent['stub'] = linkable < 2
    new_rows.append(ent)
    audit.append({'class': 'R2', 'num': num, 'kind': 'stage1', 'off': None,
                  'span': None, 'header': ent['header'], 'groups': len(ent['groups']),
                  'linkable': linkable, 'stub': ent['stub'], 'host_chunk': None,
                  'taqrib': tq_note if not tq else tq['no'],
                  'teachers_n': ent['teachers_n'], 'students_n': ent['students_n']})

json.dump(new_rows, open('recovery_new_rows.json', 'w'), ensure_ascii=False)
json.dump(host_updates, open('recovery_host_updates.json', 'w'), ensure_ascii=False)
json.dump(audit, open('recovery_audit.json', 'w'), ensure_ascii=False, indent=1)
print('new rows:', len(new_rows), '| stubs:', sum(1 for r in new_rows if r['stub']),
      '| host rows to rebuild:', len(host_updates))
for a in audit:
    print(a['class'], a.get('num', a.get('chunk')), '| groups', a.get('groups'),
          '| linkable', a.get('linkable'), '| stub', a.get('stub'), '| taq', a.get('taqrib'),
          '|', (a.get('header') or '')[:44])
