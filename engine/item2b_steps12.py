#!/usr/bin/env python3
"""Item 2b steps 1-2: re-home the 204 OFF_+1 groups + boundary-sibling sweep."""
import json, collections, re, bisect, unicodedata, importlib.util, sys
sys.path.insert(0, '.')
asm = open('asm_c.txt', encoding='utf-8').read()
sp = json.load(open('spans_c.json', encoding='utf-8'))['spans']
starts = [s[1] for s in sp]
def span_at(pos):
    i = bisect.bisect_right(starts, pos) - 1
    return i if i >= 0 else None
def norm(s):
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[ً-ٰٟ]', '', s)
    return s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').strip()
CODE = re.compile(r'^(تمييز|ومن الأوهام|[خمدتسقعكنبفليص]{1,5})\s*[:：]?\s*')
def name_core(h):
    h = norm(h or '')
    h = re.sub(r'^[٠-٩0-9]{1,4}\s*-\s*', '', h)
    h = CODE.sub('', h)
    return re.sub(r'\s+', ' ', h).strip(' ،.')
spec = importlib.util.spec_from_file_location('rp', 'reduce_patched.py')
rp = importlib.util.module_from_spec(spec); spec.loader.exec_module(rp)
rows = [json.loads(l) for l in open('tahdhib_merged_v49is.jsonl', encoding='utf-8')]
by_entry = collections.defaultdict(list)
for i, r in enumerate(rows):
    by_entry[str(r.get('entry'))].append(i)
    for e in (r.get('entries') or []): by_entry[str(e)].append(i)
MANUAL = {2868: 10273, 4666: 10674}
ABSENT_HOSTS = {273}
def owner_span(m):
    ph = m['phrases'][0]
    j = asm.find(ph)
    while j != -1:
        i = span_at(j)
        if i is not None and sp[i][0] == m['span_entry']: return sp[i]
        j = asm.find(ph, j + 1)
    return None
def resolve_owner(m):
    if m['row'] in MANUAL: return MANUAL[m['row']]
    if m['row'] in ABSENT_HOSTS: return None
    cands = list(dict.fromkeys(by_entry.get(m['span_entry'], [])))
    if len(cands) == 1: return cands[0]
    s = owner_span(m)
    sname = name_core(s[2]) if s else ''
    toks = [t for t in sname.split() if len(t) > 2]
    scored = sorted(((sum(1 for t in toks if t in name_core(rows[c].get('header'))), c) for c in cands), reverse=True)
    if scored and (len(scored) == 1 or scored[0][0] > scored[1][0]): return scored[0][1]
    if scored and scored[0][0] > 0:
        return max((c for sc, c in scored if sc == scored[0][0]), key=lambda c: len(rows[c].get('groups', [])))
    return None
def min_axis(a, b):
    vals = [v for v in (a, b) if v is not None]
    return min(vals) if vals else None
def move_group(host_i, owner_i, g, audit, tag):
    owner = rows[owner_i]
    for og in owner.get('groups', []):
        if og.get('critic') == g.get('critic') and og.get('scope_kind', 'GLOBAL') == g.get('scope_kind', 'GLOBAL') and (og.get('scope_teacher') or og.get('scope_teacher_name')) == (g.get('scope_teacher') or g.get('scope_teacher_name')):
            mph = list(og.get('phrases') or [])
            for p in g.get('phrases') or []:
                if p not in mph: mph.append(p)
            for field in ('tokens', 'semantics'):
                mt = list(og.get(field) or [])
                for t in g.get(field) or []:
                    if t not in mt: mt.append(t)
                if mt: og[field] = mt
            og['phrases'] = mph
            fresh, spread = rp.reduce_group(og)
            old = og.get('obs_2d') or [None, None]
            og['obs_2d'] = [min_axis(old[0], fresh[0]), min_axis(old[1], fresh[1])]
            og['obs_spread'] = spread; og['obs_2d_conflict'] = spread > 0
            og['fit_weight'] = 1.0 / (1 + spread) if spread >= 2 else 1.0
            og['n_obs'] = og.get('n_obs', 1) + g.get('n_obs', 1)
            srcs = og.setdefault('sources', [])
            if 'homing_2b' not in srcs: srcs.append('homing_2b')
            audit.append({'tag': tag, 'action': 'merged', 'from': host_i, 'to': owner_i, 'critic': g.get('critic')})
            return 'merged'
    g = dict(g)
    srcs = list(g.get('sources') or [])
    if 'homing_2b' not in srcs: srcs.append('homing_2b')
    g['sources'] = srcs
    owner.setdefault('groups', []).append(g)
    audit.append({'tag': tag, 'action': 'moved', 'from': host_i, 'to': owner_i, 'critic': g.get('critic')})
    return 'moved'
aud = json.load(open('homing_audit_result.json', encoding='utf-8'))
mm = aud['mishomed_list']
audit = []
total_before = sum(len(r.get('groups', [])) for r in rows)
# STEP 1
for m in mm:
    host = rows[m['row']]
    gi = next((k for k, g in enumerate(host.get('groups', [])) if g.get('critic') == m['critic'] and g.get('phrases') == m['phrases']), None)
    assert gi is not None, m
    g = host['groups'].pop(gi)
    owner = resolve_owner(m)
    if owner is None:
        audit.append({'tag': 'step1', 'action': 'removed_owner_absent', 'from': m['row'], 'critic': m['critic'], 'phrases': m['phrases']})
    else:
        move_group(m['row'], owner, g, audit, 'step1')
# STEP 2: boundary siblings on the 121 host rows
host_rows = sorted({m['row'] for m in mm})
span_by_entry = collections.defaultdict(list)
for idx, s in enumerate(sp): span_by_entry[s[0]].append(idx)
sib_moved = 0
for hi in host_rows:
    e = str(rows[hi].get('entry'))
    idxs = span_by_entry.get(e, [])
    if len(idxs) != 1: continue
    si = idxs[0]
    if si + 1 >= len(sp): continue
    nxt = sp[si + 1]
    host_lo, host_hi = sp[si][1], nxt[1]
    keep = []
    for g in rows[hi].get('groups', []):
        verdict = None
        for ph in (g.get('phrases') or []):
            if not isinstance(ph, str) or len(ph) < 3: continue
            occ = []
            j = asm.find(ph)
            while j != -1 and len(occ) < 6:
                occ.append(j); j = asm.find(ph, j + 1)
            in_host = any(host_lo <= p < host_hi for p in occ)
            in_next = any(host_hi <= p < (sp[si + 2][1] if si + 2 < len(sp) else len(asm)) for p in occ)
            if in_host: verdict = 'keep'; break
            if in_next and not in_host: verdict = 'move'
        if verdict == 'move':
            fake_m = {'row': hi, 'span_entry': nxt[0], 'phrases': g.get('phrases') or ['']}
            owner = resolve_owner(fake_m)
            if owner is not None and owner != hi:
                move_group(hi, owner, g, audit, 'step2_sibling'); sib_moved += 1; continue
        keep.append(g)
    rows[hi]['groups'] = keep
total_after = sum(len(r.get('groups', [])) for r in rows)
print('groups before:', total_before, '| after:', total_after)
print(collections.Counter((a['tag'], a['action']) for a in audit))
print('step2 siblings moved/merged:', sib_moved)
with open('tahdhib_merged_v49js_stage12.jsonl', 'w', encoding='utf-8') as f:
    for r in rows: f.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump(audit, open('item2b_steps12_audit.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('WROTE tahdhib_merged_v49js_stage12.jsonl + item2b_steps12_audit.json')
