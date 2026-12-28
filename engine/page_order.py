"""Page order of the source texts of the Six Books and the Musnad (decision 131, proposed).

The Shamela exports print the pages of a volume out of order and mix the editor's introduction into them, so a hadith
that crosses a page break runs into a foreign page: Bukhari 323 stops in mid-sentence, Bukhari 1 holds the preface.

Rule, by the page marks alone («########## الجزء N ##########», «--- [صفحة N] ---»):
  1. gather each volume's pages wherever they are printed; back-to-back repeats of one mark are one page;
  2. leave out the volume labelled as the introduction («مقدمة»), and each volume's copyright page with the pages before it;
  3. Bukhari volume 1 only: leave out the preface, the pages before the first hadith bullet «• [n]» («مثل: • [n]» is an
     example in the preface). The later volumes have no preface: volume 6 opens with a heading and a report;
     Musnad only: leave out pages without a letter (rows of dots), and the pages before the volume's first hadith (title,
     manuscripts, preface) unless a short page there opens a section («مسند X»). The title «مسند الإمام أحمد» was read as
     a section;
  4. sort the volumes, and the pages of each volume, by number. The volume marks are not written: load_units would read
     «الجزء» as text.
A page number that comes back elsewhere in the same volume stops the run; so does a left-out title page with a hadith.
Muslim is refused: his export opens one mark per hadith, not per page.

Usage: python page_order.py BOOK IN.txt OUT.txt     (deterministic; CR/LF and LF input give the same output)
BOOK: bukhari, abudawud, tirmidhi, nasai, ibnmajah or ahmad.
Input: data/artifacts/<book>.txt; for ahmad data/texts/musnad_ahmad_raw.txt, whose output goes to musnad_segment.py. Output: the same text in page order, for the binder's load_units (staged as <book>.txt).
"""
import json
import re
import sys

MARK = re.compile(r'########## الجزء (\S+) ##########|--- \[صفحة (\d+)\] ---')
INTRO = {'مقدمة', 'المقدمة'}
COPYRIGHT = re.compile('جميع الحقوق|حقوق الطبع')
HARAKAT = re.compile('[\u064b-\u0652\u0670\u0640]')
UNIT = re.compile(r'(?m)^\s*[٠-٩\d]+\s*-\s+(?=\(?[٠-٩\d]*\)?\s*و?(?:حدثنا|حدثني|أخبرنا|أخبرني|أنبأنا))')
AHMAD_UNIT = re.compile(r'(?m)(?:^|•)\s*[٠-٩\d]{1,5}\s*-\s+(?=(?:قال|حدثنا|حدثني|أخبرنا|أنبأنا|وحدثنا|وحدثني'
                        r'|وأخبرنا|قرأت|سمعت|أملى|كتب))')
AHMAD_SECTION = re.compile(r'(?m)^\s*مسند\s+(?!الإ?مام)')
LETTER = re.compile('[ء-ي]')
BULLET = re.compile(r'(مثل:\s*)?•\s*\[')     # an example in the preface has group 1


def split_pages(txt):
    """-> [[volume, page, text]] as printed; text outside a page is the file header or blank."""
    out, vol, page, pos = [], None, None, 0
    for m in [*MARK.finditer(txt), None]:
        text = txt[pos:m.start() if m else len(txt)]
        if page is not None:
            if out and out[-1][:2] == [vol, page]:
                out[-1][2] += '\n' + text
            else:
                out.append([vol, page, text])
        elif vol is not None and text.strip():
            raise SystemExit(f'text outside a page in volume {vol}: {text.strip()[:60]}')
        if m is None:
            return out
        if m[1]:
            vol, page = m[1], None
        else:
            page = int(m[2])
        pos = m.end()


def order(txt, book):
    """-> (text in page order, statistics)"""
    if book == 'muslim':
        raise SystemExit('muslim: marks are per hadith, not per page')
    pages = split_pages(txt.replace('\r\n', '\n'))
    printed = len(pages)
    if book == 'ahmad':
        pages = [x for x in pages if LETTER.search(x[2])]
    keys = [(v, p) for v, p, _ in pages]
    if len(set(keys)) != len(keys):
        raise SystemExit(f'{book}: a page number comes back inside a volume: {sorted(k for k in set(keys) if keys.count(k) > 1)[:5]}')
    vols = {}
    for v, p, t in pages:
        vols.setdefault(v, []).append((p, t))
    out, st = [], {'pages': printed, 'no_letters': printed - len(pages), 'introduction': sum(len(vols[v]) for v in vols if v in INTRO), 'title': 0, 'front': 0}
    st['displaced'] = sum(a[0] == b[0] and b[1] < a[1] for a, b in zip(keys, keys[1:]))
    for v in sorted((v for v in vols if v not in INTRO), key=int):
        pg = sorted(vols[v])
        cut = 0 if book == 'ahmad' else max((i + 1 for i, (_, t) in enumerate(pg[:6]) if COPYRIGHT.search(HARAKAT.sub('', t))), default=0)
        if any(UNIT.search(HARAKAT.sub('', t)) for _, t in pg[:cut]):
            raise SystemExit(f'{book} volume {v}: a title page holds a hadith')
        st['title'] += cut
        if book == 'bukhari' and v == '1':
            first = next((i for i, (_, t) in enumerate(pg) if any(not m[1] for m in BULLET.finditer(t))), cut)
            st['front'] += max(0, first - cut)
            cut = max(cut, first)
        if book == 'ahmad':
            plain = [HARAKAT.sub('', t) for _, t in pg]
            first = next((i for i, t in enumerate(plain) if AHMAD_UNIT.search(t)), 0)
            heads = [x for x, t in zip(pg[:first], plain) if AHMAD_SECTION.search(t) and len(LETTER.findall(t)) < 200]
            st['front'] += first - len(heads)
            pg, cut = heads + pg[first:], 0
        out += [f'\n--- [صفحة {p}] ---\n{t}' for p, t in pg[cut:]]
    return ''.join(out), st


if __name__ == '__main__':
    book, src, dst = sys.argv[1:4]
    with open(src, encoding='utf-8') as f:
        text, stats = order(f.read(), book)
    with open(dst, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print(book, json.dumps(stats))
