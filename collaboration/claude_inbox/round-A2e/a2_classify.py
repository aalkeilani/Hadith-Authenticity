"""A2e: the A2d terminal classifier with three more checks on the last man (Claude's proposal for Pax).

A2d asks whether the written name can be the bound man's.  Its MURSAL labels stayed unsafe for other reasons:

  1. The parser stopped too early.  «عن أبي سلمة أنه سأل عائشة: … رسول الله ﷺ» is ʿAʾisha's report, not Abu
     Salama's.  When someone else speaks, or is met, before the Prophet is named, the chain goes on.
  2. A namesake.  «أسامة بن زيد» bound to al-Laythi (generation 7) although a man of generation 3 hears from him,
     or a name that is also a Companion's, bound to a man whom the biographies do not know as the student's teacher
     (while the student is old enough to have met Companions), or to a man too young to have met any Companion.
  3. «أبيه / جده»: the bound man must be the father (grandfather) of the man before him.

Two small ones: an unnamed man («مولى لعمرو بن العاص»), and in Ibn Hibban a «ذكر …» heading read as the report.

Each gives UNRESOLVED.  Never a guess: the checks take labels away, they do not make new ones.

    classify(unit_record) -> as in round A2d.  Each terminal may carry these optional fields; a check whose field
    is missing is not made, so without all of them only check 1 and the two small ones are:
        before          the links before him, nearest first: [{surface, header, tabaqa, med_death}, ...]
        known_teacher   True / False: do the biographies' lists give him as a teacher of the man before him?
        namesake        heading of a Companion's row that the written name also fits, or None

Everything else is round-A2d/a2_classify.py (and round-A2b's), loaded from the folders beside this one.  Stdlib only."""
import importlib.util
import re
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "a2d_for_a2e", Path(__file__).resolve().parents[1] / "round-A2d" / "a2_classify.py")
a2d = importlib.util.module_from_spec(_SPEC)      # a private copy: patching it below touches no other user
_SPEC.loader.exec_module(a2d)
a2b = a2d.a2b
name_check = a2d.name_check

# --- 1. the chain goes on --------------------------------------------------------------------
PROPHET_NEXT = {"رسول", "النبي", "نبي", "نبيكم", "نبينا"}
KIN_SOURCE = {"ابيه", "ابيها", "جده", "جدته", "جدتها", "عمه", "عمته", "عمها", "خاله", "خالته", "امه", "امها", "اخيه"}
NAME_START = {"ابو", "ابي", "ابا", "ابن", "بن", "عبد", "ام"} | {w.split()[0] for w in a2b.COMPANION_SURFACE}
HEARD = {"سمع", "سمعت", "سمعا", "سمعنا", "سمعوا", "اسمعت", "سمعته", "سمعناه", "حفظناه", "حفظته"}
TOLD_ME = {"حدثني", "حدثنا", "حدثتني", "حدثتنا", "حدثتناه", "حدثناه", "حدثنيه", "اخبرني", "اخبرنا", "اخبرتني", "اخبرتنا", "انباني",
           "انبانا"}
# «أنه أخبره أن رسول الله …»: said of the terminal himself.  «أخبره ابن عباس»: a further source
TOLD_HIM = {"حدثه", "حدثها", "حدثهم", "حدثهما", "حدثته", "حدثتها", "حدثتهم", "حدثتهما", "اخبره", "اخبرها", "اخبرهم", "اخبرهما",
            "اخبرته", "اخبرتها", "اخبرتهم", "اخبرتهما", "حدثاه", "حدثوه", "حدثتاه", "اخبراه", "اخبروه", "اخبرتاه"}
ASKED = {"سال", "سالت", "سالنا", "سالوا", "سالا", "سئل", "سئلت"}
QUESTION = {"عن", "كيف", "ما", "ماذا", "هل", "اي", "كم", "متي", "اين", "ا"}      # «سأل عائشة كيف كانت صلاة النبي»
WROTE = {"كتبت", "اساله", "يساله", "تساله"}
# a later man who tells what he did or saw cannot be telling it of the Prophet
FIRST_PERSON = {"دخلت", "دخلنا", "اتيت", "اتينا", "لقيت", "لقينا", "قدمت", "قدمنا", "كنت", "كنا", "جلست", "جلسنا", "نزلت", "نزلنا",
                "خرجت", "خرجنا", "انطلقت", "انطلقنا", "رايت", "راينا", "شهدت", "شهدنا", "صليت", "صلينا", "قلت", "قلنا", "جاءنا",
                "اتانا", "حججت", "حججنا", "غزونا", "مررت", "مررنا", "ارسلني", "بعثني", "خطبنا", "ذهبت", "حضرت", "صحبت",
                "لقيني", "راني", "اتاني", "بيدي", "بنا", "لنا", "علينا", "الينا", "معنا", "مجلسنا", "مسجدنا"}
SAYS = {"قال", "قالت", "يقول", "تقول"}
NOBODY = {"رجل", "رجلان", "رجال", "امراه", "اعرابي", "ناس", "الناس", "قوم", "قائل", "اصحاب", "المسلمون", "المشركون", "ان", "انه"}
QUOTES = {"ان", "قال", "قالت", "لقد", "قد", "كان", "سمعت", "رايت"}      # «… يقول: إن رسول الله …»


def before_the_prophet(zone):
    """The words of the report up to the first mention that attributes something to the Prophet; None if there is none."""
    words = zone.split()
    if not a2b.prophetic_signal(zone):
        return None
    for k in range(1, len(words) + 1):
        if a2b.prophetic_signal(" ".join(words[:k])):
            return words[:k]
    return words


def companion_at(words, i):
    """A famous Companion's name that starts at words[i], or None."""
    for k in (4, 3, 2, 1):
        name = " ".join(words[i:i + k])
        if len(words[i:i + k]) == k and name in a2b.COMPANION_SURFACE:
            return name
    return None


def further_source(zone):
    """The words that show that someone after the terminal is the one who reports of the Prophet, or None."""
    words = before_the_prophet(zone) or []
    known = HEARD | TOLD_ME | TOLD_HIM | ASKED | FIRST_PERSON | SAYS | WROTE | {"حدث", "حدثت", "زعم", "يحدث"}
    for i, raw in enumerate(words[:-1]):
        w, nxt = a2b._bare(raw, known), words[i + 1]
        said = " ".join(words[i:i + 4])
        if nxt in PROPHET_NEXT:
            continue                                  # «سمعت النبي ﷺ» is round A2's audition check
        if w in HEARD | TOLD_ME | FIRST_PERSON | WROTE | {"اباه", "اباها"}:
            return said
        if w == "عمن" or w == "عن" and (nxt in NAME_START | KIN_SOURCE | {"رجل"} or i and words[i - 1] in TOLD_HIM):
            return said
        if w in TOLD_HIM and (nxt in NAME_START or i and words[i - 1] not in ("انه", "انها", "انهما", "قال")):
            return said                               # «أن حمران أخبره أن عثمان …»
        if i > 1 and words[i - 1] not in ("انه", "انها") and (w in ("حدث", "حدثت", "زعم") or w == "يحدث" and nxt in ("ان", "عن")):
            return said                               # «جاء سهل إلى مجلسنا فحدث أن النبي ﷺ …»
        if w in ("سئل", "سئلت") and nxt in NAME_START:
            return said
        if w in ASKED and nxt in NAME_START and (
                QUESTION & set(words[i + 2:i + 6]) or not PROPHET_NEXT & set(words[i + 2:i + 6])):     # not «سأل عمر رسول الله»
            return said
        if i == 1 and words[0] in SAYS and w in SAYS | {"ذكر"} and nxt not in NOBODY:
            return said                               # «قال: قالت فاطمة بنت قيس: …»
        if w in SAYS and (companion_at(words, i + 1) or nxt == "عبد" and words[i + 2:i + 3] == ["الله"]
                          and words[i + 3:i + 4] != ["بن"]):
            return said                               # «قال عبد الله: …»: Ibn Masʿud, or Ibn ʿUmar
        if w in SAYS and i > 3 and nxt in QUOTES and PROPHET_NEXT & set(words[i + 2:i + 4]):
            return said                               # someone in the story quotes: «… يقول: إن رسول الله ﷺ …»
    return None


# --- 2. a namesake ----------------------------------------------------------------------------
GENERATIONS_YOUNGER = 2          # a teacher this many Taqrib generations after his student is another man
YEARS_LATER = 60                 # and so is one who died this many years after him
MET_COMPANIONS = 4               # the last Taqrib generation of which this is common
MET_NO_COMPANION = 6             # from this Taqrib generation on, nobody did
LAST_DEATH = 125                 # al-Zuhri, who heard Companions, died in 124


def sound(link):
    """A link before the terminal whose own row can be used."""
    return bool(link and link.get("header")) and name_check(link.get("surface"), link["header"]) != "other"


def too_late(t):
    """Why the bound man is too young to have taught the man before him, or None."""
    student = (t.get("before") or [None])[0]
    if student and a2b.norm(student.get("surface")).strip() in a2b.COMPANION_SURFACE:
        a = t.get("tabaqa")                            # «عائشة أن حمزة بن عمرو …», whatever row she is bound to
        return "generation %s cannot teach a Companion" % a if a is not None and a > MET_COMPANIONS else None
    if not sound(student):
        return None
    a, b = t.get("tabaqa"), student.get("tabaqa")
    if a is not None and b is not None and a - b >= GENERATIONS_YOUNGER:
        return "generation %s cannot teach generation %s" % (a, b)
    a, b = t.get("med_death"), student.get("med_death")
    if a is not None and b is not None and a - b >= YEARS_LATER:
        return "he died in %g, his student in %g" % (a, b)
    return None


def met_none(link):
    """True when the man of this link lived too late for a Companion to be his teacher."""
    if not sound(link):
        return False
    return (link.get("tabaqa") or 0) > MET_COMPANIONS or (link.get("med_death") or 0) > LAST_DEATH


def namesake(t, surface, prophetic):
    """The Companion who may be meant by the same name, or None."""
    before = t.get("before") or []
    name = a2b.norm(surface).strip()
    if not before or not t.get("namesake") or re.fullmatch(r"ال[ء-ي]+ي", name):      # «الزهري»: no Companion is called so
        return None
    found = " ".join(t["namesake"].split())[:60]
    if name == "عبد الله":       # nobody but a Companion is quoted by this name alone
        return found
    if prophetic and (t.get("tabaqa") or 0) >= MET_NO_COMPANION:
        return found
    return found if t.get("known_teacher") is False and sound(before[0]) and not met_none(before[0]) else None


# --- 3. «أبيه / جده» --------------------------------------------------------------------------
FATHER = {"ابيه", "ابيها", "ابوه", "ابي", "ابوها"}
GRANDFATHER = {"جده", "جدها", "جدي"}
OTHER_KIN = {"امه", "امها", "عمه", "عمها", "عمته", "عمتها", "خاله", "خالها", "خالته", "خالتها", "جدته", "جدتها", "اخيه", "اخيها",
             "اخته", "اختها", "زوجه", "زوجها", "زوجته", "مولاته", "مولاتها", "مولاه", "مولاها"}


def line_of(link):
    """[his fathers' names, his grandfathers' names] by the written name and by the row; a wrong row does not count."""
    out = [set(), set(), set()]
    for text in (link.get("surface"), a2d.heading(link["header"]) if sound(link) else None):
        ancestors = [n for n, place in a2d.units(text or "") if place == "line"]
        for i, name in enumerate(ancestors[:3]):
            out[i].add(name)
    return out


def plain(names):
    """The names without «ال»: «الحجاج» and «حجاج» are one."""
    return {n[2:] if n.startswith("ال") else n for n in names}


def kin_check(t, surface):
    """-> 'fits' | 'other' (the bound man is not the father, or the grandfather, that is meant) | None."""
    kin = a2b.norm(surface).strip()
    links = t.get("before") or []
    if kin in OTHER_KIN:                              # no heading names them: only a known link can support the row
        return "other" if t.get("known_teacher") is False else None
    if kin not in FATHER | GRANDFATHER or not t.get("header") or not links:
        return None
    if kin in GRANDFATHER and any(a2b.norm(x.get("surface")).strip() == "عمرو بن شعيب" for x in links):
        # by convention Shuʿayb's grandfather, the Companion ʿAbd Allah b. ʿAmr, not ʿAmr's own, Muhammad
        return "fits" if a2d.name_check("عبد الله بن عمرو", t["header"]) == "fits" else "other"
    own = {n for n, place in a2d.units(a2d.heading(t["header"])) if place == "own"}
    speaker = next((x for x in links if a2b.norm(x.get("surface")).strip() not in FATHER | GRANDFATHER), None)
    if speaker is None or not own:
        return None
    steps = links.index(speaker)                      # 1 in «عمرو عن أبيه عن جده»
    line = line_of(speaker)
    if kin in FATHER:
        wanted = line[min(steps, 2)]
    else:                                             # «جده»: of the speaker, or of his father
        wanted = line[1] | (line[2] if steps else set())
    return None if not wanted else "fits" if plain(own) & plain(wanted) else "other"


# --- all three --------------------------------------------------------------------------------
_status = a2b.terminal_status


def terminal_status(t, surface, book, chain_len, zone, balagha=False, wide_zone=""):
    status, reasons = _status(t, surface, book, chain_len, zone, balagha, wide_zone)
    if status not in ("companion", "later") and not balagha:
        return status, reasons
    if balagha:                                       # «بلغه عن جابر أن رسول الله ﷺ …»: a named source, not mursal
        words = before_the_prophet(zone) or []
        named = any(w == "عن" and n in NAME_START for w, n in zip(words, words[1:]))
        return ("conflict", reasons + ["goes on: the balagh names its source"]) if named else (status, reasons)
    from_row = bool(reasons) and reasons[0].startswith(a2d.FROM_ROW)
    if from_row and kin_check(t, surface) == "other":
        return "conflict", reasons + ["kin: «%s» is not the bound man «%s»" % (surface, " ".join(t["header"].split())[:60])]
    if status == "companion":
        return status, reasons
    words = a2b.tokens(surface)
    if words and (words[0] in a2d.UNNAMED or a2d.SLAVE.match(" ".join(words))) and name_check(surface, t.get("header")) is None:
        return "unknown", reasons + ["unnamed: «%s»" % surface]
    opening = zone.split()[:2]
    if book == "ibn_hibban" and opening[:1] == ["ذكر"] and not PROPHET_NEXT & set(opening) and a2b.prophetic_signal(zone):
        return "conflict", reasons + ["heading: a «ذكر …» heading follows the terminal: no matn in this unit"]
    more = further_source(zone)
    if more:
        return "conflict", reasons + ["goes on: «%s» comes before the Prophet is named" % more]
    if from_row:
        late = too_late(t)
        if late:
            return "conflict", reasons + ["too late: " + late]
        other = namesake(t, surface, a2b.prophetic_signal(zone))
        if other:
            return "conflict", reasons + ["namesake: a Companion has the same name, as «%s»" % other]
    return status, reasons


a2b.terminal_status = terminal_status
classify = a2b.classify
