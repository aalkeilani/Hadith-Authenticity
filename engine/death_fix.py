"""Death-date teen+mi'a misparse repair (round 48).

Stage-1's numeral parser read phrases like «سنة سبع عشرة ومئة» (117 AH)
as 1007. Only 17 rows corpus-wide carried values > 400, but one was
Qatada ibn Di'ama — the bad era (1007) vetoed all his real students in
graph binding. This script re-parses the STORED SNIPPETS of every
death candidate whose value exceeds 400 with a proper Arabic
number-word parser and writes tahdhib_merged_v33f.jsonl.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract13 import parse_year

UNITS = {'واحد': 1, 'احد': 1, 'اثنان': 2, 'اثنين': 2, 'ثلاث': 3, 'ثلاثه': 3, 'اربع': 4, 'اربعه': 4, 'خمس': 5, 'خمسه': 5, 'ست': 6, 'سته': 6, 'سبع': 7, 'سبعه': 7, 'ثمان': 8, 'ثماني': 8, 'ثمانيه': 8, 'تسع': 9, 'تسعه': 9, 'عشر': 10, 'عشره': 10}
TEENS = {'احد عشر': 11, 'اثنا عشر': 12, 'ثلاثه عشر': 13, 'اربعه عشر': 14, 'خمسه عشر': 15, 'سته عشر': 16, 'سبعه عشر': 17, 'ثمانيه عشر': 18, 'تسعه عشر': 19,
         'احدى عشره': 11, 'اثنتا عشره': 12, 'ثلاث عشره': 13, 'اربع عشره': 14, 'خمس عشره': 15, 'ست عشره': 16, 'سبع عشره': 17, 'ثماني عشره': 18, 'تسع عشره': 19}
TENS = {'عشرون': 20, 'عشرين': 20, 'ثلاثون': 30, 'ثلاثين': 30, 'اربعون': 40, 'اربعين': 40, 'خمسون': 50, 'خمسين': 50, 'ستون': 60, 'ستين': 60, 'سبعون': 70, 'سبعين': 70, 'ثمانون': 80, 'ثمانين': 80, 'تسعون': 90, 'تسعين': 90}
HUNDREDS = {'مئه': 100, 'مائه': 100, 'مائتين': 200, 'مئتين': 200, 'ثلاثمئه': 300, 'اربعمئه': 400, 'خمسمئه': 500, 'ستمئه': 600, 'سبعمئه': 700, 'ثمانمئه': 800, 'تسعمئه': 900}

def parse_ar_num(text):
    """Item-2: delegate to the repaired phrase parser (extract13.parse_year).
    The old substring-sum parser misread teens split by whitespace or a و,
    summed age clauses into the year, chose teen keys by dict order rather
    than text order, and missed split hundreds. Stored snippets are death-
    clause fragments: prefer the phrase after سنة/عام when present."""
    t = re.sub(r'\s+', ' ', (text or '')).strip()
    if not t:
        return None
    m = re.search(r'(سنة|عام|سنه)\s+', t)
    v = parse_year(t[m.end():]) if m else None
    if v is None:
        v = parse_year(t)
    if isinstance(v, list):
        v = v[0]
    return v

def main():
    rows = [json.loads(l) for l in open('tahdhib_merged_v33.jsonl', encoding='utf-8')]
    fixed = 0
    for i, r in enumerate(rows):
        for c in r.get('death_candidates', []):
            v = c.get('value')
            if isinstance(v, int) and v > 400 and c.get('snippet'):
                nv = parse_ar_num(c['snippet'])
                if nv and 30 <= nv <= 400:
                    print(f'row {i}: {v} -> {nv}')
                    c['value'] = nv
                    fixed += 1
    with open('tahdhib_merged_v33f.jsonl', 'w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('candidates fixed:', fixed)

if __name__ == '__main__':
    main()
