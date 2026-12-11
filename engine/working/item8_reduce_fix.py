#!/usr/bin/env python3
"""Item 8 completion: run the round-23 reduce chain over every
group whose obs_2d is [None, None] (repair-path rows bypassed
finalization). v46e -> v47e."""
import json, sys
sys.path.insert(0, '.')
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

rows = [json.loads(l) for l in open('tahdhib_merged_v46e_clean.jsonl', encoding='utf-8')]
fixed = still = 0
for r in rows:
    for g in r.get('groups') or []:
        if g.get('obs_2d') == [None, None]:
            obs, spread = reduce_group(g)
            if obs != [None, None]:
                g['obs_2d'], g['obs_spread'] = obs, spread
                g['fit_weight'] = 1.0 / (1 + spread) if spread >= 2 else 1.0
                g['obs_2d_conflict'] = spread > 0
                g['grm_eligible'] = True
                fixed += 1
            else: still += 1
print('groups newly reduced:', fixed, '| still unmapped (genuinely idiomatic):', still)
with open('tahdhib_merged_v47e_clean.jsonl', 'w', encoding='utf-8') as fh:
    for r in rows: fh.write(json.dumps(r, ensure_ascii=False) + '\n')
