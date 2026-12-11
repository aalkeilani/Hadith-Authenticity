#!/usr/bin/env python3
import re
def sub_once(src, pat, rep, tag, flags=0):
    out, k = re.subn(pat, lambda m: rep, src, count=1, flags=flags)
    assert k == 1, f'{tag}: {k} replacements'
    return out

# ---- taqrib_join5.py ----
src = open('taqrib_join5.py', encoding='utf-8').read()
src = sub_once(src, r"'الثانية عشرة': 12, 'الثانية عشر': 12\}",
               "'الثانية عشرة': 12, 'الثانية عشر': 12,\n            'الثانيه': 2, 'الثالثه': 3, 'الرابعه': 4, 'الخامسه': 5, 'السادسه': 6,\n            'السابعه': 7, 'الثامنه': 8, 'التاسعه': 9, 'العاشره': 10,\n            'الحادية عشره': 11, 'الثانية عشره': 12}", 'tj5:ordinals')
old_tabre = "TABAQA_RE = re.compile(r'من\\s+(?:رؤوس\\s+|كبار\\s+|صغار\\s+|أواسط\\s+)?(?:الطبقة\\s+)?(' + '|'.join(ORDINALS) + r')')"
assert src.count(old_tabre) == 1, 'tj5:tabre literal count ' + str(src.count(old_tabre))
src = src.replace(old_tabre, "TABAQA_RE = re.compile(r'من\\s+(?:رؤوس\\s+|كبار\\s+|صغار\\s+|أواسط\\s+)?(?:الطبقة\\s+)?(' + '|'.join(sorted(ORDINALS, key=len, reverse=True)) + r')')")
old_hdr = "HDR = re.compile(r'(?:^|\\n)\\s*([٠-٩0-9]{3,4})\\s*-\\s*')"
assert src.count(old_hdr) == 1, 'tj5:hdr literal count ' + str(src.count(old_hdr))
src = src.replace(old_hdr, "HDR = re.compile(r'(?:^|\\n|\\s)([٠-٩0-9]{1,4})\\s*-\\s*')")
src = sub_once(src, r"marks = \[\(m\.start\(\), m\.group\(1\)\.translate\(AR2EN\)\) for m in HDR\.finditer\(full\)\]",
               "marks = [(m.start(1), m.group(1).translate(AR2EN)) for m in HDR.finditer(full)]", 'tj5:marks')
old_res = """            if death is not None and death < 100 and tab:
                lo, hi = WINDOWS[tab]
                def dist(d):
                    return 0 if lo <= d <= hi else min(abs(d - lo), abs(d - hi))
                death = min((death, death + 100, death + 200, death + 300), key=dist)"""
new_res = """            if death is not None and death < 100 and tab:
                # Ibn Hajar's stated rule (Taqrib introduction; Gemini round
                # 99 part 2a): tabaqa 1-2 before 100, 3-8 after 100,
                # 9-12 after 200. Replaces the window-nearest heuristic.
                if tab <= 2:
                    pass
                elif tab <= 8:
                    death += 100
                else:
                    death += 200"""
assert src.count(old_res) == 1, 'tj5:resolver count'
src = src.replace(old_res, new_res)
open('taqrib_join5.py', 'w', encoding='utf-8').write(src)
print('patched taqrib_join5.py')

# ---- taqrib_deaths_fix.py ----
src = open('taqrib_deaths_fix.py', encoding='utf-8').read()
src = sub_once(src, r"marks = \[\(m\.start\(\), m\.group\(1\)\.translate\(tj5\.AR2EN\)\) for m in tj5\.HDR\.finditer\(full\)\]",
               "marks = [(m.start(1), m.group(1).translate(tj5.AR2EN)) for m in tj5.HDR.finditer(full)]", 'tfix:marks')
old_d2 = "DEATH2 = re.compile(r'(مات|توفي|قتل|استشهد)\\s+(?:\\S+\\s+){0,2}?سنة\\s+([^،.؛]{3,44})')"
assert src.count(old_d2) == 1, 'tfix:death2 literal count ' + str(src.count(old_d2))
src = src.replace(old_d2, "DEATH2 = re.compile(r'(?:^|\\s)(?:[وف])?(مات|توفي|قتل|استشهد)\\s+(?:\\S+\\s+){0,6}?سنة\\s+([^،.؛]{3,44})')")
old_res2 = """        if death is not None and death < 100:
            if tab:
                lo, hi = tj5.WINDOWS[tab]
                def dist(d):
                    return 0 if lo <= d <= hi else min(abs(d - lo), abs(d - hi))
                death = min((death, death + 100, death + 200, death + 300), key=dist)
            else:
                death = None"""
new_res2 = """        if death is not None and death < 100:
            if tab:
                # Ibn Hajar's stated rule (round 99 part 2a), as in tj5.
                if tab <= 2:
                    pass
                elif tab <= 8:
                    death += 100
                else:
                    death += 200
            else:
                death = None"""
assert src.count(old_res2) == 1, 'tfix:resolver count'
src = src.replace(old_res2, new_res2)
open('taqrib_deaths_fix.py', 'w', encoding='utf-8').write(src)
print('patched taqrib_deaths_fix.py')

# ---- death_fix.py ----
src = open('death_fix.py', encoding='utf-8').read()
src = sub_once(src, r"def parse_ar_num\(text\):.*?return total if total > 0 else None",
               '''def parse_ar_num(text):
    """Item-2: delegate to the repaired phrase parser (extract13.parse_year).
    The old substring-sum parser misread teens split by whitespace or a و,
    summed age clauses into the year, chose teen keys by dict order rather
    than text order, and missed split hundreds. Stored snippets are death-
    clause fragments: prefer the phrase after سنة/عام when present."""
    t = re.sub(r'\\s+', ' ', (text or '')).strip()
    if not t:
        return None
    m = re.search(r'(سنة|عام|سنه)\\s+', t)
    v = parse_year(t[m.end():]) if m else None
    if v is None:
        v = parse_year(t)
    if isinstance(v, list):
        v = v[0]
    return v''', 'dfix:parse', re.S)
src = sub_once(src, r"import json, re\n",
               "import json, os, re, sys\nsys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))\nfrom extract13 import parse_year\n", 'dfix:import')
open('death_fix.py', 'w', encoding='utf-8').write(src)
print('patched death_fix.py')
