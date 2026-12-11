"""A2 — terminal stratification classifier (DRAFT, Claude's proposal for Pax).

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
    'أصحاب', 'ربيب', 'حب', 'كاتب', 'رسول', 'أزواج', 'بيت', 'مسجد', 'منبر', 'حجرة', 'ذمة', 'سنة')}
RAF_FORMULAS = [norm(w) for w in ('يرفعه', 'رفعه', 'يبلغ به', 'ينميه', 'ينمي به', 'رواية', 'يرويه')]
HUKMAN_PATTERNS = [(name, re.compile(p)) for name, p in (
    ('من السنة', r'(?:^| )(?:من السنه|السنه ان|سنه ان|السنه في)(?: |$)'),
    ('أمرنا/نهينا', r'(?:^| )(?:امرنا|نهينا|كنا نومر|كنا ننهي|امرن|نهين|رخص لنا|اوجب علينا)(?: |$)'),
    ('على عهد النبي', r'(?:^| )(?:علي|في) (?:عهد|زمان|زمن) (?:رسول الله|النبي|نبي الله)'),
)]
CONTACT = re.compile(r'(?:^| )(?:سمعت|رايت|صليت مع|كنا مع|كنت مع|قال لي|اتيت|سالت|خدمت|بايعت|دخلت علي)'
                     r' (?:رسول الله|النبي|نبي الله)')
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
    for nm in names:
        e = _find_name(t, nm, pos)
        if e >= 0:
            pos = e
    return ' '.join(tokens(t[pos:])[:n])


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


CHAIN_FRAMES = {'نا', 'ثنا', 'حدثنا', 'اخبرنا', 'حدثني', 'اخبرني', 'انبانا', 'وحدثنا', 'وثنا', 'ونا'}


def chain_continues(zone):
    """Transmission frames right after the parsed terminal, before any mention of the Prophet:
    the parser stopped early.  («أنا» is left out: outside Ibn Khuzayma it is the pronoun.)"""
    tk = zone.split()[:8]
    for i, w in enumerate(tk):
        if w in ('رسول', 'النبي', 'ﷺ'):
            break
        if w in CHAIN_FRAMES:
            return 'a transmission frame («%s») follows the parsed terminal: the chain continues' % w
    if tk[:1] == ['عن'] and len(tk) > 1 and tk[1] not in ('رسول', 'النبي'):
        return '«عن %s» follows the parsed terminal: the chain continues' % tk[1]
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
    for f in RAF_FORMULAS:
        if re.search(r'(?:^| )' + f + r'(?: |$)', zone):
            return f
    return None


def hukman_formula(zone):
    for name, rx in HUKMAN_PATTERNS:
        m = rx.search(zone)
        if not m:
            continue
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
        zone = attribution_zone(text, s_term, chain=s_chain) if text else ''
        wide = attribution_zone(text, s_term, CONTACT_TOKENS, chain=s_chain) if text else ''
        sf = unit.get('speech_frame')
        if isinstance(sf, dict):
            sf = sf.get('fires')
        if sf is None:
            prophetic, source = (prophetic_signal(zone), 'text') if text else (False, 'none')
        else:
            prophetic, source = bool(sf), 'pax'
        raf = raf_formula(zone) if text else None
        huk = hukman_formula(zone) if text else None
        if raf and not prophetic:
            huk = huk or raf
        if huk and prophetic and huk == 'على عهد النبي':
            prophetic = False            # «كنا نفعل على عهد النبي ﷺ»: approval implied, hukman
        status, reasons = terminal_status(t, s_term, book, len(ch), zone, bool(unit.get('balagha')), wide)
        inc = (incomplete(zone) or chain_continues(zone)) if text else None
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
                    'surface': s_term, 'status': status, 'prophetic': prophetic, 'signal_source': source,
                    'hukman': huk, 'reasons': reasons})
    resolved = [p for p in per if p['label'] != 'UNRESOLVED']
    best = max(resolved, key=lambda p: STRENGTH[p['label']]) if resolved else per[0]
    labels = sorted({p['label'] for p in per})
    ev = {'terminal_uid': best['uid'], 'terminal_tabaqa': best['tabaqa'], 'terminal_surface': best['surface'],
          'terminal_status': best['status'], 'speech_frame': best['prophetic'],
          'speech_frame_source': best['signal_source'], 'hukman_formula': best['hukman'],
          'an_subject_used': an_used, 'reasons': best['reasons']}
    if len(labels) > 1:
        ev['chain_conflict'] = labels
    return {'label': best['label'], 'evidence': ev}
