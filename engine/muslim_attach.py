"""Muslim's records and the unit each one belongs to (decision 133, ruling 144: option C).

In muslim.txt one page mark opens one record. A unit is «N - (S) حدثنا …»: N numbers the hadith in its book, S is
the serial of its topic. Other records («(S) - وحدثني …», «N - م - (S) …») are further routes. Through e18 they were
read as the tail of the unit printed before them, often a unit of another hadith.

- A record is cut at its page mark; the units are the ones fusion_v49e18.load_units opens, in the same order.
- The serial is read before bracketed numbers are stripped, and never from a heading «(B) باب» / «(B) كتاب».
- Records are ordered by volume and page. A record belongs to the nearest unit with its serial before it, else the
  nearest after it, in the same volume and at most MAX_PAGES away; otherwise it is refused. A repeat «N - م» looks
  only at units with the number N, when the volume has one with that serial.
- «بهذا الإسناد» and its like end the chain of an attached record at the shared shaykh (cut_ihala); complete() then
  continues it along a chain of the unit. The binder decides what enters (fusion_v49e19.unit_chains).

Stdlib only. Input: the text of muslim.txt. Nothing is written.
"""
import re
import unicodedata
from collections import Counter, namedtuple

MAX_PAGES = 20
_AR = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
_MARK = re.compile(r'(?m)^(#{5,} .*? #{5,}|--- \[صفحة \w+\] ---)$')
_PAGE = re.compile(r'\[صفحة (\w+)\]')
_UNIT = re.compile(r'(?m)^\s*([٠-٩\d]+)\s*-\s+(?=\(?[٠-٩\d]*\)?\s*و?(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا))')
_SERIAL = re.compile(r'(?m)^[ \t]*(?:([٠-٩]+)\s*[-_]?\s*(م)?[ \t\-٠-٩]*)?\(([٠-٩]+)(?:\s*/\s*([٠-٩]+))?\)'
                     r'(?!\s*-?\s*(?:باب|كتاب))')
_IHALA = re.compile(r'\s*[،.؛]?\s*(?:في|علي)?\s*(?:بهذا الاسناد|هذا الاسناد|باسناده|باسنادهما|باسنادهم|بالاسنادين'
                    r'|بهذين الاسنادين|باسناد\s)')

Record = namedtuple('Record', 'idx vol page units num repeat serials text')
# units: ((unit index, number, serials, own text), …); num / repeat / serials / text describe a record without units


def _devoc(s):
    """The same normalization as fusion_v49e18.devoc."""
    s = unicodedata.normalize('NFKC', s or '')
    s = re.sub(r'[\u064b-\u065f\u0670]', '', s)
    return s.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي').replace('ة', 'ه').replace('ـ', '')


def _int(s):
    return int(s.translate(_AR))


def _strip(piece):
    """The clean text of a record as load_units makes it, and [(position, serial)] of the numbers it strips."""
    t = _devoc(re.sub(r'\(¬\d+\)', ' ', piece))
    out, last, size, found = [], 0, 0, []
    for m in re.finditer(r'\((\d+)\)', t):
        out += [t[last:m.start()], ' ']
        size += m.start() - last + 1
        found.append((size - 1, _int(m[1])))
        last = m.end()
    out.append(t[last:])
    return ''.join(out), found, t


def read_records(raw):
    raw = raw.replace('\r\n', '\n').replace('\r', '\n')
    parts = _MARK.split(raw)
    recs, vol, n_unit = [], None, 0
    for mark, piece in zip(parts[1::2], parts[2::2]):
        if mark[0] == '#':
            d = re.search(r'\d+', mark)
            vol = _int(d[0]) if d else mark
            continue
        page = _PAGE.search(mark)[1]
        page = _int(page) if page.isdigit() else None
        clean, found, full = _strip(piece)
        clean_out = re.sub(r'⦗[^⦘]{0,16}⦘', ' ', clean)
        if not clean_out.strip():
            continue
        ms = list(_UNIT.finditer(clean))
        if ms:
            units = []
            for i, m in enumerate(ms):
                end = ms[i + 1].start() if i + 1 < len(ms) else len(clean)
                verb = re.compile(r'حدثنا|حدثني|اخبرنا|اخبرني|انبانا').search(clean, m.end()).start()
                own = tuple(s for p, s in found if m.start(1) <= p < verb)
                units.append((n_unit, m[1], own[:1], re.sub(r'⦗[^⦘]{0,16}⦘', ' ', clean[m.end():end])))
                n_unit += 1
            recs.append(Record(len(recs), vol, page, tuple(units), None, False, (), ''))
            continue
        m = _SERIAL.search(full)
        serials = tuple(_int(x) for x in (m[3], m[4]) if x) if m else ()
        text = re.sub(r'⦗[^⦘]{0,16}⦘', ' ', full[m.end():] if m else full)
        recs.append(Record(len(recs), vol, page, (), m[1] if m else None, bool(m and m[2]), serials,
                           re.sub(r'\(\d+\)', ' ', text)))
    return recs


def attach(recs):
    """[(record, unit index or None, reason)] for every record without a unit; reasons: same / other (the unit printed
    before it has this serial or another), no serial, no unit (the serial has none), far (none within reach)."""
    order = sorted((r for r in recs), key=lambda r: (str(r.vol), r.page if r.page is not None else -1, r.idx))
    seat, prev = {}, {}
    by_serial, last = {}, ()
    for i, r in enumerate(order):
        for k, num, serials, _ in r.units:
            last = serials
            for s in serials:
                by_serial.setdefault(s, []).append((i, r.vol, r.page, num, k))
        seat[r.idx], prev[r.idx] = i, last
    out = []
    for r in recs:
        if r.units:
            continue
        if not r.serials:
            out.append((r, None, 'no serial'))
            continue
        every = [c for s in r.serials for c in by_serial.get(s, ())]
        here = [c for c in every if c[1] == r.vol]
        if r.repeat:
            here = [c for c in here if c[3] == r.num] or here
        here = [c for c in here if r.page is not None and c[2] is not None and abs(c[2] - r.page) <= MAX_PAGES]
        i = seat[r.idx]
        before, after = [c for c in here if c[0] < i], [c for c in here if c[0] > i]
        hit = max(before) if before else min(after) if after else None
        if hit is None:
            out.append((r, None, 'far' if every else 'no unit'))
        else:
            out.append((r, hit[4], 'same' if set(r.serials) & set(prev[r.idx]) else 'other'))
    return out


def units_and_routes(raw):
    """([(number, own text)], {unit index: [record, …] in book order}, Counter of reasons)."""
    recs = read_records(raw)
    units = [(num, text) for r in recs for _, num, _, text in r.units]
    pairs = attach(recs)
    routes = {}
    for r, k, _ in sorted(pairs, key=lambda x: (str(x[0].vol), x[0].page or -1, x[0].idx)):
        if k is not None:
            routes.setdefault(k, []).append(r)
    stats = Counter(why for *_, why in pairs)
    stats['with a unit'] = sum(1 for r in recs if r.units)
    return units, routes, stats


def cut_ihala(text):
    """(text cut where it refers to the isnad before it, whether it did). The full stop ends the chain at the last name."""
    m = _IHALA.search(text)
    return (text[:m.start()] + ' .', True) if m else (text, False)


_KIN = {'ابي', 'ابيه', 'ابيها', 'ابوه', 'امه', 'جده', 'جدته', 'عمه', 'عمته', 'عمها', 'خاله', 'خالته', 'اخيه', 'اخوه', 'اخي', 'مولاه',
        'رجل', 'امراه'}


def complete(chain, targets, same_name):
    """The chain continued along the first target chain that holds its last narrator before its own end, or None.
    «أبيه» and its like name a man only through the narrator before them, who must match too."""
    kin = chain[-1].strip() in _KIN
    for t in targets:
        for p in range(1 if kin else 0, len(t) - 1):
            if same_name(t[p], chain[-1]) and not (kin and not same_name(t[p - 1], chain[-2])):
                return list(chain) + list(t[p + 1:])
    return None
