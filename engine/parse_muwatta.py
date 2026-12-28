# -*- coding: utf-8 -*-
"""parse_muwatta.py — Item 6 parser draft (Claude, round 13 + 13b proposal; for Pax).

Muwatta (Yahya recension, Abd al-Baqi ed.) parser.

Root normalisation: the recension frame (حدثني يحيى / قال يحيى / زياد …) is dropped and
chains are rooted at مالك whenever the opening frame names him; a chain the text does not
root at Malik is left as written (Malik is never inserted).  بلغه attached directly to
Malik -> balagha=True, chains=[['مالك']].  قال/سئل مالك units -> [['مالك']], balagha=False.

Round 11: chains continue through continuation frames (أنّ + named person, audition /
encounter frames, links inside the terminal narrator's speech, dialogue routes).
Round 12: rule (a) is blocked when the أنّ subject is a kin term, addresses the
Prophet (… قال: يا رسول الله), or the clause re-attributes the report onward
(… فحدثه/فأخبره + name); a bare verb is never emitted as a name; frame words glued
to the next name (حدثنايحيى, عنالزهري) are split.
Round 13: KIN_BLOCK_NAMED=False as installed; additive an_subject side field (the
أنّ subject at the end of the chain: name, kind, appended).  Chains unchanged.
Round 13b proposal: TERMINAL_GUARD (default False = round-13 output byte-for-byte);
set True to drop non-name chain terminals (see item6_round13b_report.md).

Decision 134: heading lines after a hadith are left out of its body (chains, seq, num and section unchanged).

Decision 136: chains read on through «أنه سمع X», «سمع X يحدث عن Y», «حدثه أنه سمع», «. عن X», [ …، عن]; the man of «أن X …» ends
a chain only when he speaks, reports, is asked or (in a report without the Prophet) rules or has a habit (is_source).

Contract: parse(text) -> list[dict] with keys book, seq, num, section, body, chains,
balagha, an_subject (+ optional notes).  stdlib only, deterministic, no network.  Name strings
are harakat-stripped, as in golden_item6_dev.jsonl.
The part between «# --- segmentation» and «# Book-specific layer» is the same text in the four Item-6 parsers.
Decision 137: the text is read three times (read_twice): the first readings show who stands behind whom in this book, the last one uses it to
split two routes that are printed as one line («عن الأعرج، عن أبي هريرة، وابن عجلان، عن أبيه، عن أبي هريرة»). See split_routes, complete, unfold.
"""
import re
from collections import Counter


HARAKAT_RE = re.compile('[\u064B-\u0652\u0670\u0640]')
START_RE = re.compile(r'^([٠-٩0-9]+)[ \t]*-(?=\s|$)')
HDR_RE = re.compile(r'^(?:بَابُ|باب)\s')
SECTION_MAXLEN = 86
PAGE_RE = re.compile(r'^-{2,}\s*\[صفحة\s*[^\]]*\]\s*-{2,}\s*$')
VOL_RE = re.compile(r'^#{3,}\s*الجزء\b.*#{3,}\s*$')
AR = 'ء-ي'
DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩',
                       '0123456789')


def strip_h(s):
    return HARAKAT_RE.sub('', s)


def akey(w):
    """Alef-normalised key for matching function words (never used for output)."""
    return w.replace('أ', 'ا').replace('إ', 'ا').replace('آ', 'ا').replace('ى', 'ي')


# ----------------------------------------------------------------- segmentation
UNDASHED_RE = re.compile('^([\u0660-\u06690-9]+)[ \t]*[-\u0640]?[ \t]*(?=[\u064B-\u0652]*(?:أ|ا|ح)[\u064B-\u0652]*'
                         '(?:خ|د)[\u064B-\u0652]*(?:ب|ث)[\u064B-\u0652]*(?:ر|ن)[\u064B-\u0652]*(?:ن|ا))')
GLUED_RE = re.compile('(?<=[\u0621-\u064A\u064B-\u0652])([\u0660-\u0669]{2,5})[ \t]*-[ \t]*(?=[\u064B-\u0652]*'
                      '(?:أ|ح)[\u064B-\u0652]*(?:خ|د)[\u064B-\u0652]*(?:ب|ث)[\u064B-\u0652]*(?:ر|ن))')


def split_units(text, split_undashed=False):
    """Return list of raw units: dict(num, seq, section, lines).
    split_undashed=True additionally opens a unit at numbered hadith starts that the
    'N - ' convention misses ('١٧١١-أخبرنا', '٥٧٥٧  أخبرنا', '…به٨٩٢ - أخبرنا')."""
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    lines = text.split('\n')
    if split_undashed:
        fixed = []
        for ln in lines:
            m = GLUED_RE.search(ln)
            if m and not START_RE.match(ln.strip()):
                fixed.append(ln[:m.start()])
                ln = m.group(1) + ' - ' + ln[m.end():]
            s0 = ln.strip()
            m2 = UNDASHED_RE.match(s0)
            if m2 and not START_RE.match(s0):
                ln = m2.group(1) + ' - ' + s0[m2.end():]
            fixed.append(ln)
        lines = fixed
    units = []
    section = ''
    cur = None
    for ln in lines:
        s = ln.strip()
        m = START_RE.match(s)
        if m:
            cur = {'num': m.group(1).translate(DIGITS), 'section': section,
                   'lines': [ln], 'trail': []}
            units.append(cur)
            continue
        if HDR_RE.match(s) and len(s) <= SECTION_MAXLEN:
            section = s
            if cur is not None:
                cur['trail'].append(len(cur['lines']))   # header line: not unit text
            if cur is not None:
                cur['lines'].append(ln)
            continue
        if cur is not None:
            cur['lines'].append(ln)
    for i, u in enumerate(units):
        u['seq'] = i + 1
    return units


def body_of(u):
    out = []
    skip = set(u['trail'])
    for i, ln in enumerate(u['lines']):
        s = ln.strip()
        if i in skip or PAGE_RE.match(s) or VOL_RE.match(s):
            continue
        out.append(ln.rstrip())
    while out and not out[-1].strip():
        out.pop()
    return '\n'.join(out)


# --------------------------------------------------------------- head assembly
def head_text(u, hard_stop):
    """Unit start line plus continuation lines, up to the first hard boundary."""
    parts = []
    for i, ln in enumerate(u['lines']):
        s = ln.strip()
        if i == 0:
            parts.append(START_RE.sub('', s, count=1))
            continue
        if not s or PAGE_RE.match(s):
            continue
        if VOL_RE.match(s) or hard_stop(s):
            break
        parts.append(s)
        if len(parts) >= 6:
            break
    return ' \u2029 '.join(parts)


def common_hard_stop(s):
    t = strip_h(s)
    return (t.startswith('[') or t.startswith('ذكر ') or HDR_RE.match(s) is not None
            or t.startswith('باب') or t.startswith('كتاب') or t.startswith('فصل ')
            or t.startswith('قال الأعظمي') or t.startswith('قال الألباني')
            or t.startswith('علق الألباني') or t.startswith('قال أبو حاتم')
            or t.startswith('قال أبو بكر'))


# ------------------------------------------------------------------ cleaning
HONORIFIC_RE = re.compile('[﵀-﵏﷿﷾]')
WORDV_RE = re.compile('[' + AR + '\u064B-\u0652\u0670]+')
ACC_END_RE = re.compile('(?:\u0651?\u064B\u0627|\u0627\u0651?\u064B)$')


def _acc(m):
    w = m.group(0)
    if ACC_END_RE.search(w) and len(strip_h(w)) >= 4:
        return ACC_END_RE.sub('', w)
    return w


def clean_head(raw):
    s = raw
    s = WORDV_RE.sub(_acc, s)         # accusative tanwin-alif: zaydan -> zayd
    s = strip_h(s)
    s = re.sub(r'⦗[^⦘]*⦘', ' ', s)                       # inline page markers
    s = re.sub(r'\(¬?[٠-٩0-9]+\)', ' ', s)     # (¬١) footnote refs
    s = re.sub(r'\[[٠-٩0-9 :]+\]', ' ', s)    # [٦٤:٣]
    s = re.sub('(?<![' + AR + '])و[٠-٩0-9]+(?=[' + AR + '])', 'و', s)   # «و٢يزيد» (decision 136)
    s = re.sub('(?<=[' + AR + '])[٠-٩0-9]+(?=[' + AR + '])', ' ', s)   # ابن١جابر
    s = re.sub('(?<=[' + AR + '])[٠-٩0-9]+', '', s)   # يعفور١
    s = re.sub(r'(?<=[\s،\]])[٠-٩0-9]+(?=[\s،.:؛])', ' ', s).replace('*', ' ').replace('?', ' ')   # a footnote number of its own, «*»
    s = re.sub('(?<![' + AR + '])و +(?=(?:عن|حدثنا|حدثني|أخبرنا|أخبرني)(?![' + AR + ']))', 'و', s)   # «و عن»
    s = HONORIFIC_RE.sub(' ', s)
    s = re.sub(r'رض[يى] الله (?:تعالى )?عن(?:هما|هم|ها|ه)(?![' + AR + r'])', ' ', s)
    # dash asides: "- وهذا حديث المخزومي -", "- يعني -"
    s = re.sub(r'[-–—][ \t]*((?:[' + AR + r']+[ \t:]+){0,11}[' + AR + r']+)[ \t:]*[-–—]', ' ', s)
    s = s.replace('…', ' . ')
    s = re.sub(r'قرأت على|قرات على|قرأنا على', ' قراتعلى ', s)
    s = re.sub(r'قرئ على', ' قرئعلى ', s)
    s = re.sub(r'كل هؤلاء', ' كلهم ', s)
    s = re.sub(r'(?<![' + AR + r'])مرة أخرى(?![' + AR + r'])', ' ', s)
    s = re.sub(r'(?<![' + AR + r'])منذ [' + AR + r']+ (?:سنة|عاما|عام)(?![' + AR + r'])', ' ', s)
    s = re.sub(r'(?<![' + AR + r'])بمثل (?:هذا اللفظ|حديث [' + AR + r']+)(?![' + AR + r'])', ' ', s)
    s = re.sub(r'(?<![' + AR + r'])(ثنا|نا|حدثنا|أخبرنا|حدثني|أخبرني|أنبأنا)\s+به(?![' + AR + r'])', r'\1', s)
    s = re.sub(r'كتب إلي(?![' + AR + r'])', ' كتبإلي ', s)
    s = re.sub(r'سمعه من(?![' + AR + r'])', ' سمعهمن ', s)
    s = re.sub(r'سمعته (?:من|عن)(?![' + AR + r'])', ' سمعهمن ', s)
    s = re.sub(r'حفظ(?:ته|ناه)\s+(?:عن|من)(?![' + AR + r'])', ' حفظتهمن ', s)     # حفظته عن/من X (rule b)
    s = re.sub(r'[،,]?\s*وهذا\s*[،,]?\s*(?:حديث|لفظ)(?:\s+(?!(?:ثنا|نا|حدثنا|أخبرنا|قالا|قالوا|قال|بن)(?![' + AR
               + r']))[' + AR + r']+){1,2}(?:\s+بن\s+[' + AR + r']+)*', ' ', s)
    s = re.sub(r'[،,]?\s*وأنا أسمع', ' ', s)
    s = re.sub(r'"\s*[\u0660-\u06690-9]+\s*"', ' ', s)          # " ١ " footnote marks
    s = re.sub(r'\[\s*([' + AR + r' ،,]+?)\s*\]', r' \1 ', s)       # [ خالد ], [حدثنا سفيان، عن] editorial supply
    s = re.sub(r'\s(?:بخبر غريب الإسناد|بخبر غريب|ما لا أحصي من مرة|في آخرين|في عقبه'
               r'|رضي الله تعالى عنه)(?=[\s،,])', ' ', s)
    s = re.sub(r'\s*:\s*(هو|يعني)\s+', r' \1 ', s)
    s = re.sub(r'(?<![' + AR + r'])(أخبرنا|اخبرنا|حدثنا|حدثني|أخبرني|أنبأنا)(?=[' + AR + r']{2,})'
               r'(?!(?:ه|هم|ها|هما|كم|كما|ني)(?![' + AR + r']))', r'\1 ', s)     # حدثنايحيى -> حدثنا يحيى
    s = re.sub(r'(?<![' + AR + r'])عن(?=ال[' + AR + r']{2,}|عبد)', 'عن ', s)        # عنالزهري -> عن الزهري
    if TERMINAL_GUARD:                 # round 13b text repairs
        L = '[' + AR + ']'
        s = re.sub(r'(?<!' + L + r')ع مه(?!' + L + r')', 'عمه', s)                       # «ع مه» -> عمه
        s = re.sub(r'(?<=' + L + L + r')ذكر(?= (?:الإخبار|البيان|الخبر|وصف|الزجر|الأمر|إباحة|العلة|خبر'
                   r'|إثبات|نفي|استحباب|كراهية|الإباحة|الحكم|السبب|ما ))', ' ذكر', s)      # زرذكر الإخبار
        s = re.sub(r'(?<!' + L + r')(عن|من) حديث (?=' + L + r')', r'\1 ', s)              # عن حديث عروة
        s = re.sub(r'((?<!' + L + r')(?:(?:[وف](?:سألته|سألناه|سأله|سألها|سألتها|سألوه|سألت|سألنا)|يسأله)'
                   r'(?:\s+' + L + r'+){0,4}?|يسأل(?:\s+' + L + r'+){1,4}?))\s+عن(?=\s)',
                   r'\1 بشأن', s)                                                        # وسألته عن X (= about)
        s = re.sub(r'(?<!' + L + r')(سمعت|سمع)\s+(?:رجلا|رجل|أعرابيا|أعرابي)\s+يسأل\s+', r'\1 ', s)
        # «عن X، وسألته عن …، فقال: حدثنا Y» / «… فزعم أن Y أخبره»: drop the question aside
        s = re.sub(r'[،,]?\s*و(?:سألته|سألناه|سأله|سألها|سألتها)\s+بشأن\s+[^،:«\n]{1,80}?[،,]?\s*(?:ف(قال)\s*:|فزعم\s+)',
                   lambda m: ' قال :' if m.group(1) else ' ', s)
        s = re.sub(r'[،,]?\s*وكتبته من أصله', '', s)                                        # mode note
        s = re.sub(r'[،,]?\s*(?:نا|ثنا|حدثنا|أخبرنا)\s+(?:إملاء|قراءة)(?:\s+و(?:إملاء|قراءة))?(?!' + L + r')',
                   '', s)                                                                 # نا إملاء وقراءة
        s = re.sub(r'\s+و(?:قرأته|قرأتها|قرأت) عليه(?!' + L + r')', '', s)                # وقرأته عليه
        s = re.sub(r'(?<!' + L + r')(و?)قرأته على(?!' + L + r')', r' \1قراتعلى', s)        # وقرأته على بندار
    s = re.sub(r'(?<![' + AR + r'])بن(?=أ|إ|ال|عبد)', 'بن ', s)
    s = re.sub(r'(?<=[' + AR + r']{3})(عن|ذكر|حدثنا|أخبرنا)(?=\s)', r' \1', s)
    s = s.replace('اللهبن', 'الله بن')
    s = re.sub(r'(?<=قال )خبرنا(?=\s+(?!عن)[' + AR + r']+ بن\s)', 'أخبرنا', s)      # «قال خبرنا معتمر بن سليمان»
    s = re.sub(r'(?<![' + AR + r'])بن(?=ذكر)', 'بن ', s)
    s = re.sub(r'\s(?:من أصل كتابه|من كتابه|في كتابه|إملاء من حفظه|إملاء)(?=\s*[،,:]?\s*(?:قال|قالا|قالوا|حدثنا|أخبرنا|ثنا|نا)(?![' + AR + r']))', ' ', s)
    s = re.sub(r'\s+(هو|يعني)\s*:\s*', r' \1 ', s)
    return s


TOKEN_RE = re.compile('[' + AR + ']+|[٠-٩0-9]+|ﷺ|\\S')


class Toks(list):
    """Token list that remembers where the head's source lines begin."""
    breaks = frozenset()


def tokenize(s):
    out = Toks()
    br = set()
    for p, part in enumerate(s.split('\u2029')):
        if p:
            br.add(len(out))
        out.extend(TOKEN_RE.findall(part))
    out.breaks = frozenset(br)
    return out


# ------------------------------------------------------------------ lexicon
FRAMES_ALL = {'حدثنا', 'حدثني', 'حدثناه', 'حدثنيه', 'اخبرنا', 'اخبرني', 'اخبرناه',
              'انبانا', 'انباني', 'نبانا', 'سمعت', 'سمعنا', 'عن', 'ثنا', 'ثناه',
              'حدثانا', 'اخبرانا', 'اخبرا', 'قراتعلي', 'قرئعلي', 'كتبالي', 'سمعهمن', 'حفظتهمن',
              'حدثتني', 'اخبرتني', 'حدثتنا', 'اخبرتنا', 'ثن'}
FRAMES_ABBR = {'نا', 'انا', 'ناه'}
PUNCT = set('،,:؛;.')
STOPWORDS = {'قال', 'قالت', 'قالا', 'قالتا', 'كانا', 'كانتا', 'قالوا', 'يقول', 'تقول', 'يقولان', 'يقولون',
             'يحدث', 'ان', 'انه', 'انها', 'انهما', 'انهم', 'في', 'كان', 'كانت',
             'يرفعه', 'رفعه', 'يرفع', 'به', 'بهذا', 'بنحوه', 'نحوه', 'مثله', 'بمثله',
             'رسول', 'النبي', 'سمع', 'سال', 'سئل', 'سالت', 'سالنا', 'راي', 'رايت',
             'قلت', 'قلنا', 'بلغه', 'حدثه', 'اخبره', 'حدثهم', 'اخبرهم', 'حدثها',
             'اخبرها', 'ح', 'يبلغ', 'قالتا', 'كلاهما', 'جميعا', 'جميع', 'كلهم',
             'وكان', 'وكانت', 'وهو', 'هو', 'يعني', 'مرسل', 'مرسلا', 'موقوف',
             'اذ', 'اذا', 'لما', 'حين', 'ثم', 'وعن', 'او', 'اما', 'انما', 'لا',
             'على', 'الى', 'ما', 'ذلك', 'هذا', 'هذه', 'نهى', 'امر', 'قضى', 'عام', 'يوم',
             'ليلة', 'زمن', 'زمان', 'بخبر', 'سكن', 'ياثره', 'يحدثه', 'يحدثان', 'اسمه',
             'واسمه', 'ذكر', 'اي', 'وسئل', 'وقال', 'وقالت', 'قيل', 'فقال', 'فقالت', 'مثل',
             'انهما', 'كلهم', 'لان', 'يخبر', 'هي', 'وهي', 'زعم', 'وزعم', 'فذكر', 'فذكره',
             'فذكرت', 'ونحن', 'نحن', 'فحدثت', 'حدثت', 'منذ', 'كتابه', 'كتابي', 'الذي', 'التي', 'يقال', 'لامها', 'لامه', 'لابيه',
             'اخبراهم', 'حدثاهم', 'اخبرتاه', 'حدثتاه'}
STOPWORDS = {akey(w) for w in STOPWORDS} - {'علي'}
STOPWORDS |= {'ولقبه', 'وكنيته', 'اخبرته', 'حدثته', 'اخبرتها', 'حدثتها', 'اخبرتهم', 'حدثتهم', 'اخبراه', 'حدثاه',
              'اخبروه', 'حدثوه', 'يحدثونه', 'يحدثانه', 'يخبره', 'يخبرانه', 'يخبرونه', 'يحدثه',
              'حدثهما', 'اخبرهما', 'تحدث', 'تخبر', 'انباه', 'انباته', 'انباهم', 'سئلت', 'استفتيت', 'زعمت'}
JOIN_WORDS = {'يعني', 'هو', 'وهو'}
DUAL_TELL = {'اخبراه', 'حدثاه', 'اخبروه', 'حدثوه', 'يحدثونه', 'يحدثانه', 'يخبره', 'يخبرانه',
             'يخبرونه', 'يحدثه', 'حدثاني', 'اخبراني', 'حدثانا', 'اخبرانا'}
CONV_WORDS = {'كلاهما', 'جميعا', 'جميع', 'كلهم', 'كلاهم'}
DUAL_SAID = {'قالا', 'قالوا', 'قالتا'}
TELL_VERBS = {'حدثه', 'اخبره', 'حدثهم', 'اخبرهم', 'حدثها', 'اخبرها', 'حدثني', 'اخبرني',
              'حدثنا', 'اخبرنا', 'اخبرته', 'حدثته'}
CONNECTORS = {'بن', 'ابن', 'بنت', 'ابنة', 'ابي', 'ابو', 'ابا', 'ام', 'عبد', 'مولي', 'مولاة',
              'من', 'اهل', 'اصحاب', 'اخي', 'اخو', 'اخت', 'ال', 'بني', 'ولد', 'زوج', 'صاحب',
              'ذي', 'ذو', 'عم', 'خال', 'جد'}
DESC_HEADS = {'مولي', 'زوج', 'صاحب', 'خادم', 'ابن', 'اخو', 'اخي', 'ختن', 'كاتب', 'يعني', 'وهو', 'هو'}
KIN_WORDS = {'ابيه', 'جده', 'جدي', 'عمه', 'عمي', 'خاله', 'خالي', 'امه', 'امي', 'جدته',
             'جدتي', 'ابي', 'اباه', 'ابوه', 'مولاي', 'اخيه', 'اخي', 'اخته', 'اختي', 'عمته',
             'عمتي', 'خالته', 'خالتي', 'اخاه', 'اخوه', 'جدك', 'ابوك', 'ابيك', 'امك', 'عمك', 'خالك',
             'اخوك', 'اخيك'}
KIN_3P = {'جدي': 'جده', 'عمي': 'عمه', 'خالي': 'خاله', 'امي': 'أمه', 'جدتي': 'جدته',
          'ابي': 'أبيه', 'اباه': 'أبيه', 'ابوه': 'أبيه', 'مولاي': 'مولاه', 'اخي': 'أخيه',
          'اختي': 'أخته', 'عمتي': 'عمته', 'خالتي': 'خالته', 'اخاه': 'أخيه', 'اخوه': 'أخيه'}
WAW_NAMES = {'وكيع', 'وهب', 'وهيب', 'وائل', 'واصل', 'ورقاء', 'وبرة', 'وضاح', 'وراد',
             'وابصة', 'وحشي', 'وردان', 'وداعة', 'واقد', 'واثلة', 'ورد', 'وهبان', 'وثاب',
             'وقاص', 'ولاد', 'وازع', 'وشاح', 'والان', 'واسع', 'واضح', 'وعلة', 'وهرام',
             'وديعة', 'وصيف', 'وزير', 'وليد', 'واحد', 'والد', 'ولد', 'ولده', 'والدة',
             'وارة', 'وافد', 'واهب', 'وثيمة', 'وقدان', 'والبة', 'ورقة', 'وحيد', 'واسمه'}
PLACE_FIRST = {'بحران', 'ببست', 'بدمشق', 'بتستر', 'بعسكر', 'بواسط', 'بحمص', 'ببغداد',
               'ببيت', 'بصيدا', 'بفم', 'بعسقلان', 'ببيروت', 'بمصر', 'باذنة', 'بنسا',
               'بمرو', 'بعكبرا', 'بعكبراء', 'بمكة', 'ببلد', 'بحلب', 'بطرسوس', 'بجرجان',
               'بعبدان', 'بعبادان', 'بقرية', 'ببخاري', 'بنصيبين', 'بهراة', 'بطرطوس',
               'بصغد', 'بمنبج', 'بمنبح', 'بانطاكية', 'بسنج', 'بسرخس', 'بهمذان',
               'بسمرقند', 'باطرابلس', 'بارغيان', 'بتنيس', 'بنيسابور', 'باصبهان',
               'بجنديسابور', 'بكرمان', 'بحمص', 'بمنيح', 'ببلخ', 'بمرو', 'بغزة'}


class Cfg(object):
    def __init__(self, abbr=False, bare_an_root=False, root_names=()):
        self.frames = set(FRAMES_ALL) | (FRAMES_ABBR if abbr else set())
        self.abbr = abbr
        self.bare_an_root = bare_an_root     # Muwatta: "عن مالك" opens a normal unit
        self.root_names = set(root_names)


def is_word(t):
    return bool(re.match('[' + AR + ']', t))


def frame_of(t, cfg):
    """'F' plain frame, 'WF' waw+frame (may open a parallel route), None."""
    k = akey(t)
    if k in cfg.frames:
        return 'F'
    if k.startswith('و') and k[1:] in cfg.frames:
        return 'WF'
    if k.startswith('ف') and k[1:] in cfg.frames and k[1:] != 'عن':
        return 'FF'      # ف+frame: isnad only at the opening or after قرأت على
    return None


def is_prophet(tokens, i):
    if i >= len(tokens):
        return False
    k = akey(tokens[i])
    return k in ('رسول', 'النبي', 'نبي', 'ﷺ', 'الرسول', 'جبريل', 'جبرائيل', 'ميكائيل') \
        or k.startswith('النبي')


# --------------------------------------------------------------- name strings
# deliberately excludes verb forms that are also narrator names (أسلم, طلق, …)
NARRATIVE_VERBS = {akey(v) for v in (
    'أعتق', 'أعتقت', 'أتى', 'أتت', 'غزا', 'كان', 'كانت', 'قال', 'قالت', 'رأى', 'رأت', 'سأل', 'سألت', 'دعا',
    'دعت', 'أراد', 'أرادت', 'خرج', 'خرجت', 'دخل', 'دخلت', 'جاء', 'جاءت', 'ذهب', 'صلى', 'توفي', 'توفيت',
    'مات', 'ماتت', 'هلك', 'هلكت', 'باع', 'باعت', 'اشترى', 'أوصى', 'أوصت', 'حج', 'حجت', 'اعتمر',
    'أسلمت', 'نذر', 'نذرت', 'حلف', 'قضى', 'كتب', 'أمر', 'نهى', 'أهدى', 'أهدت', 'أعطى', 'أعطاه',
    'أعطته', 'ولدت', 'وضعت', 'قتل', 'أصاب', 'أخذ', 'أكل', 'شرب', 'نام', 'قام', 'جلس', 'ركب', 'سافر',
    'تزوج', 'تزوجت', 'نكح', 'استأذن', 'استأذنت', 'ضحى', 'ذبح', 'لبس', 'بعث', 'أرسل', 'أرسلت', 'كسا',
    'كست', 'تصدق', 'تصدقت', 'اشتكى', 'مرض', 'حدث', 'أخبر', 'ذكر', 'ذكرت', 'سمع', 'سمعت', 'وجد',
    'وجدت', 'نزل', 'كفن', 'ابتاع', 'استعمل', 'عاد', 'أقام', 'أفطر', 'صام', 'اغتسل', 'توضأ')}


def finish_name(words, ctx):
    """words: list of stripped tokens of one name; ctx: 'an' | 'tell' | 'acc' | 'conj'."""
    nm = _finish_name(words, ctx)
    if TERMINAL_GUARD and nm:
        k = akey(nm)
        if k in NAME_FRAGMENTS or akey(nm.split()[0]) in EXTRA_VERBS:
            return ''                  # round 13b: fragment («حدثنا عبد», «ع») or bare verb
    return nm


def _finish_name(words, ctx):
    w = [x for x in words if x not in ('-', '–', '—')]
    while len(w) > 1 and akey(w[-1]) in CONNECTORS:
        w = w[:-1]
    if not w:
        return ''
    if ctx == 'acc' and len(w[0]) >= 3 and w[0].endswith('ا') and akey(w[0]) not in (
            'زكريا', 'ابا', 'ايا', 'اما'):
        w = [w[0][:-1]] + w[1:]
    # interpolations: X يعني ابن Y / X هو ابن Y / X وهو ابن Y
    out = []
    i = 0
    while i < len(w):
        if akey(w[i]) in JOIN_WORDS and out:
            nxt = w[i + 1] if i + 1 < len(w) else ''
            if nxt in ('ابن', 'بن'):
                out.append('بن')
                i += 2
                continue
            i += 1
            continue
        out.append(w[i])
        i += 1
    w = out
    if len(w) > 1 and akey(w[0]) == 'اياه':
        w = w[1:]
    # place-of-hearing suffix
    for j in range(1, len(w)):
        k = akey(w[j])
        if k in PLACE_FIRST or (k.startswith('بال') and len(k) > 4 and w[j - 1] != 'بن'):
            w = w[:j]
            break
    # kinship word in front of a full name / first person -> third person
    k0 = akey(w[0])
    ubayy = k0 == 'ابي' and len(w) > 1 and w[1] in ('بن', 'ابن')
    if k0 in KIN_WORDS and not ubayy:
        if len(w) > 1 and (akey(w[1]) in NARRATIVE_VERBS or (TERMINAL_GUARD and akey(w[1]) in EXTRA_VERBS)):
            w = w[:1]                  # "أباه أعتق …": keep the kin term, never emit the verb
            k0 = akey(w[0])
        if len(w) > 1 and not (k0 == 'ابي' and ctx in ('an', 'acc', 'conj')):
            w = w[1:]
        elif len(w) == 1:
            if k0 in KIN_3P:
                w = [KIN_3P[k0]]
    # name-initial kunya case
    if len(w) > 1 and w[0] in ('أبي', 'أبا', 'ابي', 'ابا') and not ubayy:
        w[0] = 'أبو'
    for j in range(1, len(w)):
        if akey(w[j]) in ('ابا', 'ابي') and j + 1 < len(w) and akey(w[j - 1]) not in CONNECTORS:
            w[j] = 'أبو'
    if w[0] == 'بن':
        w[0] = 'ابن'
    if akey(w[0]) in NARRATIVE_VERBS:
        return ''                      # a bare verb is never a narrator's name
    if len(w) == 1 and w[0] == 'أبي':
        w = ['أبيه']
    return ' '.join(w)


# --------------------------------------------------------------- isnad parser
OPEN_PREFIX = {'قال', ':', '،', 'ثم', 'كذلك', 'وقد', 'قد', 'مكرر', '-', 'و', 'وقال', 'برنا'}
SKIP_PUNCT = {'،', ',', ':', '؛', ';'}
AUTHOR_KUNYA = {'ابو بكر', 'ابو محمد', 'ابو حاتم'}
NONFRAME_TELL = {'حدثه', 'اخبره', 'حدثهم', 'اخبرهم', 'حدثها', 'اخبرها', 'اخبرته', 'حدثته',
                 'اخبرتها', 'حدثتها', 'اخبرتهم', 'حدثتهم', 'اخبراه', 'حدثاه', 'اخبروه', 'حدثوه',
                 'اخبراهم', 'حدثاهم', 'اخبرتاه', 'حدثتاه', 'حدثهما', 'اخبرهما',
                 'انباه', 'انباته', 'انباهم', 'علمه', 'علمها', 'علمهم'}
# decision 136: «أنه سمع X», «أنها أخبرته أن X …», «يحدث عن X» lead on to the next man
ANNA_PRON = {'انه', 'انها', 'انهما', 'انهم'}
HEARD = {'سمع', 'سمعت', 'سمعا', 'سمعوا'}
REPORTS = {'يحدث', 'تحدث', 'يخبر', 'تخبر', 'يحدثونه', 'يحدثانه', 'يخبرونه', 'يخبرانه'}
AFTER_STOP = {'عن', 'حدثنا', 'حدثني', 'اخبرنا', 'اخبرني'}
HE_HEARD = {'عمرو', 'الزهري'}          # «سفيان، قال: سمع عمرو جابرا» (as in fusion_v49e20)
FATHER_FRAMES = {'حدثني', 'حدثنا', 'اخبرني', 'اخبرنا', 'ثنا', 'نا', 'انا'}
NON_PERSON = {'النساء', 'الناس', 'قوم', 'ناس', 'القوم', 'اهل', 'الرجال'}
# not a named person (round 11, rule a): anonymous / collective subjects of an أنّ-clause
ANON = NON_PERSON | {'رجل', 'رجلا', 'رجلين', 'رجلان', 'رجال', 'امراة', 'نساء', 'اعرابي', 'غلام',
                     'جارية', 'ناسا', 'قوما', 'اصحاب', 'بني', 'نفر', 'نفرا', 'رهط', 'صبي', 'يهودي',
                     'يهودية', 'شيخ', 'فتي', 'وفد', 'عبدا', 'اناسا', 'اناس', 'المسلمين', 'الانصار',
                     'المهاجرين', 'قريش', 'قريشا', 'العرب', 'اليهود', 'النصاري', 'ابنا', 'ابنة', 'بنتا'}
PLACE_NOUNS = {'المدينة', 'مكة', 'البيت', 'المسجد', 'الكعبة', 'السوق', 'الشام', 'اليمن', 'العراق',
               'الكوفة', 'البصرة', 'مني', 'عرفة', 'عرفات', 'خيبر', 'الطائف', 'الجمعة', 'الصلاة',
               'المسجد الحرام', 'الحج', 'العمرة', 'باب', 'دار', 'بيت', 'منزل', 'الحمام', 'ارض'}
ENC_ALA = {'دخلنا', 'دخلت'}                              # دخلنا/دخلت على X
ENC_DIRECT = {'اتانا', 'اتاني', 'اتينا', 'اتيت', 'جاءنا', 'جاءني', 'لقيت', 'لقينا', 'لقيني'}
SPEECH_FRAMES = {'حدثني', 'حدثنا', 'اخبرنا', 'اخبرني', 'سمعت'}


def is_conj_token(t):
    k = akey(t)
    if len(k) < 3 or not k.startswith('و') or not is_word(t) or k in SKIP_WORDS:
        return False
    if k in WAW_NAMES or k in STOPWORDS or k == 'وقراه':
        return False
    if k[1:] in STOPWORDS or k[1:] in FRAMES_ALL or k[1:] in FRAMES_ABBR:
        return False
    return True


def read_mubham(tokens, i, cfg):
    """TERMINAL_GUARD: «غير واحد (من …)» / «بعض (،) أصحاب النبي ﷺ / علمائنا / ولد ابن الحنفية»."""
    k = akey(tok(tokens, i))
    if k == 'غير' and akey(tok(tokens, i + 1)) == 'واحد':
        words, j, cap = [tokens[i], tokens[i + 1]], i + 2, 3
        if akey(tok(tokens, j)) != 'من':
            return words, j
        words.append(tokens[j])
        j += 1
    elif k == 'بعض':
        words, j, cap = [tokens[i]], i + 1, 6
        if tok(tokens, j) in ('،', ','):
            j += 1
    else:
        return None
    took = 0
    while j < len(tokens) and took < cap:
        t = tokens[j]
        if t == 'ﷺ':
            j += 1
            continue
        kt = akey(t)
        if not is_word(t) or frame_of(t, cfg) or (kt in STOPWORDS and kt not in ('رسول', 'الله', 'النبي')):
            break
        words.append(t)
        took += 1
        j += 1
    if akey(words[-1]) == 'من':
        words = words[:-1]
    return (words, j) if len(words) > 1 else None


STOPWORDS |= {'حجة', 'اصله', 'علمه', 'علمها', 'علمهم', 'يسال', 'تسال'}      # decision 136: verbs, never part of a name


def read_name(tokens, i, cfg):
    """Read the words of one name from tokens[i:]. Returns (words, j)."""
    if TERMINAL_GUARD:
        mb = read_mubham(tokens, i, cfg)
        if mb is not None:
            return mb
    words = []
    j = i
    n = len(tokens)
    while j < n and tokens[j] in ('،', ','):       # «عَنْ ,أَيُّوبَ» (decision 136)
        j += 1
    while j < n:
        t = tokens[j]
        k = akey(t)
        if t in ('،', ',') and words and tok(tokens, j + 1) == 'بن':   # «جبلة, بن سحيم»
            j += 1
            continue
        if k == 'جميع' and not words and tok(tokens, j + 1) == 'بن':   # «جميع بن عمير»
            words.append(t)
            j += 1
            continue
        if len(words) == 1 and is_conj_token(t) and akey(words[0]) in KIN_WORDS and (
                akey(words[0]) not in CONNECTORS or (akey(words[0]) == 'ابي' and akey(tok(tokens, i - 1)) in FATHER_FRAMES)):
            break                      # «حدثنا أبي وبندار», «حدثني عمي وشعيب»: two men
        if t in ('-', '–', '—', '¶'):
            j += 1
            continue
        if not is_word(t):
            break
        if k in JOIN_WORDS and words:
            nxt = tokens[j + 1] if j + 1 < n else ''
            if nxt in ('ابن', 'بن') or (k == 'وهو' and nxt.startswith('ال') and akey(nxt) not in ('الذي', 'التي')) or (k in ('يعني', 'هو') and is_word(nxt)
                                         and frame_of(nxt, cfg) is None
                                         and akey(nxt) not in STOPWORDS):
                words.append(t)
                j += 1
                continue
            break
        if words and akey(words[-1]) in ('بن', 'ابن', 'بنت') and k in ('جميع', 'عام'):
            words.append(t)            # "ثابت بن الوليد بن جميع": a stop-word that is a name here
            j += 1
            continue
        if k == 'يقال' and words and akey(tok(tokens, j + 1)) in ('له', 'لها') and \
                is_word(tok(tokens, j + 2)) and akey(tok(tokens, j + 2)) not in STOPWORDS:
            words = []                 # "مولاة لبني عدي يقال لها زبراء" -> زبراء
            j += 2
            continue
        if k == 'ثم' and words and tok(tokens, j + 1).startswith('ال'):   # القرشي ثم الجمحي
            words.append(t)
            j += 1
            continue
        if frame_of(t, cfg) or k in STOPWORDS or (k[:1] == 'و' and k[1:] in STOPWORDS):
            break
        if words and is_conj_token(t) and akey(words[-1]) not in CONNECTORS | KIN_WORDS:
            break
        if akey(t) in SKIP_WORDS:
            break
        words.append(t)
        j += 1
    return words, j


SKIP_WORDS = {'وغيرهما', 'وغيره', 'وغيرهم', 'ايض', 'ايضا', 'غريب', 'املي', 'نحوه', 'مثله',
              'بنحوه', 'بمثله'}


def is_place(t):
    k = akey(t)
    return k in PLACE_FIRST or (k.startswith('بال') and len(k) > 4)


def skip_p(tokens, j):
    while j < len(tokens) and (tokens[j] in SKIP_PUNCT or tokens[j] in ('-', '–', '—')
                               or (tokens[j] == '.' and akey(tok(tokens, j + 1)) in AFTER_STOP)      # «ثابت . عن أنس»
                               or akey(tokens[j]) in SKIP_WORDS or is_place(tokens[j])):
        j += 1
    return j


def tok(tokens, j):
    return tokens[j] if 0 <= j < len(tokens) else ''


def read_descriptor(tokens, j, cfg):
    """', مولى ابن عباس،' is kept only when the chain continues after it."""
    if tok(tokens, j) not in ('،', ','):
        return None, j
    k = j + 1
    if akey(tok(tokens, k)) not in DESC_HEADS:
        return None, j
    d = [tokens[k]]
    k += 1
    while k < len(tokens) and is_word(tokens[k]) and frame_of(tokens[k], cfg) is None \
            and akey(tokens[k]) not in STOPWORDS and len(d) < 12:
        d.append(tokens[k])
        k += 1
    k2 = skip_p(tokens, k)
    nk = akey(tok(tokens, k2))
    gloss = akey(d[0]) in ('وهو', 'هو') and (len(d) < 2 or d[1] not in ('ابن', 'بن'))
    if nk in ('قال', 'قالت') and frame_of(tok(tokens, skip_p(tokens, k2 + 1)), cfg) == 'F':
        return ([] if gloss else d), k          # "، مولى ثقيف، قال: حدثنا"
    if frame_of(tok(tokens, k2), cfg) == 'F' or nk in NONFRAME_TELL or nk in CONV_WORDS or \
            (nk == 'انه' and akey(tok(tokens, k2 + 1)) in NONFRAME_TELL) or \
            (gloss and nk in ('قال', 'قالت')):
        if gloss:
            return [], k              # ', وهو جد فلان،' gloss: skipped, not part of the name
        return d, k
    return None, j


def conj_valid(tokens, j, cfg, depth=0):
    d, jd = read_descriptor(tokens, j, cfg)
    if d and akey(tok(tokens, skip_p(tokens, jd))) in CONV_WORDS:       # «ومحمد بن الوليد، مولى آل الزبير، كلاهما»
        return True
    j = skip_p(tokens, j)
    t = tok(tokens, j)
    k = akey(t)
    if k.startswith('ب') and akey(tok(tokens, skip_p(tokens, j + 1))) in DUAL_SAID:      # «والحسين بن إدريس بهراة، قالا»
        return True
    if k == 'قال' and akey(tok(tokens, skip_p(tokens, j + 1))) in GLOSS_FRAMES - {'عن'}:      # «وسعيد بن عبد الرحمن قال: ثنا»
        return True
    if frame_of(t, cfg) == 'F' or k in DUAL_SAID or k in CONV_WORDS or t == 'ح' \
            or k in ('يقولان', 'يقولون'):
        return True
    if k in ('ان', 'انه', 'انها', 'انهما', 'انهم') and not is_prophet(tokens, j + 1) \
            or (k == 'ان' and is_prophet(tokens, j + 1)):
        return True                      # terminal co-narrators: "عن سالم، وعبيد الله ابني عبد الله، أن …"
    if is_conj_token(t) and depth < 8:
        w, j2 = read_name([t[1:]] + tokens[j + 1:], 0, cfg)
        return bool(w) and conj_valid(tokens, j + j2, cfg, depth + 1)
    if k == 'قال' and depth < 8:
        return attribution(tokens, j, cfg, [], need_match=False) is not None
    return False


def lam_name(t):
    """'لعبد' -> 'عبد'; 'للربيع' -> 'الربيع'."""
    if t.startswith('لل'):
        return 'ال' + t[2:]
    return t[1:]


def looks_verbal(t):
    """Dual/plural verb endings or a few narrative verbs ('اختلفا', 'ذكرتا', 'كانوا', 'يذكر')."""
    k = akey(t)
    return (len(k) >= 4 and (k.endswith('ا') or k.endswith('وا') or k.endswith('تا'))) or \
        k in ('يذكر', 'يذكره', 'ياثره', 'يرويه', 'يسنده')


def trim_terminal(name):
    """Cut a terminal name where matn words run on without punctuation
    ('عبد الله بن مسعود ابتاع جارية' -> 'عبد الله بن مسعود')."""
    w = name.split()
    if TERMINAL_GUARD and w and akey(w[0]) in ('غير', 'بعض') and len(w) > 1:
        return name                    # round 13b: «غير واحد», «بعض أصحاب النبي» are whole links
    out = w[:1]
    for p in range(1, len(w)):
        t, prev = w[p], w[p - 1]
        if akey(prev) in CONNECTORS or akey(t) in CONNECTORS or t.startswith('ال') \
                or (p == 2 and akey(w[0]) in ('ابو', 'ام') and not looks_verbal(t) and akey(t) not in NARRATIVE_VERBS):
            out.append(t)
            continue
        break
    while len(out) > 1 and akey(out[-1]) in CONNECTORS:
        out.pop()
    return ' '.join(out)


def read_level(tokens, i, cfg, ctx):
    names = []
    w, j = read_name(tokens, i, cfg)
    if not w:
        return [], j
    d, j2 = read_descriptor(tokens, j, cfg)
    if d is not None:
        w = w + d
        j = j2
    names.append(finish_name(w, ctx))
    while True:
        k = j
        if tok(tokens, k) in ('،', ','):
            k += 1
        t = tok(tokens, k)
        if akey(t) == 'وعن' and ctx in ('an', 'conj') and not is_prophet(tokens, k + 1):
            w2, j2 = read_name(tokens, k + 1, cfg)
            if w2:
                d, jd = read_descriptor(tokens, j2, cfg)
                if d is not None:
                    w2 = w2 + d
                    j2 = jd
                names.append(finish_name(w2, 'an'))
                j = j2
                continue
            break
        if not is_conj_token(t):
            break
        sub = [t[1:]] + tokens[k + 1:]
        w2, j2 = read_name(sub, 0, cfg)
        if not w2:
            break
        jj = k + j2
        if not conj_valid(tokens, jj, cfg):
            break
        d, jd = read_descriptor(tokens, jj, cfg)
        if d is not None:
            w2 = w2 + d
            jj = jd
        names.append(finish_name(w2, 'conj' if ctx == 'an' else ctx))
        j = jj
    return dual_nasab(names), j


def dual_nasab(names):
    """'عبد الله' + 'الحسن ابني محمد بن علي' -> both get 'بن محمد بن علي'."""
    if len(names) < 2:
        return names
    w = names[-1].split()
    for p, x in enumerate(w):
        if akey(x) in ('ابني', 'ابنا') and p + 1 < len(w):
            tail = ' '.join(w[p + 1:])
            out = [nm + ' بن ' + tail for nm in names[:-1]]
            out.append(' '.join(w[:p]) + ' بن ' + tail)
            return out
    return names


GENERIC_ATTR = {'الاخران', 'الاخرون', 'الباقون', 'الاخر', 'غيره', 'كلهم', 'الاخرين'}


def attr_match(attr, levels):
    """Does an attribution name ('زياد', 'ابن رافع', 'الشهيدي') refer to one of the
    narrators already read in a multi-name level?"""
    a = [x for x in akey(attr).split() if x not in ('بن', 'ابن', 'ابو', 'عبد', 'ابي')]
    if not a:
        return False
    if ' '.join(akey(attr).split()) in GENERIC_ATTR:
        return True
    for lv in levels:
        if len(lv) < 2:
            continue
        for nm in lv:
            toks = akey(nm).split()
            toks = toks + [t[2:] for t in toks if t.startswith('ال')]
            for x in a:
                x2 = x[2:] if x.startswith('ال') else x
                if x in toks or x2 in toks or (x.endswith('ي') and x[:-1] in toks):
                    return True
    return False


def attribution(tokens, j, cfg, levels, need_match=True, allow_empty=False):
    """At tokens[j] == قال/وقال: 'قال زياد: قال: ثنا …' / 'قال ابن رافع: ثنا …'.
    Returns the index of the frame after the attribution clause, else None."""
    if akey(tok(tokens, j)) not in ('قال', 'وقال'):
        return None
    j1 = skip_p(tokens, j + 1)
    names = []
    if is_word(tok(tokens, j1)) and not frame_of(tok(tokens, j1), cfg) and \
            akey(tok(tokens, j1)) != 'قال':
        if is_prophet(tokens, j1):
            return None
        names, j1 = read_level(tokens, j1, cfg, 'tell')
        if not names:
            return None
        if need_match and not all(attr_match(nm, levels) for nm in names):
            return None
    if not names and not allow_empty:
        return None
    j2 = skip_p(tokens, j1)
    if akey(tok(tokens, j2)) == 'قال':
        j2 = skip_p(tokens, j2 + 1)
    f = frame_of(tok(tokens, j2), cfg)
    if f in ('F', 'WF'):
        return j2
    return None


def names_match_loose(a, b):
    if name_match(a, b):
        return True
    x, y = akey(a).split(), akey(b).split()
    return bool(x and y) and x[-1] == y[-1] and ('ابن' in (x[0], y[0]))


def skip_variant(tokens, j, cfg, cur):
    """', وقال مؤمل، عن أيوب' — a wording variant that re-reaches the current
    narrator; returns the index after it, else None."""
    if akey(tok(tokens, j)) != 'وقال':
        return None
    j2 = attribution(tokens, j, cfg, cur, need_match=False)
    if j2 is None:
        return None
    target = cur[-1]
    for _ in range(6):
        if not frame_of(tok(tokens, j2), cfg):
            return None
        lv, j3 = read_level(tokens, j2 + 1, cfg, frame_ctx(tokens[j2]))
        if not lv:
            return None
        if any(names_match_loose(m, t) for m in lv for t in target):
            return j3
        j2 = skip_p(tokens, j3)
        if akey(tok(tokens, j2)) in ('قال',):
            j2 = skip_p(tokens, j2 + 1)
    return None


def frame_ctx(t):
    k = akey(t)
    if k[:1] in ('و', 'ف') and k[1:] in FRAMES_ALL | FRAMES_ABBR:
        k = k[1:]
    if k in ('عن', 'قراتعلي', 'قرئعلي', 'سمعهمن', 'حفظتهمن'):
        return 'an'
    if k in ('سمعت', 'سمعنا'):
        return 'acc'
    return 'tell'


def find_open(tokens, cfg):
    """(index, implicit) of the opening frame; implicit=True when the text opens
    directly with the shaykh's name and the frame word is elided."""
    j = 0
    steps = 0
    if akey(tok(tokens, 0)) == 'كتاب':          # "كتاب الطهارة وحدثني عن مالك …" on one line
        for q in range(1, min(8, len(tokens))):
            if frame_of(tokens[q], cfg) in ('F', 'WF'):
                j = q
                break
            if not is_word(tokens[q]) and tokens[q] != '¶':
                break
    while j < len(tokens) and steps < 6:
        t = tokens[j]
        k = akey(t)
        if t == 'ح' or frame_of(t, cfg):
            if not cfg.bare_an_root and k in ('عن', 'وعن') and steps == 0:
                return None, False
            return j, False
        if k == 'قال' and akey(tok(tokens, j + 1)) == 'ابو' and \
                'ابو ' + akey(tok(tokens, j + 2)) in AUTHOR_KUNYA:
            j2 = skip_p(tokens, j + 3)
            if frame_of(tok(tokens, j2), cfg) and akey(tok(tokens, j2)) not in ('عن', 'وعن'):
                return j2, False
            return None, False
        if k in OPEN_PREFIX or t in OPEN_PREFIX:
            j += 1
            steps += 1
            continue
        break
    # elided opening frame: "<name>، نا ..." / "أن <name>، حدثنا ..."
    j0 = 1 if akey(tok(tokens, 0)) in ('ان', 'لان') else 0
    t0 = tok(tokens, j0)
    if is_word(t0) and not is_conj_token(t0) and akey(t0) not in STOPWORDS:
        lv, j = read_level(tokens, j0, cfg, 'tell')
        if lv and len(lv[0].split()) >= 1:
            j2 = skip_p(tokens, j)
            t2 = tok(tokens, j2)
            if (frame_of(t2, cfg) == 'F' and (akey(t2) != 'عن' or cfg.bare_an_root)) \
                    or akey(t2) in DUAL_SAID:
                return j0, True
    return None, False


KIN_BLOCK_NAMED = False      # round 12 ruling as installed: a named kinsman is appended
# Round 13b proposal: guards against non-name chain terminals.  OFF by default, so output is
# byte-identical to round 13 until Pax has verified the 78 listed units and the golden sets.
TERMINAL_GUARD = True
AN_SUBJECT_ATHAR = True      # round 13: also report ordinary rule-(a) subjects (kind athar_source)
REATTR = {'حدثه', 'فحدثه', 'اخبره', 'فاخبره', 'حدثهم', 'فحدثهم', 'اخبرهم', 'فاخبرهم', 'حدثها',
          'فحدثها', 'اخبرها', 'فاخبرها'}


def rule_a_tests(tokens, w, j5, cfg, limit=60):
    """The round-12 shape tests on an أنّ subject (raw words w; j5 = first token after it).
    Each test is independent of the others:
    - kin / kin_named: the subject is a kin term, bare or with a name in apposition;
    - kin_block: the kin subject blocks rule (a) (bare kin, kin + verb, or any kin when
      KIN_BLOCK_NAMED);
    - vocative: the subject addresses the Prophet directly (أن عويمرا قال: يا رسول الله …);
    - reattr: the clause re-attributes the report to someone who told the subject
      (أن عمر خرج … فحدثه عبد الرحمن بن عوف عن النبي ﷺ)."""
    k0 = akey(w[0])
    ubayy = k0 == 'ابي' and len(w) > 1 and w[1] in ('بن', 'ابن')
    kin = (k0 in KIN_WORDS or (TERMINAL_GUARD and k0 in REL_WORDS)) and not ubayy
    kin_named = kin and len(w) > 1 and akey(w[1]) not in NARRATIVE_VERBS
    if TERMINAL_GUARD and kin_named and (k0 in REL_WORDS or akey(w[1]) in REL_WORDS or akey(w[1]) in EXTRA_VERBS
                                         or akey(w[1]) in ('له', 'لها', 'لهم', 'لي')):
        kin_named = False              # "أن أباها زوجها", "أن عمة له", "أن أباه شهد"
    kin_block = kin and (KIN_BLOCK_NAMED or not kin_named)
    vocative = False
    k5 = akey(tok(tokens, j5))
    if k5 in ('قال', 'قالت', 'فقال', 'فقالت'):
        j6 = skip_p(tokens, j5 + 1)
        if akey(tok(tokens, j6)) == 'يا' and is_prophet(tokens, j6 + 1):
            vocative = True
    reattr = False
    breaks = getattr(tokens, 'breaks', frozenset())
    for q in range(j5, min(len(tokens), j5 + limit)):
        t = tokens[q]
        if (q > j5 and q in breaks) or t in ('«', 'ح') or is_prophet(tokens, q):
            break
        if akey(t) in REATTR:
            w2, _ = read_name(tokens, q + 1, cfg)
            if w2 and is_named(w2):
                reattr = True
                break
    return {'kin': kin, 'kin_named': kin_named, 'kin_block': kin_block,
            'vocative': vocative, 'reattr': reattr}


# decision 136 (ruling 151): the man of «أن X …» is a narrator when he speaks, reports or is asked; in a report that does not
# name the Prophet also when the clause states his habit or ruling. Any other verb makes him a man of the story.
SAID_PRED = {'قال', 'قالت', 'قالا', 'قالتا', 'قالوا', 'يقول', 'تقول', 'يقولان', 'يقولون', 'فقال', 'فقالت', 'سئل', 'سئلت', 'استفتي', 'استفتيت',
             'اخبر', 'اخبرت', 'حدث', 'حدثت', 'ذكر', 'ذكرت', 'انبا', 'يحدث', 'تحدث', 'يخبر', 'تخبر', 'زعم', 'زعمت', 'يزعم', 'يذكر',
             'تذكر', 'يرفع', 'يرفعه', 'رفعه', 'يروي', 'يفتي', 'تفتي', 'اخبرتني', 'حدثتني', 'اخبرني', 'حدثني'}
ASIDE = {'وكان', 'وكانت', 'وهو', 'وهي', 'وهم'}          # «أم قيس، وكانت من المهاجرات، قالت»
WITNESS = {'سمعت', 'رايت', 'شهدت', 'اخبرنا', 'اخبرني', 'حدثنا', 'حدثني'}
THEN_SAID = {'قال', 'قالت', 'فقال', 'فقالت'}
KANA = {'كان', 'كانت', 'كانا', 'كانتا', 'كانوا'}
HIS_WIFE = {'زوج', 'زوجي', 'زوجا', 'ازواج'}
RULED = {'قضي', 'قضت', 'كتب', 'كتبت', 'امر', 'امرت', 'نهي', 'نهت', 'افتي', 'افتت', 'خطب', 'اراهم', 'اراها', 'اوصي', 'وصي', 'اجاز', 'رخص',
         'احل', 'حرم', 'كره', 'كرهت', 'حكم', 'فرض', 'سن', 'ورث', 'جعل', 'جلد', 'رجم', 'قطع', 'قسم', 'راي', 'رات', 'رايا', 'اختلفا',
         'اختلفوا'}
STATIVE = {'تحت', 'يهوديا', 'يهودية', 'يتيما', 'يتيمة', 'يومئذ', 'تاجرا'}
HONOR_WORDS = {'رضي', 'رضوان', 'الله', 'تعالي', 'عنه', 'عنها', 'عنهما', 'عنهم', 'ﷺ', 'رحمه', 'عليه', 'السلام'}
HIS_KIN_RE = re.compile('(?:زوج|ازواج|امراة|نساء|مولي|مولاة|صاحب|اصحاب|خادم|بنت|ابنة|عم|عمة) (?:النبي|رسول الله|نبي الله)(?: *ﷺ)?')
PROPHET_REF_RE = re.compile('رسول الله|النبي|نبي الله|ﷺ')
REMARK_LINE_RE = re.compile('^(?:وحدثني (?:عن )?(?:مالك|يحيي)|(?:و?قال|و?سئل|و?قيل) (?:ل?مالك|يحيي|ابو محمد|ابو حاتم|ابو بكر))(?![' + AR + '])')


REMARK_RE = re.compile('(?<![' + AR + '])(?:و?قال (?:مالك|يحيي) *[،:]|و?سئل مالك)')     # in the Muwatta also inside the line


def names_prophet(body):
    """Does the report itself name the Prophet?  «زوج النبي ﷺ» and the like, and the collector's remarks after it, do not count."""
    part = []
    for p, ln in enumerate(body.split('\n')):
        a = akey(strip_h(ln)).strip()
        if p and REMARK_LINE_RE.match(a):
            break
        m = REMARK_RE.search(a, 60)
        part.append(a[:m.start()] if m else a)
        if m:
            break
    return PROPHET_REF_RE.search(HIS_KIN_RE.sub(' ', ' '.join(part))) is not None


GLOSS_VERBS = {'يسكن', 'يسمي', 'ينزل', 'يقال', 'يكني'}
ISMS_YT = {'يزيد', 'يحيي', 'يعقوب', 'يونس', 'يوسف', 'يسار', 'تميم'}
GLOSS_FRAMES = {'عن', 'حدثنا', 'حدثني', 'اخبرنا', 'اخبرني', 'انبانا', 'ثنا', 'نا'}


def past_gloss(tokens, j, cfg):
    """The next transmission word after «وهو أبو بشر، عن», «وكان من أعلم الأنصار، حدثني», «يعني عن»; j itself when the words
    after the man are something he did («كان ينهى عن», «وهو يسأل عن»)."""
    k = akey(tok(tokens, j))
    if k not in ('وهو', 'هو', 'وهي', 'هي', 'يعني', 'وكان', 'وكانت'):
        return j
    k1 = akey(tok(tokens, j + 1))
    if (k1[:1] in ('ي', 'ت') and k1 not in GLOSS_VERBS | ISMS_YT) or k1 in ('اذا', 'لا', 'ربما', 'سئل', 'سال', 'نهي', 'علي', 'في'):
        return j
    for q in range(j + 1, min(len(tokens), j + 13)):
        if frame_of(tokens[q], cfg) or akey(tokens[q]) in CONV_WORDS:
            return q if akey(tokens[q]).lstrip('و') in GLOSS_FRAMES or akey(tokens[q]) in CONV_WORDS else j
        if akey(tokens[q]) in ('قال', 'قالت') and akey(tok(tokens, skip_p(tokens, q + 1))) in GLOSS_FRAMES - {'عن'}:
            return q
        if not (is_word(tokens[q]) or tokens[q] in ('،', ',')) or akey(tokens[q]) in ('ان', 'انه', 'انها', 'قال', 'قالت') \
                or is_prophet(tokens, q):
            break
    return j


TOLD_US = {'حدثنا', 'حدثني', 'اخبرنا', 'اخبرني', 'انبانا', 'ثنا', 'نا'}
STORY = {'ان', 'انه', 'انها', 'سالت', 'سالته', 'سال', 'سئل', 'قلت', 'رايت', 'كان', 'كنا', 'كنت', 'اتيت', 'لقيت', 'دخلت', 'جاء', 'ح', 'سمع', 'سمعت',
         'مثل', 'مثله', 'بمثله', 'نحو', 'نحوه', 'بنحوه', 'هكذا'}


def past_remark(tokens, j, cfg):
    """The «حدثنا» after a remark of place, office, time or kin, or after a second man («ببيت المقدس، قال: حدثنا», «إمام مسجد
    الجامع بأنطاكية، قال: حدثنا», «وعبد الواحد بن غياث، قال: حدثنا»); j itself when the words are a story."""
    remark = akey(tok(tokens, j)) in ('وكان', 'وكانت')
    for q in range(j, min(len(tokens), j + 14)):
        k = akey(tokens[q])
        if k in ('قال', 'قالا', 'قالوا', 'فقال', 'قا', 'قالك'):
            q2 = skip_p(tokens, q + 1)
            return q2 if akey(tok(tokens, q2)) in TOLD_US and not is_prophet(tokens, q2 + 1) else j
        if k in TOLD_US:
            return q if not is_prophet(tokens, q + 1) else j
        if not (is_word(tokens[q]) or tokens[q] in ('،', ',')) or frame_of(tokens[q], cfg) or k in STORY or is_prophet(tokens, q) \
                or (k[:1] in ('ي', 'ت') and k not in ISMS_YT | GLOSS_VERBS and not remark):
            break
    return j


def said_by(tokens, j, cfg, cur, routes):
    """«شعبة، قال واقد: أخبرني عن أبيه», «قال القعنبي عن مالك», «وقال عيسى: عن عمرو» after a man of the chain.
    Returns (the new man or None, where to go on), or None when it is no such clause."""
    w, j2 = read_name(tokens, skip_p(tokens, j + 1), cfg)
    if not w or not is_named(w) or trim_terminal(' '.join(w)) != ' '.join(w):
        return None
    nm = finish_name(w, 'tell')
    if ' '.join(akey(nm).split()[:2]) in AUTHOR_KUNYA:       # «قال: أبو محمد هو أبو سعد الصاغاني»: the author's remark
        return None
    if len(nm) < 2 or akey(w[0]) in {'بلغني', 'بلغنا', 'سالته', 'سالتها', 'سالناه', 'حفظناه', 'حفظته', 'سمعته', 'سمعناه'}:
        return None                        # «قال: بلغني عن», «قال: سألته عن المرأة»: a verb, no man
    q = skip_p(tokens, j2)
    while tok(tokens, q) == ':':
        q = skip_p(tokens, q + 1)
    if akey(tok(tokens, q)) in ('يعني', 'اراه'):
        q = next((x for x in range(q + 1, min(len(tokens), q + 8)) if frame_of(tokens[x], cfg)), q)
    if akey(tok(tokens, q)) not in GLOSS_FRAMES:
        return None
    known = any(name_match(nm, a) or (len(akey(nm).split()) == 1 and akey(nm) in akey(a).split())
                for r_ in [cur] + [x[0] for x in routes] for lv in r_ for a in lv)
    w3, j3 = read_name(tokens, skip_p(tokens, q + 1), cfg)
    if w3 and any(name_match(finish_name(w3, 'an'), a) for a in cur[-1]):      # «وقال عيسى: عن عمرو بن الحارث»: the same man again
        return None, j3
    if known:
        return (None, q) if akey(tok(tokens, q)) == 'عن' and akey(tok(tokens, j)) == 'قال' else None
    if akey(tok(tokens, j)) != 'قال' or not cur or is_prophet(tokens, skip_p(tokens, j + 1)):
        return None
    return nm, q


def past_aside(tokens, j, cfg):
    """Where «أخبره» stands after an aside («وكان من أصحاب رسول الله ﷺ», «الذي يقال له سيف الله»); j itself when it does not come."""
    for jq in range(j + 1, min(len(tokens), j + 12)):
        if akey(tokens[jq]) in NONFRAME_TELL:
            return jq
        if tokens[jq] in ('«', ':') or frame_of(tokens[jq], cfg):
            break
    return j


def asks_prophet(tokens, j):
    """«أنها سمعت امرأة تسأل النبي ﷺ»: she is heard, but as part of the story"""
    return akey(tok(tokens, j)) in ('يسال', 'تسال', 'سال', 'سالت') and is_prophet(tokens, j + 1)


def is_source(tokens, j, cfg, prophetic, w):
    """w are the words read as X, tokens[j:] what the clause «أن X …» says of him: is he its source (see above)?"""
    while akey(tok(tokens, j)) in HONOR_WORDS or (j < len(tokens) and not is_word(tokens[j])):
        j += 1
    nm = finish_name(w, 'acc').split()
    ran_on = nm[len(trim_terminal(' '.join(nm)).split()):]      # «أن معاوية خطب بالمدينة»: the verb was read into the name
    said = [akey(x) for x in ran_on + tokens[j:j + 32] if is_word(x)] + ['', '']      # without quotation marks
    while said[0] in HONOR_WORDS:
        said = said[1:]
    if said[0] in HIS_WIFE and said[1] in ('النبي', 'رسول'):      # «أن حفصة، زوج النبي ﷺ قالت»
        said = said[2:]
        while said[0] in HONOR_WORDS:
            said = said[1:]
    k, k1 = said[:2]
    if k == 'او':                          # «أن أبا أيوب، أو زيد بن ثابت، فذكر الحديث»
        w2, j2 = read_name(tokens, skip_p(tokens, j + 1), cfg)
        return bool(w2) and is_source(tokens, j2, cfg, prophetic, w2)
    if k in ('فذكر', 'فذكرت') and k1 in ('الحديث', 'نحوه', 'مثله', 'بمثله', 'هذا'):
        return True
    if k in ASIDE | {'اخت', 'اخو', 'اخي', 'اخا'}:      # «أم قيس، أخت عكاشة وكانت من المهاجرات اللاتي بايعن النبي ﷺ، أخبرتني»
        told = next((p for p, x in enumerate(said) if x in ('اخبرتني', 'حدثتني', 'اخبرني', 'حدثني') or x in NONFRAME_TELL), None)
        if told is not None and not any(x in KANA | THEN_SAID for x in said[1:told]):
            return True
        if k not in ASIDE and any(x in ASIDE for x in said[1:6]):
            said = said[next(p for p, x in enumerate(said) if x in ASIDE):]
        p = next((p for p, x in enumerate(said[:14]) if p and x in SAID_PRED | NONFRAME_TELL and x not in THEN_SAID - {'قال', 'قالت'}), None)
        return p is not None and said[p + 1] not in ('لرسول', 'للنبي', 'لنبي') and not any(x in KANA | ASIDE for x in said[1:p])
    if k in ('استفتي', 'استفتيت'):         # «استُفتي في كذا», not «استفتى رسول الله»
        return k1 in ('عن', 'في', 'وهو', 'وهي')
    if k in ('حين', 'لما'):                # «أن أبا موسى حين حضره الموت قال: …»
        q = next((q for q in range(j, min(j + 12, len(tokens))) if akey(tokens[q]) in ('قال', 'قالت')), None)
        if q is not None and not is_word(tok(tokens, q + 1)):
            return True
    if k == 'خطب' and k1 not in ('امراة', 'بنت', 'ابنة', 'الي', 'علي', 'ام') and any(x in THEN_SAID for x in said[1:14]):
        return True                    # «أن عمر خطب الناس فقال»
    if k in SAID_PRED:
        return k1 not in ('لرسول', 'للنبي', 'لنبي')
    if k in HEARD and not ran_on:
        if is_prophet(tokens, j + 1):
            return True
        w, j2 = read_name(tokens, j + 1, cfg)
        return bool(w) and is_named(w) and akey(tok(tokens, skip_p(tokens, j2))) in SAID_PRED
    words = [(q, akey(x)) for q, x in enumerate(tokens[j:j + 90], j) if is_word(x)]
    spoke = [p for p, (q, x) in enumerate(words) if x in THEN_SAID]
    for p in spoke if k != 'كتب' else ():
        nxt = tok(tokens, words[p][0] + 1)
        if (akey(nxt) == akey(nm[0]) if nm else False) or (p == spoke[0] and (
                not is_word(nxt) or akey(nxt) in ('اني', 'سمعت', 'رايت', 'هكذا'))
                and not any(x in ('عليه', 'اليه', 'له') for q, x in words[:p])):
            if any(x in WITNESS and is_prophet(tokens, q + 1) for q, x in words[p + 1:p + 25]):
                return True            # «أن عثمان دعا بوضوء … ثم قال: رأيت رسول الله ﷺ»: the story ends in his own report
    if k in KANA:
        if k1 in SAID_PRED:
            return True
        if k1 == 'اذا' and any(x in SAID_PRED for x in said[2:14]):
            return True
        return not prophetic and (k1 in ('لا', 'اذا', 'ربما') or (k1[:1] in ('ي', 'ت') and len(k1) > 2 and k1 not in STATIVE))
    if k == 'جعل' and k1[:1] in ('ي', 'ت'):      # «جعل يسأل عن أشياء»: he began to
        return False
    return not prophetic and k in RULED


def rule_a_blocked(tokens, w, j5, cfg, limit=60):
    """Round 12 blocks on rule (a): kin subject, vocative to the Prophet, onward
    re-attribution (see rule_a_tests)."""
    r = rule_a_tests(tokens, w, j5, cfg, limit)
    return r['kin_block'] or r['vocative'] or r['reattr']


def an_kind(r):
    """Round 13: role of an أنّ subject for the an_subject side field."""
    if r['reattr']:
        return 'reattributed'
    if r['vocative'] or r.get('hero'):
        return 'participant'
    if r['kin']:
        return 'kin_named' if r['kin_named'] else 'kin_anon'
    return 'athar_source'


# round 13b (TERMINAL_GUARD): anonymous or non-person heads of an أنّ subject
ANON_EXT = {akey(x) for x in (
    'مكاتب', 'مخنث', 'نصراني', 'نصرانية', 'مسكين', 'مسكينة', 'سائبة', 'سارق', 'سارقة', 'سائل',
    'عامل', 'ناقة', 'بعير', 'فأرة', 'رقيق', 'وليدة', 'امرأتين', 'نسوة', 'أخوين', 'الملأ', 'ملك',
    'صاحب', 'زوج', 'أخت', 'أزواج', 'تلبية', 'الشمس', 'القمر', 'الفتيا', 'شاة', 'ذئب', 'دابة', 'كلب', 'فرس', 'الطاعون', 'مددي', 'رومي',
    'أعرابية', 'المسلمين', 'الأنصار', 'المهاجرين', 'قريش', 'العرب', 'اليهود', 'النصارى')}
# relational subjects treated like kin terms in rule (a)
REL_WORDS = {akey(x) for x in (
    'زوجها', 'زوجه', 'زوجته', 'امرأته', 'عمة', 'عمومة', 'أباها', 'أبوها', 'أبيها', 'أمها', 'عمها',
    'خالها', 'أخوها', 'أخاها', 'جدها', 'أباهم')}
NAME_FRAGMENTS = {akey(x) for x in ('ابن', 'بن', 'عبد', 'أبو', 'أبي', 'أم', 'ها', 'ه', 'هم', 'ع')}
EXTRA_VERBS = {akey(x) for x in ('شهد', 'تشهد', 'طيبت', 'قرأته', 'وصف')}
PLACE_EXTRA = {akey(x) for x in ('الحيرة',)}


def nonperson_head(words):
    """TERMINAL_GUARD: the first word is an anonymous / non-person head (tanwin alif tolerated)."""
    if not (TERMINAL_GUARD and words):
        return False
    k0 = akey(words[0])
    kb = k0[:-1] if k0.endswith('ا') and len(k0) > 3 else k0
    return k0 in ANON_EXT or kb in ANON_EXT or kb in ANON or k0 in PLACE_EXTRA


def is_named(words):
    """A named person (or kin term) rather than an anonymous / collective subject."""
    if not words:
        return False
    k0 = akey(words[0])
    if k0 in ANON or k0 in PLACE_NOUNS or (k0 == 'عبد' and len(words) == 1) \
            or k0.startswith('اهل') or k0 in ('مولي', 'مولاة', 'صلاة', 'كتاب', 'حديث', 'الحديث', 'احد', 'احسن',
                                            'احدا', 'احدهم', 'بعض', 'بعضهم') \
            or (k0.startswith('بال') and len(k0) > 4) or k0 in ('بهذا', 'بذلك', 'بصلاة', 'بحديث', 'بنحو'):
        return False
    if nonperson_head(words):
        return False
    return not is_prophet(words, 0)


def encounter(tokens, j, cfg):
    """Rule (b): 'دخلنا على X' / 'أتانا X' / 'لقيت X' at tokens[j] -> (name, end)."""
    k = akey(tok(tokens, j))
    if k in ENC_ALA and akey(tok(tokens, j + 1)) == 'علي':
        s0 = j + 2
    elif k in ENC_DIRECT:
        s0 = j + 2 if akey(tok(tokens, j + 1)) == 'علي' and tok(tokens, j + 2) in ('ابن', 'أبا', 'أبي', 'ابا') \
            else j + 1
    else:
        return None
    if is_prophet(tokens, s0):
        return None
    w, je = read_name(tokens, s0, cfg)
    if not w or not is_named(w):
        return None
    if TERMINAL_GUARD and akey(w[0]) in KIN_WORDS and (len(w) == 1 or w[1].startswith('و')):
        return None                    # round 13b: «لقيت عمي ومعه راية» -> participant
    return trim_terminal(finish_name(w, 'acc')), je


PROPHET_KUNYA = {'ابو القاسم', 'خليلي ابو القاسم', 'خليلي', 'حبيبي', 'الصادق المصدوق'}
SCAN_BAD_PREV = {'ما', 'حين', 'لولا', 'اما', 'بني', 'تعال', 'لا', 'لم', 'لن', 'اذا', 'كما', 'مما',
                 'حتي', 'لما', 'كيف', 'هل', 'متي', 'ان', 'فلما', 'وما', 'فما', 'الا', 'لو', 'ولو'}
HEARD_THINGS = {'الاقامة', 'الموذن', 'المؤذن', 'النداء', 'الاذان', 'صوت', 'بخسف', 'ابنا', 'ذلك', 'هذا'}
SCAN_NOT_NAMES = {'رجل', 'رجلا', 'منك', 'منه', 'منها', 'منهم', 'فيمن', 'النداء', 'الاذان', 'الاقامة', 'اعجب', 'قريب',
                  'هل', 'من', 'ما', 'انت', 'انا', 'هو', 'هي', 'نحن', 'انتم', 'صوت', 'كلام', 'قول', 'بكذا',
                  'به', 'بها', 'بمثله', 'بنحوه', 'بشيء', 'فلان', 'فلانا', 'خليلي', 'حبيبي', 'صاحبكم'}


def speech_continuation(tokens, j, cfg, limit=100, seen=()):
    """Round 11: a حدثني/أخبرنا/سمعت link inside the terminal narrator's speech extends
    the chain.  Scan forward from j (same line only) for the first plain audition frame
    followed by a named narrator; give up at any mention of the Prophet, at «, or at a
    line break."""
    end = min(len(tokens), j + limit)
    breaks = getattr(tokens, 'breaks', frozenset())
    for q in range(j, end):
        t = tokens[q]
        if (q > j and q in breaks) or t in ('«', 'ح') or is_prophet(tokens, q) \
                or frame_of(t, cfg) == 'WF':
            return None
        if akey(t) == 'قال' and akey(tok(tokens, q + 1)) == 'ابو' and \
                'ابو ' + akey(tok(tokens, q + 2)) in AUTHOR_KUNYA:
            return None
        if akey(t) in SPEECH_FRAMES:
            pk = akey(tok(tokens, q - 1))
            if pk in SCAN_BAD_PREV and not (pk == 'ما' and akey(tok(tokens, q - 2)) == 'هذا'):
                continue                          # negated / conditional / temporal audition
            if is_prophet(tokens, q + 1):
                return None
            w, je = read_name(tokens, q + 1, cfg)
            if not w or akey(w[0]) in SCAN_NOT_NAMES or not is_named(w):
                continue
            if (tok(tokens, je) == 'ﷺ' and akey(finish_name(w, 'acc')) in PROPHET_KUNYA) \
                    or is_prophet(tokens, je):
                return None                       # "سمعت خليلي أبا القاسم ﷺ"
            nm = finish_name(w, 'acc')
            if any(names_match_loose(nm, x) or (len(nm.split()) == 1 and nm == x.split()[0])
                   for x in seen) or nm in cfg.root_names:
                return None                       # back to a narrator already in the chain
            return q
    return None


def dialogue_open(tokens, cfg):
    """Rule (c): a unit that opens with a route stated by a narrator —
    'قال A: (و|ف)حدثني B …' or 'قال A: فحدثت به B فقال: حدثني C عن D' — is the chain
    [A, (B,) …], not a back-reference.  Returns (prefix_names, start_index) or None."""
    if akey(tok(tokens, 0)) not in ('قال', 'قالت'):
        return None
    j = skip_p(tokens, 1)
    if not is_word(tok(tokens, j)) or frame_of(tok(tokens, j), cfg) or is_prophet(tokens, j):
        return None
    if akey(tok(tokens, j)) == 'ابو' and 'ابو ' + akey(tok(tokens, j + 1)) in AUTHOR_KUNYA:
        return None                     # the collector himself (قال أبو بكر/أبو محمد/أبو حاتم)
    w, j1 = read_name(tokens, j, cfg)
    if not w or not is_named(w):
        return None
    prefix = [finish_name(w, 'tell')]
    j2 = skip_p(tokens, j1)
    if akey(tok(tokens, j2)) in ('فحدثت', 'حدثت', 'وحدثت', 'فحدثته'):
        j3 = j2 + 1
        while akey(tok(tokens, j3)) in ('به', 'بهذا', 'بذلك', 'الحديث'):
            j3 += 1
        w2, j4 = read_name(tokens, j3, cfg)
        if not w2:
            return None
        prefix.append(finish_name(w2, 'acc'))
        j2 = skip_p(tokens, j4)
        if akey(tok(tokens, j2)) in ('فقال', 'قال'):
            j2 = skip_p(tokens, j2 + 1)
        if not frame_of(tok(tokens, j2), cfg):
            return prefix, None
        return prefix, j2
    f = frame_of(tok(tokens, j2), cfg)
    if f is None or (akey(tok(tokens, j2)) in ('عن', 'وعن') and not cfg.bare_an_root):
        return None
    return prefix, j2


def parse_isnad(tokens, cfg, start=None, implicit=False, info=None):
    """Return (chains, notes).  If info (a dict) is given, info['an_subject'] receives the
    round-13 side field for the أنّ subject at the end of the final route (or None)."""
    notes = []
    prophetic = True
    if info is not None:
        info['an_subject'] = None
        prophetic = info.get('prophetic', True)
    if start is None:
        start, implicit = find_open(tokens, cfg)
        if start is None:
            dl = dialogue_open(tokens, cfg)
            if dl is None:
                return [], notes
            prefix, st = dl
            notes.append('unit opens with a route stated by a narrator (قال A: …); chain starts at A')
            if st is None:
                return [prefix], notes
            rest, n2 = parse_isnad(tokens, cfg, start=st, info=info)
            notes.extend(n2)
            return ([prefix + c for c in rest] if rest else [prefix]), notes
        if implicit:
            notes.append('opening transmission word absent in text; chain read from the first name')
    i = start
    routes = []
    cur = []
    conv = None
    cont = False          # next و+frame continues the route instead of opening a new one
    n = len(tokens)
    first = True
    prev_key = ''
    used_attr = False
    again = False
    last_end = i
    scans = 0
    tell_frame = False
    used_scan = False
    used_rule_a = False
    speech_stop = False
    an_ev = None          # (route index, depth, words, tests, appended)
    resume = False        # decision 136: tokens[i:] follows a man already in the chain
    while True:
        while i < n:
            t = tokens[i]
            if resume:
                ctx = 'tell'
            elif first and implicit:
                ctx = 'tell'
            else:
                if t == 'ح':
                    if cur:
                        routes.append((cur, conv))
                    cur, conv = [], None
                    i = skip_p(tokens, i + 1)
                    cont = False
                    continue
                f = frame_of(t, cfg)
                if f is None and tell_frame and akey(t) in NONFRAME_TELL:
                    f = 'F'                     # "X، حدثه Y" (rule b)
                tell_frame = False
                if f is None:
                    break
                if f == 'FF' and cur and prev_key != 'قراتعلي':
                    break
                if (f == 'WF' and cur and akey(t) != 'وعن' and (not cont or new_teacher(tokens, i, cfg))
                        or f == 'F' and len(cur) > 1 and (akey(t) in ('ناه', 'ثناه', 'حدثناه', 'اخبرناه')
                                                            or akey(t) in ('حدثنا', 'ثنا', 'نا', 'اخبرنا') and new_teacher(tokens, i, cfg, sure=True))):
                    routes.append((cur, conv))
                    cur, conv = [], None
                ctx = frame_ctx(t)
                prev_key = akey(t)
                i += 1
            if not resume:
                first = False
                cont = False
                level, i = read_level(tokens, skip_p(tokens, i) if tok(tokens, i) == ':' else i, cfg, ctx)      # «حدثنا: يعقوب»
                if level and cur and prev_key in ('سمعت', 'سمعنا') and akey(level[0]).split()[:2] == ['رجل', 'يقرا']:
                    break                                   # «سمعت رجلا يقرأ آية»: heard in the story
                if len(level) > 1:                          # «والحسين بن عيسى البسطامي وجماعة»: nobody by name
                    level = [x for x in level if akey(x).split()[0] != 'جماعة'] or level
                if not level:
                    j = i
                    lac = False
                    while j < n and (tokens[j] in SKIP_PUNCT or tokens[j] in ('.', '-')
                                     or akey(tokens[j]) in DUAL_SAID):
                        if tokens[j] == '.':
                            lac = True
                        j += 1
                    if lac:
                        notes.append('lacuna in the opening of the isnad; chain starts at the first recoverable name')
                        i = j
                        continue
                    # frame followed by "أن Y حدثه/أخبرهم": Y is the transmitter
                    if akey(tok(tokens, j)) == 'ان' and not is_prophet(tokens, j + 1):
                        w, j4 = read_name(tokens, j + 1, cfg)
                        j5 = skip_p(tokens, j4)
                        if w and akey(tok(tokens, j5)) in NONFRAME_TELL:
                            level = [finish_name(w, 'acc')]
                            i = j4
                    if not level:
                        ja = attribution(tokens, skip_p(tokens, j), cfg, cur, need_match=False,
                                         allow_empty=True)
                        if ja is not None:
                            i = ja
                            cont = True
                            continue
                        i = j
                        continue
                if any(is_prophet(nm.split(), 0) for nm in level) or (
                        tok(tokens, i) == 'ﷺ' and any(akey(nm) in PROPHET_KUNYA for nm in level)):
                    break
                if again and cur and len(level) == 1 and any(same_name(level[0], x) or any(      # «قال وكيع: عن الزرقي»
                        akey(level[0]) in akey(y).split()[2:] and akey(y).split()[:3] == akey(x).split()[:3]
                        for r_ in routes for l_ in r_[0] for y in l_) for x in cur[-1]):
                    if len(cur[-1]) == 1 and len(level[0]) > len(cur[-1][0]):       # «قال بشر: ثنا عمرو، وقال الآخران: عن عمرو بن دينار»
                        cur[-1] = level
                else:
                    cur.append(level)
                again = False
                last_end = i
                speech_stop = False
                if level[0] in cfg.root_names:
                    cont = True
            resume = False
            # ---------------- what follows the name
            j = skip_p(tokens, i)
            t = tok(tokens, j)
            k = akey(t)
            if k in ('واسمه', 'اسمه'):                 # "… واسمه سليم بن جبير عن …" aside
                for j2 in range(j + 1, min(j + 10, n)):
                    if frame_of(tokens[j2], cfg) == 'F':
                        break
                else:
                    break
                if frame_of(tok(tokens, j2), cfg) == 'F':
                    i = j2
                    continue
                break
            jg = past_gloss(tokens, j, cfg)
            if jg != j:
                j = jg
                t = tok(tokens, j)
                k = akey(t)
            ja1 = skip_p(tokens, j + 1)
            ka1 = akey(tok(tokens, ja1)) if k in ANNA_PRON else ''
            if ka1 in ('قال', 'قالت', 'قالا', 'قالوا'):      # "أنه قال: سمعت X"
                j2 = skip_p(tokens, ja1 + 1)
                if frame_of(tok(tokens, j2), cfg) == 'F' and akey(tok(tokens, j2)) != 'عن':
                    i = j2
                    cont = True
                    continue
            if ka1 == 'كان' and akey(tok(tokens, ja1 + 1)) in REPORTS:       # "أنه كان يحدث عن X"
                ja1 += 1
                ka1 = akey(tok(tokens, ja1))
            if ka1 in NONFRAME_TELL or ka1 in REPORTS:
                j2 = skip_p(tokens, ja1 + 1)
                if akey(tok(tokens, j2)) in ('قال', 'قالت') and frame_of(tok(tokens, skip_p(tokens, j2 + 1)), cfg):
                    j2 = skip_p(tokens, j2 + 1)
                if frame_of(tok(tokens, j2), cfg):
                    i = j2
                    cont = True
                    continue
                if akey(tok(tokens, j2)) == 'ان' or akey(tok(tokens, j2)) in ANNA_PRON:
                    i = j2
                    resume = True
                    continue
            if k in ('انه', 'انها') and akey(tok(tokens, j + 1)) in ('قال', 'قالت') and \
                    akey(tok(tokens, skip_p(tokens, j + 2))) in {'سالت', 'سالنا', 'قلت', 'قلنا'} | ENC_ALA | ENC_DIRECT:
                j = j + 1
                t, k = tokens[j], akey(tokens[j])
            if k in NONFRAME_TELL:                      # "X، حدثهم، عن" / "X أخبره قال: أخبرنا"
                j2 = skip_p(tokens, j + 1)
                if akey(tok(tokens, j2)) in ('قال', 'قالت'):
                    j2 = skip_p(tokens, j2 + 1)
                if frame_of(tok(tokens, j2), cfg):
                    i = j2
                    cont = True
                    continue
                if k in ('حدثه', 'اخبره') and is_word(tok(tokens, j + 1)) and \
                        not frame_of(tok(tokens, j + 1), cfg) and akey(tok(tokens, j + 1)) not in STOPWORDS \
                        and not is_prophet(tokens, j + 1):
                    i = j
                    tell_frame = True
                    cont = True
                    continue
                if akey(tok(tokens, j2)) in ANNA_PRON | {'ان', 'سمع'}:    # "X، حدثه أنه سمع Y"
                    i = j2
                    resume = True
                    continue
            if t == 'ح' or frame_of(t, cfg):
                i = j
                continue
            if k in DUAL_SAID:
                speech_stop = True
                j2 = skip_p(tokens, j + 1)
                if frame_of(tok(tokens, j2), cfg):
                    i = j2
                    cont = True
                    continue
                break
            if k in ('انهما', 'انهم') and akey(tok(tokens, j + 1)) in DUAL_TELL:
                j2 = skip_p(tokens, j + 2)
                if frame_of(tok(tokens, j2), cfg) == 'F':
                    i = j2
                    cont = True
                    continue
                break
            if k in CONV_WORDS:
                conv = len(cur)
                j2 = skip_p(tokens, j + 1)
                if akey(tok(tokens, j2)) in DUAL_TELL | NONFRAME_TELL | {'يقول', 'يقولون', 'قالوا', 'قال'}:
                    j2 = skip_p(tokens, j2 + 1)
                if frame_of(tok(tokens, j2), cfg):
                    i = j2
                    cont = True
                    continue
                break
            if k == 'قال' and past_author(tokens, j, cfg) != j:
                i = past_author(tokens, j, cfg)
                cont = True
                continue
            if k in ('قال', 'وقال'):
                jv = skip_variant(tokens, j, cfg, cur)
                if jv is not None:
                    used_attr = again = True
                    i = jv
                    j = skip_p(tokens, i)
                    if frame_of(tok(tokens, j), cfg) or tok(tokens, j) == 'ح':
                        i = j
                        continue
                    if akey(tok(tokens, j)) == 'ان':       # «وقال عيسى: عن عمرو بن الحارث أن بكيرا، حدثه»
                        resume = True
                        continue
                    break
                ja = attribution(tokens, j, cfg, cur)
                if ja is not None and (frame_of(tok(tokens, skip_p(tokens, ja)), cfg) or said_by(tokens, j, cfg, cur, routes) is None):
                    used_attr = again = True
                    i = ja
                    cont = True
                    continue
                sb = said_by(tokens, j, cfg, cur, routes) if cur else None
                if sb is not None:
                    if sb[0]:
                        cur.append([sb[0]])
                    else:                                   # «قال وكيع: عن الزرقي»: perhaps the man before, by his nisba
                        again = True
                    last_end = i = sb[1]
                    cont = True
                    if not frame_of(tok(tokens, i), cfg):
                        resume = True
                    continue
            if k in ENC_ALA or k in ENC_DIRECT:          # "… دخلنا على X" (rule b)
                enc = encounter(tokens, j, cfg)
                if enc:
                    cur.append([enc[0]])
                    last_end = enc[1]
                    speech_stop = True
                break
            if k == 'سمع':                               # "X سمع Y يقول" (rule b)
                speech_stop = True
                if is_prophet(tokens, j + 1):
                    break
                w, j4 = read_name(tokens, j + 1, cfg)
                if not w or akey(w[0]) in SCAN_NOT_NAMES or akey(w[0]) in HEARD_THINGS or asks_prophet(tokens, j4):
                    break
                cur.append([finish_name(w, 'acc')])
                last_end = i = j4
                resume = True
                continue
            if k in ('قال', 'قالت', 'يقول', 'تقول') or k in REPORTS:
                speech_stop = True
                j2 = skip_p(tokens, j + 1)
                t2 = tok(tokens, j2)
                k2 = akey(t2)
                if frame_of(t2, cfg) and (k2 not in ('عن', 'وعن') or k in REPORTS):
                    i = j2
                    cont = True
                    continue
                if k in REPORTS and (k2 == 'ان' or k2 in ANNA_PRON) or (
                        k2 in ANNA_PRON and akey(tok(tokens, skip_p(tokens, j2 + 1))) in HEARD):          # "سمع X يحدث أنه سمع Y"
                    i = j2
                    resume = True
                    continue
                if k == 'قال' and k2 == 'سمع' and akey(tok(tokens, j2 + 1)) in HE_HEARD:   # "قال: سمع عمرو جابرا"
                    j3 = j2 + 2
                    if tok(tokens, j3) == 'بن':
                        j3 += 2
                    w, j4 = read_name(tokens, j3, cfg)
                    if w and w[0] != 'ابن' and is_named(w) and not is_prophet(tokens, j3):
                        cur.append([' '.join(tokens[j2 + 1:j3])])
                        cur.append([finish_name(w, 'acc')])
                        last_end = i = j4
                        resume = True
                        continue
                    break
                if t2 == 'ح':
                    i = j2
                    continue
                if k in ('قال', 'قالت') and (k2 in ENC_ALA or k2 in ENC_DIRECT):
                    enc = encounter(tokens, j2, cfg)
                    if enc:
                        cur.append([enc[0]])
                        last_end = enc[1]
                    break
                if k2 in ('قال', 'قالت'):
                    speech_stop = False          # the speech that follows is a third party's
                    j3 = skip_p(tokens, j2 + 1)
                    if is_prophet(tokens, j3):
                        break
                    if frame_of(tok(tokens, j3), cfg) == 'F' and akey(tok(tokens, j3)) != 'عن':    # "قال: قال: حدثنا"
                        i = j3
                        cont = True
                        continue
                    w, j4 = read_name(tokens, j3, cfg)
                    j5 = skip_p(tokens, j4)
                    if w and (frame_of(tok(tokens, j5), cfg) or tok(tokens, j5) == 'ح') \
                            and not akey(tok(tokens, j5)).startswith('ف') \
                            and trim_terminal(' '.join(w)) == ' '.join(w):
                        cur.append([finish_name(w, 'tell')])
                        last_end = j4
                        i = j5
                        cont = True
                        continue
                    break
                if k2 in ('سالت', 'سالنا'):
                    if not is_prophet(tokens, j2 + 1):
                        w, je = read_name(tokens, j2 + 1, cfg)
                        if w and is_named(w):
                            cur.append([finish_name(w, 'acc')])
                            last_end = je
                    break
                if k2 in ('قلت', 'قلنا'):
                    j3 = skip_p(tokens, j2 + 1)
                    t3 = tok(tokens, j3)
                    if t3.startswith('ل') and len(t3) > 2:
                        w, je = read_name([lam_name(t3)] + tokens[j3 + 1:j3 + 40], 0, cfg)
                        if w and is_named(w):
                            cur.append([finish_name(w, 'acc')])
                            last_end = j3 + je
                    break
                break
            if k in ('قلت', 'قلنا'):
                speech_stop = True
                j3 = skip_p(tokens, j + 1)
                t3 = tok(tokens, j3)
                if t3.startswith('ل') and len(t3) > 2:
                    w, je = read_name([lam_name(t3)] + tokens[j3 + 1:j3 + 40], 0, cfg)
                    if w and is_named(w):
                        cur.append([finish_name(w, 'acc')])
                        last_end = j3 + je
                break
            if k in ('سالت', 'سالنا'):
                speech_stop = True
                if not is_prophet(tokens, j + 1):
                    w, je = read_name(tokens, j + 1, cfg)
                    if w and is_named(w):
                        cur.append([finish_name(w, 'acc')])
                        last_end = je
                break
            if k in ('انه', 'انها') and akey(tok(tokens, j + 1)) in ('قال', 'قالت', 'كان', 'كانت', 'يقول',
                                                                 'تقول', 'سمع'):
                speech_stop = True
            if ka1 in HEARD:
                speech_stop = True
                j3 = ja1 + 1
                if tok(tokens, j3) == 'من' and akey(tok(tokens, j3 + 1)) in ('ابن', 'ابي') or tok(tokens, j3 + 2) in ('بن', 'ابن'):
                    j3 += tok(tokens, j3) == 'من'              # "أنه سمع من سعيد بن المسيب"
                if is_prophet(tokens, j3):
                    break
                w, j4 = read_name(tokens, j3, cfg)
                if not w or akey(w[0]) in SCAN_NOT_NAMES or akey(w[0]) in HEARD_THINGS or asks_prophet(tokens, j4):
                    break
                cur.append([finish_name(w, 'acc')])
                last_end = i = j4
                resume = True
                continue
            if k == 'ان':
                # "أن Y، حدثه/أخبره" -> Y transmits; "أن Y <verb>" -> matn (Y excluded)
                nxt = None
                jj = j
                while akey(tok(tokens, jj)) == 'ان':
                    if is_prophet(tokens, jj + 1):
                        break
                    w, j4 = read_name(tokens, jj + 1, cfg)
                    if not w:
                        break
                    if akey(w[-1]) in DESC_HEADS:        # "أن عائشة زوج النبي ﷺ أخبرته"
                        while akey(tok(tokens, j4)) in ('النبي', 'رسول', 'الله') or tok(tokens, j4) == 'ﷺ':
                            j4 += 1
                    d, j4b = read_descriptor(tokens, j4, cfg)
                    if d is not None:
                        w = w + d
                        j4 = j4b
                    ylevel = [finish_name(w, 'acc')]
                    strong = []                           # conjunct is comma-separated or kunya/ism-headed
                    while True:                           # "أن A، وB أخبراه"
                        comma = tok(tokens, j4) in ('،', ',')
                        jc = j4 + 1 if comma else j4
                        if not is_conj_token(tok(tokens, jc)):
                            break
                        w3, j3 = read_name([tok(tokens, jc)[1:]] + tokens[jc + 1:jc + 40], 0, cfg)
                        if not w3:
                            break
                        ylevel.append(finish_name(w3, 'acc'))
                        strong.append(comma or akey(w3[0]) in ('ابو', 'ابا', 'ابي', 'ابن', 'عبد', 'ام'))
                        j4 = jc + j3
                        if akey(w3[-1]) in DESC_HEADS:    # "وعائشة زوج النبي ﷺ، كانوا"
                            while akey(tok(tokens, j4)) in ('النبي', 'رسول', 'الله') or tok(tokens, j4) == 'ﷺ':
                                j4 += 1
                    pk = akey(tok(tokens, skip_p(tokens, j4)))
                    plural_pred = len(pk) >= 3 and (pk.endswith('ا') or pk.endswith('اه') or pk.endswith('ان')
                                                    or pk.endswith('ون') or pk.endswith('وا'))
                    if not plural_pred:
                        strong = [False] * len(strong)
                    j5 = skip_p(tokens, j4)
                    if akey(tok(tokens, j5)) in ('وكان', 'وكانت', 'وهو', 'وهي', 'الذي', 'التي', 'او'):
                        j5 = past_aside(tokens, j5, cfg)
                    if tok(tokens, j5) in ('"', '«') and akey(tok(tokens, j5 + 1)) in NONFRAME_TELL:
                        j5 += 1                           # «أن أنس بن مالك، "حدثهم»
                    if akey(tok(tokens, j5)) not in NONFRAME_TELL:
                        # rule (a): "عن X أن Y قال/كان يقول/فعل …" -> Y is the terminal link
                        ra = None
                        anon_intro = TERMINAL_GUARD and (akey(tok(tokens, jj + 1)) in ANON
                                                         or nonperson_head([tok(tokens, jj + 1)]))
                        if is_named(w) and not frame_of(tok(tokens, j5), cfg) and not anon_intro:
                            ra = rule_a_tests(tokens, w, j5, cfg)
                            ra['hero'] = not is_source(tokens, j5, cfg, prophetic, w)
                            if ra['kin_block'] or ra['vocative'] or ra['reattr'] or ra['hero']:
                                bn = ylevel[0]
                                if TERMINAL_GUARD and ra['kin'] and not ra['kin_named']:
                                    bn = w[0] if akey(w[0]) in REL_WORDS else finish_name(w[:1], 'acc')
                                an_ev = (len(routes), len(cur), bn, ra, False)
                        if ra is not None and not (ra['kin_block'] or ra['vocative'] or ra['reattr'] or ra['hero']):
                            keep = [ylevel[0]]
                            for nm, ok in zip(ylevel[1:], strong):
                                if not ok or not is_named(nm.split()):
                                    break
                                keep.append(nm)
                            cur.append([trim_terminal(x) for x in dual_nasab(keep)])
                            an_ev = (len(routes), len(cur), None, ra, True)
                            used_rule_a = True
                            speech_stop = True
                            last_end = j4
                            if akey(tok(tokens, j5)) in ('قال', 'قالت', 'يقول', 'تقول'):
                                j6 = skip_p(tokens, j5 + 1)
                                if frame_of(tok(tokens, j6), cfg) == 'F' and akey(tok(tokens, j6)) != 'عن':
                                    nxt = j6
                            elif akey(tok(tokens, j5)) == 'سمع' and not is_prophet(tokens, j5 + 1):
                                nxt = j5                       # "أن عطاء سمع أبا هريرة يقول"
                                resume = True
                            elif akey(tok(tokens, j5)) in ('زعم', 'زعمت', 'ذكر', 'ذكرت', 'حدث', 'اخبر') and \
                                    akey(tok(tokens, skip_p(tokens, j5 + 1))) in ANNA_PRON | {'ان'}:
                                nxt = skip_p(tokens, j5 + 1)   # "أن عبيد بن السباق زعم أن جويرية أخبرته"
                                resume = True
                        break
                    cur.append(dual_nasab(ylevel))
                    last_end = j4
                    j6 = skip_p(tokens, j5 + 1)
                    if akey(tok(tokens, j6)) in ('قال', 'قالت') or akey(tok(tokens, j6)) in DUAL_SAID:
                        j7 = skip_p(tokens, j6 + 1)
                        if frame_of(tok(tokens, j7), cfg):
                            j6 = j7
                    t6 = tok(tokens, j6)
                    if frame_of(t6, cfg) or t6 == 'ح':
                        nxt = j6
                        break
                    if akey(t6) in ANNA_PRON or akey(t6) == 'سمع':                  # "أن أبا الخير حدثه أنه سمع عقبة"
                        nxt = j6
                        resume = True
                        break
                    if akey(t6) == 'ان':
                        if is_prophet(tokens, j6 + 1):
                            break
                        w2, j7 = read_name(tokens, j6 + 1, cfg)
                        j8 = j7
                        if w2 and akey(w2[-1]) in DESC_HEADS:
                            while akey(tok(tokens, j8)) in ('النبي', 'رسول', 'الله') or tok(tokens, j8) == 'ﷺ':
                                j8 += 1
                        j8 = skip_p(tokens, j8)
                        if akey(tok(tokens, j8)) in ('الذي', 'التي', 'وكان', 'وكانت'):
                            j8 = past_aside(tokens, j8, cfg)
                        if w2 and akey(tok(tokens, j8)) in NONFRAME_TELL:
                            jj = j6
                            continue
                        p2_block = False
                        if TERMINAL_GUARD and w2:
                            t2 = rule_a_tests(tokens, w2, j8, cfg)
                            if akey(w2[0]) in REL_WORDS or t2['kin_block']:
                                p2_block = True        # relational / bare kin subject: round-12 kin block
                                an_ev = (len(routes), len(cur),
                                         w2[0] if akey(w2[0]) in REL_WORDS else finish_name(w2[:1], 'acc'),
                                         t2, False)
                            elif nonperson_head(w2):
                                p2_block = True
                                for q in range(j8, min(len(tokens), j8 + 14)):
                                    if tokens[q] in ('«', ':') or is_prophet(tokens, q):
                                        break
                                    if akey(tokens[q]) in NONFRAME_TELL:
                                        p2_block = False    # «أن رجلا من الشام وكانت له صحبة … أخبره»
                                        break
                        if w2 and not p2_block and is_named(w2) and not is_source(tokens, j8, cfg, prophetic, w2):
                            p2_block = True            # decision 136: a man of the story
                            an_ev = (len(routes), len(cur), finish_name(w2, 'acc'),
                                     dict(rule_a_tests(tokens, w2, j8, cfg), hero=True), False)
                        if w2 and akey(w2[0]) not in NON_PERSON and not p2_block:  # round-10 behaviour
                            cur.append([finish_name(w2, 'acc')])
                            last_end = j7
                            if is_named(w2):
                                an_ev = (len(routes), len(cur), None, rule_a_tests(tokens, w2, j8, cfg), True)
                        break
                    break
                if nxt is None:
                    break
                i = nxt
                cont = True
                continue
            jr = past_remark(tokens, j, cfg)
            if jr != j:
                i = jr
                cont = True
                continue
            break
        # round 11: a حدثني/أخبرنا/سمعت link inside the terminal narrator's speech
        if cur and speech_stop and scans < 3 and last_end is not None:
            q = speech_continuation(tokens, last_end, cfg,
                                    seen=[nm for lv in cur for nm in lv])
            if q is not None and q >= last_end:
                i = q
                cont = True
                scans += 1
                used_scan = True
                last_end = None
                continue
        break
    if cur:
        cur[-1] = [trim_terminal(nm) for nm in cur[-1]]
    if info is not None and an_ev is not None and cur and an_ev[0] == len(routes) and an_ev[1] == len(cur):
        nm = cur[-1][0] if an_ev[4] else trim_terminal(an_ev[2])
        kind = an_kind(an_ev[3])
        if nm and (AN_SUBJECT_ATHAR or kind != 'athar_source'):
            info['an_subject'] = {'name': nm, 'kind': kind, 'appended': an_ev[4]}
    if cur:
        routes.append((cur, conv))
    chains, by_depth = expand(routes)
    if by_depth:
        notes.append('parallel route joined to the shared suffix by depth (no common narrator or '
                     'convergence word at the join)')
    if used_attr:
        notes.append('wording-attribution clause (قال فلان: … / وقال فلان: …) read as non-structural')
    if used_scan:
        notes.append('chain continued through a حدثني/أخبرنا/سمعت link found later in the narrator\'s '
                     'speech (round 11)')
    return chains, notes


# decision 137: what the book itself shows in its units of one plain chain, counted by a first reading (read_twice)
NEXT, LASTS, INNER, FIRST = Counter(), Counter(), Counter(), Counter()
KIN_NAMES = {'ابيه', 'جده', 'عمه', 'امه', 'ابي', 'اخيه', 'جدته', 'خاله', 'رجل'}


def new_teacher(tokens, i, cfg, sure=False):
    """«أن مالكا حدثه، وحدثنا أبو موسى»: a route of the author begins at tokens[i]; «قال: وأخبرني عبد الله بن دينار» goes on.
    sure: no «و» stands before it («أخبرنا عباد، ثنا يوسف بن موسى»), so only a man known as the author's teacher counts,
    and only before a word of convergence («جميعا عن عاصم»)."""
    p = i - 1
    while p > 0 and tokens[p] in SKIP_PUNCT:
        p -= 1
    w, _ = read_name(tokens, i + 1, cfg)
    nm = finish_name(w, 'tell') if w else ''
    if sure:
        return any(akey(x) in CONV_WORDS for x in tokens[i:i + 25]) and FIRST[akey(nm)] >= 5 and FIRST[akey(nm)] > 4 * (INNER[akey(nm)] - FIRST[akey(nm)])
    if akey(tok(tokens, p)) in NONFRAME_TELL:      # but «أن ابن وهب أخبرهم، وأخبرني أنس بن عياض» goes on
        return FIRST[akey(nm)] > 0 and 2 * FIRST[akey(nm)] >= INNER[akey(nm)]
    return opens_chains(nm)


def past_author(tokens, j, cfg):
    """«محمد بن أبي زكريا، قال: أبو محمد هو أبو سعد الصاغاني، عن سفيان»: the author says who the man is; the index behind it, or j."""
    j2 = skip_p(tokens, j + 1)
    if akey(tok(tokens, j2)) + ' ' + akey(tok(tokens, j2 + 1)) in AUTHOR_KUNYA and akey(tok(tokens, j2 + 2)) == 'هو':
        w, j3 = read_name(tokens, j2 + 3, cfg)
        if w and frame_of(tok(tokens, skip_p(tokens, j3)), cfg) == 'F':
            return skip_p(tokens, j3)
    return j


def read_twice(read):
    """read() gives the units. First reading: who stands behind whom, at the end, at the head, in the units of one chain. Second:
    who stands behind whom in all units, now that the plain cases are split. Third: the result."""
    for c in (NEXT, LASTS, INNER, FIRST):
        c.clear()
    try:
        for u in read():
            if len(u['chains']) == 1 and len(u['chains'][0]) > 2:
                c = [akey(x) for x in u['chains'][0]]
                FIRST[c[0]] += 1
                LASTS[c[-1]] += 1
                INNER.update(c[:-1])
                NEXT.update(zip(c, c[1:]))
        pairs = Counter()
        for u in read():
            if 'joined to the shared suffix by depth' not in u.get('notes', ''):
                pairs.update({(akey(x), akey(y)) for c in u['chains'] for x, y in zip(c, c[1:])})
        NEXT.clear()
        NEXT.update(pairs)
        return read()
    finally:
        for c in (NEXT, LASTS, INNER, FIRST):
            c.clear()


def same_name(a, b):
    """The same man in a longer or shorter form, also «عمرو» for «عمرو بن دينار»."""
    a, b = akey(a).split(), akey(b).split()
    m = min(len(a), len(b))
    return m > 0 and a[:m] == b[:m]


def opens_chains(nm):
    """A teacher of the author: he stands at the head more often than anywhere else."""
    return FIRST[akey(nm)] >= 1 and 2 * FIRST[akey(nm)] > INNER[akey(nm)]


def alike(a, b):
    """«عبد العزيز بن عبد الله بن أبي سلمة» and «عبد العزيز بن أبي سلمة»"""
    x, y = akey(a).split(), akey(b).split()
    return same_name(a, b) or len(x) > 3 and len(y) > 3 and x[:2] == y[:2] and x[-2:] == y[-2:]


def ends_chains(nm):
    return LASTS[akey(nm)] >= 3 and LASTS[akey(nm)] > 4 * INNER[akey(nm)]


def attested(a, b):
    """How often b stands directly behind a in the book, a also in a longer or shorter form."""
    if akey(a) in KIN_NAMES:
        return 0
    k = akey(a)
    return sum(n for (x, y), n in NEXT.items() if y == akey(b) and (
        x == k or name_match(x, k) and not (k.startswith('عبد ') and min(len(x.split()), len(k.split())) < 4)
        or min(len(x.split()), len(k.split())) == 1 and same_name(x, k)))


def split_routes(levels, near=frozenset()):
    """«سفيان، عن أبي الزناد، عن الأعرج، عن أبي هريرة، وابن عجلان، عن أبيه، عن أبي هريرة»: «وابن عجلان» opens a second route and is no
    companion of Abu Hurayra. Returns the complete routes; one route when there is nothing to split. The teacher of the second
    route is the man named before («وهشام، عن ابن سيرين»), else the one before him in the unit's other routes (near), else
    the one before him elsewhere in the book; when none of these tells, the second route is left out."""
    for i in range(2, len(levels) - 1):
        lv = levels[i]
        for t in range(1, len(lv)):
            a, b = lv[t - 1], lv[t]
            rep = next((p for p in range(i - 1, 0, -1) if any(akey(b) == akey(x) for x in levels[p])), None)
            again = None if akey(a) in KIN_NAMES else next(
                (r for r in range(i + 1, len(levels)) if any(name_match(a, x) for x in levels[r])), None)
            ends = (all(ends_chains(x) for x in lv[:t]) and not ends_chains(b)
                    and any(NEXT[akey(x), akey(a)] for x in levels[i - 1]) and not any(attested(x, b) for x in levels[i - 1]))
            if not ends and i > 1 and t == 1 and not any(attested(x, b) for x in levels[i - 1]):      # b belongs to an earlier man, and only b to the next
                ends = (any(len(l) == 1 and attested(l[0], b) for l in levels[:i - 1])
                        and any(attested(b, y) for y in levels[i + 1]) and not any(attested(a, y) for y in levels[i + 1]))
            if rep is None and again is None and not ends:
                continue
            head = None
            if rep is not None:
                head = levels[:rep]
            else:
                p = next((p for p in reversed(range(i)) if any((akey(x), akey(b)) in near for x in levels[p])), None)
                if p is None:              # a level of two men is no place to branch off
                    n, p = max((max(attested(levels[p][0], y) for y in lv[t:]) if len(levels[p]) == 1 else 0, p) for p in range(i))
                    p = p if n else None
                if p is not None:
                    head = levels[:p + 1]
            first = levels[:i] + [lv[:t]]
            if t == 1 and again is not None and len(levels[again]) == 1:      # «عن سعيد بن المسيب، ومنصور، عن الزهري، عن سعيد بن المسيب، عن أبي هريرة»
                first += levels[again + 1:]
            elif again is None and len(levels[-1]) == 1 and ends_chains(levels[-1][0]) and all(
                    LASTS[akey(x)] <= INNER[akey(x)] and attested(x, levels[-1][0]) for x in lv[:t]):
                first.append(levels[-1])        # «عن مسروق، وعن إبراهيم، عن الأسود، كلاهما، عن عائشة»: the last man belongs to both
            return [first] + (split_routes(head + [lv[t:]] + levels[i + 1:], near) if head else [])
    for i in range(3, len(levels) - 1):                    # «عن ابن أم مكتوم، ناه محمد بن الحسن»: a teacher of the author behind a Companion
        if len(levels[i]) == 1 and opens_chains(levels[i][0]) and (
                all(ends_chains(x) for x in levels[i - 1]) or not any(same_name(x, y) for x in levels[i - 1] for lv in levels[i + 1:] for y in lv)
                and any(name_match(x, y) for l2 in levels[1:i - 1] for x in l2 for lv in levels[i + 1:] for y in lv)):
            return [levels[:i]] + split_routes(levels[i:], near)
    return [levels]


def complete(levels, final, fconv):
    """A partial route with the rest of the final one behind the man where they meet; and whether they met by depth only."""
    last = set(levels[-1])
    idx = None
    for p, lv in enumerate(final):
        if last & set(lv) and (not all(akey(x) in KIN_NAMES for x in last)          # «عن أبيه» is another man after another son
                               or p and len(levels) > 1 and any(same_name(a, b) for a in levels[-2] for b in final[p - 1])):
            idx = p
    if idx is None:                  # decision 136: the same man in a longer or shorter form
        idx = next((p for p in reversed(range(len(final))) if any(name_match(a, b) and akey(a) not in KIN_NAMES for a in last for b in final[p])), None)
    if fconv is not None:
        if idx is None and any(same_name(a, b) for a in last for b in final[fconv]):
            return levels[:-1] + [max(levels[-1], final[fconv], key=lambda lv: max(map(len, lv)))
                                  if len(levels[-1]) == len(final[fconv]) == 1 else levels[-1]] + final[fconv + 1:], False      # «حصين بن عبد الرحمن … كلهم عن حصين»
        if idx is not None and idx >= fconv:               # «ثنا الأعمش، ح … جميعا عن الأعمش»
            return levels + final[idx + 1:], False
        for p in range(fconv, len(final) - 1):             # «عمرو بن دينار، عن جابر، ح … كلهم عن عمرو بن دينار، عن جابر بن عبد الله»
            if len(levels) > 1 and set(levels[-2]) & set(final[p]) and any(alike(a, b) for a in last for b in final[p + 1]):
                return levels[:-1] + final[p + 1:], False
        return levels + final[fconv:], False
    if idx is None or idx == 0:
        for p in range(1, len(final) - 1):
            if len(levels) > 1 and set(levels[-2]) & set(final[p]) and any(alike(a, b) for a in last for b in final[p + 1]):
                return levels + final[p + 2:], False
    if idx is not None:
        return levels + final[idx + 1:], False
    return levels + final[len(levels):], True


def unfold(chain):
    """«عن مسعر، حدثنا علي بن خشرم، أخبرنا ابن يونس، عن مسعر، عن المقدام»: a teacher of the author behind a man who comes again."""
    # printed twice; «خالد، عن خالد» are two men, «الشعبي … سمعت الشعبي» is one
    chain = [x for p, x in enumerate(chain) if not (p and x == chain[p - 1] and (len(x.split()) > 1 or x[:2] == 'ال' and x[-1] == 'ي'))]
    for p in range(len(chain) - 5):
        q = next((q for q in range(p + 3, len(chain) - 2) if chain[p:p + 3] == chain[q:q + 3]), None)
        if q is not None:            # three men in a row come again: the printer's repetition
            chain = chain[:q] if q + 3 == len(chain) else chain[:p] + chain[q:]
            break
    for a in range(1, len(chain) - 3):
        if opens_chains(chain[a + 1]) and akey(chain[a]) not in KIN_NAMES:
            c = next((c for c in range(a + 2, len(chain)) if same_name(chain[c], chain[a])), None)
            if c is not None:
                return [chain[:a + 1] + chain[c + 1:], chain[a + 1:]]
    return [chain]


def expand(routes):
    """routes: list of (levels, conv). Partial routes (closed by ح or و+frame) are
    completed with the final route's suffix below the join; same-level alternatives
    are expanded into separate chains."""
    if not routes:
        return [], False
    final, fconv = routes[-1]
    near = {(akey(x), akey(y)) for lv, _ in routes[:-1] for p, q in zip(lv, lv[1:]) for x in p for y in q}
    parts = split_routes(final, near)
    if fconv is not None and fconv >= len(parts[0]):
        fconv = None
    full = []
    by_depth = False
    for levels, conv in routes[:-1]:
        own = split_routes(levels, near)
        full += own[:-1]
        done, depth = complete(own[-1], parts[0], fconv)
        for q in parts[1:] if depth else ():
            d2, dp2 = complete(own[-1], q, None)
            if not dp2:
                done, depth = d2, False
                break
        by_depth |= depth
        full.append(done)
    full += parts
    chains = []
    for levels in full:
        acc = [[]]
        for lv in levels:
            acc = [a + [nm] for a in acc for nm in lv]
        for a in acc:
            for c in unfold([x for x in a if x]):
                if c and c not in chains:
                    chains.append(c)
    return chains, by_depth


# ------------------------------------------------------ back-reference splice
BACKREF = {'حدثناه', 'ناه', 'ثناه', 'اخبرناه', 'حدثنيه', 'وحدثناه', 'وناه', 'وثناه',
           'واخبرناه', 'وحدثنيه'}
CITE_HEAD = {'رواه', 'ورواه', 'وقال', 'وروي', 'وروى', 'جاء', 'وجاء', 'وهكذا', 'هكذا'}


def name_match(a, b):
    a, b = akey(a).split(), akey(b).split()
    if not a or not b:
        return False
    m = min(len(a), len(b))
    return a[:m] == b[:m] and (m >= 2 or len(a) == len(b))


def backref_splice(tokens, cfg, info=None):
    """'ورواه S، عن A، عن B … ناه P، نا S' -> [P, S', A, B …]. The pronoun ـه of
    the author's back-referenced frame points at the route cited just before it."""
    bi = None
    for j, t in enumerate(tokens):
        if akey(t) in BACKREF:
            bi = j
            break
    if bi is None:
        return None
    cite = tokens[:bi]
    # cited transmitter (subject) and the cited route below him
    ci = None
    for j, t in enumerate(cite):
        if akey(t) in CITE_HEAD:
            ci = j
            break
    if ci is None:
        return None
    j = ci + 1
    if akey(tok(cite, j)) in ('رواه',):
        j += 1
    subj, j2 = read_name(cite, j, cfg)
    if not subj:
        # "وجاء خالد بن حيان الرقي بطامة رواه عن …"
        return None
    if akey(tok(cite, j2)) not in ('عن',) and akey(tok(cite, skip_p(cite, j2))) != 'عن':
        # subject followed by other words up to "رواه عن"
        r = None
        for k in range(j2, len(cite)):
            if akey(cite[k]) == 'رواه' and akey(tok(cite, k + 1)) == 'عن':
                r = k + 1
                break
        if r is None:
            return None
        an = r
    else:
        an = skip_p(cite, j2)
    sinfo = {}
    sub, _ = parse_isnad(cite, cfg, start=an, info=sinfo)
    cited = [finish_name(subj, 'tell')] + (sub[0] if sub else [])
    auth, _ = parse_isnad(tokens, cfg, start=bi)
    if not auth:
        return None
    a = auth[0]
    for q in range(len(cited) - 1, -1, -1):
        if name_match(a[-1], cited[q]):
            if info is not None and sub:
                info['an_subject'] = sinfo.get('an_subject')
            return [a + cited[q + 1:]]
    return None


# ---------------------------------------------------------------------------
# Book-specific layer
# ---------------------------------------------------------------------------
BOOK = 'muwatta'
CFG = Cfg(abbr=False, bare_an_root=True, root_names=('مالك',))
YAHYA = {'يحيى', 'يحيي', 'يحيى بن يحيى', 'يحيي بن يحيي', 'يحيى بن يحيى الليثي'}
MALIK = {'مالك', 'مالك بن أنس'}


def hard_stop(s):
    return common_hard_stop(s)


def unit_chains(u, info=None):
    """info (dict, optional) receives the round-13 an_subject side field."""
    if info is None:
        info = {}
    info['an_subject'] = None
    info['prophetic'] = names_prophet(body_of(u))
    toks = tokenize(clean_head(head_text(u, hard_stop)))
    notes = []
    # recension frame "قال يحيى:" / "حدثني يحيى، قال مالك" in front of Malik's own words
    if akey(tok(toks, 0)) in ('قال', 'وقال') and akey(tok(toks, 1)) == 'يحيي':
        toks = toks[skip_p(toks, 2):]
    j = skip_p(toks, 1)
    if akey(tok(toks, 0)) in ('حدثني', 'حدثنا', 'وحدثني', 'وحدثنا') and akey(tok(toks, j)) == 'يحيي':
        w, j2 = read_name(toks, j, CFG)
        if ' '.join(w) in YAHYA:
            toks = toks[skip_p(toks, j2):]      # drop the recension frame "حدثني يحيى،"
    k0, k1 = akey(tok(toks, 0)), akey(tok(toks, 1))
    if k1 == 'مالك' and k0 in ('قال', 'وقال', 'سئل', 'وسئل'):
        j = skip_p(toks, 2)
        if akey(tok(toks, j)) in ('بلغني', 'وبلغني') and k0 in ('قال', 'وقال'):
            return [['مالك']], True, ['first-person balagh (قال مالك: بلغني) treated as بلغه']
        if k0 in ('قال', 'وقال') and frame_of(tok(toks, j), CFG):
            # "قال مالك: وحدثني X …" / "قال مالك، عن نافع …": Malik states a route (rule c)
            rest, notes = parse_isnad(toks, CFG, start=j, info=info)
            return ([['مالك'] + c for c in rest] if rest else [['مالك']]), False, notes
        return [['مالك']], False, notes
    if k0 in ('سمعت',) and k1 == 'مالك':
        j = skip_p(toks, 2)
        if akey(tok(toks, j)) in ('يقول', 'قال'):
            return [['مالك']], False, notes
    # balagha: the بلغه formula attached directly to Malik
    for j, t in enumerate(toks[:12]):
        if akey(t) == 'مالك':
            j2 = skip_p(toks, j + 1)
            if akey(tok(toks, j2)) == 'انه':
                j2 += 1
            if akey(tok(toks, j2)) == 'بلغه':
                return [['مالك']], True, notes
            break
    chains, notes = parse_isnad(toks, CFG, info=info)
    out = []
    for c in chains:
        # collector-root normalisation: drop the recension frame (يحيى / زياد …) above Malik
        for p, nm in enumerate(c[:3]):
            if nm in MALIK:
                if p:
                    c = c[p:]
                c = ['مالك'] + c[1:]
                break
        else:
            while c and c[0] in YAHYA:
                c = c[1:]
        if c and c not in out:
            out.append(c)
    return out, False, notes


# decision 134: a heading of its own line («باب …», «بَابٌ: …», «جماع أبواب …», «٢ - كتاب …») printed after a hadith is no
# part of its text, whatever its length; a line that also holds a numbered hadith stays
HEADING_RE = re.compile(r'^\[?(?:[٠-٩0-9]+\s*[-–]\s*)?\(?(?:و?من\s+)?(?:هذا\s+)?(?:باب|كتاب|جماع|أبواب|ابواب|فصل)(?=[\s:]|$)')
NUMBERED_RE = re.compile(r'[٠-٩0-9]+\s*-\s')


def strip_headings(body):
    """The body without the heading lines after its first line; a body without one is returned unchanged."""
    lines = body.split('\n')
    keep = [ln for i, ln in enumerate(lines)
            if not i or not HEADING_RE.match(strip_h(ln).strip()) or NUMBERED_RE.search(strip_h(ln).strip(), 5)]
    return body if len(keep) == len(lines) else '\n'.join(keep).rstrip()


def parse(text):
    return read_twice(lambda: read_units(text))


def read_units(text):
    res = []
    for u in split_units(text):
        info = {}
        chains, bal, notes = unit_chains(u, info)
        d = {'book': BOOK, 'seq': u['seq'], 'num': u['num'], 'section': u['section'],
             'body': strip_headings(body_of(u)), 'chains': chains, 'balagha': bal,
             'an_subject': info.get('an_subject') if chains else None}
        if notes:
            d['notes'] = '; '.join(notes)
        res.append(d)
    return res


if __name__ == '__main__':
    import json
    import sys
    with open(sys.argv[1], encoding='utf-8') as fh:
        units = parse(fh.read())
    out = open(sys.argv[2], 'w', encoding='utf-8') if len(sys.argv) > 2 else sys.stdout
    for u in units:
        out.write(json.dumps(u, ensure_ascii=False) + '\n')
