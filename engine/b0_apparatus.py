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

Ruling 125 Q4 fixes (review of round 125):
  (a) the matching copy folds ى -> ي, so the grade pattern reads «علي شرط» (it never matched «على شرط»).
  (b) «متابع», «شاهد», «شواهد», «لغيره» do not count after a negation within the three words before
    them («ولا يوجد له متابع», «ولم أجد متابعا له»; «غير أن» is not a negation), nor in the definitional
    «عند المتابعة» (Ibn Ḥajar's «مقبول»), nor as «متابعة» within eight words after «أخرج» / «روى»
    (a collector citing the narrator in follow-ups only: «إنما أخرج لعاصم … متابعة»). «والحديث صحيح /
    حسن» counts only when it raises a weaker isnad grade: «صحيح» over None / ضعيف جدا / ضعيف / حسن / جيد /
    قوي, «حسن» over None / ضعيف جدا / ضعيف.
  (c) an Ibn Khuzayma note that carries the other editor's unnumbered reply («إسناده صحيح قال الألباني:
    لولا …») is split at «قال / علق الألباني:» (or «الأعظمي:»): each part is its own record with its own
    editor and labels, split = True. Unit level (out_units): per (book, seq), the weakest stated isnad
    grade (ضعيف جدا < ضعيف < حسن < جيد = قوي < صحيح), grade_disagree when the stated grades differ,
    corroborated when any note is, the union of markers, and the number of notes.
  (d) outputs are written with LF line ends on every platform.

Inputs: the guard-on unit files item6_units_darimi_prod.jsonl and item6_units_ibn_khuzayma_prod.jsonl
(paths as arguments). Output: one JSONL record per note: {book, seq, num, editor, note, isnad_grade,
corroborated, markers, num_ref, num_ref_ok, split}. num_ref is the number an Ibn Khuzayma note
carries. num_ref_ok tells whether it equals the unit's printed num; it is only a check, and the key is
seq. Optional out_units: one record per unit {book, seq, num, n_notes, editors, isnad_grade,
grade_disagree, corroborated, markers}. The printed summary reports «متفق عليه» apart from the other
markers (it is a book-inclusion statement). stdlib only, deterministic.

usage: python b0_apparatus.py <darimi_units.jsonl> <ibn_khuzayma_units.jsonl> <out.jsonl> [<out_units.jsonl>]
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


GRADE_RE = re.compile(r'اسناده\s+(ضعيف\s+جدا|ضعيف|حسن|جيد|قوي|صحيح|علي\s+شرط)')   # Q4 (a): ى is folded
MARKERS = [('لغيره', r'لغيره'), ('بشواهده', r'بشواهده'), ('بشاهده', r'بشاهده'),
           ('له شاهد', r'له\s+شاهد'), ('شواهد', r'شواهد'), ('متابع', r'متابع'),
           ('متفق عليه', r'متفق\s+عليه'), ('والحديث صحيح/حسن', r'والحديث\s+(صحيح|حسن)')]
MARKER_RE = [(k, re.compile(p)) for k, p in MARKERS]
GUARDED = {'لغيره', 'بشواهده', 'بشاهده', 'له شاهد', 'شواهد', 'متابع'}   # Q4 (b)
NEG = {'لا', 'ولا', 'لم', 'ولم', 'ليس', 'وليس', 'غير'}
RANK = {'ضعيف جدا': 0, 'ضعيف': 1, 'حسن': 2, 'جيد': 3, 'قوي': 3, 'صحيح': 4}
EDITOR_REPLY = re.compile(r'(?:قال|علق)\s+(الألباني|الأعظمي|الألبانى)\s*:')   # Q4 (c), on the stored text


def _negated(n, start):
    """Q4 (b): a negation among the three words before position start, in the marker's own clause: no
    word between them opens a coordinated clause with «و» («ولم يخرجاه وله شاهد» is not negated), and
    «غير أن» («however») and «لا سيما» («especially») are not negations."""
    w = n[:start].split()[-3:]
    for i, t in enumerate(w):
        if t not in NEG or any(x.startswith('و') for x in w[i + 1:]):
            continue
        if t == 'غير' and i + 1 < len(w) and w[i + 1] in ('ان', 'انه'):
            continue
        if t in ('لا', 'ولا') and i + 1 < len(w) and w[i + 1] == 'سيما':
            continue
        return True
    return False


def _marker_hits(n, g):
    """Markers of one normalized note under the Q4 (b) guards; g is the note's isnad grade."""
    mk = []
    for k, r in MARKER_RE:
        ok = False
        for m in r.finditer(n):
            if k in GUARDED and _negated(n, m.start()):
                continue
            if k == 'متابع':
                if re.search(r'عند\s+ال$', n[:m.start()]):            # «عند المتابعة»: definitional
                    continue
                if n[m.start():m.start() + 6] == 'متابعه' and {'اخرج', 'روي'} & set(n[:m.start()].split()[-8:]):
                    continue                                          # «أخرج لعاصم … متابعة»
            if k == 'والحديث صحيح/حسن':
                need = 4 if m.group(1) == 'صحيح' else 2               # raises a weaker isnad grade only
                if g is not None and RANK[g] >= need:
                    continue
            ok = True
            break
        if ok:
            mk.append(k)
    return mk

DARIMI_NOTE = re.compile(r'\[تعليق المحقق\]\s*(.*?)(?=\[تعليق المحقق\]|\Z)', re.S)
KHUZ_NOTE = re.compile(r'(?m)^\s*([٠-٩0-9]+)\s*-?\s*((?:قال|علق)\s+(?:الأعظمي|الأعظي|الألباني))\s*:?\s*(.*?)'
                       r'(?=^\s*[٠-٩0-9]+\s*-?\s*(?:قال|علق)\s+(?:الأعظمي|الأعظي|الألباني)|\n\s*\n|\Z)', re.S)


PAGE_LINE = re.compile(r'^\s*(?:⦗[٠-٩0-9]+⦘|-+\s*\[صفحة\s*[٠-٩0-9]+\]\s*-+)\s*$')


def labels(note):
    n = norm(note)
    m = GRADE_RE.search(n)
    g = re.sub(r'\s+', ' ', m.group(1)) if m else None
    if g == 'علي شرط':          # «إسناده على شرط مسلم / الشيخين»: graded ṣaḥīḥ on that collector's terms
        g = 'صحيح'
    return g, _marker_hits(n, g)


def _split_reply(note, ed):
    """Q4 (c): [(editor, text), ...] — the note, cut where the other editor's unnumbered reply starts."""
    parts, cur, last = [], ed, 0
    for m in EDITOR_REPLY.finditer(note):
        other = 'الألباني' if m.group(1) in ('الألباني', 'الألبانى') else 'الأعظمي'
        if other == cur:
            continue
        parts.append((cur, note[last:m.start()].strip()))
        cur, last = other, m.end()
    parts.append((cur, note[last:].strip()))
    return [(e, t) for e, t in parts if t]


def units_of(recs):
    """Q4 (c): one deterministic record per (book, seq)."""
    by = {}
    for r in recs:
        by.setdefault((r['book'], r['seq']), []).append(r)
    out = []
    for (b, s), rs in sorted(by.items(), key=lambda x: (x[0][0], x[0][1])):
        gs = [r['isnad_grade'] for r in rs if r['isnad_grade'] is not None]
        out.append({'book': b, 'seq': s, 'num': rs[0]['num'], 'n_notes': len(rs),
                    'editors': sorted({r['editor'] for r in rs}),
                    'isnad_grade': min(gs, key=lambda g: (RANK[g], g)) if gs else None,
                    'grade_disagree': len({RANK[g] for g in gs}) > 1,
                    'corroborated': any(r['corroborated'] for r in rs),
                    'markers': sorted({k for r in rs for k in r['markers']})})
    return out


def main():
    darimi, khuz, out = sys.argv[1], sys.argv[2], sys.argv[3]
    out_units = sys.argv[4] if len(sys.argv) > 4 else None
    recs = []
    for u in (json.loads(l) for l in open(darimi, encoding='utf-8')):
        for m in DARIMI_NOTE.finditer(u['body']):
            # a Dārimī note is one line; the next line is a chapter heading or the matn resuming
            note = m.group(1).strip().split('\n', 1)[0].strip()
            g, mk = labels(note)
            recs.append({'book': 'darimi', 'seq': u['seq'], 'num': u['num'], 'editor': 'محقق',
                         'note': note, 'isnad_grade': g, 'corroborated': bool(mk), 'markers': mk,
                         'num_ref': None, 'num_ref_ok': None, 'split': False})
    for u in (json.loads(l) for l in open(khuz, encoding='utf-8')):
        for m in KHUZ_NOTE.finditer(u['body']):
            # Ibn Khuzayma notes run over lines (one editor answering the other); drop page markers only
            note = '\n'.join(l for l in m.group(3).strip().split('\n')
                             if not PAGE_LINE.match(l)).strip()
            ref = m.group(1).translate(AR_DIGITS)
            ed = 'الألباني' if 'الألباني' in m.group(2) else 'الأعظمي'
            parts = _split_reply(note, ed)
            for e, t in parts:
                g, mk = labels(t)
                recs.append({'book': 'ibn_khuzayma', 'seq': u['seq'], 'num': u['num'], 'editor': e,
                             'note': t, 'isnad_grade': g, 'corroborated': bool(mk), 'markers': mk,
                             'num_ref': ref, 'num_ref_ok': ref == str(u['num']).translate(AR_DIGITS),
                             'split': len(parts) > 1})
    with open(out, 'w', encoding='utf-8', newline='\n') as f:                       # Q4 (d)
        for r in recs:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    us = units_of(recs)
    if out_units:
        with open(out_units, 'w', encoding='utf-8', newline='\n') as f:
            for r in us:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
    for b in ('darimi', 'ibn_khuzayma'):
        rs = [r for r in recs if r['book'] == b]
        ub = [r for r in us if r['book'] == b]
        print(b, 'notes', len(rs), '| units', len(ub), '| split notes', sum(r['split'] for r in rs),
              '| isnad grade', dict(Counter(r['isnad_grade'] for r in rs).most_common()),
              '| corroborated', sum(r['corroborated'] for r in rs),
              '| markers', dict(Counter(k for r in rs for k in r['markers']).most_common()))
        print('   units: isnad grade', dict(Counter(r['isnad_grade'] for r in ub).most_common()),
              '| grade_disagree', sum(r['grade_disagree'] for r in ub),
              '| corroborated', sum(r['corroborated'] for r in ub),
              '| of which «متفق عليه» only', sum(r['corroborated'] and r['markers'] == ['متفق عليه'] for r in ub),
              '| non-«متفق» corroborated', sum(any(k != 'متفق عليه' for k in r['markers']) for r in ub))
        if b == 'ibn_khuzayma':
            print('   editors', dict(Counter(r['editor'] for r in rs)),
                  '| num_ref == unit num', sum(bool(r['num_ref_ok']) for r in rs), 'of', len(rs))


if __name__ == '__main__':
    main()
