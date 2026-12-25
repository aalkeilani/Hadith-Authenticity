"""A2b — terminal stratification classifier (revised draft, Claude's proposal for Pax).

Round A2b answers the round-116 verdict on round A2.  What changed is marked «A2b» below:
  1. «يرفعه / يبلغ به / رواية …» at the terminal is an explicit attribution, not hukman;
  2. hukman formulas: the passive is read from the vowels, more wordings are known, and
     «على عهد رسول الله ﷺ» no longer hides an explicit act or word of the Prophet beside it;
  3. the matn is read only up to the next heading or the compiler's or editor's note, and a
     narrator's name repeated in such a note no longer moves the reading there (Ibn Hibban 2925).

Phase-4 scores track, item A2.  Stdlib only, deterministic.

    classify(unit_record) -> {"label": ..., "evidence": {...}}

Labels: MARFU_MUSNAD | MARFU_MURSAL | MARFU_HUKMAN | MAWQUF | MAQTU | UNRESOLVED

unit_record (Pax's fields):
    book, seq, num, balagha, bound_chains (uid lists), terminals ([{uid, tabaqa, med_death,
    companion?}] one per chain), an_subject (parser side field or None),
    speech_frame (Item-4 signal or None)
Optional fields the draft uses when present (the dev sample had speech_frame = null for every
record, so the draft derives its own matn signal from the unit text):
    text            unit body (as the parsers emit it)
    surface_chains  the parsers' surface-name chains, aligned with bound_chains

Design rules (see the round note for the reasoning):
  * Attribution and terminal status are decided separately, then combined:
        Prophetic attribution + Companion terminal  -> MARFU_MUSNAD
        Prophetic attribution + later terminal      -> MARFU_MURSAL
        hukman formula (no explicit attribution)    -> MARFU_HUKMAN
        no attribution + Companion terminal         -> MAWQUF
        no attribution + later terminal             -> MAQTU
  * Any conflict, or a terminal whose status cannot be read, gives UNRESOLVED.  Never guess.
  * Multi-chain units: each chain is labelled; the strongest wins
    (MUSNAD > HUKMAN > MURSAL > MAWQUF > MAQTU); disagreement is flagged.
  * Taqrib grades are never read.  Tabaqa (generation) and death year are used only to decide
    Companion vs later, and to catch impossible bindings.
"""

import re

LABELS = ('MARFU_MUSNAD', 'MARFU_HUKMAN', 'MARFU_MURSAL', 'MAWQUF', 'MAQTU', 'UNRESOLVED')
STRENGTH = {'MARFU_MUSNAD': 5, 'MARFU_HUKMAN': 4, 'MARFU_MURSAL': 3, 'MAWQUF': 2, 'MAQTU': 1}

# --- text normalisation -------------------------------------------------------------------
_HARAKAT = re.compile('[ً-ْٰـ]')
_ALEF = str.maketrans({'أ': 'ا', 'إ': 'ا', 'آ': 'ا', 'ٱ': 'ا', 'ى': 'ي', 'ة': 'ه'})


def norm(s):
    return _HARAKAT.sub('', s or '').translate(_ALEF)


def tokens(s):
    return re.findall(r'[ء-يﷺ]+', norm(s))


def norm_with_map(s):
    """norm(s) and, for each of its characters, the index of the same character in s (A2b)."""
    kept = [i for i, ch in enumerate(s or '') if not _HARAKAT.match(ch)]
    return ''.join(s[i] for i in kept).translate(_ALEF), kept


def words_of(text, t, index, start, end):
    """[(normalised word, the same word as printed with its vowels)] of t[start:end] (A2b)."""
    out = []
    for m in re.finditer(r'[ء-يﷺ]+', t[start:end]):
        a, b = start + m.start(), start + m.end()
        out.append((m.group(), text[index[a]:index[b] if b < len(index) else len(text)]))
    return out


FATHA, DAMMA, KASRA = '\u064e', '\u064f', '\u0650'


def first_vowel(raw, letter=0):
    """The vowel printed on the given letter of a raw word, '' if it has none."""
    seen = -1
    for ch in raw:
        if _HARAKAT.match(ch):
            if seen == letter and ch in (FATHA, DAMMA, KASRA):
                return ch
        else:
            seen += 1
            if seen > letter:
                break
    return ''


# --- Prophetic attribution ------------------------------------------------------------------
PROPHET = ('رسول الله', 'النبي', 'نبي الله', 'رسول الله')
# descriptor constructions that mention the Prophet without attributing anything to him
DESCRIPTOR_HEADS = {norm(w) for w in (
    'زوج', 'مولى', 'مولاة', 'صاحب', 'صاحبة', 'خادم', 'ابن عم', 'عم', 'عمة', 'بنت', 'ابنة', 'ابن',
    'أصحاب', 'ربيب', 'حب', 'كاتب', 'رسول', 'أزواج', 'بيت', 'مسجد', 'منبر', 'حجرة', 'ذمة', 'سنة', 'نعت')}
# A2b: explicit attribution by a formula at the terminal («عن أبي هريرة يرفعه قال: …»)
RAF_ONE = {'يرفعه', 'رفعه', 'ينميه', 'نماه', 'يسنده', 'ياثره'}
RAF_TWO = {('يبلغ', 'به'), ('ينمي', 'به'), ('يرفع', 'الحديث'), ('رفع', 'الحديث'), ('ينمي', 'الحديث'), ('بلغ', 'به')}
RAF_OPEN = {'روايه', 'يرويه'}        # only directly after the name: elsewhere they are plain words
RAF_LEAD = {'قال', 'قالت', 'انه', 'انها', 'كان', 'يقول', 'رضي', 'الله', 'عنه', 'عنها', 'عنهما'}
NEGATIONS = {'لم', 'ولم', 'فلم', 'لا', 'ولا', 'ما', 'وما', 'ليس', 'وليس', 'ليست', 'وليست'}
ERA = re.compile(r'(?:^|(?<= ))(?:[وف]?(?:علي|في|من|منذ) (?:عهد|زمان|زمن|ايام|حياه)|زمن|زمان|ايام) '
                 r'(?:رسول الله|النبي|نبي الله)(?: ﷺ)?(?= |$)'
                 r'|(?:^|(?<= ))ورسول الله(?: ﷺ)? (?:حي|فينا|بين اظهرنا)(?= |$)')
SUNNA_PATTERNS = [re.compile(p) for p in (
    r'(?:^| )[وف]?(?:من السنه|السنه ان|سنه ان|السنه في)(?= |$)',
    r'(?:^| )[وف]?من سنه (?:الصلاه|الحج|الامام)(?= |$)',
    r'(?:^| )[وف]?انما سنه (?:الصلاه|الحج)(?= |$)',
    r'(?:^| )[وف]?(?:هي|انها|ذلك|تلك|هكذا) (?:هي )?السنه(?= |$)',
    r'(?:^| )[وف]?(?:تريد|تصيب|تصيب اليوم|اصبت|اصاب|تركوا) السنه(?= |$)',
    r'(?:^| )[وف]?(?:رغبت|ارغبت|ترغب|اترغب) عن سنه (?:رسول الله|النبي)(?= |$)',
    r'(?:^| )[وف]?(?:هي|انها|تلك|هذه|من|علينا) سنه (?:رسول الله|النبي|نبيكم|نبينا|ابي القاسم)(?= |$)',
)]
PASSIVE_WE = {'امرنا', 'نهينا', 'امرن', 'نهين'}
PASSIVE_THEY = {'امر', 'امروا', 'نهي', 'نهوا', 'رخص', 'يومرن', 'يومرون'}   # Companion terminals only
ECLIPSE = re.compile(r'(?:كسفت|انكسفت|خسفت|انخسفت)')
CONTACT = re.compile(r'(?:^| )(?:سمعت|رايت|صليت مع|كنا مع|كنت مع|قال لي|اتيت|سالت|خدمت|بايعت|دخلت علي)'
                     r' (?:رسول الله|النبي|نبي الله)')
CLOSING = re.compile(r'(?:^| )سمعت(?:ه|ها|هن)? من (?:رسول الله|النبي|نبي الله|نبيكم)')   # said after the matn
# A2b: in a long story the Prophet comes in after word ZONE_TOKENS.  There only a clear verb counts:
# «ليقض بما قضى به رسول الله» and «أصحاب رسول الله» attribute nothing.
LATE = re.compile(r'(?:^| )[وفا]?(?:قال|سمعت|رايت|ار|سالت|سالنا|اتيت|اتيا|ان|امرنا|بعثني|حضرت|كان|الي|مع|يا) '
                  r'(?:رسول الله|نبي الله|النبي|خليلي)(?= |$)')
ZONE_TOKENS = 40          # attribution zone: the matn opening after the terminal's name
CONTACT_TOKENS = 80       # wider window for audition claims (embedded chains)
INCOMPLETE = re.compile(r'ذكر (?:خبر|الخبر|الاخبار|البيان|وصف|الزجر|الامر|اباحه|الاباحه|العله|ما |السبب|نفي|اثبات)')
SCENE_VERDICT = re.compile(r'(?:^| )(?:فقال|قال|فقضي|قضي|فكتب|كتب|فافتاه|افتاه|فامر|فقالت|قالت) (?:له |لها |لهم )?'
                           r'((?:[^ ]+ ){0,3}?[^ ]+)(?: |$)')


def _find_name(t, name, start):
    """Position just after `name` in normalised text t, searching from start; -1 if absent."""
    w = norm(name).split()
    if not w:
        return -1
    variants = [w]
    if w[0] == 'ابو':
        variants.append(['ابي'] + w[1:])           # «أبو سعيد» is written «عن أبي سعيد»
    keys = []
    for v in variants:
        keys += [(' '.join(v), False), (' '.join(v[:2]), True)]
    keys.append((w[-1], False))
    for key, prefix in keys:
        if not key or (key in ('بن', 'ابن', 'ابو', 'ابي', 'عبد') and len(w) > 1):
            continue
        k = t.find(key, start)
        if k >= 0:
            end = k + len(key)
            if prefix and key != ' '.join(w):
                # skip the rest of the name's words
                rest = t[end:].split()
                skip = max(0, len(w) - len(key.split()))
                for r in rest[:skip]:
                    j = t.find(r, end)
                    if j < 0 or j - end > 3:
                        break
                    end = j + len(r)
            return end
    return -1


# A2b: where the matn ends.  Headings open a line; notes are recognised by the book's own wording.
HEADING = re.compile(r'\n\s*(?=(?:ذكر|باب|جماع|كتاب|ابواب) )')
NOTES = {
    'muwatta': re.compile(r'(?:^|(?<=[^ء-ي]))(?:قال (?:يحيي|مالك)(?!\W+لا (?:اعلمه? الا|ادري اعن))|وحدثني (?:عن )?مالك|وسئل مالك|و?سمعت مالكا)(?![ء-ي])'),
    'darimi': re.compile(r'\[?تعليق المحقق|(?:^|(?<=[^ء-ي]))قال ابو محمد(?![ء-ي])'),
    'ibn_khuzayma': re.compile(r'(?:[٠-٩]+ )?قال (?:الالباني|الاعظمي)|(?:^|(?<=[^ء-ي]))قال ابو بكر(?![ء-ي])'),
    'ibn_hibban': re.compile(r'(?:^|(?<=[^ء-ي]))قال ابو حاتم(?![ء-ي])'),
}
ABU_BAKR = re.compile(r'(?<![ء-ي])(?:[وفبل]?اب[يوا] بكر)(?![ء-ي])')
GAP = re.compile(r'(?:\n[^\S\n]*){3,}')     # Ibn Hibban: what follows three line breaks is a piece of another hadith
FAR = 20                  # words skipped before a name that make its match doubtful


def matn_end(text, t, index, pos, book, terminal):
    """Index in t of the first heading or note after pos; len(t) if there is none."""
    ends = [len(t)]
    for m in HEADING.finditer(t, pos):
        # «ذَكَرَ» at a line start is a verb of the matn, «ذِكْرُ» a heading
        if not (t.startswith('ذكر', m.end()) and first_vowel(text[index[m.end()]:index[m.end()] + 8]) == FATHA):
            ends.append(m.start())
            break
    gap = GAP.search(t, pos) if book == 'ibn_hibban' else None
    if gap:
        ends.append(gap.start())
    rx = NOTES.get(book)
    if book == 'muwatta' and norm(terminal) in ('مالك', 'اهل العلم', 'بعض اهل العلم', ''):
        rx = None                       # Malik's own words are the report itself
    note = rx.search(t, pos) if rx else None
    if note and note.group().endswith('ابو بكر') and ABU_BAKR.search(t[:note.start()]):
        note = None                     # Abu Bakr is already in the report: not the compiler's note
    if note:
        ends.append(note.start())
    return min(ends)


_LINK = r'(?<![ء-ي])(?:عن|ان|نا|ثنا|حدثنا|حدثني|اخبرنا|اخبرني|انبانا|سمعت|سمع|قال)[^ء-ي]*'
_MY_FATHER = re.compile(r'(?<![ء-ي])ابي(?=\s*[،,:]|\s+(?:قال|ان|انه|عن|يقول|يحدث)(?![ء-ي]))')


def nearest_name(t, name, start):
    """Position after the nearest full form of the name; _find_name's shortened keys come second.
    Round A2 looked for «أبو هريرة» in the whole unit before «أبي هريرة», so «ثم يقول أبو هريرة»
    after the hadith won over «عن أبي هريرة» in the isnad."""
    n = norm(name)
    ends = []
    forms = [n] + ([case + n[3:] for case in ('ابي', 'ابا')] if n.startswith('ابو ') else [])
    for form in forms:
        k = t.find(form, start) if form else -1
        if k >= 0:
            ends.append((k, k + len(form)))
    if n.startswith('ابن '):                       # also printed «عن بن أبي صعصعة»
        m = re.compile(_LINK + re.escape(n[1:])).search(t, start)
        if m:
            ends.append((m.end() - len(n) + 1, m.end()))
    if n == 'ابيه':
        m = _MY_FATHER.search(t, start)
        if m:
            ends.append(m.span())
    return min(ends)[1] if ends else _find_name(t, name, start)


def locate(t, names, start):
    """Position after the last of names, found in order.  A match more than FAR words ahead is
    dropped when that lets more of the remaining names be found (A2b)."""
    memo = {}

    def best(i, pos):
        if i == len(names):
            return 0, pos
        if (i, pos) in memo:
            return memo[i, pos]
        end = nearest_name(t, names[i], pos)
        options = []
        if end >= 0:
            options.append(best(i + 1, end))
        if end < 0 or len(tokens(t[pos:end])) - len(names[i].split()) > FAR:
            missing, last = best(i + 1, pos)
            options.append((missing + 1, last))
        memo[i, pos] = min(options, key=lambda o: o[0])
        return memo[i, pos]

    return best(0, start)[1]


def read_report(text, terminal_surface, chain=None, book=None):
    """The report itself: from the terminal narrator's name to the matn's end.  The chain's names
    are located in order, so a terminal that shares a word with an earlier link («محمد» after
    «عمر بن محمد») is found at its own place.
    -> words   [(normalised, as printed)] of the report
       rest    every word after the terminal, headings and notes included
       asked   the terminal is the man asked («سألت ابن عباس عن …»)
       broken  the report stops in the middle of a sentence (Ibn Hibban's text has such holes)"""
    t, index = norm_with_map(text)
    m = re.match(r'\s*[٠-٩0-9]+\s*-\s*', t)
    names = list(chain or [])
    if terminal_surface and (not names or names[-1] != terminal_surface):
        names.append(terminal_surface)
    pos = locate(t, names, m.end() if m else 0)
    end = matn_end(text, t, index, pos, book, terminal_surface)
    last = t[pos:end].rstrip()[-1:]
    return {'words': words_of(text, t, index, pos, end),
            'rest': [w for w, _ in words_of(text, t, index, pos, len(t))],
            'asked': bool(re.search(r'(?<![ء-ي])[وف]?سال(?:ت|نا|ته|وا)? [^:،,]*$', t[max(0, pos - 45):pos])),
            'broken': book == 'ibn_hibban' and end < len(t) and bool(re.match(r'[ء-يﷺ،,:]', last))}


def attribution_zone(text, terminal_surface, n=None, chain=None, book=None):
    """The first n words of the report, normalised, as one string."""
    return ' '.join(w for w, _ in read_report(text, terminal_surface, chain, book)['words'][:n or ZONE_TOKENS])


NO_MATN = {norm(w) for w in 'قال قالت قالا يقول تقول عن أن أنه أنها حدثه يحدث أخبره بمثله مثله نحوه بنحوه بهذا الإسناد '
           'الحديث فذكر ذكر فذكره وذكر سواء ح ا وغيره'.split()}


def no_matn(report):
    """A2b: without an attribution, a cut or empty report shows nothing: neither mawquf nor maqtu'."""
    words = report['words']
    if all(w in NO_MATN for w, _ in words):
        return 'no matn of its own after the terminal'
    if words[0][0].endswith('ذكر') and first_vowel(words[0][1], len(words[0][0]) - 3) == KASRA:
        return 'a «ذِكْرُ …» heading is glued to the terminal: no matn in this unit'
    if report['broken']:
        return 'the text breaks off in the middle of the report'
    if INCOMPLETE.search(' '.join(report['rest'][:10])):
        return 'a «ذكر …» heading follows within ten words: the matn is cut short'
    return None


def incomplete(zone):
    """The unit has no matn after the terminal: a glued «ذكر …» heading or a cut name."""
    tk = zone.split()
    if not tk:
        return 'no text after the terminal'
    if tk[0] in ('بن', 'ابن'):
        return 'terminal name cut off in the source («%s …»)' % tk[0]
    if INCOMPLETE.search(' '.join(tk[:10])):
        return 'a «ذكر …» heading follows the terminal: no matn in this unit'
    return None


VERDICT_VERBS = {'فقال', 'قال', 'فقضي', 'قضي', 'فكتب', 'كتب', 'فافتاه', 'افتاه', 'فامر', 'فقالت', 'قالت', 'فقالا', 'قالا'}


def scene_companion_verdict(zone):
    """A Companion's word quoted in the scene («… فقال عمر: ليس ذاك لك», «قال: قال ابن عباس: …»)."""
    tk = zone.split()
    for i, w in enumerate(tk):
        if w not in VERDICT_VERBS:
            continue
        j = i + 1
        while j < len(tk) and tk[j] in ('له', 'لها', 'لهم', 'قال', 'فقال'):
            j += 1
        for k in (4, 3, 2, 1):
            cand = ' '.join(tk[j:j + k])
            if len(tk[j:j + k]) == k and cand in COMPANION_SURFACE:
                return cand
    return None


CHAIN_FRAMES = {'نا', 'ثنا', 'حدثنا', 'اخبرنا', 'حدثني', 'اخبرني', 'انبانا', 'وحدثنا', 'وثنا', 'ونا',
                'واخبرنا', 'واخبرني', 'وحدثني', 'وحدثناه'}


def chain_continues(zone, asked=False):
    """Transmission frames right after the parsed terminal, before any mention of the Prophet:
    the parser stopped early.  After «سألت ابن عباس عن …» (asked) the «عن» opens the question.  («أنا» is left out: outside Ibn Khuzayma it is the pronoun.)"""
    tk = zone.split()[:8]
    for i, w in enumerate(tk):
        if w in ('رسول', 'النبي', 'ﷺ'):
            break
        if w in CHAIN_FRAMES:
            return 'a transmission frame («%s») follows the parsed terminal: the chain continues' % w
    if not asked and tk[:1] == ['عن'] and len(tk) > 1 and tk[1] not in ('رسول', 'النبي'):
        return '«عن %s» follows the parsed terminal: the chain continues' % tk[1]
    return None


MESSENGER = {'رسول', 'ورسول', 'فرسول', 'لرسول', 'برسول'}
PROPHET_WORD = {'النبي', 'والنبي', 'فالنبي', 'للنبي', 'بالنبي'}
YOUR_PROPHET = {'نبيكم', 'نبينا'}         # «أُمِرَ نبيكم», «أمرنا نبينا»; not «بعد نبيكم», «بعم نبيك أو نبينا»
NOT_FROM = {'بعد', 'قبل', 'او', 'عم', 'بعم', 'علي'}


def prophetic_signal(zone):
    """True if the zone attributes speech / action / approval to the Prophet."""
    tk = zone.split()
    for i, w in enumerate(tk):
        prev = tk[i - 1] if i else ''
        nxt = tk[i + 1] if i + 1 < len(tk) else ''
        if w == 'ﷺ':
            # «… رسول الله ﷺ» was judged at the name itself; a bare ﷺ («سيد المسلمين ﷺ») counts
            if prev not in ('الله', *PROPHET_WORD, *YOUR_PROPHET):
                return True
        elif w in PROPHET_WORD or (w == 'نبي' and nxt == 'الله') or (w in MESSENGER and nxt == 'الله'):
            if prev in DESCRIPTOR_HEADS or (i > 1 and ' '.join(tk[i - 2:i]) in DESCRIPTOR_HEADS):
                continue
            return True
        elif w in YOUR_PROPHET and prev not in DESCRIPTOR_HEADS | NOT_FROM:
            return True
        elif w in ('خليلي', 'حبيبي') and prev == 'اوصاني':
            return True
    return False


def _bare(w, known):
    """w without a leading و / ف when that gives a known word."""
    return w if w in known or w[:1] not in ('و', 'ف') else w[1:]


def raf_formula(words):
    """A2b: the formula by which the terminal's report is raised to the Prophet, or None.  It must
    stand at the terminal: «يلقي لها بالا يرفعه الله بها» or «لم يرفعه» is not one."""
    ws = [w for w, _ in words]
    if ('ينمي', 'ذلك') in zip(ws, ws[1:]):       # «لا أعلم إلا أنه ينمي ذلك»: said of the terminal
        return 'ينمي ذلك'
    for i, w in enumerate(ws[:6]):
        nxt = ws[i + 1] if i + 1 < len(ws) else ''
        w = _bare(w, RAF_ONE | {'يبلغ', 'بلغ', 'ينمي', 'يرفع', 'رفع'})
        if w == 'مرفوعا' and not NEGATIONS & set(ws[:i]):
            return w
        if any(x not in RAF_LEAD for x in ws[:i]):
            continue
        if w in RAF_ONE and nxt not in ('الله', 'بعض', 'غير'):
            return w
        if (w, nxt) in RAF_TWO:
            return w + ' ' + nxt
        if w in RAF_OPEN and i == 0 and nxt in ('', 'قال', 'قالت', 'ان', 'انه'):
            return w
    return None


def raf_remark(words):
    """A2b: a remark further on that someone raised the report («قال شعبة: رفعه مرة»).  The text then
    gives two signals, so the unit is not decided."""
    ws = [w for w, _ in words]
    for i, w in enumerate(ws):
        prev, nxt = ws[i - 1] if i else '', ws[i + 1] if i + 1 < len(ws) else ''
        if _bare(w, RAF_ONE) in ('يرفعه', 'رفعه') and prev not in NEGATIONS | {'اذا', 'واذا', 'فاذا'} and nxt != 'الله':
            return True
    return False


def without_era(zone):
    """The zone without «على عهد رسول الله ﷺ»: what is left shows whether he also acts or speaks."""
    return re.sub(' +', ' ', ERA.sub(' ', zone)).strip()


def eclipse_prayer(zone):
    """«كسفت الشمس على عهد رسول الله ﷺ فصلى بالناس»: the one who prays is the Prophet."""
    m = ERA.search(zone)
    if not m or not ECLIPSE.search(zone[:m.start()]):
        return False
    return any(w in ('فصلي', 'فقام') for w in zone[m.end():].split()[:12])


def hukman_formula(words, companion=True):
    """The name of the hukman formula in the report, or None.  «أُمِرَ بلال» and its kind count only
    from a Companion (companion=True) and only when the printed vowels show the passive."""
    ws = [w for w, _ in words]
    zone = ' '.join(ws)
    for rx in SUNNA_PATTERNS:
        m = rx.search(zone)
        if not m:
            continue
        k = len(zone[:m.start()].split())
        n = len(m.group().split())
        year = any(_bare(w, {'السنه', 'سنه'}) in ('السنه', 'سنه') and first_vowel(raw, w.index('سنه')) == FATHA
                   for w, raw in words[k:k + n])
        if m.group().split()[-1] == 'السنه' and ws[k + n:k + n + 1] in (['ان'], ['اذا']):
            year = False                # «من السنة إذا …» whatever the printed vowels
        if not year and not (k and ws[k - 1] in NEGATIONS):
            return 'من السنة'
    for i, (w, raw) in enumerate(words):
        after = ws[i + 1:i + 4]
        if any(a in ('رسول', 'النبي', 'نبي') for a in after):
            continue                    # «أمرنا رسول الله» is an explicit attribution, not hukman
        bare = _bare(w, PASSIVE_WE | PASSIVE_THEY | {'نومر', 'ننهي'})
        vowel = first_vowel(raw, len(w) - len(bare))
        if bare in PASSIVE_WE and vowel != FATHA:
            return 'أمرنا/نهينا'
        if bare in ('نومر', 'ننهي') and vowel != FATHA and any(_bare(x, {'كنا'}) == 'كنا' for x in ws[max(0, i - 3):i]):
            return 'أمرنا/نهينا'
        if (bare, after[:1]) in (('رخص', ['لنا']), ('اوجب', ['علينا'])):
            return 'أمرنا/نهينا'
        if companion and bare in PASSIVE_THEY and vowel == DAMMA:
            return 'أُمِرَ/نُهِيَ/رُخِّصَ'
    return 'على عهد النبي' if ERA.search(zone) else None


# --- terminal status -----------------------------------------------------------------------
ROOT_TABAQA = {'muwatta': 7, 'darimi': 10, 'ibn_khuzayma': 11, 'ibn_hibban': 12}
KNOWN_STUBS = {11018}        # Pax, Item A: the Ata cross-reference stub row
MUBHAM_HEADS = {norm(w) for w in ('رجل', 'امرأة', 'بعض', 'غير', 'شيخ', 'أعرابي', 'نفر', 'ناس', 'أناس')}
ROOT_NAMES = {'muwatta': {norm('مالك')}}
# a short list of very famous Companions, used ONLY to detect bindings that contradict the text
COMPANION_SURFACE = {norm(w) for w in (
    'أبو هريرة', 'عبد الله بن عمر', 'ابن عمر', 'عبد الله بن عباس', 'ابن عباس', 'عائشة',
    'عائشة أم المؤمنين', 'أنس بن مالك', 'أنس', 'جابر بن عبد الله', 'جابر', 'أبو سعيد الخدري',
    'عمر بن الخطاب', 'عمر', 'علي بن أبي طالب', 'علي', 'عبد الله بن مسعود', 'ابن مسعود',
    'أبو موسى الأشعري', 'أبو موسى', 'أبو مسعود', 'أبو مسعود الأنصاري', 'أم سلمة', 'ميمونة',
    'عثمان بن عفان', 'أبو بكر الصديق', 'معاذ بن جبل', 'أبو ذر', 'سعد بن أبي وقاص',
    'عبد الله بن عمرو', 'عبد الله بن عمرو بن العاص', 'أبو الدرداء', 'أبي بن كعب', 'زيد بن ثابت',
    'البراء بن عازب', 'زيد بن خالد الجهني', 'زيد بن خالد', 'تميم الداري', 'فضالة بن عبيد', 'سهل بن سعد', 'سهل بن سعد الساعدي', 'أبو أيوب الأنصاري', 'حذيفة',
    'حفصة', 'أسماء بنت أبي بكر', 'عبد الله بن الزبير', 'المغيرة بن شعبة', 'أبو قتادة',
    'أبو طلحة', 'عمار بن ياسر', 'بلال', 'سلمان', 'عبد الله بن بسر', 'عمران بن حصين')}


def terminal_status(t, surface, book, chain_len, zone, balagha=False, wide_zone=''):
    """-> (status, reasons) with status in companion | later | unknown | conflict."""
    reasons = []
    if t is None:
        return 'unknown', ['no bound terminal']
    if t.get('uid') in KNOWN_STUBS:
        return 'conflict', ['terminal bound to a known cross-reference stub (uid %s)' % t.get('uid')]
    s = norm(surface or '')
    if s and s.split()[0] in MUBHAM_HEADS:
        return 'unknown', ['unnamed terminal «%s»' % surface]
    if s and book in ROOT_NAMES and s in ROOT_NAMES[book] and chain_len == 1 and not balagha:
        return 'author', ['statement of the book\'s root (%s)' % surface]
    comp = t.get('companion')
    tab, md = t.get('tabaqa'), t.get('med_death')
    if comp is True:
        status = 'companion'; reasons.append('companion flag')
    elif comp is False:
        status = 'later'; reasons.append('companion flag = false')
    elif tab == 1:
        status = 'companion'; reasons.append('tabaqa 1')
    elif tab is not None:
        status = 'later'; reasons.append('tabaqa %s' % tab)
    elif md is not None and md <= 100:
        status = 'companion'; reasons.append('no tabaqa, death %s <= 100 (inferred)' % md)
    elif md is not None:
        status = 'later'; reasons.append('no tabaqa, death %s > 100' % md)
    else:
        status = 'unknown'; reasons.append('no tabaqa, no death year')
    if status == 'unknown' and s in COMPANION_SURFACE:
        status = 'companion'; reasons.append('surface name «%s» is a Companion' % surface)
    contact = bool(CONTACT.search(wide_zone or zone))
    if status == 'unknown' and contact:
        status = 'companion'; reasons.append('direct contact with the Prophet in the text')
    elif status == 'later' and contact:
        return 'conflict', reasons + ['an audition of the Prophet in the text: the chain continues past '
                                      'the parsed terminal, or the binding is wrong']
    if status == 'later' and s in COMPANION_SURFACE:
        return 'conflict', reasons + ['surface name «%s» is a Companion; binding looks wrong' % surface]
    if status == 'later' and tab is not None and book in ROOT_TABAQA:
        bound = ROOT_TABAQA[book] - (chain_len - 1) * 0.5
        if tab > bound:
            return 'conflict', reasons + ['tabaqa %s impossible at depth %d (bound %.1f)' % (tab, chain_len, bound)]
    return status, reasons


# --- main ----------------------------------------------------------------------------------
def _chain_label(status, prophetic, hukman):
    if status in ('unknown', 'conflict'):
        return 'UNRESOLVED'
    if status == 'author':
        return 'UNRESOLVED' if prophetic or hukman == 'على عهد النبي' else 'MAQTU'
    if prophetic:
        return 'MARFU_MUSNAD' if status == 'companion' else 'MARFU_MURSAL'
    if hukman:
        return 'MARFU_HUKMAN'
    return 'MAWQUF' if status == 'companion' else 'MAQTU'


def classify(unit):
    chains = unit.get('bound_chains') or []
    terms = unit.get('terminals') or []
    surf = unit.get('surface_chains') or []
    text = unit.get('text') or ''
    an = unit.get('an_subject')
    an_used = bool(an and an.get('appended') and an.get('kind') in ('athar_source', 'kin_named'))
    book = unit.get('book')
    if not chains:
        return {'label': 'UNRESOLVED', 'evidence': {'terminal_uid': None, 'terminal_tabaqa': None,
                'speech_frame': False, 'hukman_formula': None, 'raf_formula': None, 'an_subject_used': an_used,
                'reasons': ['no bound chain']}}
    per = []
    for i, ch in enumerate(chains):
        t = terms[i] if i < len(terms) else None
        s_chain = surf[i] if i < len(surf) else []
        s_term = s_chain[-1] if s_chain else ''
        report = read_report(text, s_term, s_chain, book) if text else {'words': [], 'asked': False}
        words = report['words'][:ZONE_TOKENS]
        zone = ' '.join(w for w, _ in words)
        wide = ' '.join(w for w, _ in report['words'][:CONTACT_TOKENS])
        sf = unit.get('speech_frame')
        if isinstance(sf, dict):
            sf = sf.get('fires')
        if sf is None:
            prophetic, source = (prophetic_signal(zone) or bool(CLOSING.search(wide)), 'text') if text else (False, 'none')
        else:
            prophetic, source = bool(sf), 'pax'
        if text and prophetic and ERA.search(zone) and not (
                prophetic_signal(without_era(wide)) or eclipse_prayer(wide)):
            prophetic = False            # «كنا نفعل على عهد النبي ﷺ»: approval implied, hukman
        frame = prophetic
        raf = raf_formula(words) if not frame else None
        prophetic = frame or bool(raf)   # A2b (round-116 ruling): «يرفعه» is an explicit attribution
        status, reasons = terminal_status(t, s_term, book, len(ch), zone, bool(unit.get('balagha')), wide)
        inc = (incomplete(zone) or chain_continues(zone, report['asked'])) if text else None
        huk = hukman_formula(words, status == 'companion') if not prophetic else None
        if not prophetic and not huk and status in ('companion', 'later') and raf_remark(words):
            status, reasons = 'conflict', reasons + ['a remark says the report was raised to the Prophet, '
                                                     'or the chain continues to a later «يرفعه»']
        if status in ('companion', 'later') and not prophetic and not huk and LATE.search(wide):
            if status == 'companion':
                prophetic = frame = True
            else:
                status, reasons = 'conflict', reasons + ['far into the story someone else reports from the Prophet: '
                                                         'the chain continues past the parsed terminal']
        if text and not inc and not prophetic and not huk:
            inc = no_matn(report)
        if inc and not unit.get('balagha'):
            status, reasons = 'conflict', reasons + [inc]
        if unit.get('balagha') and status in ('companion', 'later') and len(ch) == 1:
            status, reasons = 'unknown', reasons + ['balagh: the bound uid is the root, not the source']
        if unit.get('balagha') and prophetic and status == 'unknown':
            status, reasons = 'later', reasons + ['balagh: the chain is cut before a Companion']
        lab = _chain_label(status, prophetic, huk)
        if source == 'none' and lab in ('MAWQUF', 'MAQTU'):
            lab = 'UNRESOLVED'           # attribution unknown: no Item-4 signal and no text
            reasons = reasons + ['no speech-frame signal and no unit text: attribution cannot be read']
        verdict = scene_companion_verdict(zone) if text and not prophetic and not huk else None
        if verdict and (lab == 'MAQTU' or (lab == 'UNRESOLVED' and unit.get('balagha') and status == 'unknown')):
            lab = 'MAWQUF'
            reasons = reasons + ['the scene reports a Companion\'s verdict («%s»): mawquf on that Companion' % verdict]
        if unit.get('balagha') and lab in ('MAWQUF', 'MAQTU', 'UNRESOLVED') and not prophetic:
            reasons = reasons + ['balagh without a Prophetic frame: not mursal by construction']
        per.append({'label': lab, 'uid': t.get('uid') if t else None, 'tabaqa': t.get('tabaqa') if t else None,
                    'surface': s_term, 'status': status, 'prophetic': frame, 'signal_source': source,
                    'raf': raf, 'hukman': huk, 'reasons': reasons})
    resolved = [p for p in per if p['label'] != 'UNRESOLVED']
    best = max(resolved, key=lambda p: STRENGTH[p['label']]) if resolved else per[0]
    labels = sorted({p['label'] for p in per})
    ev = {'terminal_uid': best['uid'], 'terminal_tabaqa': best['tabaqa'], 'terminal_surface': best['surface'],
          'terminal_status': best['status'], 'speech_frame': best['prophetic'],
          'speech_frame_source': best['signal_source'], 'hukman_formula': best['hukman'],
          'raf_formula': best['raf'],
          'an_subject_used': an_used, 'reasons': best['reasons']}
    if len(labels) > 1:
        ev['chain_conflict'] = labels
    return {'label': best['label'], 'evidence': ev}
