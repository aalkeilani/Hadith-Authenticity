#!/usr/bin/env python3
"""Item 2 / A6b: candidate refresh + sanitizer v4.1 rerun.
The 1A sanitizer replaced death_candidates with its sanitized sets, so rows
it emptied (the 30 ceiling-lost) hold their original candidates only in
death_rejected, and every stored value was produced by the OLD parser.
Refresh: pool death_candidates + death_rejected, re-parse each snippet with
the repaired parse_year (accept only 30..360), dedupe -> the v4.1 input."""
import json, subprocess, sys
sys.path.insert(0, '.')
import extract13 as ex
from collections import Counter

raw = [json.loads(l) for l in open('tahdhib_merged_v49f_raw2.jsonl', encoding='utf-8')]
stats = Counter()
for r in raw:
    pool, seen = [], set()
    for c in list(r.get('death_candidates') or []) + list(r.get('death_rejected') or []):
        if not isinstance(c, dict):
            c = {'value': c}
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
        pool.append(c)
    r['death_candidates'] = pool
    r['death_rejected'] = []
with open('tahdhib_merged_v49f_raw3.jsonl', 'w', encoding='utf-8') as f:
    for r in raw:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')
json.dump({str(i): {'taqrib': r.get('taqrib')} for i, r in enumerate(raw)},
          open('taqrib_relink_map_g.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('refresh stats:', dict(stats))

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
print('A6b DONE')
