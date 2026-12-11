#!/usr/bin/env python3
"""Reference unit segmenter for Item 6 (Pax's baseline + golden generator).
Shared rules per claude_item6_spec.md. Usage: ref_parse.py <book>
Writes item6_units_<book>.jsonl with {book, seq, num, section, body, chains, balagha}.
Chain segmentation is heuristic v1: split the isnad zone (text up to the
matn boundary) on transmission frames; ح and same-level و produce parallel
chains sharing the suffix.
"""
import re, sys, json, unicodedata

BOOKS = {'muwatta': 'muwatta_raw.txt', 'darimi': 'darimi_raw.txt',
         'ibn_khuzayma': 'ibn_khuzayma_raw.txt', 'ibn_hibban': 'ibn_hibban_raw.txt'}
AR_NUM = '٠١٢٣٤٥٦٧٨٩'
def denum(s):
    return ''.join(str(AR_NUM.index(c)) if c in AR_NUM else c for c in s)

def clean_text(txt):
    i = txt.find('============')
    if i >= 0: txt = txt[i:]
    txt = re.sub(r'---\s*\[صفحة[^\]]*\]\s*---', '\n', txt)
    txt = re.sub(r'#{2,}\s*الجزء[^\n#]*#{2,}', '\n', txt)
    return txt

UNIT_RE = re.compile(r'(?m)^\s*([٠-٩\d]+)\s*[-–]\s+')
HEADER_RE = re.compile(r'(?m)^(كتاب\s[^\n]{0,80}|باب\s[^\n]{0,80}|كِتَابُ\s[^\n]{0,80}|بَابُ\s[^\n]{0,80})\s*$')

H = '[ً-ٰٟ]*'  # optional harakat after a letter
FRAME = re.compile(r'(ح' + H + 'د' + H + 'ث' + H + 'ن' + H + 'ا|ح' + H + 'د' + H + 'ث' + H + 'ن' + H + 'ي|أ' + H + 'خ' + H + 'ب' + H + 'ر' + H + 'ن' + H + 'ا|أ' + H + 'خ' + H + 'ب' + H + 'ر' + H + 'ن' + H + 'ي|أ' + H + 'ن' + H + 'ب' + H + 'أ' + H + 'ن' + H + 'ا|س' + H + 'م' + H + 'ع' + H + 'ت' + H + '|ع' + H + 'ن' + H + '|نا\s|ثنا\s|أنا\s)')
MATN_HINT = re.compile(r'(أَنَّ\s+(?:النَّبِيَّ|رَسُولَ\s+اللَّهِ)|أَنَّهُ\s+(?:سَمِعَ|رَأَى)|قَالَ\s*:\s*قال|،\s*قَالَ\s*:|أَنَّ\s+رَسُولَ)')

def strip_harakat(s):
    return re.sub(r'[ً-ٰٟ]', '', s)

def segment_chains(body, book):
    """Return (chains, balagha). Heuristic: isnad zone = up to first matn hint
    or 600 chars; split zone on frames; names = segments between frames."""
    zone = body[:700]
    m = MATN_HINT.search(zone)
    if m: zone = zone[:m.start()]
    # split off the unit number remnant if present
    zone = re.sub(r'^\s*[٠-٩\d]+\s*[-–]\s*', '', zone)
    parts = FRAME.split(zone)
    # parts alternate [pre, frame, name, frame, name...]; names are odd-index after frames
    names = []
    ha_breaks = []
    for i in range(1, len(parts), 2):
        seg = parts[i + 1] if i + 1 < len(parts) else ''
        seg = seg.strip(' ،,.:؛\n')
        # a name segment may contain a ح conjunction introducing a parallel route
        if re.search(r'(?:^|\s)ح\s', seg) or seg.startswith('ح '):
            ha_breaks.append(len(names))
        seg = re.split(r'\s+ح\s+', seg)[0].strip(' ،,.:؛')
        seg = re.sub(r'\s+قَالَ\s*$', '', seg).strip(' ،,.:؛')
        if seg and len(seg) < 90:
            names.append(seg)
    balagha = False
    if book == 'muwatta':
        if 'بلغه' in strip_harakat(body[:200]):
            balagha = True
        # root at Malik: drop leading Yahya frame names
        while names and ('يحيي' in strip_harakat(names[0]).replace('ى', 'ي')):
            names.pop(0)
        if names and strip_harakat(names[0]).startswith('مالك'):
            names[0] = 'مالك'
    if balagha:
        return [['مالك']], True
    return [names] if names else [], False

def parse(book):
    txt = clean_text(open(BOOKS[book], encoding='utf-8').read())
    starts = [(m.start(), m.end(), denum(m.group(1))) for m in UNIT_RE.finditer(txt)]
    headers = [(m.start(), m.group(1).strip()) for m in HEADER_RE.finditer(txt)]
    units = []
    for idx, (s, e, num) in enumerate(starts):
        end = starts[idx + 1][0] if idx + 1 < len(starts) else len(txt)
        body = txt[e:end].strip()
        sec = ''
        for hs, h in headers:
            if hs < s: sec = h
            else: break
        chains, balagha = segment_chains(body, book)
        units.append({'book': book, 'seq': idx + 1, 'num': num, 'section': sec,
                      'body': body[:4000], 'chains': chains, 'balagha': balagha})
    return units

if __name__ == '__main__':
    book = sys.argv[1]
    units = parse(book)
    with open(f'item6_units_{book}.jsonl', 'w', encoding='utf-8') as f:
        for u in units: f.write(json.dumps(u, ensure_ascii=False) + '\n')
    with_chains = sum(1 for u in units if u['chains'] and u['chains'][0])
    print(f'{book}: {len(units)} units | with chains {with_chains} | balagha {sum(1 for u in units if u["balagha"])}')
    for u in units[:4]:
        print(' seq', u['seq'], 'num', u['num'], '| chain:', ' <- '.join(u['chains'][0][:6]) if u['chains'] else 'NONE')
