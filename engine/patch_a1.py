#!/usr/bin/env python3
"""Item 2 / A1: parser source fixes (Claude audit parts a + a4; Gemini round 99/100).
Applied identically to extract13.py and extract9.py; Taqrib path and death_fix too."""
import re, sys

NEW_TABLES = """UNITS = {'واحد':1,'إحدى':1,'احدى':1,'احدي':1,'اثنين':2,'اثنتين':2,'اثنان':2,'ثنتين':2,'اثنتي':2,'ثنتي':2,
         'ثلاث':3,'أربع':4,'اربع':4,'خمس':5,'ست':6,'سبع':7,'ثمان':8,'ثماني':8,'تسع':9,'عشر':10,'عشرة':10,'عشره':10}
TENS = {'عشرين':20,'عشرون':20,'ثلاثين':30,'أربعين':40,'اربعين':40,'خمسين':50,'ستين':60,
        'سبعين':70,'ثمانين':80,'تسعين':90}
HUNDREDS = {'مائة':100,'مئة':100,'مائه':100,'مئه':100,'مائتين':200,'مئتين':200,'ثلاثمائة':300,'ثلاثمئة':300,
            'ثلاث مائة':300,'أربعمائة':400,'أربعمئة':400,'اربع مائة':400,'خمسمائة':500,'خمسمئة':500,'ستمائة':600,'ستمئة':600,
            'سبعمائة':700,'سبعمئة':700,'ثمانمائة':800,'ثمانئة':800,'تسعمائة':900,'تسعمئة':900}
CALIPHS = {'المنصور':(136,158),'المهدي':(158,169),'الهادي':(169,170),'الرشيد':(170,193),
           'هارون':(170,193),'الأمين':(193,198),'المأمون':(198,218),'المعتصم':(218,227),
           'المتوكل':(232,247),'معاوية':(41,60),'عبد الملك':(65,86),'الوليد':(86,96),
           'الوليد بن عبد الملك':(86,96),'سليمان بن عبد الملك':(96,99),'يزيد بن معاوية':(60,64),
           'يزيد بن عبد الملك':(101,105),
           'عمر بن عبد العزيز':(99,101),'هشام بن عبد الملك':(105,125),
           'عثمان':(23,35),'علي بن أبي طالب':(35,40)}"""

NEW_PARSE = '''_SING_HUND = ('مائة', 'مئة', 'مائه', 'مئه')
_TEEN_TAIL = ('عشرة', 'عشر', 'عشره')

def _numtok(raw):
    """Normalize one token for number parsing: strip brackets/punctuation,
    and strip a glued proclitic (و ب ف ل) when the remainder is a number word
    or بضع/نيف. Returns (word, had_waw_proclitic)."""
    w = raw.strip('[](){}،.؛:')
    if len(w) > 2 and w[0] in 'وبفل':
        rest = w[1:]
        if rest in HUNDREDS or rest in TENS or rest in UNITS or rest in ('بضع', 'نيف'):
            return rest, w[0] == 'و'
    return w, False

def _phrase_value(toks, i):
    """Parse ONE Arabic number phrase starting at toks[i] ((word, had_waw)
    pairs). Each magnitude class (hundreds, tens, unit/teen) is consumed at
    most once; a second component of a class, or any non-number token, ends
    the phrase. أو between same-class alternatives keeps the first. A bare
    unit before a bare singular hundred multiplies (ثلاث مائة = 300); a
    و-glued hundred adds (ست ومئة = 106). The teen marker عشرة is consumed
    with its unit BEFORE any hundred logic (the old ×1000 bug)."""
    hund = tens = low = None
    approx = None
    parts = 0
    last = None
    j, n = i, len(toks)
    while j < n:
        w, waw = toks[j]
        if w == 'أو':
            if j + 1 < n:
                nw = toks[j + 1][0]
                cls = ('hundred' if nw in HUNDREDS else
                       'tens' if nw in TENS else
                       'low' if nw in UNITS else None)
                if cls is not None and cls == last:
                    j += 2
                    continue
            break
        if w in ('بضع', 'نيف'):
            if approx is None:
                approx = w; j += 1; continue
            break
        if w in HUNDREDS:
            if hund is not None:
                break
            hund = HUNDREDS[w]; parts += 1; last = 'hundred'; j += 1; continue
        if w in TENS:
            if tens is not None:
                break
            tens = TENS[w]; parts += 1; last = 'tens'; j += 1; continue
        if w in UNITS:
            if low is not None:
                break
            u = UNITS[w]
            if u <= 9 and w not in _TEEN_TAIL and j + 1 < n \\
                    and toks[j + 1][0] in _SING_HUND and not toks[j + 1][1]:
                if hund is not None:
                    break
                hund = u * 100; parts += 1; last = 'hundred'; j += 2; continue
            if u <= 9 and w not in _TEEN_TAIL and j + 1 < n \\
                    and toks[j + 1][0] in _TEEN_TAIL:
                low = u + 10; parts += 1; last = 'low'; j += 2; continue
            low = u; parts += 1; last = 'low'; j += 1; continue
        break
    if approx == 'بضع':
        return [(hund or 0) + (tens or 0) + (low or 0) + 3,
                (hund or 0) + (tens or 0) + (low or 0) + 9], parts
    if approx == 'نيف':
        base = (hund or 0) + (tens or 0) + (low or 0)
        return [base, base + 9], parts
    if parts == 0:
        return None, 0
    return (hund or 0) + (tens or 0) + (low or 0), parts

def parse_year(text):
    """Hijri year from Arabic number words / Arabic-Indic digits.
    Item-2 rewrite (Claude audit part a): parses the FIRST complete number
    phrase instead of summing every number word in the span — the teen
    marker no longer hits the unit×hundred rule (the ×1000 bug), single-
    component years parse (سنة تسعين = 90), أو alternatives are not summed,
    and trailing age clauses never enter the sum. Digits are only a
    fallback when no word phrase parses."""
    if text is None:
        return None
    text = re.sub(r'\\s+', ' ', str(text)).strip()
    if not text:
        return None
    toks = [_numtok(t) for t in text.split(' ')]
    for i, (w, _) in enumerate(toks):
        if w in UNITS or w in TENS or w in HUNDREDS or w in ('بضع', 'نيف'):
            val, parts = _phrase_value(toks, i)
            if val is not None:
                return val
    m = re.search(r'[٠-٩0-9]{2,4}', text)
    if m:
        return int(m.group(0).translate(AR2EN))
    return None
'''

def sub_once(src, pat, rep, tag, flags=0):
    out, k = re.subn(pat, lambda m: rep, src, count=1, flags=flags)
    assert k == 1, f'{tag}: {k} replacements'
    return out

def patch_extract(path):
    src = open(path, encoding='utf-8').read()
    # 1. tables block: from "UNITS = {" through the CALIPHS closing "}"
    src = sub_once(src, r"UNITS = \{.*?'علي بن أبي طالب':\(35,40\)\}", NEW_TABLES, path + ':tables', re.S)
    # 2. parse_year: from "def parse_year" up to (not incl.) "DEATH_RE ="
    src = sub_once(src, r"def parse_year\(text\):.*?return None\n", NEW_PARSE, path + ':parse_year', re.S)
    # 3. DEATH_RE / BIRTH_RE with word boundaries (kills the مقتل false hit; allows ولدت)
    src = sub_once(src, r"DEATH_RE = re\.compile\(r'\(مات\|توفي\|قتل\|استشهد\|هلك\).*?'\)",
                   "DEATH_RE = re.compile(r'(?:^|\\s)(?:[وف])?(مات|توفي|قتل|استشهد|هلك)\\s+(?:\\S+\\s+){0,3}?(سنة|عام|في خلافة|بخلافة)\\s+([^،.؛]{3,40})')",
                   path + ':death_re')
    src = sub_once(src, r"BIRTH_RE = re\.compile\(r'\(ولد\).*?'\)",
                   "BIRTH_RE = re.compile(r'(?:^|\\s)(?:[وف])?(ولدت|ولد)\\s+(?:\\S+\\s+){0,3}?(سنة|عام|في خلافة)\\s+([^،.؛]{3,40})')",
                   path + ':birth_re')
    # 4. decade phrases: no assumed century (the phrase carries none; era
    #    arbitration belongs to the tabaqa-aware sanitizer)
    src = sub_once(src, r"base = DECADES\[dm\.group\(3\)\] \+ 100", "base = DECADES[dm.group(3)]", path + ':decade')
    src = sub_once(src, r"re\.finditer\(r'\(مات\|توفي\)\\s\+\(\?:\\S\+\\s\+\)\{0,4\}\?",
                   "re.finditer(r'(?:^|\\s)(?:[وف])?(مات|توفي)\\s+(?:\\S+\\s+){0,4}?", path + ':decade_re')
    # 5. kinship: also scan between the verb and the year span (مات أبوه سنة...)
    src = sub_once(src, r"after_verb = text\[m\.end\(\):m\.end\(\) \+ 18\]\n(\s+)if any\(k in after_verb for k in KINSHIP\)",
                   "after_verb = text[m.end():m.end() + 18]\n\\1middle = text[m.start():m.start(3)]\n\\1if any(k in middle for k in KINSHIP) or any(k in after_verb for k in KINSHIP)",
                   path + ':kinship')
    # 6. caliph branch: explicit year inside the span wins; longest name first
    old_cal = """        if 'خلافة' in kind:
            for cal, iv in CALIPHS.items():
                if cal in span or cal in text[max(0, m.start() - 30):m.end() + 10]:
                    val = [iv[0], iv[1]]
                    break"""
    new_cal = """        if 'خلافة' in kind:
            ym = re.search(r'(سنة|عام)\\s+([^،.؛]{3,30})', span)
            if ym:
                val = parse_year(ym.group(2))
            if val is None:
                for cal, iv in sorted(CALIPHS.items(), key=lambda kv: -len(kv[0])):
                    if cal in span or cal in text[max(0, m.start() - 30):m.end() + 10]:
                        val = [iv[0], iv[1]]
                        break"""
    assert src.count(old_cal) == 1, path + ':caliph count ' + str(src.count(old_cal))
    src = src.replace(old_cal, new_cal)
    # 7. birth caliph loop: longest first
    old_b = """            for cal, iv in CALIPHS.items():
                if cal in span:
                    birth = [iv[0], iv[1]]
                    break"""
    new_b = """            for cal, iv in sorted(CALIPHS.items(), key=lambda kv: -len(kv[0])):
                if cal in span:
                    birth = [iv[0], iv[1]]
                    break"""
    assert src.count(old_b) == 1, path + ':birth caliph count'
    src = src.replace(old_b, new_b)
    open(path, 'w', encoding='utf-8').write(src)
    print('patched', path)

patch_extract('extract13.py')
patch_extract('extract9.py')

# ---- taqrib_join5.py ----
src = open('taqrib_join5.py', encoding='utf-8').read()
src = sub_once(src, r"'الثانية عشرة': 12, 'الثانية عشر': 12\}",
               "'الثانية عشرة': 12, 'الثانية عشر': 12,\n            'الثانيه': 2, 'الثالثه': 3, 'الرابعه': 4, 'الخامسه': 5, 'السادسه': 6,\n            'السابعه': 7, 'الثامنه': 8, 'التاسعه': 9, 'العاشره': 10,\n            'الحادية عشره': 11, 'الثانية عشره': 12}", 'tj5:ordinals')
src = sub_once(src, r"TABAQA_RE = re\.compile\(r'من\\s\+\(\?:رؤوس\\s\+\|كبار\\s\+\|صغار\\s\+\|أواسط\\s\+\)\?\(\?:الطبقة\\s\+\)\?\(' \+ '\|' \+ '\]' \)", "X", 'tj5:tabre_probe') if False else src
# rebuild TABAQA_RE with longest-first alternation (tabaqa 12 before 2)
src = sub_once(src, r"TABAQA_RE = re\.compile\(r'من.*?'\)\)",
               "TABAQA_RE = re.compile(r'من\\s+(?:رؤوس\\s+|كبار\\s+|صغار\\s+|أواسط\\s+)?(?:الطبقة\\s+)?(' + '|'.join(sorted(ORDINALS, key=len, reverse=True)) + r')')",
               'tj5:tabre', re.S)
src = sub_once(src, r"HDR = re\.compile\(r'\(\?:\^\|\\n\)\\s\*\(\[٠-٩0-9\]\{3,4\}\)\\s\*-\\s\*'\)",
               "HDR = re.compile(r'(?:^|\\n|\\s)([٠-٩0-9]{1,4})\\s*-\\s*')", 'tj5:hdr')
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
src = sub_once(src, r"DEATH2 = re\.compile\(r'\(مات\|توفي\|قتل\|استشهد\)\\s\+\(\?:\\S\+\\s\+\)\{0,2\}\?سنة\\s\+\(\[\^،\.؛\]\{3,44\}\)'\)",
               "DEATH2 = re.compile(r'(?:^|\\s)(?:[وف])?(مات|توفي|قتل|استشهد)\\s+(?:\\S+\\s+){0,6}?سنة\\s+([^،.؛]{3,44})')", 'tfix:death2')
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

# ---- death_fix.py: parse_ar_num delegates to the repaired parser ----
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
