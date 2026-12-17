"""b0_apparatus (decision 125 Q4): editor-apparatus labels for the B0 / B benchmark.

Role: read the parsed Item-6 units of Dārimī (ed. Ḥusayn Asad: «[تعليق المحقق] …») and Ibn Khuzayma
(«N - قال الأعظمي: …», «N - قال الألباني: …») and pull each editor note out of the unit body it
closes. Each note gets two labels, matched on a normalized copy (diacritics, hamza, ة / ى folded).
The stored note is the original text.
  isnad_grade: the grade after «إسناده»: صحيح / قوي / جيد / حسن / ضعيف / ضعيف جدا; «إسناده على شرط …»
    counts as صحيح; the first one wins. Notes without «إسناده X» (e.g. «مرسل رجاله ثقات») stay None.
  corroborated: the note cites routes outside this one: «لغيره», «بشواهده», «بشاهده», «له شاهد»,
    «شواهد», «متابع», «متفق عليه», or «والحديث صحيح / حسن» (the hadith graded apart from the isnad).
These are held-out labels. Nothing may be fitted to them (AGENTS.md; round 112).

Inputs: the guard-on unit files item6_units_darimi_prod.jsonl and item6_units_ibn_khuzayma_prod.jsonl
(paths as arguments). Output: one JSONL record per note: {book, seq, num, editor, note, isnad_grade,
corroborated, markers, num_ref, num_ref_ok}. num_ref is the number an Ibn Khuzayma note carries.
num_ref_ok tells whether it equals the unit's printed num; it is only a check, and the key is seq.
stdlib only, deterministic.

usage: python b0_apparatus.py <darimi_units.jsonl> <ibn_khuzayma_units.jsonl> <out.jsonl>
"""
import json, re, sys
from collections import Counter

HARAKAT = re.compile('[ؐ-ًؚ-ٰٟۖ-ۭـ]')
AR_DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')


def norm(s):
    """Matching copy only: strip harakat and tatweel, fold hamza seats, ة -> ه, ى -> ي."""
    s = HARAKAT.sub('', s)
    s = re.sub('[إأآٱ]', 'ا', s).replace('ة', 'ه').replace('ى', 'ي')
    return s


GRADE_RE = re.compile(r'اسناده\s+(ضعيف\s+جدا|ضعيف|حسن|جيد|قوي|صحيح|على\s+شرط)')
MARKERS = [('لغيره', r'لغيره'), ('بشواهده', r'بشواهده'), ('بشاهده', r'بشاهده'),
           ('له شاهد', r'له\s+شاهد'), ('شواهد', r'شواهد'), ('متابع', r'متابع'),
           ('متفق عليه', r'متفق\s+عليه'), ('والحديث صحيح/حسن', r'والحديث\s+(?:صحيح|حسن)')]
MARKER_RE = [(k, re.compile(p)) for k, p in MARKERS]

DARIMI_NOTE = re.compile(r'\[تعليق المحقق\]\s*(.*?)(?=\[تعليق المحقق\]|\Z)', re.S)
KHUZ_NOTE = re.compile(r'(?m)^\s*([٠-٩0-9]+)\s*-?\s*((?:قال|علق)\s+(?:الأعظمي|الأعظي|الألباني))\s*:?\s*(.*?)'
                       r'(?=^\s*[٠-٩0-9]+\s*-?\s*(?:قال|علق)\s+(?:الأعظمي|الأعظي|الألباني)|\n\s*\n|\Z)', re.S)


PAGE_LINE = re.compile(r'^\s*(?:⦗[٠-٩0-9]+⦘|-+\s*\[صفحة\s*[٠-٩0-9]+\]\s*-+)\s*$')


def labels(note):
    n = norm(note)
    m = GRADE_RE.search(n)
    g = re.sub(r'\s+', ' ', m.group(1)) if m else None
    if g == 'على شرط':          # «إسناده على شرط مسلم / الشيخين»: graded ṣaḥīḥ on that collector's terms
        g = 'صحيح'
    mk = [k for k, r in MARKER_RE if r.search(n)]
    return g, mk


def main():
    darimi, khuz, out = sys.argv[1], sys.argv[2], sys.argv[3]
    recs = []
    for u in (json.loads(l) for l in open(darimi, encoding='utf-8')):
        for m in DARIMI_NOTE.finditer(u['body']):
            # a Dārimī note is one line; the next line is a chapter heading or the matn resuming
            note = m.group(1).strip().split('\n', 1)[0].strip()
            g, mk = labels(note)
            recs.append({'book': 'darimi', 'seq': u['seq'], 'num': u['num'], 'editor': 'محقق',
                         'note': note, 'isnad_grade': g, 'corroborated': bool(mk), 'markers': mk,
                         'num_ref': None, 'num_ref_ok': None})
    for u in (json.loads(l) for l in open(khuz, encoding='utf-8')):
        for m in KHUZ_NOTE.finditer(u['body']):
            # Ibn Khuzayma notes run over lines (one editor answering the other); drop page markers only
            note = '\n'.join(l for l in m.group(3).strip().split('\n')
                             if not PAGE_LINE.match(l)).strip()
            g, mk = labels(note)
            ref = m.group(1).translate(AR_DIGITS)
            ed = 'الألباني' if 'الألباني' in m.group(2) else 'الأعظمي'
            recs.append({'book': 'ibn_khuzayma', 'seq': u['seq'], 'num': u['num'], 'editor': ed,
                         'note': note, 'isnad_grade': g, 'corroborated': bool(mk), 'markers': mk,
                         'num_ref': ref, 'num_ref_ok': ref == str(u['num']).translate(AR_DIGITS)})
    with open(out, 'w', encoding='utf-8') as f:
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    for b in ('darimi', 'ibn_khuzayma'):
        rs = [r for r in recs if r['book'] == b]
        print(b, 'notes', len(rs), '| units', len({r['seq'] for r in rs}),
              '| isnad grade', dict(Counter(r['isnad_grade'] for r in rs).most_common()),
              '| corroborated', sum(r['corroborated'] for r in rs),
              '| markers', dict(Counter(k for r in rs for k in r['markers']).most_common()))
        if b == 'ibn_khuzayma':
            print('   editors', dict(Counter(r['editor'] for r in rs)),
                  '| num_ref == unit num', sum(bool(r['num_ref_ok']) for r in rs), 'of', len(rs))


if __name__ == '__main__':
    main()
