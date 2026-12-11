#!/usr/bin/env python3
"""Item 2 / A6: regenerate the Taqrib layer with the repaired parsers and
re-sanitize v49f_raw with sanitizer v4 -> tahdhib_merged_v49gs.jsonl."""
import json, subprocess, sys
sys.path.insert(0, '.')

print('== 1. taqrib_deaths_fix (patched pipeline) ==')
r = subprocess.run([sys.executable, 'taqrib_deaths_fix.py'], capture_output=True, text=True)
print(r.stdout.strip()[-300:], r.stderr[-500:] if r.returncode else '')
assert r.returncode == 0

print('== 2. taqrib_relink (against v49e4_clean, new taqrib_fixed) ==')
r = subprocess.run([sys.executable, 'taqrib_relink.py'], capture_output=True, text=True)
print(r.stdout.strip()[-300:], r.stderr[-500:] if r.returncode else '')
assert r.returncode == 0

print('== 3. refresh taqrib attachments on v49f_raw ==')
raw = [json.loads(l) for l in open('tahdhib_merged_v49f_raw.jsonl', encoding='utf-8')]
relink = {int(k): v for k, v in json.load(open('taqrib_relink_map.json', encoding='utf-8')).items()}
import importlib.util as ilu
sp = ilu.spec_from_file_location('tj5', 'taqrib_join5.py'); tj5 = ilu.module_from_spec(sp); sp.loader.exec_module(tj5)
by_no = {str(t['no']): t for t in tj5.parse_taqrib('taqrib_pages.jsonl')}
chg = 0
for i, row in enumerate(raw):
    if i < 9831:
        newt = relink[i]['taqrib']
        if row.get('taqrib') != newt:
            chg += 1
        row['taqrib'] = newt
    else:
        tq = row.get('taqrib')
        if tq and tq.get('no') and str(tq['no']) in by_no:
            nt = by_no[str(tq['no'])]
            if tq.get('death') != nt['death'] or tq.get('tabaqa') != nt['tabaqa']:
                chg += 1
            tq['death'], tq['tabaqa'] = nt['death'], nt['tabaqa']
with open('tahdhib_merged_v49f_raw2.jsonl', 'w', encoding='utf-8') as f:
    for row in raw:
        f.write(json.dumps(row, ensure_ascii=False) + '\n')
json.dump({str(i): {'taqrib': row.get('taqrib')} for i, row in enumerate(raw)},
          open('taqrib_relink_map_g.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('attachments changed:', chg, '| rows:', len(raw))

print('== 4. sanitizer v4 production run ==')
src = open('death_sanitize.py', encoding='utf-8').read()
src = src.replace("open('tahdhib_merged_v49e4_clean.jsonl', encoding='utf-8')", "open('tahdhib_merged_v49f_raw2.jsonl', encoding='utf-8')")
src = src.replace("open('taqrib_relink_map.json', encoding='utf-8')", "open('taqrib_relink_map_g.json', encoding='utf-8')")
src = src.replace("open('tahdhib_merged_v49e4s.jsonl', 'w', encoding='utf-8')", "open('tahdhib_merged_v49gs.jsonl', 'w', encoding='utf-8')")
src = src.replace("open('tahdhib_merged_v49e4s.jsonl', encoding='utf-8')", "open('tahdhib_merged_v49gs.jsonl', encoding='utf-8')")
src = src.replace("open('death_audit.json', 'w')", "open('death_audit_g.json', 'w')")
src = src.replace("open('death_sanitize_stats.json', 'w')", "open('death_sanitize_stats_g.json', 'w')")
assert 'v49gs' in src and 'v49f_raw2' in src
open('death_sanitize_g.py', 'w', encoding='utf-8').write(src)
r = subprocess.run([sys.executable, 'death_sanitize_g.py'], capture_output=True, text=True)
print(r.stdout.strip()[-1200:])
print(r.stderr[-800:] if r.returncode else '')
assert r.returncode == 0
print('A6 DONE')
