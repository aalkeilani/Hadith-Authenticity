#!/usr/bin/env python3
"""Item 2 / A6c: refresh v2 + sanitizer v4.2 -> final v49gs.
Refresh v2 era rule: era-window rejections ('outside tabaqa window' from the
extract lineage, 'era_window_san' from sanitizer v3) are re-admitted ONLY when
the row currently carries a taqrib tabaqa, so v4.2's window re-decides them;
with no tabaqa the original era decision stands (the Budayl 197 case)."""
import json, subprocess, sys
sys.path.insert(0, '.')
import extract13 as ex
from collections import Counter

raw = [json.loads(l) for l in open('tahdhib_merged_v49f_raw2.jsonl', encoding='utf-8')]
stats = Counter()
ERA_REASONS = {'outside tabaqa window', 'era_window_san'}
for r in raw:
    has_tab = bool((r.get('taqrib') or {}).get('tabaqa'))
    pool, seen = [], set()
    items = [(c, False) for c in list(r.get('death_candidates') or [])]
    items += [(c, True) for c in list(r.get('death_rejected') or [])]
    for c, from_rejected in items:
        if not isinstance(c, dict):
            c = {'value': c}
        # the era rule applies only to the rejected list: an item already in
        # death_candidates is a later stage's keep decision, even when it
        # still carries a stale 'reason' field (round-23 restorations do)
        if from_rejected and c.get('reason') in ERA_REASONS and not has_tab:
            stats['era_reject_kept_out'] += 1
            continue
        v, snip = c.get('value'), c.get('snippet')
        if isinstance(v, int) and snip:
            nv = ex.parse_year(snip)
            if isinstance(nv, int) and 30 <= nv <= 360 and nv != v:
                stats['refreshed_x1000' if v > 360 else 'refreshed_value'] += 1
                c = {**c, 'value': nv}
                v = nv
        key = json.dumps(v, ensure_ascii=False) if not isinstance(v, (int, float)) else v
        if key in seen:
            stats['deduped'] += 1
            continue
        seen.add(key)
        pool.append({k: val for k, val in c.items() if k != 'reason'})
    r['death_candidates'] = pool
    r['death_rejected'] = []
with open('tahdhib_merged_v49f_raw3.jsonl', 'w', encoding='utf-8') as f:
    for r in raw:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump({str(i): {'taqrib': r.get('taqrib')} for i, r in enumerate(raw)},
          open('taqrib_relink_map_g.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('refresh v2 stats:', dict(stats))

src = open('death_sanitize.py', encoding='utf-8').read()
src = src.replace("open('tahdhib_merged_v49e4_clean.jsonl', encoding='utf-8')", "open('tahdhib_merged_v49f_raw3.jsonl', encoding='utf-8')")
src = src.replace("open('taqrib_relink_map.json', encoding='utf-8')", "open('taqrib_relink_map_g.json', encoding='utf-8')")
src = src.replace("open('tahdhib_merged_v49e4s.jsonl', 'w', encoding='utf-8')", "open('tahdhib_merged_v49gs.jsonl', 'w', encoding='utf-8')")
src = src.replace("open('tahdhib_merged_v49e4s.jsonl', encoding='utf-8')", "open('tahdhib_merged_v49gs.jsonl', encoding='utf-8')")
src = src.replace("open('death_audit.json', 'w')", "open('death_audit_g.json', 'w')")
src = src.replace("open('death_sanitize_stats.json', 'w')", "open('death_sanitize_stats_g.json', 'w')")
assert 'v49gs' in src and 'raw3' in src
open('death_sanitize_g.py', 'w', encoding='utf-8').write(src)
r = subprocess.run([sys.executable, 'death_sanitize_g.py'], capture_output=True, text=True)
print(r.stdout.strip()[-1100:])
print(r.stderr[-600:] if r.returncode else '')
assert r.returncode == 0
print('A6c DONE')
