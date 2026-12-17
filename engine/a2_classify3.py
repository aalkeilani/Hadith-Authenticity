"""a2_classify3 (decision 126; review 124 finding 6): a2_classify2 with one change. The guard of
patch 21 / 21b on «على عهد النبي» now also covers the ḥukman formulas «من السنة» and «أمرنا / نهينا».
When the terminal is not a Companion, the formula counts as a Companion's ḥukman only if a Companion is
named in the attribution zone (companion_before_prophet) or quoted as its speaker (quoted_speaker).
Otherwise it is the Successor's own word (Ibn Shihāb: «مضت السنة …»; Makḥūl: «السنة سنتان …»), and the
unit is labelled as his. No new constant. a2_classify2 header follows.

a2_classify2 — A2 terminal stratification classifier, production version for the combined
rescore (decision 122 run-order step 6). It is the round-A2 draft (accepted in round 116) with the
round-116 verdict folded in:
  * Ruling 5: «يرفعه / رفعه / يبلغ به / ينميه / ينمي به / رواية / يرويه» are EXPLICIT Prophetic
    attribution, not hukman. They set the speech frame (-> MUSNAD or MURSAL by the terminal), and
    the formula is recorded in evidence.raf_formula. The draft had folded them into hukman.
  * Ruling item 1 (HUKMAN coverage): a Companion reporting the community's practice in the first
    person plural («كنا نصلي …», «كنا لا نرى …», «كان يعجبنا أن …») is a practice report, hukman,
    also without «على عهد» and also when the practice is oriented to the Prophet. It stays
    Prophetic only when the zone quotes him explicitly («قال رسول الله», «سمعت النبي يقول»).
  * chain_continues() also fires on «عن» + a listed Companion name within the first 12 words of the
    zone, before the Prophet is named: the parser stopped early, so the unit is UNRESOLVED rather
    than a wrong MURSAL / MAQTU (round-A2 note: parser early stops; dev units muwatta|599,
    darimi|784).
  * Verdict item 5 (Ibn Hibban 2925, a speech-frame miss): attribution_zone locates the chain's
    names in order. When a name's own occurrence is hidden («عن١ بن أبي صعصعة»: footnote mark,
    «بن» for «ابن»), it matched the same name in a comment after the matn, and the zone became
    that comment. If the terminal is not found, the search is retried accepting only matches
    within NAME_GAP = 120 characters of the previous name. 2925 is a golden unit, so its golden
    result is no longer held out.
  * Six-Book and Musnad chains come from the regex extractor, which stops at the Successor in
    anna-chains («عن عروة أن عائشة قالت») and in scenes the Successor narrates («قال: لقيت أبا ذر
    … فقال»). A Prophetic zone after a later terminal that names a listed Companion before the
    Prophet is therefore a conflict (UNRESOLVED), not a MURSAL. Not applied to balagh or to
    explicit raf formulas. The Companion-name checks also fold «أبي / أبا» to «أبو» (comp_key);
    a bare «علي» is not taken as the Companion there, because «على» normalises to it.
  * A would-be MURSAL is UNRESOLVED when the chain ends in the double kin «عن أبيه عن جده» (ʿAmr
    b. Shuʿayb, Bahz b. Hakim: which grandfather is meant is the classic open question, and the
    binder picks a Successor), or when the terminal's tabaqa is 6 or later (TAB_NO_COMPANION, Ibn
    Hajar's own definition: these met no Companion, so a Prophetic frame there is a cut chain or a
    namesake binding such as «سهل» -> Sahl b. ʿUthman, tabaqa 10). A single kin term («هشام بن
    عروة عن أبيه») stays with the binder. CONTACT also reads first-person-plural company of the
    Prophet («حججنا / غزونا / أقبلنا / خرجنا مع رسول الله»). Measured on a 20-unit hand sample of
    Six-Book MURSAL before these rules: 6 right, 10 binding errors, 4 chains that continue.
  * Hand sample after the rules above (seed 23): Six-Book MURSAL 3/20 right, Musnad MURSAL 1/10,
    «كنا» HUKMAN 6/15. Fixes, all by rule: Companion names from the data (COMPANION_DATA /
    KUNYA_DATA, see set_companion_names) feed the conflict checks; a would-be MURSAL whose terminal
    name or kunya is borne by a Companion is UNRESOLVED; a kin word («أن أباه حدثهم») before the
    Prophet is a chain that continues; iḥāla («بهذا الإسناد / بمثله / نحوه») at the zone opening is
    UNRESOLVED unless a Companion terminal's own zone is Prophetic; «… من أصحاب النبي» is an
    unnamed Companion; «كنا» counts only in the zone opening (OPENING = 8 tokens), never over the
    Prophet's own speech or command (prophet_speaks), and only for a Companion terminal (a
    Successor's «كنا» is his circle's practice); raf formulas count only in the opening, never
    negated («ولم يرفعه») or as «في رواية».
  * Hand sample after those fixes (seed 31): Six-Book MURSAL 8/20, Musnad MURSAL 2/10, Item-6
    MURSAL 7/10, «كنا» HUKMAN 11/15, other HUKMAN 9/10, raf MUSNAD 8/8, but Six-Book MAWQUF 1/10 and
    MAQTU 3/10 (draft behaviour). Fixes: proclitics no longer hide the Prophet («والنبي», «للنبي»,
    «برسول الله») or a Companion («لأنس», «للزبير»); MAWQUF / MAQTU need no Prophet anywhere in the
    matn (MATN_TOKENS, cut at the next heading / note / isnad), else UNRESOLVED; «باب» right after the
    terminal is a heading, not matn; iḥāla counts anywhere in the opening before the Prophet; an
    unvocalized «أمر / نهى» opening is not called MAWQUF; asbāb al-nuzūl («فنزلت») from a Companion
    is hukman; «على عهد» does not override the Prophet's own quoted speech or answer
    (prophet_speaks, which now skips the salawat and reads dialogue); a non-father kin terminal, or
    «عن أبيه» bound to a man not named as the father, is not called MURSAL; «حدثني أبي» and «علي»
    after a verb are read in the zone; «رواية» counts only right after the terminal; nisbas and
    «زوج …» are trimmed before the name check.
  * Hand sample after those fixes (seed 47): Six-Book MURSAL 3/20, Musnad MURSAL 0/10, Item-6
    MURSAL 8/10, «كنا» HUKMAN 9/15, other HUKMAN 5/10, Six-Book MAWQUF 9/15, Musnad MAWQUF 5/10,
    Six-Book MAQTU 5/10, Musnad MAQTU 1/5, raf MUSNAD 5/5. Fixes: «للنبي» split (a bug of the
    first v2 patch); «أبو القاسم» and «أوصاني خليلي / حبي» name the Prophet; «مرفوعا» is a raf
    formula; the collector's comment («هذا حديث …»), an Ibn Hibban «ذكر» heading, and fewer than
    three words of text are no matn; more iḥāla forms; «لما نزلت» is asbāb; a verb right before
    the Prophet's name (ACTS_BEFORE: «فصلى رسول الله», «فنهانا رسول الله») keeps him the speaker /
    actor against «على عهد» and «كنا»; «شهدت» and «خرج مع» are contact; «X مؤذن / زوج / مولى
    النبي» is a Companion by description. mursal_guard: a MURSAL needs the Prophet named in the
    opening, no named man before him, no transmission frame to another narrator, and a student of
    a later tabaqa than the terminal.
  * Hand sample after those fixes (seed 59): Six-Book MURSAL 12/20, Musnad MURSAL 3/10, Item-6
    MURSAL 10/10, «كنا» HUKMAN 13/15, other HUKMAN 8/10, Six-Book MAWQUF 11/15, Musnad MAWQUF
    4/10, Six-Book MAQTU 5/10, Musnad MAQTU 2/5, raf MUSNAD 4/5. Fixes: spelled-out salawat is
    folded to ﷺ, and after a verb («فقال ﷺ») it names the Prophet, as do «نبيكم / نبينا ﷺ», «قضى
    محمد ﷺ» and «رسول ﷺ» (a dropped «الله»); Ibn Hibban «ذكر …» headings end the zone; «قدمت على
    رسول الله» is contact; «بنت رسول الله» is a Companion by description; a MURSAL is withheld when a
    transmission frame stands in its first 20 tokens, when the Prophet is only in a «ل …» phrase,
    or when the terminal died no earlier than his student (student_death); a surface cut by one
    letter («أبي هرير») is matched; «أمرنا / نهينا» counts only in the opening; «ليس / غير
    مرفوعا» is a negation; «ح» right after the terminal is a taḥwīl; more iḥāla forms.
  * Hand sample (seed 71): Six-Book MURSAL 15/20, Musnad MURSAL 3/10, Item-6 MURSAL 9/10, «كنا»
    HUKMAN 11/15, other HUKMAN 9/10, Six-Book MAWQUF 7/15, Musnad MAWQUF 2/10, Six-Book MAQTU
    6/10, Musnad MAQTU 0/5, raf MUSNAD 5/5. Fixes: a MAWQUF / MAQTU needs a matn with no mention
    of the Prophet at all (PROPHET_MENTION: descriptors, «نبيكم», «يا محمد», Jibrīl) and no iḥāla;
    «قالوا السنة», «كان أصحاب رسول الله …» (Pax item 1) and «عصى الله ورسوله» are hukman; «كنا
    نتحدث» is talk, not practice; «فقال لنا النبي» is his speech; «رفع الحديث» is a raf formula; a
    first-person witness («فأتيته», «فقلت») or «فأخبرني» early in the zone withholds a MURSAL;
    «كنا جلوسا عند», «أنه سأل رسول الله» are contact; «سمع عليا» names ʿAlī; a kin word before a
    Companion name («أبيه ابن مسعود») is that Companion; COMPANION_SURFACE gains the Companions
    the binder sends to later namesakes (the round-A2 binder finding).
  * Hand sample (seed 83): Six-Book MURSAL 14/20, Musnad MURSAL 5/10, Item-6 MURSAL 9/10, «كنا»
    HUKMAN 15/15, other HUKMAN 9/10, Six-Book MAWQUF 11/15, Musnad MAWQUF 2/10, Six-Book MAQTU
    6/10, Musnad MAQTU 0/5, raf MUSNAD 5/5. Fixes: the matn window reads on past «حدثني» and past
    «قال: حدثنا» (a story quoting its source); al-Sindi's notes are cut; «رسوله» and «أمتي» are
    Prophet mentions; a raf note («وهو مرفوع») or a compiler's «مرسل» withholds a MAWQUF / MAQTU; a
    text ending at «قال» has no matn; a MURSAL is withheld when a Companion is named as a source
    («كان أبو هريرة يحدثهما»), when a first person is «معه», when the zone opens «يا رسول الله», or
    when the matn says «يحدث بهذا عن …»; a surface with «=» or a pronoun is not a name; a chain that
    opens and ends on the same name is misparsed; «عمرو جابرا» (two names run together) ends in a
    Companion; a descriptor mention («قدح النبي») does not end the Companion scan.
  * Hand sample (seed 97, e12): Six-Book MURSAL 14/20, Musnad MURSAL 6/10, Item-6 MURSAL 9/10,
    «كنا» HUKMAN 14/15, other HUKMAN 8/10, Six-Book MAWQUF 8/15, Musnad MAWQUF 3/10, Six-Book MAQTU
    7/10, Musnad MAQTU 1/5, raf MUSNAD 5/5. Fixes (patch 20): «أخطأ / أصاب / خالف السنة» and «سنة
    الـX أن» are «من السنة»; «الكتاب مرفوع» is a raf note; «أتانا / جاءنا / زارنا / أتاني / جاءني
    رسول الله» is contact; «فذكر مثل / وذكر مثل» is iḥāla; a MAWQUF / MAQTU is UNRESOLVED when its
    matn opens mid-report («ثم», «ولا», «فيـ…»), is a heading («باب»), a reference tail, a frame
    lead or the compiler's own voice (fragment_note).
  * Hand sample (seed 109, e13): Six-Book MURSAL 14/20, Musnad MURSAL 3/10, Item-6 MURSAL 9/10,
    «كنا» HUKMAN 12/15, other HUKMAN 8/10, Six-Book MAWQUF 5/15, Musnad MAWQUF 6/10, Six-Book
    MAQTU 2/10, Musnad MAQTU 1/5, raf MUSNAD 5/5. Fixes (patch 21, 21b): an unnamed Companion
    before the Prophet («عن أصحاب النبي», «رجلا صحب النبي») withholds a MURSAL (UNNAMED_COMP);
    «على عهد / في زمان النبي» after a non-Companion terminal counts only when a Companion is named,
    or a named man is quoted (quoted_speaker), before it; bare «بمعنى» is iḥāla; «حتى» opens
    mid-report. Patch 21 changes 6 of seed 109's 140 sampled units: 5 wrong labels become
    UNRESOLVED; 1 right ḥukman, lost by 21, is restored by 21b.
Unchanged: rulings 1-4 and 6-8 (already in the draft).
Draft header follows.

A2 — terminal stratification classifier (DRAFT, Claude's proposal for Pax).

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


# --- Prophetic attribution ------------------------------------------------------------------
PROPHET = ('رسول الله', 'النبي', 'نبي الله', 'رسول الله')
# descriptor constructions that mention the Prophet without attributing anything to him
DESCRIPTOR_HEADS = {norm(w) for w in (
    'زوج', 'مولى', 'مولاة', 'صاحب', 'صاحبة', 'خادم', 'ابن عم', 'عم', 'عمة', 'بنت', 'ابنة', 'ابن',
    'أصحاب', 'ربيب', 'حب', 'كاتب', 'رسول', 'أزواج', 'بيت', 'مسجد', 'منبر', 'حجرة', 'ذمة', 'سنة',
    'محمد')}                  # v2: «محمد رسول الله» is a description (Kaʿb: «نجده مكتوبا محمد رسول الله …»)
RAF_FORMULAS = [norm(w) for w in ('يرفعه', 'رفعه', 'يبلغ به', 'ينميه', 'ينمي به', 'رواية', 'يرويه', 'مرفوعا',
                                  'رفع الحديث')]   # v2: «لا أعلمه إلا رفع الحديث»
HUKMAN_PATTERNS = [(name, re.compile(p)) for name, p in (
    ('من السنة', r'(?:^| )(?:من السنه|السنه ان|سنه ان|السنه في|(?:ف|و)?قالوا السنه|(?:ف|و)?قال السنه|(?:ف|و)?قالت السنه|(?:اخطا|اخطات|اخطاتم|اصاب|اصبت|خالف|خالفت|خالفتم) السنه|سنه ال\S+ ان)(?: |$)'),  # v2 patch20
    ('عمل الصحابة', r'^(?:\S+ ){0,2}(?:كان|وكان|ان) اصحاب (?:رسول الله|النبي)(?: |$)'),   # v2, Pax item 1
    ('معصية', r'(?:^| )(?:فقد )?عصي (?:الله ورسوله|ابا القاسم)(?: |$)'),                    # v2
    ('أمرنا/نهينا', r'(?:^| )(?:امرنا|نهينا|كنا نومر|كنا ننهي|امرن|نهين|رخص لنا|اوجب علينا)(?: |$)'),
    ('على عهد النبي', r'(?:^| )(?:علي|في) (?:عهد|زمان|زمن) (?:رسول الله|النبي|نبي الله)'),
    ('كنا نفعل', r'(?:^| )(?:و|ف)?(?:كنا (?:لا )?ن(?!حن |تحدث )[^ ]{2,}|كان يعجبنا)(?: |$)'),
    ('سبب النزول', r'(?:^| )(?:فنزلت|نزلت فيه|نزلت في|نزلت هذه|فانزل الله|وانزل الله|فانزلت|لما نزلت|انزلت)(?: |$)'),  # v2
)]
def prophet_speaks(zone):
    """v2: the Prophet speaks or commands in the zone: a speech / command verb within 10 tokens
    after he is named, or a dialogue «يا رسول الله»."""
    tk = zone.split()
    for i, w in enumerate(tk):
        if w == 'النبي' or (w in ('رسول', 'نبي') and tk[i + 1:i + 2] == ['الله']):
            after = [x for x in tk[i + 1:i + 1 + SPEECH_WINDOW] if x not in SALAWAT]
            prev = tk[i - 1] if i else ''
            if prev in PRON_PREP and i > 1:
                prev = tk[i - 2]         # «فقال لنا النبي ﷺ»
            if tk[i - 1:i] == ['يا'] or (SPEECH_AFTER | DIALOGUE) & set(after) or prev in ACTS_BEFORE:
                return True
    return False


PROCLITIC_PROPHET = {'والنبي': 'و النبي', 'فالنبي': 'ف النبي', 'بالنبي': 'ب النبي', 'كالنبي': 'ك النبي',
                     'للنبي': 'ل النبي', 'ورسول': 'و رسول', 'فرسول': 'ف رسول', 'برسول': 'ب رسول',
                     'لرسول': 'ل رسول', 'كرسول': 'ك رسول', 'ونبي': 'و نبي', 'لنبي': 'ل نبي', 'بنبي': 'ب نبي'}


def split_proclitics(zone):
    """v2: «والنبي / للنبي / برسول الله» -> «و النبي / ل النبي / ب رسول الله», so the Prophet is seen.
    «رسول / نبي» forms split only before «الله». The editor's note («تعليق المحقق …») is cut off."""
    zone = zone.split('تعليق المحقق')[0].split('قال السندي')[0]   # editor's / al-Sindi's notes
    m = INCOMPLETE.search(zone)
    if m and len(zone[:m.start()].split()) >= 10:
        zone = zone[:m.start()]      # an Ibn Hibban «ذكر …» heading ends the matn (nearer: incomplete())
    zone = re.sub(r'صلي الله عليه وسلم', 'ﷺ', zone)
    tk = zone.split()
    out = []
    for i, w in enumerate(tk):
        r = PROCLITIC_PROPHET.get(w)
        nxt = tk[i + 1] if i + 1 < len(tk) else ''
        if r and (r.endswith('النبي') or nxt == 'الله'):
            out.append(r)
        elif w in ('ابو', 'ابا', 'ابي') and nxt == 'القاسم':
            out.append('النبي')        # «قال أبو القاسم ﷺ»
        elif w == 'القاسم' and out and out[-1] == 'النبي' and tk[i - 1] in ('ابو', 'ابا', 'ابي'):
            continue
        elif w == 'رسول' and nxt == 'ﷺ':
            out.append('رسول الله')    # «رسول صلى الله عليه وسلم» (the source dropped «الله»)
        elif w in ('نبيكم', 'نبينا') and nxt == 'ﷺ':
            out.append('النبي')
        elif w == 'محمد' and nxt == 'ﷺ' and i and (tk[i - 1] in ACTS_BEFORE or tk[i - 1] in ('ان', 'عن')):
            out.append('النبي')        # «قضى محمد ﷺ»
        elif w == 'ﷺ' and i and tk[i - 1] in (SPEECH_AFTER | ACTS_BEFORE):
            out.append('النبي')        # «فقال ﷺ: …» (salawat after a verb, no name)
        elif w in ('خليلي', 'حبي') and i and tk[i - 1] in ('اوصاني', 'حدثني', 'سمعت', 'قال', 'اخبرني', 'عهد'):
            out.append('النبي')        # «أوصاني خليلي / حبي»
        else:
            out.append(w)
    return ' '.join(out)


def matn_window(zone_long):
    """v2: the matn up to the next heading, editor's note or isnad."""
    out = []
    for w in zone_long.split():
        if w in MATN_END and out and out[-1] not in QUOTE_VERBS:
            break
        out.append(w)
    return ' '.join(out)


def unvocalized_command(zone):
    """v2: «أُمر بلال …», «نُهي عن …» at the opening: unvocalized, active (the Companion's own act)
    and passive (hukman) cannot be told apart."""
    tk = zone.split()[:4]
    for i, w in enumerate(tk):
        if w in ('امر', 'نهي') and not set(tk[i + 1:i + 3]) & {'رسول', 'النبي', 'نبي'}:
            return 'unvocalized «%s» at the opening: passive (hukman) or active cannot be told' % w
    return None


PROPHET_QUOTE = re.compile(r'(?:^| )(?:قال|يقول|فقال|سمعت|سمعنا) (?:رسول الله|النبي|نبي الله)(?: |$)'
                           r'|(?:^| )(?:رسول الله|النبي|نبي الله) (?:ﷺ )?(?:قال|يقول|فقال)(?: |$)')
CONTACT = re.compile(r'(?:^| )(?:سمعت|رايت|صليت مع|كنا مع|كنت مع|قال لي|اتيت|سالت|خدمت|بايعت|دخلت علي'
                     r'|حججنا مع|غزونا مع|اقبلنا مع|خرجنا مع|سافرنا مع|صلينا مع|صليت خلف|صلينا خلف'  # v2: first-person plural
                     r'|شهدت|شهدنا|خرج مع|غزا مع|حج مع|سافر مع|قدمت علي|قدمنا علي'  # v2: witness, own company
                     r'|كنا جلوسا عند|كنا جلوسا مع|كنا قعودا عند|كنا عند|كنت عند|جلسنا عند|جلست عند'
                     r'|انه سال|انها سالت|انه اتي|انها اتت|انه سمع|انها سمعت'
                     r'|اتانا|جاءنا|زارنا|اتاني|جاءني)'  # v2 patch20: first-person visit
                     r' (?:رسول الله|النبي|نبي الله)')
KIN_TERMS = {'ابيه', 'جده', 'عمه', 'خاله', 'امه', 'جدته', 'ابي', 'ابيها', 'جدها', 'امها', 'عمها', 'خالها'}  # v2
ZONE_TOKENS = 40          # attribution zone: the matn opening after the terminal's name
NAME_GAP = 120            # v2 retry: max characters between consecutive chain names
TAB_NO_COMPANION = 6      # v2: Ibn Hajar's tabaqa 6 and later met no Companion (Taqrib, muqaddima)
OPENING = 8               # v2: the zone opening, where a terminal's own formula stands
FRAME_WORDS = {'قال', 'يقول', 'حدثه', 'حدثني', 'حدثنا', 'يحدث', 'عن', 'ان', 'انه', 'انها', 'قالت', 'سمعت', 'اخبره',
               'اخبرني', 'حديث', 'يذكر', 'ذكر', 'نحوه', 'مثله', 'يخبر'}
ZONE_KIN = {'اباه', 'ابيه', 'جده', 'عمه', 'اخيه', 'امه', 'ابيها', 'امها', 'جدها', 'عمته', 'خالته',
            'اباها', 'ابوه', 'ابوها', 'اخاه', 'اخوه', 'جدي', 'عمي'}
KIN_ABI_NEXT = {'ان', 'انه', 'انها', 'قال', 'يقول', 'عن', 'حدثه', 'حدثني', 'كان', 'يحدث', 'اخبرني', 'يذكر'}
KIN_ABI_PREV = {'حدثني', 'اخبرني', 'سمعت', 'حدث', 'وحدثني', 'فحدثني', 'كان', 'فدعاه'}
ALI_PREV = {'حدثنا', 'فحدثنا', 'حدثني', 'قال', 'فقال', 'وقال', 'سمعت', 'عن', 'ان', 'خطبنا', 'سالت', 'اتيت', 'نشد', 'سئل',
            'سمع',
            'خطب', 'فخطب', 'قام', 'فقام',
            'رايت', 'فقال له', 'اخبرني', 'سالنا'}
NON_FATHER_KIN = {'عمه', 'امه', 'امها', 'جدته', 'خالته', 'عمته', 'اخيه', 'خاله', 'عمها', 'خالها'}
MATN_TOKENS = 400         # v2: the whole matn, for the «no Prophet anywhere» test of MAWQUF / MAQTU
MATN_END = {'باب', 'تعليق', 'وحدثني', 'وحدثنا', 'حدثنا', 'اخبرنا', 'وحدثناه'}   # v2: not «حدثني أبي» inside a story
QUOTE_VERBS = {'قال', 'فقال', 'قالت', 'فقالت', 'يقول', 'ثم'}     # «… قال: حدثنا ابن مسعود …» is in the story
SPEECH_WINDOW = 25        # v2: prophet_speaks looks this far after the Prophet is named
SALAWAT = {'صلي', 'الله', 'عليه', 'وسلم', 'ﷺ'}
PRON_PREP = {'لنا', 'لي', 'له', 'لها', 'لهم', 'علينا', 'الينا', 'اليهما', 'اليهم', 'اليه', 'اليها', 'عليهم',
             'عليها', 'عليه', 'بنا', 'بهم'}   # v2: «فقال لنا رسول الله», «فخرج إليهما رسول الله»
FIRST_PERSON = {'فقلت', 'قلت', 'فاتيته', 'اتيته', 'سالته', 'فسالته', 'فاتيت', 'لقيته', 'فلقيته'}   # v2
# v2: any mention of the Prophet, descriptors included («حجرة النبي», «نبيكم», «يا محمد», Jibrīl)
PROPHET_MENTION = re.compile(r'(?:^| )(?:النبي|رسول الله|نبي الله|ﷺ|نبيكم|نبينا|نبيه|يا محمد|جبريل|و?رسوله'
                             r'|امتي)(?: |$)')    # «أمتي»: only the Prophet says «my community»
RAF_NOTE = re.compile(r'(?:^| )(?:(?:وهو|هو|الكتاب) مرفوع|(?:(?!لم |ولم |لا |ما |فلم )\S+ )(?:يرفعه|رفعه|ينميه|مرفوعا|رفع الحديث))(?: |$)')
WITH_HIM = re.compile(r'(?:^| )(?:وانا|انا|ونحن|نحن|كنت|كنا) معه(?: |$)')
SOURCE_VERBS = {'يحدث', 'يحدثهما', 'يحدثه', 'يحدثنا', 'حدثني', 'حدثه', 'حدثنا', 'اخبرني', 'اخبره', 'يرويه',
                'يرفعه', 'رفعه'}
SAME_SOURCE = re.compile(r'يحدث (?:بهذا|بذلك|بمثل هذا)(?: الحديث)? عن')
JUNK_SURFACE = {'ذلك', 'هذا', 'ما', 'احد', 'من', 'هو'}
NASAB_HEADS = {'بن', 'بنت', 'ابن', 'ابو', 'ابي', 'ابا', 'ام', 'عبد'}
DIALOGUE = {'سالته', 'فسالته', 'سالنا', 'فسالنا', 'سالناه', 'فسالناه', 'فقلت', 'قلت'}
SPEECH_AFTER = {'قال', 'فقال', 'يقول', 'فيقول', 'نهي', 'فنهي', 'نهانا', 'فنهانا', 'امر', 'فامر',
                'امرنا', 'فامرنا', 'قضي', 'فقضي', 'وقال', 'ويقول', 'وامر', 'ونهي'}
# v2: a verb right before the Prophet's name makes him the speaker / actor («فنهانا رسول الله»,
# «فصلى رسول الله», «كان رسول الله …»)
ACTS_BEFORE = {'قال', 'فقال', 'وقال', 'يقول', 'نهي', 'فنهي', 'ونهي', 'نهانا', 'فنهانا', 'امر', 'فامر', 'وامر',
               'امرنا', 'فامرنا', 'قضي', 'فقضي', 'صلي', 'فصلي', 'وصلي', 'قام', 'فقام', 'وقام', 'خطب', 'فخطب',
               'وخطب', 'خرج', 'فخرج', 'دخل', 'فدخل', 'كان', 'وكان', 'فكان', 'اتي', 'فاتي', 'جعل', 'فجعل',
               'توضا', 'فتوضا', 'رفع', 'فرفع', 'ثبت', 'وثبت', 'اخذ', 'فاخذ', 'ركع', 'فركع', 'سجد', 'فسجد',
               'بعث', 'فبعث', 'كتب', 'فكتب', 'اعطي', 'فاعطي', 'مر', 'فمر', 'رخص', 'فرخص', 'لعن', 'فلعن'}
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


def attribution_zone(text, terminal_surface, n=None, chain=None):
    """The words that follow the terminal narrator's name in the unit text (the matn opening).
    The chain's names are located in order, so a terminal that shares a word with an earlier
    link («محمد» after «عمر بن محمد») is found at its own place."""
    n = n or ZONE_TOKENS
    t = norm(text)
    t = re.sub(r'^\s*[٠-٩0-9]+\s*-\s*', '', t)
    pos = 0
    names = list(chain or [])
    if terminal_surface and (not names or names[-1] != terminal_surface):
        names.append(terminal_surface)
    start = pos
    term_found = False
    for k, nm in enumerate(names):
        e = _find_name(t, nm, pos)
        if e >= 0:
            pos = e
            term_found = k == len(names) - 1
    if not term_found and names:
        # v2: a name was matched past the matn (a glued footnote mark or «بن» for «ابن» hid its
        # own occurrence, and a later comment repeats it), so the terminal was never found. Retry,
        # accepting only matches close to the previous name.
        pos = start
        for nm in names:
            e = _find_name(t, nm, pos)
            if e >= 0 and e - pos <= NAME_GAP:
                pos = e
    return ' '.join(tokens(t[pos:])[:n])


def incomplete(zone):
    """The unit has no matn after the terminal: a glued «ذكر …» heading or a cut name."""
    tk = zone.split()
    if not tk:
        return 'no text after the terminal'
    if tk[0] in ('بن', 'ابن'):
        return 'terminal name cut off in the source («%s …»)' % tk[0]
    if ' '.join(tk[:3]).startswith('هذا حديث') or ' '.join(tk[1:4]).startswith('هذا حديث'):
        return 'the collector\'s comment («هذا حديث …») follows the terminal: no matn here'
    content = [w for w in tk[:12] if w not in FRAME_WORDS]
    if len(content) < 3:
        return 'fewer than three words of text after the terminal: no matn here'
    if 'باب' in tk[:2]:
        return 'a chapter heading («باب …») follows the terminal: no matn in this unit'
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
                'فحدثنيه', 'فحدثني', 'حدثنيه', 'فاخبرني'}   # v2


def chain_continues(zone):
    """Transmission frames right after the parsed terminal, before any mention of the Prophet:
    the parser stopped early.  («أنا» is left out: outside Ibn Khuzayma it is the pronoun.)"""
    if zone.split()[:1] == ['ح']:
        return 'a taḥwīl («ح») follows the parsed terminal: the chain continues'
    tk = zone.split()[:12]
    for i, w in enumerate(tk):
        if w in ('رسول', 'النبي', 'ﷺ'):
            break
        if w in CHAIN_FRAMES:
            return 'a transmission frame («%s») follows the parsed terminal: the chain continues' % w
    if tk[:1] == ['عن'] and len(tk) > 1 and tk[1] not in ('رسول', 'النبي'):
        return '«عن %s» follows the parsed terminal: the chain continues' % tk[1]
    # v2: «عن» + a Companion's name a few words on, before the Prophet is named
    # (comp_key folds «أبي / أبا» to «أبو», as the name list is nominative)
    # («… أنها أخبرته، عن أم سلمة», «… وكان مرضيا من أهل المدينة عن أبي أيوب»)
    tk = zone.split()[:12]
    for i, w in enumerate(tk):
        if w in ('رسول', 'النبي', 'ﷺ'):
            break
        if w != 'عن':
            continue
        nxt = ['ابو' if x == 'ابي' else x for x in tk[i + 1:i + 5]]
        for k in (4, 3, 2, 1):
            cand = ' '.join(nxt[:k])
            if len(nxt) >= k and is_companion_name(cand):
                return '«عن %s» follows the parsed terminal: the chain continues to a Companion' % cand
    return None


IHALA = re.compile(r'(?:^| )(?:بهذا الاسناد|بهذا الحديث|باسناده|باسناد|بمثله|بمثل|مثله|بنحوه|نحوه|بمعناه'
                   r'|وساق الحديث|فذكر الحديث|وذكر الحديث|فذكر نحوه|فذكر مثله|فذكره|وساقه|وساقوا الحديث'
                   r'|ساق الحديث|بمعني حديث|بمعني|مثل حديث|نحو حديث|بمثل حديث|ذكر مثل|فذكر مثل|وذكر مثل|نحوا من حديث|فذكر معناه|معناه'
                   r'|بنحو|نحوا)(?: |$)')


REF_TAIL = re.compile(r'(?:^| )(?:مثل|نحو|بمثل|بنحو) (?:ذلك|هذا)(?: الحديث)?\s*$')   # v2 patch20
FRAME_LEAD = re.compile(r'^(?:(?:انه|انها|ان) )?(?:(?:قال|قالت|يقول|تقول|فقال|فقالت)[:]? )?')
FRAGMENT_OPEN = re.compile(r'^(?:ثم|وثم|ولا|حتي|ف[يتن]\S{3,})(?: |$)')   # patch21: «حتى»
HEADING_OPEN = re.compile(r'^(?:كتاب \S+ )?باب(?: |$)')
COMPILER_VOICE = re.compile(r'(?:^| )(?:و?سالت محمد بن اسماعيل|و?سالت محمدا|قال ابو عيسي|قال ابو داود'
                            r'|قال ابو عبد الرحمن)(?: |$)')


def fragment_note(zone, matn):
    """v2 patch20: the text read as this unit's matn is not a whole report of the terminal's own."""
    z = FRAME_LEAD.sub('', zone, count=1)
    if REF_TAIL.search(matn) and len(matn.split()) <= 25:
        return 'a short unit that ends on a reference («%s»): the text is defined elsewhere' % REF_TAIL.search(matn).group().strip()
    if FRAGMENT_OPEN.match(z):
        return 'the matn opens mid-report («%s»): a fragment of a longer narrative' % z.split()[0]
    if HEADING_OPEN.match(z):
        return 'a book / chapter heading follows the terminal: no matn of his'
    if COMPILER_VOICE.search(' '.join(zone.split()[:OPENING + 4])):
        return 'the compiler\'s own voice («%s»): a note, not a report' % COMPILER_VOICE.search(' '.join(zone.split()[:OPENING + 4])).group().strip()
    return None


def ihala(zone):
    """v2: «بهذا الإسناد / بمثله / نحوه» right after the terminal: the chain and matn are those of
    the unit referred to; this unit's own text cannot be read."""
    op = ' '.join(zone.split()[:OPENING + 8])
    m = IHALA.search(op)
    if not m:
        return None
    before = op[:m.start()].split()
    if 'النبي' in before or any(before[j] in ('رسول', 'نبي') and before[j + 1:j + 2] == ['الله'] for j in range(len(before))):
        return None                  # the attribution is read before the reference («أن رسول الله … فذكره»)
    return 'iḥāla («%s»): the chain and matn are the referenced unit\'s' % m.group(0).strip()


def comp_key(s):
    """Fold a surface name for the Companion list: «أبي / أبا» -> «أبو», accusative «أنسا» -> «أنس»."""
    w = re.sub(r'[^\w\s]', ' ', s).split()
    if w and w[0] in ('ابي', 'ابا'):
        w[0] = 'ابو'
    if len(w) == 1 and len(w[0]) >= 4 and w[0].endswith('ا') and (w[0][:-1] in COMPANION_SURFACE
                                                                  or w[0][:-1] in COMPANION_DATA):
        w[0] = w[0][:-1]
    return ' '.join(w)


# v2: Companion names from the data, set by the driver (set_companion_names); empty = hand list only.
# COMPANION_DATA: «ism b. father» from the headers of ksc rows with is_sahabi, and terminal surfaces
# that the binder binds to a Companion in more than half of >= 3 occurrences (its own majority).
# KUNYA_DATA: «Abu / Umm X» kunyas that open an is_sahabi header; ambiguous (al-Hasan al-Basri is
# also Abu Saʿid), so they only block a MURSAL, never make a terminal a Companion.
COMPANION_DATA = set()
KUNYA_DATA = set()


def set_companion_names(names, kunyas=()):
    COMPANION_DATA.clear(); COMPANION_DATA.update(names)
    KUNYA_DATA.clear(); KUNYA_DATA.update(kunyas)


def is_companion_name(s, kunya=False, trim=True):
    w = comp_key(s).split()
    while w:
        k = ' '.join(w)
        if k in COMPANION_SURFACE or k in COMPANION_DATA or (kunya and k in KUNYA_DATA):
            return True
        if not trim:
            return False
        if len(w) >= 2 and any(' '.join(w[:-1] + [w[-1] + x]) in COMPANION_SURFACE | COMPANION_DATA for x in ('ه', 'ي')):
            return True                  # a surface cut by one letter («أبي هرير», «أبي موس»)
        if len(w) > 1 and w[0] in (KIN_TERMS | ZONE_KIN) and is_companion_name(' '.join(w[1:]), kunya, trim):
            return True                  # «أبيه ابن مسعود»: the kin word glosses a named Companion
        # v2: drop a trailing nisba («زيد بن ثابت الأنصاري») or «زوج …» («عائشة زوج النبي»)
        if len(w) > 2 and w[-1].startswith('ال'):
            w = w[:-1]
        elif 'زوج' in w[1:]:
            w = w[:w.index('زوج', 1)]
        else:
            return False
    return False


PERSON_HEADS = {'ابو', 'ابا', 'ابي', 'ام', 'ابن'}
DESC_COMPANION = {'زوج', 'مولي', 'مولاه', 'مؤذن', 'موذن', 'خادم', 'صاحب', 'ربيب', 'كاتب', 'بنت', 'ابنه'}
MURSAL_FRAMES = {'حدثني', 'اخبرني', 'حدثنا', 'اخبرنا', 'سمعت', 'انبانا', 'ثنا', 'نا', 'فحدثني', 'فحدثنيه',
                 'فاخبرني', 'واخبرني', 'وحدثني'}


def first_prophet(tk):
    for i, w in enumerate(tk):
        if w == 'النبي' or (w in ('رسول', 'نبي') and tk[i + 1:i + 2] == ['الله']):
            if (tk[i - 1] if i else '') in DESCRIPTOR_HEADS:
                continue
            return i
    return None


def named_person(tk):
    """A named man in tokens tk: «X بن Y», a kunya «أبو / أم X», «ابن X». Returns the name or None."""
    for i, w in enumerate(tk):
        if w in ('بن', 'بنت') and 0 < i < len(tk) - 1:
            return ' '.join(tk[i - 1:i + 2])
        if w in PERSON_HEADS and i + 1 < len(tk) and tk[i + 1] not in ('النبي', 'رسول', 'القاسم') and \
                not (w == 'ابي' and (tk[i + 1] in KIN_ABI_NEXT or tk[i + 1].startswith('و'))):
            return ' '.join(tk[i:i + 2])
    return None


SPEECH_VERBS = {'فقال', 'قال', 'يقول', 'فقالت', 'قالت', 'تقول', 'فيقول'}


def quoted_speaker(tk):
    """v2 patch21b: a named man who speaks before the first Prophet mention («سألت رافع بن خديج …
    فقال …»). Returns the name or None."""
    end = first_prophet(tk)
    for j in range(1, end if end is not None else len(tk)):
        if tk[j] in SPEECH_VERBS:
            who = named_person(tk[:j])
            if who:
                return who
    return None


UNNAMED_COMP = re.compile(r'(?:^| )(?:(?:اصحاب|صاحب|صحب|اصحابه) (?:النبي|رسول الله|نبي الله)'
                          r'|(?:رجل|رجلا|رجال|بعض) من اصحاب)(?: |$)')   # v2 patch21


def mursal_guard(zone, t, matn=''):
    """v2: a MURSAL claim needs the Successor to open with the Prophet. Returns a reason to
    withhold it, or None: the Prophet is named only after a scene (OPENING); a named man reports
    before him; a transmission frame inside the zone hands the matn to another narrator; the
    terminal is no older than his student (student_tabaqa <= tabaqa: a Companion bound to a
    namesake)."""
    tk = zone.split()
    fp = first_prophet(tk)
    if fp is None or fp > OPENING:
        return 'the Prophet is named only after a scene: not the terminal\'s own mursal'
    who = named_person(tk[:fp])
    if who:
        return 'a named man («%s») reports before the Prophet: not the terminal\'s own mursal' % who
    m = UNNAMED_COMP.search(' '.join(tk[:fp + 2]))
    if m:   # v2 patch21
        return 'an unnamed Companion («%s») stands before the Prophet: the chain is connected' % m.group().strip()
    if fp and tk[fp - 1] == 'ل':
        return 'the Prophet is mentioned in a phrase («ل %s»), not quoted' % tk[fp]
    if tk[:1] == ['يا'] or tk[:2] == ['قال', 'يا']:
        return 'the zone opens with an address to the Prophet: a fragment, or a Companion\'s own dialogue'
    if WITH_HIM.search(' '.join(tk[:25])):
        return 'a first-person companion of the Prophet («%s») speaks in the zone' % WITH_HIM.search(' '.join(tk[:25])).group().strip()
    src = companion_source(tk[:40])
    if src:
        return 'a Companion («%s») is named as the source in the zone: the report is his' % src
    if SAME_SOURCE.search(matn):
        return 'the matn names the source of this text («%s»): the chain continues' % SAME_SOURCE.search(matn).group()
    fpw = [w for w in tk[:25] if w in FIRST_PERSON]
    if fpw:
        return 'a first-person witness («%s») speaks in the zone: the report is his, not the terminal\'s mursal' % fpw[0]
    for i, w in enumerate(tk[:20]):
        if w in MURSAL_FRAMES:
            return 'a transmission frame inside the zone («%s»): the matn comes through another narrator' % w
    st, tb = (t or {}).get('student_tabaqa'), (t or {}).get('tabaqa')
    if st is not None and tb is not None and st <= tb:
        return 'the terminal (tabaqa %s) is no older than his student (tabaqa %s): a Companion bound to a namesake?' % (tb, st)
    sd, td = (t or {}).get('student_death'), (t or {}).get('med_death')
    if sd is not None and td is not None and td >= sd:
        return 'the terminal (d. %s) died no earlier than his student (d. %s): a Companion bound to a namesake?' % (td, sd)
    return None


def companion_source(tk):
    """v2: a Companion named and followed by a transmission verb («كان أبو هريرة يحدثهما …»)."""
    for i in range(len(tk)):
        if (tk[i - 1] if i else '') in NASAB_HEADS:
            continue
        for k in (3, 2, 1):
            if i + k > len(tk) or tk[i + k:i + k + 1] in (['بن'], ['بنت']):
                continue
            cand = comp_key(' '.join(tk[i:i + k]))
            if cand == 'علي':
                continue
            if is_companion_name(cand, kunya=k == 2, trim=False) and set(tk[i + k:i + k + 3]) & SOURCE_VERBS:
                return cand
    return None


def father_mismatch(prev_tokens, t):
    """v2: «A بن B عن أبيه» bound to a row whose name does not start with B."""
    if not t or not t.get('name') or 'بن' not in prev_tokens[:-1]:
        return False
    j = prev_tokens.index('بن') + 1
    want = prev_tokens[j:j + 2] if prev_tokens[j] in ('عبد', 'ابي', 'ابو') else prev_tokens[j:j + 1]
    got = t['name'].split()[:len(want)]
    fold = lambda x: ['ابو' if y in ('ابي', 'ابا') else y for y in x]
    return fold(want) != fold(got)


def companion_before_prophet(zone):
    """v2: a listed Companion is named in the zone before the Prophet is («… أن عائشة قالت: قال
    رسول الله», «قال: لقيت أبا ذر … فقال: قال رسول الله»). After a later terminal this is an
    anna-chain or a scene narrated by the Successor: the report reaches the Prophet through that
    Companion, not as the Successor's own mursal. Returns the Companion's name or None."""
    tk = zone.split()
    for i, w in enumerate(tk):
        if w in ('ﷺ', 'النبي') or (w == 'رسول' and tk[i + 1:i + 2] == ['الله']) or \
                (w == 'نبي' and tk[i + 1:i + 2] == ['الله']):
            if w != 'ﷺ' and (tk[i - 1] if i else '') in DESCRIPTOR_HEADS:
                continue             # v2: «رأيت قدح النبي ﷺ عند أنس»: a description, read on
            return None
        if (tk[i - 1] if i else '') in ('بن', 'بنت', 'ابن', 'ابو', 'ابي', 'ابا', 'ام', 'عبد'):
            continue                     # inside a nasab or kunya («… بن سعد», «أبو سلمة»), not the person
        variants = [w]
        if len(w) >= 4 and w[0] in 'وفلب':
            variants.append(w[1:])       # v2: «لأنس», «وأبي برزة», «لعبد الله»
        if w.startswith('لل') and len(w) >= 4:
            variants.append('ال' + w[2:])    # «للزبير»
        for v in variants:
            for k in (4, 3, 2, 1):
                if i + k <= len(tk):
                    cand = comp_key(' '.join([v] + tk[i + 1:i + k]))
                    if cand == 'علي' and (k > 1 or (tk[i - 1] if i else '') not in ALI_PREV):
                        continue             # «علي» is also «على»: only after a speech / transmission verb
                    if tk[i + k:i + k + 1] in (['بن'], ['بنت']):
                        continue             # the name goes on («عمر بن عبد العزيز»): read it whole
                    if is_companion_name(cand, kunya=k == 2, trim=False):
                        return cand
        if w == 'ابي' and ((tk[i + 1] if i + 1 < len(tk) else '') in KIN_ABI_NEXT or (tk[i - 1] if i else '') in KIN_ABI_PREV):
            return 'ابي'                 # «حدثني أبي أن رسول الله …»
        if w in ZONE_KIN:
            return w                     # «أن أباه حدثهم أن النبي …»: the father reports
    return None


def prophetic_signal(zone):
    """True if the zone attributes speech / action / approval to the Prophet."""
    tk = zone.split()
    for i, w in enumerate(tk):
        hit = None
        if w == 'ﷺ':
            hit = i
        elif w == 'النبي' or (w == 'نبي' and i + 1 < len(tk) and tk[i + 1] == 'الله'):
            hit = i
        elif w == 'رسول' and i + 1 < len(tk) and tk[i + 1] == 'الله':
            hit = i
        if hit is None:
            continue
        prev = tk[i - 1] if i else ''
        if w == 'ﷺ':
            # «… رسول الله ﷺ» was judged at the name itself; a bare ﷺ («سيد المسلمين ﷺ») counts
            if prev in ('الله', 'النبي'):
                continue
            return True
        if prev in DESCRIPTOR_HEADS or (i > 1 and ' '.join(tk[i - 2:i]) in DESCRIPTOR_HEADS):
            continue
        return True
    return False


def raf_formula(zone):
    """v2: only in the zone opening (the formula follows the terminal's name: «عن أبي هريرة يرفعه»,
    «… يبلغ به النبي»), never negated («ولم يرفعه») and never «في رواية» (= «in the version of»)."""
    op = ' '.join(zone.split()[:OPENING])
    for f in RAF_FORMULAS:
        m = re.search(r'(?:^| )((?:\S+ )?)' + f + r'(?: |$)', op)
        if m and m.group(1).strip() not in ('لم', 'ولم', 'لا', 'ما', 'في', 'وفي', 'فلم', 'ليس', 'غير'):
            if f == 'روايه' and len(op[:m.start()].split()) + len(m.group(1).split()) > 1:
                continue     # «رواية» counts only right after the terminal («عن أبي هريرة رواية»)
            return f
    return None


def hukman_formula(zone):
    for name, rx in HUKMAN_PATTERNS:
        m = rx.search(zone)
        if not m:
            continue
        if name == 'كنا نفعل' and len(zone[:m.start()].split()) > OPENING:
            continue     # v2: «كنا» deep in the zone is someone else's (a narrator, an editor)
        if name == 'أمرنا/نهينا' and len(zone[:m.start()].split()) > OPENING:
            continue     # v2: the terminal's own formula stands in the opening
        if name == 'أمرنا/نهينا':
            after = zone[m.end():].split()[:3]
            if any(a in ('رسول', 'النبي') for a in after):
                continue     # «أمرنا رسول الله» is an explicit attribution, not hukman
        return name
    return None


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
    'أبو طلحة', 'عمار بن ياسر', 'بلال', 'سلمان', 'عبد الله بن بسر', 'عمران بن حصين',
    # v2: surfaces the binder sends to a later namesake (round-A2 binder finding: Companion share of
    # bindings for «أم حبيبة» 0/70, «أبو الطفيل» 0/48, «سعد بن عبادة» 0/27, «الحسن بن علي» 0/18, …)
    'العرباض بن سارية', 'ابن الزبير', 'يعلى بن أمية', 'أبو الطفيل', 'أم حبيبة', 'سعد بن عبادة',
    'الحسن بن علي', 'وائل بن حجر', 'أبو برزة', 'أبو برزة الأسلمي', 'الربيع بنت معوذ', 'أبو سعيد')}


def terminal_status(t, surface, book, chain_len, zone, balagha=False, wide_zone=''):
    """-> (status, reasons) with status in companion | later | unknown | conflict."""
    reasons = []
    if t is None:
        return 'unknown', ['no bound terminal']
    if '=' in (surface or '') or norm(surface or '') in JUNK_SURFACE:
        return 'unknown', ['the parsed terminal «%s» is not a name' % surface]
    if t.get('uid') in KNOWN_STUBS:
        return 'conflict', ['terminal bound to a known cross-reference stub (uid %s)' % t.get('uid')]
    s = norm(surface or '')
    if s and ('اصحاب النبي' in s or 'اصحاب رسول' in s or (s.endswith('اصحاب') and re.match(r'(?:النبي|رسول الله)', zone))):
        return 'companion', ['an unnamed Companion («%s»)' % surface]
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
    if status == 'unknown' and comp_key(s) in COMPANION_SURFACE:
        status = 'companion'; reasons.append('surface name «%s» is a Companion' % surface)
    contact = bool(CONTACT.search(wide_zone or zone))
    if status == 'unknown' and contact:
        status = 'companion'; reasons.append('direct contact with the Prophet in the text')
    elif status == 'later' and contact:
        return 'conflict', reasons + ['an audition of the Prophet in the text: the chain continues past '
                                      'the parsed terminal, or the binding is wrong']
    if status == 'later' and is_companion_name(s):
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
        return 'UNRESOLVED' if prophetic else 'MAQTU'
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
                'speech_frame': False, 'hukman_formula': None, 'an_subject_used': an_used,
                'reasons': ['no bound chain']}}
    per = []
    for i, ch in enumerate(chains):
        t = terms[i] if i < len(terms) else None
        s_chain = surf[i] if i < len(surf) else []
        s_term = s_chain[-1] if s_chain else ''
        zone = split_proclitics(attribution_zone(text, s_term, chain=s_chain)) if text else ''
        wide = split_proclitics(attribution_zone(text, s_term, CONTACT_TOKENS, chain=s_chain)) if text else ''
        matn = matn_window(split_proclitics(attribution_zone(text, s_term, MATN_TOKENS, chain=s_chain))) if text else ''
        desc = None
        ztk = zone.split()
        if s_term and norm(s_term).split()[-1] in DESC_COMPANION and ztk[:1] and (ztk[0] == 'النبي' or ztk[:2] in (['رسول', 'الله'], ['نبي', 'الله'])):
            k = 1 if ztk[0] == 'النبي' else 2
            while k < len(ztk) and ztk[k] in SALAWAT:
                k += 1
            desc = '«%s %s»: a Companion by description' % (s_term, ' '.join(ztk[:2]))
            zone = ' '.join(ztk[k:])
            wide = ' '.join(wide.split()[k:])
            matn = ' '.join(matn.split()[k:])
        sf = unit.get('speech_frame')
        if isinstance(sf, dict):
            sf = sf.get('fires')
        if sf is None:
            prophetic, source = (prophetic_signal(zone), 'text') if text else (False, 'none')
        else:
            prophetic, source = bool(sf), 'pax'
        raf = raf_formula(zone) if text else None
        huk = hukman_formula(zone) if text else None
        if raf:
            prophetic = True             # ruling 5: «يرفعه / يبلغ به …» is explicit attribution
        if huk and prophetic and huk == 'على عهد النبي' and not prophet_speaks(zone):
            prophetic = False            # «كنا نفعل على عهد النبي ﷺ»: approval implied, hukman
        if huk == 'كنا نفعل' and prophetic and not raf and not PROPHET_QUOTE.search(zone) and not prophet_speaks(zone):
            prophetic = False            # a practice report oriented to the Prophet, no quotation: hukman
        if huk and raf:
            huk = None                   # explicit attribution wins over the practice reading
        status, reasons = terminal_status(t, s_term, book, len(ch), zone, bool(unit.get('balagha')), wide)
        if s_term and 2 <= len(s_chain) <= 3 and norm(s_chain[0]) == norm(s_term) and \
                norm(s_term).split()[-1] not in (KIN_TERMS | ZONE_KIN):   # head == terminal: a commentary parsed as a chain
            status, reasons = 'conflict', reasons + ['the chain repeats the terminal\'s name «%s»: misparsed' % s_term]
        sw2 = comp_key(norm(s_term)).split()
        if status == 'later' and len(sw2) == 2 and not set(sw2) & NASAB_HEADS and is_companion_name(sw2[-1]):
            status, reasons = 'conflict', reasons + ['«%s» ends in a Companion\'s name: two names run together' % s_term]
        if desc and status in ('later', 'unknown'):
            status, reasons = 'companion', reasons + [desc]
        inc = (incomplete(zone) or chain_continues(zone)) if text else None
        tm = matn.split()
        if text and not inc and tm and len(tm) < 300 and tm[-1] in ('قال', 'يقول', 'قالت', 'تقول', 'فقال'):
            inc = 'the text ends at «%s»: the matn is missing' % tm[-1]   # v2: a chain fragment
        if text and not inc and book == 'ibn_hibban' and 'ذكر' in zone.split()[:3]:
            inc = 'a «ذكر …» heading right after the terminal: no matn in this unit'
        if text and not inc and (status != 'companion' or not prophetic):
            inc = ihala(zone)
        if inc and not unit.get('balagha'):
            status, reasons = 'conflict', reasons + [inc]
        if status == 'later' and prophetic and text and not unit.get('balagha'):
            why = mursal_guard(zone, t, matn)
            if why:
                status, reasons = 'conflict', reasons + [why]
        if status == 'later' and prophetic and text:
            cb = companion_before_prophet(zone)
            if cb:
                status, reasons = 'conflict', reasons + ['a Companion («%s») is named before the Prophet: '
                                                         'anna-chain or scene, not the terminal\'s own mursal' % cb]
        if status == 'later' and prophetic and not unit.get('balagha'):
            sw = norm(s_term).split()
            prev = norm(s_chain[-2]).split() if len(s_chain) > 1 else []
            ttab = t.get('tabaqa') if t else None
            if sw and sw[-1] in NON_FATHER_KIN:
                status, reasons = 'conflict', reasons + ['kin terminal «%s»: an uncle / mother / brother may be a '
                                                         'Companion, the binder cannot check it by name' % s_term]
            elif sw and sw[-1] in ('ابيه', 'ابيها') and father_mismatch(prev, t):
                status, reasons = 'conflict', reasons + ['«%s» is bound to a man not named as the father of «%s»'
                                                         % (s_term, s_chain[-2])]
            elif sw and sw[-1] in KIN_TERMS and prev and prev[-1] in KIN_TERMS:
                status, reasons = 'conflict', reasons + ['double-kin terminal («%s / %s»): which grandfather is '
                                                         'meant decides musnad vs mursal' % (s_chain[-2], s_term)]
            elif is_companion_name(norm(s_term), kunya=True):
                status, reasons = 'conflict', reasons + ['a Companion bears the name «%s»: not safe as a mursal' % s_term]
            elif ttab is not None and ttab >= TAB_NO_COMPANION:
                status, reasons = 'conflict', reasons + ['terminal tabaqa %d met no Companion: a Prophetic frame '
                                                         'there is a cut chain or a namesake binding' % ttab]
        if unit.get('balagha') and status in ('companion', 'later') and len(ch) == 1:
            status, reasons = 'unknown', reasons + ['balagh: the bound uid is the root, not the source']
        if unit.get('balagha') and prophetic and status == 'unknown':
            status, reasons = 'later', reasons + ['balagh: the chain is cut before a Companion']
        if huk in ('على عهد النبي', 'من السنة', 'أمرنا/نهينا') and status != 'companion' \
                and not companion_before_prophet(zone) and not quoted_speaker(zone.split()):   # v2 patch21b, v3
            huk = None                   # v2 patch21: a Successor's «في زمان رسول الله» is his own account;
                                         # v3: so is his own «مضت السنة» / «أمرنا» (review 124 finding 6)
        if huk in ('كنا نفعل', 'سبب النزول', 'عمل الصحابة') and status != 'companion':
            huk = None                   # a Successor's own «كنا» / tafsir: not a Companion's hukman
        lab = _chain_label(status, prophetic, huk)
        if source == 'none' and lab in ('MAWQUF', 'MAQTU'):
            lab = 'UNRESOLVED'           # attribution unknown: no Item-4 signal and no text
            reasons = reasons + ['no speech-frame signal and no unit text: attribution cannot be read']
        if lab in ('MAWQUF', 'MAQTU') and text and not unit.get('balagha'):
            if prophetic_signal(matn):
                lab, reasons = 'UNRESOLVED', reasons + ['the Prophet is named later in the matn: the narrative '
                                                        'may be marfuʿ']
            elif PROPHET_MENTION.search(matn):
                lab, reasons = 'UNRESOLVED', reasons + ['the Prophet is mentioned in the matn («%s»): the report '
                                                        'may carry his word or act' % PROPHET_MENTION.search(matn).group().strip()]
            elif RAF_NOTE.search(matn):
                lab, reasons = 'UNRESOLVED', reasons + ['a raf note in the matn («%s»)' % RAF_NOTE.search(matn).group().strip()]
            elif set(matn.split()) & {'مرسل', 'مرسلا'}:
                lab, reasons = 'UNRESOLVED', reasons + ['a compiler\'s «مرسل» note: the unit is a variant chain']
            elif IHALA.search(matn):
                lab, reasons = 'UNRESOLVED', reasons + ['an iḥāla («%s») in the matn: the text is defined elsewhere'
                                                        % IHALA.search(matn).group().strip()]
            elif fragment_note(zone, matn):
                lab, reasons = 'UNRESOLVED', reasons + [fragment_note(zone, matn)]   # v2 patch20
            elif lab == 'MAWQUF' and unvocalized_command(zone):
                lab, reasons = 'UNRESOLVED', reasons + [unvocalized_command(zone)]
        verdict = scene_companion_verdict(zone) if text and not prophetic and not huk else None
        if verdict and (lab == 'MAQTU' or (lab == 'UNRESOLVED' and unit.get('balagha') and status == 'unknown')):
            lab = 'MAWQUF'
            reasons = reasons + ['the scene reports a Companion\'s verdict («%s»): mawquf on that Companion' % verdict]
        if lab == 'MAQTU' and text and not unit.get('balagha') and \
                companion_before_prophet(' '.join(zone.split()[:OPENING]) + ' النبي'):
            lab, reasons = 'UNRESOLVED', reasons + ['a Companion is named in the scene (after ruling 4 found no '
                                                    'verdict of his): the report may be his']
        if unit.get('balagha') and lab in ('MAWQUF', 'MAQTU', 'UNRESOLVED') and not prophetic:
            reasons = reasons + ['balagh without a Prophetic frame: not mursal by construction']
        per.append({'label': lab, 'uid': t.get('uid') if t else None, 'tabaqa': t.get('tabaqa') if t else None,
                    'surface': s_term, 'status': status, 'prophetic': prophetic, 'signal_source': source,
                    'hukman': huk, 'raf': raf, 'reasons': reasons})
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
