"""Page order of the source text of Sahih Ibn Hibban (decision 132).

The export weaves two readings of the book together: the pieces that open with a heading or a hadith number, and the
pieces that carry a text on from the page before. Both print under one page mark each, often from different volumes, so a
hadith that crosses a page break stops there or runs into a foreign page (hadith 2836 stops at the foot of page 77).

Rule, by the page marks and the first words of a piece alone:
  1. leave out pieces without a letter (rows of dots: the page holds footnotes only);
  2. sort the pieces by volume and page;
  3. on one page, the piece that carries a text on comes before those that open one; otherwise as printed;
  4. exception to 3: when the page before does not end in mid-sentence, the last opening piece of this page stops
     inside an isnad, and the next page carries nothing on, the carried text belongs to this page's own hadith and follows it.
  5. when the next page carries a text on, the last piece of this page is finished, and one earlier opening piece is not,
     that piece goes last (three pages, where a finished hadith is printed after a cut one, twice as a repeat).
The title page has no number («صفحة None»); it counts as page 0.
One volume mark is written at each change of volume; the parser ends an isnad there.
No number is read, no text is changed, and no piece with a letter is dropped, also when it is printed twice.

Usage: python page_order_hibban.py IN.txt OUT.txt     (deterministic; CR/LF and LF input give the same output)
Input: data/texts/ibn_hibban_raw.txt. Output: the same text in page order, for parse_ibn_hibban.parse(text, True).
"""
import json
import re
import sys

MARK = re.compile(r'(?m)^(?:#{3,} الجزء (\d+) #{3,}|-{3} \[صفحة (\d+|None)\] -{3})[ \t]*$')
HARAKAT = re.compile('[\u064b-\u0652\u0670\u0640]')
LETTER = re.compile('[ء-ي]')
# «على ⏎ باب الحجرة فرأيتها كرهتها، وعرفت»: a chapter heading is a short line of its own without a comma
OPENS = re.compile(r'\[?[٠-٩\d]+\]?\s*[-–(/]|\[?ذكر(?=[\s٠-٩]|ال)|(?:[٠-٩\d]+\s*-?\s*)?(?:باب|كتاب|فصل)(?=\s)(?=[^\n،]{0,86}(?:\n|$))'
                   r'|(?:النوع|القسم)\s|[٠-٩\d]+\s+(?:أ|ا|ح)(?:خ|د)(?:ب|ث)(?:ر|ن)')
# a heading in a line of its own above a numbered hadith, whatever its first word («كر وصف القدر الذي …», a misprint)
HEADED = re.compile(r'[^\n.،:؟"»]{5,150}\n\s*\[?[٠-٩\d]+\]?\s*-')
ENDS = re.compile(r'[.!؟?»"\])﴾*=٠-٩\d]\s*$')
BROKEN = re.compile(r'(?:[،,:]|(?<![ء-ي])(?:قال|حدثنا|حدثني|أخبرنا|أخبرني|عن|بن))\s*$')     # an isnad that stops


def pieces(txt):
    """-> [(volume, page, text)] as printed."""
    out, vol, page, pos = [], None, None, 0
    for m in [*MARK.finditer(txt), None]:
        text = txt[pos:m.start() if m else len(txt)].strip('\n')
        if page is not None:
            out.append((vol, page, text))
        elif vol is not None and text.strip():
            raise SystemExit(f'text outside a page in volume {vol}: {text.strip()[:60]}')
        if m is None:
            return out
        if m[1]:
            vol, page = int(m[1]), None
        else:
            page = 0 if m[2] == 'None' else int(m[2])
        pos = m.end()


def order(txt):
    """-> (text in page order, statistics)"""
    printed = pieces(txt.replace('\r\n', '\n').replace('\r', '\n'))
    kept = [x for x in printed if LETTER.search(x[2])]
    pages = {}
    for v, p, t in kept:
        plain = HARAKAT.sub('', t).strip()
        pages.setdefault((v, p), []).append((bool(OPENS.match(plain)), not ENDS.search(plain), bool(BROKEN.search(plain)), t))
    out, seq, moved, last = [], [], [], []
    before_cut, vol = False, None
    for v, p in sorted(pages):
        goes_on = any(not x[0] for x in pages.get((v, p + 1), []))
        carry = [x for x in pages[v, p] if not x[0]]
        if len(carry) > 1:      # a page carries one text on: the piece with a heading opens
            carry = [x for x in carry if not HEADED.match(HARAKAT.sub('', x[3]).strip())]
        opens = [x for x in pages[v, p] if x not in carry]
        cut = [x for x in opens if x[1]]
        if goes_on and len(cut) == 1 and not opens[-1][1]:
            opens = [x for x in opens if not x[1]] + cut
            last.append((v, p))
        if carry and opens and not before_cut and opens[-1][2] and not goes_on:
            run = opens + carry
            moved.append((v, p))
        else:
            run = carry + opens
        if v != vol:
            out.append(f'\n########## الجزء {v} ##########\n')
            vol = v
        out += [f'\n--- [صفحة {p}] ---\n{t}\n' for *_, t in run]
        seq += [(v, p, *x) for x in run]
        before_cut = run[-1][1]
    st = {'pieces': len(printed), 'no_letters': len(printed) - len(kept), 'pages': len(pages), 'carried_after': moved, 'cut_last': last,
          'cut_then_opening': sum(a[3] and b[2] for a, b in zip(seq, seq[1:])),
          'broken_then_opening': sum(a[4] and b[2] for a, b in zip(seq, seq[1:]))}
    return ''.join(out), st


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as f:
        text, stats = order(f.read())
    with open(sys.argv[2], 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print(json.dumps(stats))
