#!/usr/bin/env python3
"""Corrected Taqrib death + tabaqa extraction (Phase 3 Item 1, Step 1A).
parse_taqrib defects found by measurement:
(1) year span runs 44 chars and parse_year SUMS all number words, so an age
    clause inflates the death year (Ma'mar 54+58=112; al-Farawi 53+80=133).
(2) elliptical years with no parsed tabaqa survive as fragments (219 -> 19).
(3) TABAQA_RE alternation matches 'الثانية' before 'الثانية عشرة', so ALL 87
    tabaqa-12 entries parse as tabaqa 2 (dragging 286 -> 86 via the century
    resolver and poisoning era windows).
(4) some first-match death notices are not the subject's (Ibn Burayda '515',
    Mujahid '406' at tabaqa 3) -> window guard: a death >60y outside its own
    tabaqa band, or >360, is nulled, never trusted.
Emits taqrib_fixed.json {no: {death, tabaqa}}."""
import json, re, sys
sys.path.insert(0, '.')
import importlib.util as ilu
spec = ilu.spec_from_file_location('tj5', 'taqrib_join5.py')
tj5 = ilu.module_from_spec(spec); spec.loader.exec_module(tj5)
from extract9 import norm, parse_year

pages = []
for line in open('taqrib_pages.jsonl', encoding='utf-8'):
    line = line.strip()
    if line:
        pages.append(json.loads(line))
pages.sort(key=lambda p: p['sequence_num'])
full = '\n'.join(norm(p.get('body', '')) for p in pages)
marks = [(m.start(1), m.group(1).translate(tj5.AR2EN)) for m in tj5.HDR.finditer(full)]
taq = tj5.parse_taqrib('taqrib_pages.jsonl')
by_no = {str(t['no']): t for t in taq}
DEATH2 = re.compile(r'(?:^|\s)(?:[وف])?(مات|توفي|قتل|استشهد)\s+(?:\S+\s+){0,6}?سنة\s+([^،.؛]{3,44})')
AGE_CUT = re.compile(r'\s+(وهو|وله|وعمره|وقد\s+بلغ|وهو\s+ابن)\s')
out, changed = {}, []
for i, (pos, no) in enumerate(marks):
    end = marks[i + 1][0] if i + 1 < len(marks) else len(full)
    text = full[pos:end]
    t = by_no.get(no)
    if t is None:
        continue
    tab = t['tabaqa']
    if 'الثانية عشرة' in text or 'الثانية عشر' in text:
        tab = 12
    elif 'الحادية عشرة' in text or 'الحادية عشر' in text:
        tab = 11
    death = None
    m = DEATH2.search(text)
    if m:
        span = AGE_CUT.split(m.group(2))[0]
        death = parse_year(span)
        if isinstance(death, list):
            death = death[0]
        if death is not None and death < 100:
            if 'دون المائة' in m.group(0) or 'قبل المائة' in m.group(0):
                pass  # explicit sub-100 marker: literal year, not an ellipsis
            elif tab:
                # Ibn Hajar's stated rule (round 99 part 2a), as in tj5.
                if tab <= 2:
                    pass
                elif tab <= 8:
                    death += 100
                else:
                    death += 200
            else:
                death = None
        if death is not None and tab in tj5.WINDOWS:
            lo, hi = tj5.WINDOWS[tab]
            if death < lo - 60 or death > hi + 60 or death > 360:
                death = None
        if death is not None and death > 360:
            death = None
    out[no] = {'death': death, 'tabaqa': tab}
    if t['death'] != death or t['tabaqa'] != tab:
        changed.append({'no': no, 'name': t['name'][:36], 'old_death': t['death'],
                        'new_death': death, 'old_tab': t['tabaqa'], 'new_tab': tab})
json.dump(out, open('taqrib_fixed.json', 'w'), ensure_ascii=False)
json.dump(changed, open('taqrib_fixed_changed.json', 'w'), ensure_ascii=False)
print('entries:', len(out), '| with death:', sum(1 for v in out.values() if v['death']),
      '| changed (death or tabaqa):', len(changed))
for probe in ('6809', '7245', '2377'):
    print('probe', probe, '->', out.get(probe))
