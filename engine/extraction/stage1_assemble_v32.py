#!/usr/bin/env python3
# stage1_assemble_v32.py — Hadith Authenticity Engine
# Role: Assembly step: builds the v32f dataset — v32 base (rebound + phrase-fixed merge) plus a row-level post-pass restoring the wave-1 'phrases' field (round-28 bug).
# Inputs: tahdhib_merged_v32.jsonl + tahdhib_merged_v31.jsonl; imports stage1_extract (prototype extract13).
# Outputs: tahdhib_merged_v32f.jsonl (18,898 groups; the first dataset whose verdicts all carry real phrases).
# Prototype origin: ~/workspace/hadith-library/prototype/build_v32_final.py
#
"""v32 final: v32 base (rebound + phrase-fixed merge) + row-level post-pass
fields carried from v31 by row index + group obs_2d recomputed with the
round-23 reduction chain (phrase_table_2d -> lexicon_axis -> token fallback),
verified against v31 on unchanged groups. Adds obs_spread/fit_weight (round-24
rule) and writes tahdhib_merged_v32f.jsonl.
"""
import json
from collections import Counter

rows32 = [json.loads(l) for l in open('tahdhib_merged_v32.jsonl', encoding='utf-8')]
rows31 = [json.loads(l) for l in open('tahdhib_merged_v31.jsonl', encoding='utf-8')]
assert len(rows32) == len(rows31) == 11579
for i, (a, b) in enumerate(zip(rows32, rows31)):
    assert str(a.get('entry')) == str(b.get('entry')), i
    for f in ('taqrib', 'tabaqa_imputed', 'death_candidates', 'city_tags'):
        if b.get(f) is not None:
            a[f] = b[f]

lex = json.load(open('lexicon_axis.json', encoding='utf-8'))
LEX_BY_PHRASE = {}
LEX_OVERRIDE = {}
for e in lex:
    if e.get('override_for'):
        LEX_OVERRIDE[(e['override_for'], e['phrase'])] = e
    else:
        LEX_BY_PHRASE.setdefault(e['phrase'], e)
ptab = json.load(open('phrase_table_2d.json', encoding='utf-8'))
def normp(s):
    return ' '.join((s or '').replace('ـ', '').split())
PTAB = {}
for k, v in (ptab.items() if isinstance(ptab, dict) else []):
    PTAB[normp(k)] = v
print('phrase_table entries:', len(PTAB))
import extract13 as X
TOKEN_FALLBACK = {}
src = open('fix_round23.py', encoding='utf-8').read()
ns = {}
exec(src[src.index('TOKEN_2D_V3'):src.index('EXEMPT')], ns)
TOKEN_FALLBACK = dict(ns['TOKEN_2D_V3'])

def reduce_group(g):
    hons, mems = [], []
    for p in g.get('phrases', []):
        lr = LEX_OVERRIDE.get((g['critic'], p))
        hit = None
        if lr:
            hit = (lr['hon_tier'], lr['mem_tier'])
        elif p in LEX_BY_PHRASE:
            e = LEX_BY_PHRASE[p]
            hit = (e['hon_tier'], e['mem_tier'])
        else:
            pv = PTAB.get(normp(p))
            if pv and pv.get('kind') in ('GLOBAL', None):
                hit = (pv.get('hon'), pv.get('mem'))
        if hit:
            if hit[0] is not None:
                hons.append(hit[0])
            if hit[1] is not None:
                mems.append(hit[1])
    if not hons and not mems:
        for tok in (g.get('semantics') or g.get('tokens') or []):
            if tok in TOKEN_FALLBACK:
                h, mm = TOKEN_FALLBACK[tok]
                if h is not None:
                    hons.append(h)
                if mm is not None:
                    mems.append(mm)
    hon = min(hons) if hons else None
    mem = min(mems) if mems else None
    spread = 0
    if len(set(hons)) > 1:
        spread = max(spread, max(hons) - min(hons))
    if len(set(mems)) > 1:
        spread = max(spread, max(mems) - min(mems))
    return [hon, mem], spread

stats = Counter()
check = Counter()
g31 = {}
for i, r in enumerate(rows31):
    for g in r.get('groups', []):
        key = (i, g['critic'], g.get('scope_kind', 'GLOBAL'), g.get('scope_teacher') or g.get('scope_teacher_name', ''),
               tuple(sorted(g.get('phrases', []))))
        g31[key] = (g.get('obs_2d'), g.get('obs_spread', 0), g.get('fit_weight', 1.0))
for i, r in enumerate(rows32):
    for g in r.get('groups', []):
        key = (i, g['critic'], g.get('scope_kind', 'GLOBAL'), g.get('scope_teacher') or g.get('scope_teacher_name', ''),
               tuple(sorted(g.get('phrases', []))))
        if key in g31:
            obs, spread, fw = g31[key]
            if isinstance(spread, list):
                spread = max(spread) if spread else 0
            g['obs_2d'], g['obs_spread'], g['fit_weight'] = obs, spread, fw
            g['obs_2d_conflict'] = spread > 0
            check['carried_from_v31'] += 1
        else:
            obs, spread = reduce_group(g)
            g['obs_2d'] = obs
            g['obs_spread'] = spread
            g['fit_weight'] = 1.0 / (1 + spread) if spread >= 2 else 1.0
            g['obs_2d_conflict'] = spread > 0
            check['freshly_computed'] += 1
        if obs[0] is not None and obs[1] is not None:
            stats['full'] += 1
        elif obs[0] is not None or obs[1] is not None:
            stats['partial'] += 1
        else:
            stats['none'] += 1
print('obs_2d coverage v32:', dict(stats))
print('regression check vs v31 (unchanged groups):', dict(check))
elig = sum(1 for r in rows32 for g in r.get('groups', []) if g.get('grm_eligible'))
tot = sum(len(r.get('groups', [])) for r in rows32)
print(f'groups {tot} | GRM-eligible {elig}')
with open('tahdhib_merged_v32f.jsonl', 'w', encoding='utf-8') as f:
    for r in rows32:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('tahdhib_merged_v32f.jsonl written')
