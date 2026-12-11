#!/usr/bin/env python3
"""Tahdhib al-Kamal extractor v0.4.

Round-7 changes over v0.3:
- INTRA-PAGE header splitting: entries are sliced at biography header lines
  inside the page text, not at page boundaries. Fixes both failure modes
  measured in the probe: (a) tails lost on shared pages, (b) whole entries
  zeroed when two TOC titles share one page. Cross-reference stubs
  (يأتي في الكنى / تقدم في...) are kept as XREF records, not merged.
- Specimen-hadith cutoff: the jarh stream is hard-truncated at al-Mizzi's
  specimen block markers (وقد وقع لنا / أخبرنا به / قرأت على / روى له ...
  حديثا واحدا), which had been ingesting full later isnads + matns
  (the source of 'رسول الله ﷺ' as a fake critic).
- Anaphora register extended: segment prefixes في موضع آخر / وفي رواية
  inherit the last (critic, via) like وقال أيضا.
- cross_book_refs: parsed from the edition footnotes field on each entry's
  first page (Bashshar 'Awwad Ma'ruf's apparatus, not al-Mizzi's text):
  {book, ref_raw} pairs, e.g. الجرح والتعديل: 4 / الترجمة 974. Number
  semantics (entry vs page) vary by target edition — kept raw on purpose.
Everything else (clause scopes, pooling, governed alias, comparatives)
carries over from v0.3 unchanged.
"""
import json, re, sys
from collections import defaultdict

DIAC = re.compile(r'[ً-ٰٟـ]')
FOOT = re.compile(r'\([٠-٩0-9]+\)')

def norm(t):
    t = re.sub(r'<[^>]+>', '', t or '')
    t = FOOT.sub('', t)
    t = DIAC.sub('', t)
    t = t.replace('"', '').replace('«', '').replace('»', '')
    prev = None
    while prev != t:
        prev = t
        t = re.sub(r'\b(بن|ابن)(\s+)\1\b', r'\1', t)
    return t.replace('\r', '\n')

AR2EN = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
HDR_SPLIT = re.compile(r'(?:^|\n)\s*([٠-٩0-9]{3,4})\s*-\s*')
XREF_MARK = re.compile(r'(يأتي في|تقدم في|قد تقدم|انظر ترجمته)')

HDR_LINE = re.compile(r'(?:^|\n)\s*([٠-٩0-9]{3,4})\s*-\s*')

def load_book_hybrid(pages_path, toc_path):
    """TOC marks give each entry's start page; interior pages belong wholly
    to the entry. Only boundary pages are trimmed: the start page is cut at
    the entry's own numbered header line, the final page at the NEXT
    entry's header line. No interior splits, ever."""
    raw = []
    for line in open(pages_path, encoding='utf-8'):
        line = line.strip()
        if line:
            raw.append(json.loads(line))
    raw.sort(key=lambda p: p.get('sequence_num', 0))
    seq_of_page = {p['page_id']: i for i, p in enumerate(raw)}
    bodies = [norm(p.get('body', '')) for p in raw]
    footnotes = [p.get('footnotes') or '' for p in raw]
    toc = [json.loads(l) for l in open(toc_path, encoding='utf-8') if l.strip()]
    marks = []
    for t in toc:
        i = seq_of_page.get(t['page_id'])
        if i is not None:
            marks.append((i, t['title_text']))
    marks.sort()
    page_ordinals = {}
    for k, (pi, _t) in enumerate(marks):
        page_ordinals.setdefault(pi, []).append(k)
    CODES = {'خ','م','د','ت','س','ق','ع','خت','مق','تم','سي','قد','ل','عس','ص','فق','ر','ز','مد','بخ','كد','كن','ف','ي'}
    def title_core(title):
        toks = [w.strip(' :') for w in re.split(r'\s+', title)]
        core = [w for w in toks if w not in CODES and len(w) > 1]
        return core[:4]
    def title_offset(page_i, title):
        """Earliest position where the title's name-core tokens appear in
        order within a small window — the (k+1) entry's own name, not a
        generic header shape."""
        core = title_core(title)
        if not core:
            return None
        b = bodies[page_i]
        first = core[0]
        pos = 0
        while True:
            j = b.find(first, pos)
            if j < 0:
                return None
            window = b[j:j + 160]
            ok, cur = True, 0
            for w in core[1:]:
                k2 = window.find(w, cur)
                if k2 < 0:
                    ok = False; break
                cur = k2 + len(w)
            if ok:
                return j
            pos = j + len(first)
    def header_offset(page_i, title, mark_k):
        b = bodies[page_i]
        ordinal = page_ordinals[page_i].index(mark_k) if page_i in page_ordinals else 0
        cands = []
        for m in HDR_LINE.finditer(b):
            seg = b[m.start():m.start() + 130]
            toks = [w for w in re.split(r'\s+', title) if len(w) > 2][:4]
            if sum(1 for w in toks if w in seg) >= 1:
                cands.append(m.start())
        if not cands:
            return title_offset(page_i, title)
        return cands[ordinal] if ordinal < len(cands) else cands[-1]
    entries = []
    for k, (pi, title) in enumerate(marks):
        start_off = header_offset(pi, title, k)
        first = bodies[pi][start_off:] if start_off is not None else bodies[pi]
        if k + 1 < len(marks):
            npi, ntitle = marks[k + 1]
            t_off = title_offset(npi, ntitle)
            end_off = t_off if t_off is not None else header_offset(npi, ntitle, k + 1)
            last = bodies[npi][:end_off] if end_off is not None else ''
            middle = bodies[pi + 1:npi]
            text = '\n'.join([first] + middle + ([last] if last else []))
        else:
            text = '\n'.join([first] + bodies[pi + 1:])
        no = ''
        m0 = HDR_LINE.search(text[:160])
        if m0:
            no = m0.group(1).translate(AR2EN)
        entries.append((no, title, text, footnotes[pi], False))
    return entries

SPECIMEN = [re.compile(r'وقد وقع لنا'), re.compile(r'وقع لنا بعلو'),
            re.compile(r'أخبرنا به'), re.compile(r'قرأت على'),
            re.compile(r'روى له .{0,40} حديثا (واحدا|واحد)')]

WEAK_SPECIMEN = [re.compile(r'أخبرنا به'), re.compile(r'قرأت على')]
def truncate_specimen(rest):
    cut = len(rest)
    for pat in SPECIMEN:
        if pat.pattern.startswith('أخبرنا') or pat.pattern.startswith('قرأت'):
            continue  # weak markers handled below
        m = pat.search(rest)
        if m:
            cut = min(cut, m.start())
    for pat in WEAK_SPECIMEN:
        m = pat.search(rest)
        if m and m.start() > 0.6 * len(rest):
            cut = min(cut, m.start())
    return rest[:cut]

def split_list(chunk):
    chunk = re.sub(r'\s+', ' ', chunk)
    out = []
    for p in re.split(r'،|,\s', chunk):
        p = re.sub(r'\([^)]*\)', '', p).strip(' .،')
        p = re.sub(r'^و(?=[اإأآبتثجحخدذرزسشصضطظعغفقكلمنهوي])', '', p)
        if len(p) >= 4:
            out.append(p)
    return out

def split_sections(text):
    t = re.sub(r'\s+', ' ', text)
    m_teach = re.search(r'روى عن[:\s]', t)
    m_stud = re.search(r'روى عنه[:\s]', t)
    if not (m_teach and m_stud):
        return {'header': t[:240], 'teachers': [], 'students': [], 'student_notes': [], 'rest': '',
                'has_sections': False}
    header = t[:m_teach.start()]
    teachers = split_list(t[m_teach.end():m_stud.start()])
    after = t[m_stud.end():]
    m_v = re.search(r'(وقال|قال|وقيل|وقالوا|وذكره|ذكره|روى له|استشهد به)\s', after)
    stud_zone = after[:m_v.start()] if m_v else after
    rest = after[m_v.start():] if m_v else ''
    # close the student list at the first non-name item (bio line, verb-first
    # verdict, relational note); the remainder belongs to the jarh/bio zone
    # word-boundary stopwords ONLY: v0.7's raw substring 'خال' matched the
    # name خالد and amputated Hammad's list at item 52. Inline relational
    # notes (وهو من شيوخه) become edge metadata on the previous student,
    # and the list closes only if the next 3 items are ALL non-name-like.
    STOP_ITEM = re.compile(r'(?:^|\s)(وثقه|ضعفه|ذكره|مات|توفي|سكن|عداده|والده|أخوه|عمه|خاله|كان|قال|روى له|استشهد|احتج به|خرج|نزل|تحول|يقال)(?:\s|$)')
    NOTE_ITEM = re.compile(r'^(و)?(هو|هي)?\s*(من شيوخه|من أقرانه|أقرانه|مات قبله|أكبر منه|أصغر منه|من تلاميذه|شيوخه)\s*$')
    def name_like(it):
        c = re.sub(r'\([^)]*\)', '', it).strip()
        return len(c) >= 4 and not STOP_ITEM.search(c)
    items = re.split(r'،', stud_zone)
    keep, notes = [], []
    i = 0
    while i < len(items):
        it = items[i]
        clean_it = re.sub(r'\([^)]*\)', '', it).strip()
        if NOTE_ITEM.match(clean_it) and keep:
            notes.append({'student': re.sub(r'\([^)]*\)', '', keep[-1]).strip()[:40],
                          'note': clean_it})
            i += 1
            continue
        if name_like(it):
            keep.append(it); i += 1; continue
        # non-name item: close only if the following items are also non-name
        if any(name_like(x) for x in items[i + 1:i + 4]):
            i += 1  # inline noise inside the list; skip it, keep going
            continue
        break
    students = split_list('،'.join(keep))
    remainder = '،'.join(items[i:]).strip()
    if remainder:
        rest = remainder + ' . ' + rest
    return {'header': header, 'teachers': teachers, 'students': students,
            'student_notes': notes,
            'rest': truncate_specimen(rest), 'has_sections': True}

STOP = {'بن', 'ابن', 'بنت', 'أبي', 'أبو', 'أم', 'ال', 'بنو'}
def teacher_aliases(name):
    toks = [w for w in re.split(r'\s+', name) if w]
    alias = {}
    if toks:
        alias[toks[0]] = 'first'
        alias[toks[-1]] = 'nisba' if toks[-1].startswith('ال') else 'last'
    for i, w in enumerate(toks):
        if w in ('أبو', 'أم') and i + 1 < len(toks):
            alias[w + ' ' + toks[i + 1]] = 'kunya'
        if w.startswith('ال') and len(w) > 4:
            alias[w] = 'nisba'
    return {a: k for a, k in alias.items() if a not in STOP and len(a) >= 3}

NARR_CTX = ['في ', 'عن ', 'حديث', 'أصحاب', 'روى', 'روايته', 'يروي']
PHRASES = [
    'أثبت الناس', 'أوثق الناس', 'ليس من كبار أصحاب', 'من كبار أصحاب',
    'ثقة ثبت', 'ثقة حافظ', 'ثقة متقن', 'ثقة', 'صدوق يخطئ', 'صدوق',
    'ليس به بأس', 'لا بأس به', 'ما أرى به بأسا', 'ليس بذاك', 'ليس بالقوي',
    'ليس بقوي', 'صالح الحديث', 'محله الصدق', 'مستقيم الحديث',
    'لين الحديث', 'ضعيف', 'متروك', 'كذاب', 'مضطرب', 'يخطئ كثيرا',
    'يخطئ', 'ربما أخطأ', 'سيئ الحفظ', 'تغير حفظه', 'اختلط', 'خالف الناس',
    'لا يدفع', 'حجة', 'منكر الحديث', 'ليس بشيء', 'ليس حديثه بشيء',
    'فيه نظر', 'في حديثه نظر', 'واهي الحديث', 'ذاهب الحديث',
    'يكتب حديثه ولا يحتج به', 'يكتب حديثه', 'لا يكتب حديثه', 'يتكلمون فيه', 'سكتوا عنه', 'شيخ',
]
WEAKENING = {'ليس بذاك', 'ليس بالقوي', 'ليس بقوي', 'لين الحديث', 'ضعيف', 'متروك',
             'كذاب', 'مضطرب', 'يخطئ كثيرا', 'سيئ الحفظ', 'منكر الحديث', 'ليس بشيء',
             'ليس حديثه بشيء', 'فيه نظر', 'في حديثه نظر', 'واهي الحديث',
             'ذاهب الحديث', 'لا يكتب حديثه', 'يتكلمون فيه', 'سكتوا عنه'}
SHUDHUDH = {'خالف الناس'}
PEER_RANK = {'أثبت الناس', 'أوثق الناس', 'من كبار أصحاب', 'ليس من كبار أصحاب'}

RELATOR_TABLE = [
    ('الدوري', 'يحيى', 'يحيى بن معين'),
    ('إسحاق بن منصور', 'يحيى', 'يحيى بن معين'),
    ('أبي خيثمة', 'يحيى', 'يحيى بن معين'),
    ('الطيالسي', 'يحيى', 'يحيى بن معين'),
    ('الميموني', 'يحيى', 'يحيى بن معين'),
    ('ابن المديني', 'يحيى', 'يحيى بن سعيد القطان'),
    (None, 'أبيه', 'أبو حاتم الرازي'),
]
AHMAD_RELATORS = ['المروذي', 'الأثرم', 'صالح', 'عبد الله', 'حنبل', 'أبو طالب',
                  'الميموني', 'مهنا', 'الخلال', 'ابن هانئ']
ANAPHORA = {'أيضا', 'عنه أيضا', 'أيضا عنه'}
ANAPHORA_PREFIX = re.compile(r'^(وقال\s+)?(في موضع آخر|وفي موضع آخر|وفي رواية( أخرى)?|في رواية( أخرى)?)\s*[:،]?\s*')

def canonical_critic(critic, via, seg_ctx):
    if via:
        for vsub, bare, canon in RELATOR_TABLE:
            if bare == critic and (vsub is None or vsub in via):
                return canon
    if critic == 'أبو عبد الله':
        ctx = (via or '') + ' ' + seg_ctx
        if 'الترمذي' in ctx:
            return 'محمد بن إسماعيل البخاري'
        if any(r in ctx for r in AHMAD_RELATORS):
            return 'أحمد بن حنبل'
    return critic

SEG_SPLIT = re.compile(r'(?=(?:^|\s)(?:وقال|قال|وقيل)\s)')
ATTR = re.compile(r'^(?:وقال|قال|وقيل)\s+(.+?)(?:\s*،?\s*عن\s+(.+?))?\s*[:：]\s*(.*)$', re.S)
ATTR_LI = re.compile(r'^(?:وقال|قال)\s+لي\s+(.+?)\s*[:：]\s*(.*)$', re.S)
CLAUSE_SPLIT = re.compile(r'،\s+|؛\s*|\.\s+')

def find_alias(clause, alias_map):
    for teacher, aliases in alias_map.items():
        for a, kind in aliases.items():
            if a not in clause:
                continue
            if not re.search(re.escape(a) + r'(?=[\s،.]|$)', clause):
                continue
            if kind == 'first' and not any(c in clause for c in NARR_CTX):
                continue
            return teacher, a
    return None, None

GOVERN = [r'في غير\s+', r'إلا في\s+', r'حديثه عن\s+', r'أصحاب\s+',
          r'روايته عن\s+', r'في\s+', r'عن\s+']
def governed_alias(clause, alias_map):
    hits = [(t, a) for t, als in alias_map.items() for a in als if a in clause]
    for teacher, a in hits:
        ea = re.escape(a)
        for g in GOVERN:
            if re.search(g + ea + r'(?=[\s،.]|$)', clause):
                return teacher, a
    return None, None

def clause_records(clause, alias_map, last_teacher):
    phrases = [p for p in PHRASES if p in clause]
    any_teacher, _ = find_alias(clause, alias_map)
    if re.search(r'(سمع منه|سمعت منه|لم يسمع|إنما سمع)', clause):
        return [('SAMA', any_teacher or last_teacher, [], 'SAMA_NOTE')]
    teacher, alias = governed_alias(clause, alias_map)
    if teacher:
        ea = re.escape(alias)
        if re.search(r'(في غير|سوى|ما عدا|ما خلا)\s+' + ea, clause):
            return [('GLOBAL_EXCEPT_PAIR', teacher, phrases, 'VERDICT')]
        if re.search(r'إلا في\s+' + ea, clause):
            return [('GLOBAL', None, phrases, 'VERDICT'),
                    ('PAIR', teacher, [], 'EXCEPTION')]
        return [('PAIR', teacher, phrases, 'VERDICT')]
    if 'اختلط' in clause or 'تغير حفظه' in clause or 'بأخرة' in clause:
        return [('TIME', None, phrases, 'VERDICT')]
    return [('GLOBAL', None, phrases, 'VERDICT')]

# ---- (Critic, Phrase) -> Semantic_Token overrides ----
# A GRM bias term shifts a critic's whole scale; it cannot INVERT the order
# of two phrases inside one critic's idiom. Al-Bukhari's فيه نظر / سكتوا عنه
# are fatal in his usage (per al-Dhahabi and Ibn Hajar) but mild for others,
# so the override lives here in stage 1, before any modeling.
SEMANTIC_DEFAULT = {
    'ثقة ثبت': 'POS_STRONG', 'ثقة حافظ': 'POS_STRONG', 'ثقة متقن': 'POS_STRONG',
    'ثقة': 'POS_STRONG', 'حجة': 'POS_STRONG', 'لا يدفع': 'POS_STRONG',
    'صدوق': 'POS_MILD', 'صالح الحديث': 'POS_MILD', 'محله الصدق': 'POS_MILD',
    'مستقيم الحديث': 'POS_MILD', 'ليس به بأس': 'POS_MILD', 'لا بأس به': 'POS_MILD',
    'ما أرى به بأسا': 'POS_MILD', 'يكتب حديثه': 'POS_MILD', 'شيخ': 'POS_WEAK',
    'صدوق يخطئ': 'FIDELITY_NEG', 'يخطئ': 'FIDELITY_NEG', 'ربما أخطأ': 'FIDELITY_NEG',
    'مضطرب': 'FIDELITY_NEG', 'سيئ الحفظ': 'FIDELITY_NEG', 'يخطئ كثيرا': 'FIDELITY_NEG',
    'لين الحديث': 'JARH_MILD', 'ضعيف': 'JARH', 'ليس بذاك': 'JARH',
    'ليس بالقوي': 'JARH', 'ليس بقوي': 'JARH', 'منكر الحديث': 'JARH',
    'فيه نظر': 'JARH_MILD', 'في حديثه نظر': 'JARH_MILD', 'يتكلمون فيه': 'JARH',
    'ليس بشيء': 'JARH_STRONG', 'ليس حديثه بشيء': 'JARH_STRONG',
    'واهي الحديث': 'JARH_STRONG', 'ذاهب الحديث': 'JARH_STRONG',
    'لا يكتب حديثه': 'JARH_STRONG', 'سكتوا عنه': 'JARH_STRONG',
    'متروك': 'FATAL_JARH', 'كذاب': 'FATAL_JARH',
    'خالف الناس': 'SHUDHUDH', 'تغير حفظه': 'TIME_FLAG', 'اختلط': 'TIME_FLAG',
    'أثبت الناس': 'PEER', 'أوثق الناس': 'PEER',
    'من كبار أصحاب': 'PEER', 'ليس من كبار أصحاب': 'PEER_NEG',
    'ذكره في الثقات': 'LISTING_POS', 'ذكره في المجروحين': 'LISTING_NEG',
    'تكلم فيه': 'JARH_MILD', 'احتج به': 'USAGE',
}
SEMANTIC_OVERRIDE = {
    ('BUKHARI', 'فيه نظر'): 'FATAL_JARH',
    ('BUKHARI', 'في حديثه نظر'): 'FATAL_JARH',
    ('BUKHARI', 'سكتوا عنه'): 'FATAL_JARH',
    ('BUKHARI', 'منكر الحديث'): 'FATAL_JARH',
    # Abu Hatim's own tier ladder (via Ibn Abi Hatim's introduction):
    # shaykh = write-and-examine, NOT proof; yuktabu hadithuhu / mahalluhu
    # al-sidq = corroboration-only softness, not endorsement.
    ('ABU_HATIM', 'شيخ'): 'CORROBORATION_ONLY',
    ('ABU_HATIM', 'يكتب حديثه ولا يحتج به'): 'SOFT_WEAK',
    # Ibn Ma'in stated it himself: 'laysa bihi ba's' from him = thiqah.
    ('IBN_MAIN', 'ليس به بأس'): 'POS_STRONG',
    ('IBN_MAIN', 'لا بأس به'): 'POS_STRONG',
    ('IBN_MAIN', 'ما أرى به بأسا'): 'POS_STRONG',
}
def semantic_tokens(critic, phrases):
    key = None
    if critic:
        if 'البخاري' in critic:
            key = 'BUKHARI'
        elif 'أبو حاتم' in critic:
            key = 'ABU_HATIM'
        elif critic.strip() in ('ابن معين', 'يحيى بن معين'):
            key = 'IBN_MAIN'
    clause_has_stronger = any(
        SEMANTIC_DEFAULT.get(p) in ('POS_STRONG', 'POS_MILD')
        for p in phrases if p != 'شيخ')
    out = []
    for p in phrases:
        tok = None
        if key:
            tok = SEMANTIC_OVERRIDE.get((key, p))
        if (key == 'ABU_HATIM' and p == 'شيخ' and clause_has_stronger):
            tok = None  # compound clause: shaykh rides on the stronger term
        out.append(tok or SEMANTIC_DEFAULT.get(p, 'UNKNOWN'))
    return out

SUPER_PATTERNS = [re.compile(r'(أثبت الناس|أوثق الناس|أعلم الناس)\s+(?:في|ب)\s*(\S+(?:\s+\S+)?)')]
PAIR_PATTERNS = [re.compile(r'أثبت في\s+(\S+)\s+من\s+(\S+(?:\s+بن\s+\S+)?)'),
                 re.compile(r'فضل\s+(?:ابن\s+)?(\S+)\s+على\s+(?:ابن\s+)?(\S+)')]

def feeds_of(scope, phrases):
    if any(p in PEER_RANK for p in phrases):
        return 'PEER_RANK'
    if scope == 'PAIR' and any(p in SHUDHUDH for p in phrases):
        return 'SHUDHUDH'
    if scope == 'PAIR' and any(p in WEAKENING for p in phrases):
        return 'DELTA_PAIR'
    return 'GLOBAL_VERDICT'

SAHABI_RE = re.compile(r'(له صحبة|صحابي مشهور|صحابي جليل|أدرك النبي|شهد بدرا|من أصحاب النبي|له رؤية|أسلم يوم الفتح|هاجر إلى النبي)')

def extract_entry(text):
    sec = split_sections(text)
    is_sahabi = bool(SAHABI_RE.search(text[:2000]))
    alias_map = {t: teacher_aliases(t) for t in sec['teachers']}
    segs = [s.strip() for s in SEG_SPLIT.split(sec['rest']) if s and s.strip()]
    # Fuse divided Masa'il turns BEFORE the قال-gate: a فقال/فقيل answer
    # segment does not start with قال, so the gate below would skip it
    # entirely — reattach it to the segment it answers. Then let an
    # unanswered question segment absorb its successor.
    fused = []
    for s in segs:
        if re.match(r'^(فقال|فقيل)\b', s) and fused:
            fused[-1] = fused[-1] + ' ' + s
        else:
            fused.append(s)
    QUESTION = re.compile(r'(سألت|قلت له|قيل له|ذكروا عند|سئل عن)')
    segs2, fi = [], 0
    while fi < len(fused):
        s = fused[fi]
        if QUESTION.search(s) and not any(p in s for p in PHRASES) and fi + 1 < len(fused):
            segs2.append(s + ' ' + fused[fi + 1])
            fi += 2
        else:
            segs2.append(s)
            fi += 1
    segs = segs2
    # Bare attribution stubs (قال البخاري:) are splitter artifacts: the outer
    # critic's predicate lives in the NEXT segment (severed when that segment
    # opened with its own inner attribution trigger). Prepend the stub to its
    # successor so the outer critic stays in the anaphora register — deleting
    # stubs would orphan ~7.5% of verdicts from their critics.
    merged, mi = [], 0
    while mi < len(segs):
        s = segs[mi]
        if (re.match(r'^و?قال\s', s) and len(s) <= 70
                and not any(p in s for p in PHRASES) and mi + 1 < len(segs)):
            merged.append(s + ' ' + segs[mi + 1])
            mi += 2
        else:
            merged.append(s)
            mi += 1
    segs = merged
    tuples, comparatives, sama_notes, failures, bio = [], [], [], [], []
    state = {'critic': None, 'via': None}
    seg_id = 0
    for s in segs:
        if not re.match(r'^(وقال|قال|وقيل)\s', s):
            continue
        seg_id += 1
        # anaphora prefixes inherit the register (في موضع آخر / وفي رواية)
        pm = ANAPHORA_PREFIX.match(s)
        if pm and state['critic']:
            critic, via = state['critic'], state['via']
            quote = s[pm.end():]
            m_li = None
        else:
            m_li = ATTR_LI.match(s)
            if m_li:
                via, critic, quote = None, m_li.group(1).strip(), m_li.group(2).strip()
            else:
                m = ATTR.match(s)
                if not m:
                    failures.append({'seg': s[:400], 'why': 'attribution regex failed'})
                    continue
                first, second, quote = m.group(1).strip(), m.group(2), (m.group(3) or '').strip()
                if second:
                    via, critic = first, second.strip()
                else:
                    via, critic = None, first
            if critic in ANAPHORA or critic.startswith('أيضا'):
                critic, via = state['critic'], state['via']
                if critic is None:
                    failures.append({'seg': s[:400], 'why': 'anaphora, empty register'})
                    continue
            else:
                state = {'critic': critic, 'via': via}
        # Inner terminal-critic precedence: a nested attribution inside the
        # quote (قال الدوري: قال يحيى بن معين: ثقة) rebinds the verdict to the
        # INNER critic; the outer speaker degrades to via. Without this, stub
        # fusion (and ordinary nested quotes) bind the relator as the critic.
        for _ in range(3):
            mq = ATTR.match(quote) if quote.startswith('قال') else None
            ms = re.match(r'^سمعت\s+(.+?)\s+يقول\s*[:：]?\s*(.*)$', quote, re.S)
            inner = None
            if mq:
                inner, q2 = (mq.group(2) or mq.group(1)).strip(), (mq.group(3) or '').strip()
                ivia = mq.group(1).strip() if mq.group(2) else None
            elif ms:
                inner, q2, ivia = ms.group(1).strip(), ms.group(2).strip(), None
            if not inner:
                break
            # bare ambiguous inner names resolve through the outer relator
            if inner in ('يحيى', 'يحيى بن معين') and 'الدوري' in (critic or ''):
                inner = 'يحيى بن معين'
            if not CRITIC_ALT_RE.match(inner) and inner not in CRITIC_REGISTRY:
                break
            if not any(p in q2 for p in PHRASES):
                break
            via = critic if not ivia else ivia
            critic, quote = inner, q2
            state = {'critic': critic, 'via': via}
        # Masa'il direction: '<relator>: sa'alta <authority>' — the asked
        # authority is the critic, the relator is the via.
        if any(r in (critic or '') for r in AHMAD_RELATORS) or 'الدوري' in (critic or ''):
            mq2 = re.search(r'سألت\s+(أحمد|يحيى)\b', quote)
            if mq2 and any(p in quote for p in PHRASES):
                via = critic
                critic = 'أحمد بن حنبل' if mq2.group(1) == 'أحمد' else 'يحيى بن معين'
                state = {'critic': critic, 'via': via}
        critic = canonical_critic(critic, via, s[:90])
        # Direct Q&A attribution: the son asks, the FATHER's verdict it is.
        if 'ابن أبي حاتم' in s[:140] and 'سألت أبي' in s:
            critic, via = 'أبو حاتم', 'عبد الرحمن بن أبي حاتم'
        elif 'عبد الله بن أحمد' in s[:140] and ('سألت أبي' in s or 'سمعت أبي' in s):
            critic, via = 'أحمد بن حنبل', 'عبد الله بن أحمد'
        if any(b in critic for b in BLACKLIST):
            failures.append({'seg': s[:400], 'why': 'blacklist filtered', 'critic': critic})
            continue
        is_comp = False
        for sp in SUPER_PATTERNS:
            cm = sp.search(quote)
            if cm:
                comparatives.append({'type': 'SUPERLATIVE_RANK', 'critic': critic,
                                     'via': via, 'hub_raw': cm.group(2), 'raw': quote[:150],
                                     'bt_expansion': 'synthetic wins vs hub pairwise students, w_sup=1.0'})
                is_comp = True
                break
        if not is_comp:
            for cp in PAIR_PATTERNS:
                cm = cp.search(quote)
                if cm:
                    comparatives.append({'type': 'COMPARATIVE_RANK', 'critic': critic,
                                         'via': via, 'raw': quote[:150], 'match': cm.group(0)})
                    is_comp = True
                    break
        if 'أيهما' in s:
            comparatives.append({'type': 'COMPARATIVE_RANK_QA', 'critic': critic,
                                 'via': via, 'raw': s[:150]})
            is_comp = True
        seg_phrases = []
        last_teacher = None
        for clause in CLAUSE_SPLIT.split(quote):
            clause = clause.strip()
            if len(clause) < 3:
                continue
            for scope, teacher, phrases, kind in clause_records(clause, alias_map, last_teacher):
                if teacher:
                    last_teacher = teacher
                seg_phrases.extend(phrases)
                if kind == 'SAMA_NOTE':
                    sama_notes.append({'critic': critic, 'teacher': teacher, 'raw': clause[:120]})
                    continue
                if not phrases and kind != 'EXCEPTION':
                    continue
                tuples.append({'critic': critic, 'via': via, 'seg': seg_id,
                               'scope_kind': scope, 'scope_teacher': teacher,
                               'phrases': phrases,
                               'semantics': semantic_tokens(critic, phrases),
                               'clause': clause[:130],
                               'feeds': feeds_of(scope, phrases)})
        if not seg_phrases and not is_comp:
            if is_bio_segment(quote):
                bio.append({'critic': critic, 'raw': quote[:130]})
            else:
                failures.append({'seg': s[:400], 'why': 'no lexicon phrase in any clause',
                                 'critic': critic})
    tuples.extend(nonqal_tuples(sec['rest']))
    usage = canonical_usage(sec['rest'])
    return sec, tuples, comparatives, sama_notes, failures, bio, usage

def pool(tuples):
    groups = {}
    for t in tuples:
        key = (t['critic'], t['scope_kind'], t['scope_teacher'], t['feeds'])
        g = groups.setdefault(key, {'critic': t['critic'], 'scope_kind': t['scope_kind'],
                                    'scope_teacher': t['scope_teacher'], 'feeds': t['feeds'],
                                    'phrases': [], 'vias': [], '_segs': set()})
        g['_segs'].add(t.get('seg'))
        g['phrases'].extend(t['phrases'])
        g.setdefault('semantics', []).extend(t.get('semantics', []))
        if t['via']:
            g['vias'].append(t['via'])
    out = []
    for g in groups.values():
        g['n_obs'] = len(g.pop('_segs'))
        out.append(g)
    return out

REF_BOOKS = ['الجرح والتعديل', 'ميزان الاعتدال', 'الكاشف', 'تذهيب التهذيب',
             'تهذيب التهذيب', 'سير أعلام النبلاء', 'تاريخ بغداد', 'ثقات ابن حبان',
             'المجروحين', 'الكامل', 'طبقات ابن سعد', 'تاريخ الإسلام', 'المغني',
             'الديوان', 'خلاصة الخزرجي', 'إكمال مغلطاي', 'التاريخ الكبير',
             'الضعفاء', 'لسان الميزان', 'تقريب التهذيب', 'المعرفة والتاريخ']
def cross_refs(footnotes):
    fn = norm(footnotes or '')
    refs = []
    for b in REF_BOOKS:
        for m in re.finditer(re.escape(b) + r'\s*[:：]\s*([^،.؛]+)', fn):
            refs.append({'book': b, 'ref_raw': m.group(1).strip()[:40]})
    return refs


# ================= v0.5 additions =================
BLACKLIST = ['رسول الله', 'النبي', 'صلى الله عليه وسلم', 'الله تعالى', 'رب العزة']

UNITS = {'واحد':1,'إحدى':1,'احدى':1,'احدي':1,'اثنين':2,'اثنتين':2,'اثنان':2,'ثنتين':2,'اثنتي':2,'ثنتي':2,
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
           'عثمان':(23,35),'علي بن أبي طالب':(35,40)}

_SING_HUND = ('مائة', 'مئة', 'مائه', 'مئه')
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
                    # a skipped alternative unit may carry its own teen tail
                    # (ست عشرة أو سبع عشرة ومئة: the hundred is shared)
                    if cls == 'low' and j < n and toks[j][0] in _TEEN_TAIL:
                        j += 1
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
            if u <= 9 and w not in _TEEN_TAIL and j + 1 < n \
                    and toks[j + 1][0] in _SING_HUND and not toks[j + 1][1]:
                if hund is not None:
                    break
                hund = u * 100; parts += 1; last = 'hundred'; j += 2; continue
            if u <= 9 and w not in _TEEN_TAIL and j + 1 < n \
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
    text = re.sub(r'\s+', ' ', str(text)).strip()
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

DEATH_RE = re.compile(r'(?:^|\s)(?:[وف])?(مات|توفي|قتل|استشهد|هلك)\s+(?:\S+\s+){0,3}?(سنة|عام|في خلافة|بخلافة)\s+([^،.؛]{3,40})')
BIRTH_RE = re.compile(r'(?:^|\s)(?:[وف])?(ولدت|ولد)\s+(?:\S+\s+){0,3}?(سنة|عام|في خلافة)\s+([^،.؛]{3,40})')
CITIES = ['البصرة','الكوفة','واسط','بغداد','الري','دمشق','الشام','مصر','المدينة','مكة',
          'اليمن','نيسابور','مرو','خراسان','حمص','حلب','الأندلس','قرطبة','إشبيلية',
          'الموصل','الرقة','أصبهان','شيراز','بلخ','سمرقند','بخارى','هرات','طوس',
          'جرجان','قزوين','همذان','الدينور','الكوفة','الحيرة','الأنبار','تكريت']

def death_candidates(text):
    """All attributed death-date candidates: [{value, attributed, snippet}].
    Layer 1 wants the epistemic interval, not a crowned winner."""
    out = []
    DECADES = {'العشرين':20,'الثلاثين':30,'الأربعين':40,'الخمسين':50,'الستين':60,'السبعين':70,'الثمانين':80,'التسعين':90}
    for dm in re.finditer(r'(?:^|\s)(?:[وف])?(مات|توفي)\s+(?:\S+\s+){0,4}?(بعد|في حدود|حدود|نحو|قبل)\s+(الثلاثين|الأربعين|الخمسين|الستين|السبعين|الثمانين|التسعين|العشرين)', text):
        base = DECADES[dm.group(3)]
        rel = dm.group(2)
        val = [base + 1, base + 9] if rel == 'بعد' else ([base - 9, base - 1] if rel == 'قبل' else [base - 2, base + 2])
        out.append({'value': val, 'snippet': dm.group(0)[:50]})
    KINSHIP = ('أبوه', 'أخوه', 'جده', 'ابنه', 'أمه', 'زوجته', 'أباه', 'أخاه', 'جدته', 'والده')
    for m in DEATH_RE.finditer(text):
        after_verb = text[m.end():m.end() + 18]
        middle = text[m.start():m.start(3)]
        if any(k in middle for k in KINSHIP) or any(k in after_verb for k in KINSHIP) or 'قبله' in text[m.start():m.end() + 8]:
            continue  # someone else's death (father, brother, "died before him")
        kind, span = m.group(2), m.group(3)
        val = None
        if 'خلافة' in kind:
            ym = re.search(r'(سنة|عام)\s+([^،.؛]{3,30})', span)
            if ym:
                val = parse_year(ym.group(2))
            if val is None:
                for cal, iv in sorted(CALIPHS.items(), key=lambda kv: -len(kv[0])):
                    if cal in span or cal in text[max(0, m.start() - 30):m.end() + 10]:
                        val = [iv[0], iv[1]]
                        break
        else:
            val = parse_year(span)
        if val is not None:
            srcm = None
            back = text[max(0, m.start() - 160):m.start()]
            sm = list(re.finditer(r'(?:قال|وقال)\s+([^:،.]{2,40})', back))
            if sm:
                srcm = sm[-1].group(1).strip()
            out.append({'value': val, 'source': srcm, 'snippet': m.group(0)[:50]})
    return out

def extract_dates(text):
    cands = death_candidates(text)
    death = None
    if cands:
        pts = []
        for c in cands:
            v = c['value']
            pts.extend(v if isinstance(v, list) else [v])
        if len(pts) >= 3:
            med = sorted(pts)[len(pts) // 2]
            pts = [p for p in pts if abs(p - med) <= 25] or pts
        death = [min(pts), max(pts)] if min(pts) != max(pts) else pts[0]
    birth = None
    m = BIRTH_RE.search(text)
    if m:
        kind, span = m.group(2), m.group(3)
        if 'خلافة' in kind:
            for cal, iv in sorted(CALIPHS.items(), key=lambda kv: -len(kv[0])):
                if cal in span:
                    birth = [iv[0], iv[1]]
                    break
        else:
            birth = parse_year(span)
    return death, birth, cands

BIO_HINT = re.compile(r'(مات|توفي|ولد|سنة|خلافة|سكن|نزل|قدم|تحول|كنيته|اسمه|يقال له|مولى|خرج إلى|انتقل)')
def is_bio_segment(quote):
    return bool(BIO_HINT.search(quote))

CRITIC_REGISTRY = ['يحيى بن معين','أحمد بن حنبل','أبو حاتم الرازي','أبو حاتم','أبو زرعة الرازي',
    'أبو زرعة','البخاري','مسلم','النسائي','الدارقطني','ابن حبان','ابن عدي','العجلي',
    'ابن سعد','ابن المديني','علي بن المديني','يحيى بن سعيد القطان','يحيى بن سعيد',
    'عبد الرحمن بن مهدي','شعبة','سفيان الثوري','ابن المبارك','وكيع','أبو داود',
    'الترمذي','ابن خزيمة','ابن أبي حاتم','الذهبي','ابن حجر','المزي','الخطيب',
    'ابن عبد البر','ابن الجوزي','أبو نعيم','الحاكم','البيهقي','ابن شاهين','ابن عمار',
    'يعقوب بن سفيان','الفسوي','ابن أبي شيبة','إسحاق بن راهويه','أبو عوانة','الطبراني']
CRITIC_ALT = '|'.join(re.escape(c) for c in sorted(CRITIC_REGISTRY, key=len, reverse=True))
CRITIC_ALT_RE = re.compile(r'^(?:' + CRITIC_ALT + r')(?:\s|$)')
NONQAL = [
    (re.compile(r'ذكره\s+(?:ابن حبان|أبو حاتم بن حبان)\s+في\s+(?:كتاب\s+)?الثقات'), 'ذكره في الثقات', 'ابن حبان'),
    (re.compile(r'ذكره\s+(?:ابن حبان|أبو حاتم بن حبان)\s+في\s+(?:كتاب\s+)?(?:الضعفاء|المجروحين)'), 'ذكره في المجروحين', 'ابن حبان'),
    (re.compile(r'وثقه\s+(' + CRITIC_ALT + r')'), 'ثقة', None),
    (re.compile(r'ضعفه\s+(' + CRITIC_ALT + r')'), 'ضعيف', None),
    (re.compile(r'تركه\s+(' + CRITIC_ALT + r')'), 'متروك', None),
    (re.compile(r'تكلم فيه\s+(' + CRITIC_ALT + r')'), 'تكلم فيه', None),
]
USAGE_PATTERNS = [
    re.compile(r'(احتج به|استشهد به)\s+(' + CRITIC_ALT + r')'),
    re.compile(r'روى له\s+(البخاري|مسلم|أبو داود|الترمذي|النسائي|ابن ماجه)'),
]
def canonical_usage(rest):
    out = []
    for pat in USAGE_PATTERNS:
        for m in pat.finditer(rest):
            out.append({'compiler': m.group(2) if m.lastindex and m.lastindex >= 2 else m.group(1),
                        'mode': m.group(0)[:40]})
    return out

def nonqal_tuples(rest):
    out = []
    for pat, phrase, fixed_critic in NONQAL:
        for m in pat.finditer(rest):
            critic = fixed_critic or m.group(1)
            out.append({'critic': critic, 'via': None, 'seg': -1,
                        'scope_kind': 'GLOBAL', 'scope_teacher': None,
                        'phrases': [phrase],
                        'semantics': semantic_tokens(critic, [phrase]),
                        'clause': m.group(0)[:130],
                        'feeds': 'GLOBAL_VERDICT', 'source': 'NONQAL'})
    return out
# ================= end v0.5 additions =================

NEG_LINK = re.compile(r'(لم يسمع من|لم يدرك|لم يلق|لم يصح له سماع من)\s+(.{0,40})')

def main():
    chunks = load_book_hybrid(sys.argv[1], sys.argv[2])
    if sys.argv[3] == '--all':
        stats = {'chunks': 0, 'xref_stubs': 0, 'with_sections': 0, 'tuples': 0,
                 'bio_segments': 0, 'death_extracted': 0, 'birth_extracted': 0,
                 'nonqal_tuples': 0, 'blacklist_filtered': 0, 'canonical_usage': 0, 'death_multi': 0,
                 'groups': 0, 'comparatives': 0, 'superlatives': 0, 'sama_notes': 0,
                 'failures': 0, 'entries_with_refs': 0, 'refs_total': 0,
                 'feeds': defaultdict(int), 'scopes': defaultdict(int)}
        garbage = defaultdict(int)
        residue_fh = open('tahdhib_residue.jsonl', 'w', encoding='utf-8')
        with open('tahdhib_stage1_v13_raw.jsonl', 'w', encoding='utf-8') as fh:
            for no, name, text, fn, is_xref in chunks:
                stats['chunks'] += 1
                if is_xref:
                    stats['xref_stubs'] += 1
                    continue
                sec, tuples, comps, sama, failures, bio, usage = extract_entry(text)
                groups = pool(tuples)
                refs = cross_refs(fn)
                death, birth, dcands = extract_dates(text)
                stats['bio_segments'] += len(bio)
                stats['canonical_usage'] += len(usage)
                stats.setdefault('_students', []).append(len(sec['students']))
                stats['death_extracted'] += 1 if death else 0
                stats['death_multi'] += 1 if len(dcands) >= 2 else 0
                stats['birth_extracted'] += 1 if birth else 0
                stats['nonqal_tuples'] += sum(1 for t in tuples if t.get('source') == 'NONQAL')
                stats['blacklist_filtered'] += sum(1 for f in failures if f['why'] == 'blacklist filtered')
                stats['with_sections'] += 1 if sec['has_sections'] else 0
                stats['tuples'] += len(tuples)
                stats['groups'] += len(groups)
                stats['comparatives'] += sum(1 for c in comps if c['type'] != 'SUPERLATIVE_RANK')
                stats['superlatives'] += sum(1 for c in comps if c['type'] == 'SUPERLATIVE_RANK')
                stats['sama_notes'] += len(sama)
                stats['failures'] += len(failures)
                stats['entries_with_refs'] += 1 if refs else 0
                stats['refs_total'] += len(refs)
                for g in groups:
                    stats['feeds'][g['feeds']] += 1
                    stats['scopes'][g['scope_kind']] += 1
                for f in failures:
                    if f.get('critic') and f['why'] != 'blacklist filtered':
                        garbage[f['critic']] += 1
                    if f['why'] != 'blacklist filtered':
                        residue_fh.write(json.dumps({'entry': no, 'critic': f.get('critic'),
                                                     'seg': f['seg']}, ensure_ascii=False) + '\n')
                fh.write(json.dumps({'entry': no, 'is_sahabi': bool(SAHABI_RE.search(text[:2000])), 'header': sec['header'][:120],
                                     'death': death, 'birth': birth, 'death_candidates': dcands,
                                     'teachers_n': len(sec['teachers']),
                                     'students_n': len(sec['students']),
                                     'groups': groups, 'comparatives': comps,
                                     'sama_notes': sama, 'cross_book_refs': refs, 'canonical_usage': usage,
                                     'failures_n': len(failures)},
                                    ensure_ascii=False) + '\n')
        _st = sorted(stats.pop('_students', []))
        stats['students_median'] = _st[len(_st) // 2] if _st else 0
        stats['feeds'] = dict(stats['feeds']); stats['scopes'] = dict(stats['scopes'])
        stats['top_failure_critics'] = sorted(garbage.items(), key=lambda x: -x[1])[:12]
        print(json.dumps(stats, ensure_ascii=False, indent=1))
        return
    for no, name, text, fn, is_xref in chunks:
        if sys.argv[3].translate(AR2EN) == no or sys.argv[3] in name or sys.argv[3] in text[:200]:
            sec, tuples, comps, sama, failures, bio, usage = extract_entry(text)
            death, birth, dcands = extract_dates(text)
            print(json.dumps({'entry': no, 'is_sahabi': bool(SAHABI_RE.search(text[:2000])), 'death': death, 'birth': birth, 'death_candidates': dcands,
                              'bio_segments': len(bio),
                              'header': sec['header'][:240],
                              'teachers_n': len(sec['teachers']),
                              'students_n': len(sec['students']),
                              'raw_tuples': len(tuples), 'pooled_groups': pool(tuples),
                              'comparatives': comps, 'sama_notes': sama,
                              'cross_book_refs': cross_refs(fn),
                              'failures': failures}, ensure_ascii=False, indent=1))
            return
    print('ENTRY NOT FOUND')

if __name__ == '__main__':
    main()
