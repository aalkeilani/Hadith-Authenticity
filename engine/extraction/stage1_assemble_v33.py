#!/usr/bin/env python3
# stage1_assemble_v33.py — Hadith Authenticity Engine
# Role: Assembly step: applies the round-29 Stage-1 precedence lock to produce v33 (where a v31 counterpart group exists, Stage-1 phrasing wins).
# Inputs: tahdhib_merged_v32f.jsonl + tahdhib_merged_v31.jsonl.
# Outputs: tahdhib_merged_v33.jsonl.
# Prototype origin: ~/workspace/hadith-library/prototype/fix_v33.py
#
"""v33: Stage-1 precedence lock (round 29). Where a v31 counterpart group
(stage-1 + wave-2 pooled) has any valid obs_2d, it wins over the v32 union
reduction — wave-1 residue phrases cannot drag a clean group down via min.
Pure stage-2 groups (no v31 counterpart) get fit_weight x 0.5.
"""
import json
from collections import Counter

rows32 = [json.loads(l) for l in open('tahdhib_merged_v32f.jsonl', encoding='utf-8')]
rows31 = [json.loads(l) for l in open('tahdhib_merged_v31.jsonl', encoding='utf-8')]
stats = Counter()
for i, r in enumerate(rows32):
    g31 = {}
    for g in rows31[i].get('groups', []):
        key = (g['critic'], g.get('scope_kind', 'GLOBAL'), g.get('scope_teacher') or g.get('scope_teacher_name', ''))
        g31.setdefault(key, g)
    for g in r.get('groups', []):
        key = (g['critic'], g.get('scope_kind', 'GLOBAL'), g.get('scope_teacher') or g.get('scope_teacher_name', ''))
        old = g31.get(key)
        if old is not None and old.get('obs_2d') and any(v is not None for v in old['obs_2d']):
            if g.get('obs_2d') != old['obs_2d']:
                stats['precedence_restored'] += 1
            g['obs_2d'] = old['obs_2d']
            sp = old.get('obs_spread', 0)
            g['obs_spread'] = max(sp) if isinstance(sp, list) else sp
            g['fit_weight'] = old.get('fit_weight', 1.0)
        elif old is None and g.get('source') == 'STAGE2':
            g['fit_weight'] = g.get('fit_weight', 1.0) * 0.5
            stats['pure_stage2_half_weight'] += 1
        else:
            stats['kept_v32'] += 1
print(dict(stats))
with open('tahdhib_merged_v33.jsonl', 'w', encoding='utf-8') as f:
    for r in rows32:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
print('tahdhib_merged_v33.jsonl written')
