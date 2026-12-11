#!/usr/bin/env python3
"""Item 8 merge: Stage-2 verdicts/comparatives/attestations from
the 284 swallow-repaired entries into v46e_clean.
Drops (reviewed): Ibn Hibban Thiqat listings (not verdicts),
idx75 (student-scoped, would overstate), idx41 (author's aside,
not a critic verdict), idx191 (verdict targets the father),
idx644 (classifier's own scope says another target)."""
import json, re, sys
sys.path.insert(0, '.')
import extract13 as X

DROP_IDX = {59, 158, 167, 173, 206, 269, 446, 647, 650, 41, 75, 191, 644}
# reduce_group machinery (from build_v32_final.py)
lex = json.load(open('lexicon_axis.json', encoding='utf-8'))
LEX_BY_PHRASE, LEX_OVERRIDE = {}, {}
for e in lex:
    if e.get('override_for'): LEX_OVERRIDE[(e['override_for'], e['phrase'])] = e
    else: LEX_BY_PHRASE.setdefault(e['phrase'], e)
ptab = json.load(open('phrase_table_2d.json', encoding='utf-8'))
def normp(s): return ' '.join((s or '').replace('ـ', '').split())
PTAB = {normp(k): v for k, v in (ptab.items() if isinstance(ptab, dict) else [])}
src = open('fix_round23.py', encoding='utf-8').read()
ns = {}
exec(src[src.index('TOKEN_2D_V3'):src.index('EXEMPT')], ns)
TOKEN_FALLBACK = dict(ns['TOKEN_2D_V3'])
def reduce_group(g):
    hons, mems = [], []
    for p in g.get('phrases', []):
        lr = LEX_OVERRIDE.get((g['critic'], p)); hit = None
        if lr: hit = (lr['hon_tier'], lr['mem_tier'])
        elif p in LEX_BY_PHRASE:
            e = LEX_BY_PHRASE[p]; hit = (e['hon_tier'], e['mem_tier'])
        else:
            pv = PTAB.get(normp(p))
            if pv and pv.get('kind') in ('GLOBAL', None): hit = (pv.get('hon'), pv.get('mem'))
        if hit:
            if hit[0] is not None: hons.append(hit[0])
            if hit[1] is not None: mems.append(hit[1])
    if not hons and not mems:
        for tok in (g.get('semantics') or []):
            if tok in TOKEN_FALLBACK:
                h, mm = TOKEN_FALLBACK[tok]
                if h is not None: hons.append(h)
                if mm is not None: mems.append(mm)
    hon = min(hons) if hons else None
    mem = min(mems) if mems else None
    spread = 0
    if len(set(hons)) > 1: spread = max(spread, max(hons) - min(hons))
    if len(set(mems)) > 1: spread = max(spread, max(mems) - min(mems))
    return [hon, mem], spread

rows = [json.loads(l) for l in open('tahdhib_merged_v45e_clean.jsonl', encoding='utf-8')]
ent_of = {int(k): v for k, v in json.load(open('item8_entities.json', encoding='utf-8')).items()}
# map (entry, core) -> entity, same keys used to build item8_entities
NUMP = re.compile(r'^\s*[٠-٩0-9]+\s*[-–]\s*')
CDP = re.compile(r'^[خمدتسقعهأبج\s]+[:：]\s*')
def core_of(text):
    t = NUMP.sub('', text or ''); t = CDP.sub('', t)
    t = re.split(r'[،.(]', t)[0]
    return tuple(w for w in t.split() if w not in ('بن', 'ابن') and len(w) >= 2)[:2]
residue = json.load(open('item8_residue.json', encoding='utf-8'))
by_key = {}
for i, r in enumerate(rows):
    if r.get('entry'): by_key.setdefault((str(r['entry']), core_of(r.get('header') or '')), []).append(i)
res_by_key = {}
for o in residue:
    hdr = o['header']
    res_by_key[(str(o['entry']), core_of(hdr))] = o
entity_of_residue = {}
for key, o in res_by_key.items():
    hits = by_key.get(key, [])
    if len(hits) == 1: entity_of_residue[key] = hits[0]
# flat + classified
flat = {}
for s in range(3):
    for l in open(f'item8_shard{s}.jsonl', encoding='utf-8'):
        r = json.loads(l); flat[r['idx']] = r
allc = []
for s in range(3):
    allc += [json.loads(l) for l in open(f'item8_classified{s}.jsonl', encoding='utf-8')]
# critic canonicalization against existing vocabulary
vocab = {}
for r in rows:
    for g in r.get('groups') or []: vocab[g['critic']] = vocab.get(g['critic'], 0) + 1
CANON_TABLE = {'عمرو بن علي الفلاس': 'عمرو بن علي'}
def canon(critic):
    return CANON_TABLE.get(critic, critic)
canon_log = {}
tuples_by_ent = {}
comps_by_ent, sama_by_ent, doctrinal = {}, {}, []
unmapped = 0
for c in allc:
    if c['idx'] in DROP_IDX: continue
    f = flat[c['idx']]
    key = (str(f['entry']), core_of(f['header']))
    e = entity_of_residue.get(key)
    if e is None: unmapped += 1; continue
    if c['class'] == 'SCOPED_VERDICT' and c.get('critic') and c.get('phrase'):
        critic = canon(c['critic'])
        if critic != c['critic']: canon_log[c['critic']] = critic
        scope_kind = 'PAIR' if c.get('scope') else 'GLOBAL'
        t = {'critic': critic, 'via': None, 'seg': c['idx'],
             'scope_kind': scope_kind, 'scope_teacher': c.get('scope'),
             'phrases': [c['phrase']], 'semantics': X.semantic_tokens(critic, [c['phrase']]),
             'clause': f['seg'][:130], 'feeds': X.feeds_of(scope_kind, [c['phrase']]),
             'source': 'STAGE2_ITEM8'}
        tuples_by_ent.setdefault(e, []).append(t)
    elif c['class'] == 'COMPARATIVE_RANK':
        comps_by_ent.setdefault(e, []).append({'type': 'COMPARATIVE_RANK', 'critic': c.get('critic'),
                                               'via': None, 'raw': f['seg'][:300], 'source': 'stage2_item8'})
    elif c['class'] == 'LINK_ATTESTATION':
        sama_by_ent.setdefault(e, []).append({'critic': c.get('critic'), 'teacher': None,
                                              'raw': f['seg'][:300], 'source': 'stage2_item8'})
    elif c['class'] == 'DOCTRINAL_AFFILIATION':
        doctrinal.append({'entity': e, 'seg': f['seg'][:200], 'note': c.get('note')})
print('unmapped classified records:', unmapped)
print('critic canonicalizations:', canon_log)
stats = {'new_groups': 0, 'merged_groups': 0, 'first_groups': 0, 'comps': 0, 'sama': 0}
for e, tups in tuples_by_ent.items():
    r = rows[e]
    had = len(r.get('groups') or []) > 0
    pooled = X.pool(tups)
    existing = {(g['critic'], g.get('scope_kind', 'GLOBAL'), g.get('scope_teacher'), g.get('feeds')): g
                for g in (r.get('groups') or [])}
    for g in pooled:
        key = (g['critic'], g.get('scope_kind', 'GLOBAL'), g.get('scope_teacher'), g.get('feeds'))
        if key in existing:
            eg = existing[key]
            for p in g['phrases']:
                if p not in eg['phrases']: eg['phrases'].append(p)
            eg['n_obs'] = eg.get('n_obs', 1) + g.get('n_obs', 1)
            srcs = eg.setdefault('sources', [])
            if 'tahdhib_stage2_item8' not in srcs: srcs.append('tahdhib_stage2_item8')
            obs, spread = reduce_group(eg)
            eg['obs_2d'], eg['obs_spread'] = obs, spread
            eg['fit_weight'] = 1.0 / (1 + spread) if spread >= 2 else 1.0
            eg['obs_2d_conflict'] = spread > 0
            eg['grm_eligible'] = obs != [None, None]
            stats['merged_groups'] += 1
        else:
            obs, spread = reduce_group(g)
            g['obs_2d'], g['obs_spread'] = obs, spread
            g['fit_weight'] = 1.0 / (1 + spread) if spread >= 2 else 1.0
            g['obs_2d_conflict'] = spread > 0
            g['grm_eligible'] = obs != [None, None]
            g['critic_role'] = 'CRITIC'
            g['sources'] = ['tahdhib_stage2_item8']
            r.setdefault('groups', []).append(g)
            stats['new_groups'] += 1
    if not had and (r.get('groups')): stats['first_groups'] += 1
for e, cs in comps_by_ent.items():
    rows[e].setdefault('comparatives', []).extend(cs); stats['comps'] += len(cs)
for e, ss in sama_by_ent.items():
    rows[e].setdefault('sama_notes', []).extend(ss); stats['sama'] += len(ss)
json.dump(doctrinal, open('item8_doctrinal.json', 'w', encoding='utf-8'), ensure_ascii=False)
with open('tahdhib_merged_v46e_clean.jsonl', 'w', encoding='utf-8') as fh:
    for r in rows: fh.write(json.dumps(r, ensure_ascii=False) + '\n')
print('merge stats:', stats)
print('total groups v45e -> v46e:', sum(len([json.loads(l) for l in open("tahdhib_merged_v45e_clean.jsonl", encoding="utf-8")][i].get("groups") or []) for i in range(0)), '(skip)')
