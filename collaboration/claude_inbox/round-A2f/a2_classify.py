"""A2f: the A2e terminal classifier with a second look at MURSAL, MAWQUF and MAQTU (Claude's proposal for Pax).

A2e's label is taken first.  Then the report behind it is read again:

  MAQTU   «أن أبا بكر جعل الجد أبا», «سئل ابن عباس … فقال»: the later man tells what a Companion said or did.
          That is MAWQUF, as A2b already ruled for «… فقال ابن عمر: …».  With «عبد الله» alone: UNRESOLVED.
  MAQTU, MAWQUF   «بإسناده نحوه», «نحو حديث أيوب»: the report is told elsewhere.  UNRESOLVED.
  MAWQUF  the Prophet speaks or acts further on, or a remark calls the report «مرفوع».  UNRESOLVED.
  MURSAL  a Companion is named before the Prophet is; the last man speaks of his own meeting with the Prophet;
          a Companion bears the very name that is written; a balagh names its source.  UNRESOLVED.
  MURSAL, MUSNAD   the Prophet is only mentioned («بمد النبي», «تفسير حديث رسول الله»).  UNRESOLVED.

    classify(unit_record) -> as in round A2e, with the reason added to evidence["reasons"].

Everything else is round-A2e/a2_classify.py, loaded from the folder beside this one.  Stdlib only."""
import importlib.util
import re
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "a2e_for_a2f", Path(__file__).resolve().parents[1] / "round-A2e" / "a2_classify.py")
a2e = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(a2e)
a2b = a2e.a2b

# --- a Companion's name in the report ----------------------------------------------------------
FAMOUS = a2b.COMPANION_SURFACE | {a2b.norm(n) for n in (
    "أبو بكر", "عثمان", "معاوية", "معاوية بن أبي سفيان", "الزبير", "الزبير بن العوام", "أبو حميد", "أبو حميد الساعدي", "أبو أسيد",
    "أبو أسيد الساعدي", "عبد الله بن زيد", "عبد الله بن مغفل", "معقل بن يسار", "عمرو بن العاص", "عبد الرحمن بن عوف",
    "عبد الله بن زيد بن عاصم", "أبو سعيد", "أسامة بن زيد", "سعد بن عبادة", "جويرية", "فاطمة", "أم حبيبة", "صفية بنت حيي", "عبادة بن الصامت", "النعمان بن بشير",
    "المغيرة", "سمرة بن جندب", "أبو عبيدة بن الجراح", "خالد بن الوليد", "حذيفة بن اليمان", "أبو أمامة", "أبو برزة",
    "عبد الله بن أبي أوفى", "البراء", "جرير بن عبد الله", "أبو أيوب", "عقبة بن عامر", "سعد بن معاذ", "أبو عبيدة",
    "رافع بن خديج", "أم عطية", "ابن الزبير", "ابن عمرو")}
SINGLE_ACCUSATIVE = {"انسا": "انس", "جابرا": "جابر", "بلالا": "بلال", "عليا": "علي"}
TANWIN = {"\u064b", "\u064c", "\u064d"}
LINEAGE = {"بن", "ابن", "بنت", "ابنه"}
NOT_HIM = LINEAGE | {"ابو", "ابي", "ابا", "ام", "مولي", "ال", "اصحاب", "عبد", "بني", "يا"}      # «محمد بن علي»; «يا أبا بكر» may be Ibn Sirin
BEFORE_IBN = {"عن", "ان", "قال", "علي", "الي", "سمع", "سمعت", "عند", "مع", "سال", "سالت", "سئل", "راي", "رايت", "كان"}      # «عن بن عباس»


def plain(raw):
    return a2b._HARAKAT.sub("", raw)


def companion_name(words, i):
    """-> (name, number of words) of a famous Companion whose name starts at words[i], or None."""
    if i and words[i - 1][0] in NOT_HIM:
        return None
    if words[i][0] == "بن" and not (i and words[i - 1][0] in BEFORE_IBN):      # «عروة بن الزبير» is not Ibn al-Zubayr
        return None
    first, raw = words[i][0], plain(words[i][1])
    for w in (first, first[1:] if first[:1] in "وفلب" and len(first) > 3 else None):
        if not w:
            continue
        ubayy = w == "ابي" and words[i + 1:] and words[i + 1][0] == "بن"          # «أبي بن كعب»
        w = "ابو" if w in ("ابي", "ابا") and not ubayy else "ابن" if w == "بن" else SINGLE_ACCUSATIVE.get(w, w)
        for k in (4, 3, 2, 1):
            rest = [x for x, _ in words[i + 1:i + k]]
            if k == 1 and w == "علي" and not raw.endswith("يا") and not TANWIN & set(words[i][1]):
                continue                                                       # «على», «كان عليَّ مشي»
            if len(rest) == k - 1 and " ".join([w, *rest]) in FAMOUS:
                after = words[i + k][0] if i + k < len(words) else ""
                return (" ".join([w, *rest]), k) if after not in LINEAGE else None
    return None


# --- MAQTU: a Companion's word or deed, told by a later man -------------------------------------
LEAD = {"قال", "قالت", "انه", "انها", "ان", "بلغني", "بلغه", "كان", "كانت", "لقد", "يقول", "راي", "رايت", "سمع", "سمعت", "حدثه", "اخبره", "حدثت", "لي"}
ASKING = {"سئل", "سئلت", "سال", "سالت", "سالنا", "سالوا"}
ANSWER = {"فقال", "قال", "فقالت", "قالت"}
PUPIL_WORDS = {"مع", "عند", "الي", "علي"}
OWN_ACT = {"كنت", "كنا"}         # «كنت أكتب عند ابن عباس» is the later man's own
NEAR = 12                         # a Companion named within so many words may be the one the report is about


def told_of(words):
    """-> (the Companion the report is about, sure?) or None.  Sure: he is the subject, or the one asked who answers."""
    i, asked = 0, False
    while i < len(words) and words[i][0] in LEAD | ASKING:
        asked |= words[i][0] in ASKING
        i += 1
    if i >= len(words):
        return None
    found = companion_name(words, i)
    if found:
        name, k = found
        later = [w for w, _ in words[i + k:]]
        if not later:
            return None
        return name, not asked or bool(ANSWER & set(later))
    texts = [w for w, _ in words]
    for j in range(min(NEAR, len(words))):
        found = companion_name(words, j)
        if found and not (OWN_ACT & set(texts[:3]) and not ANSWER & set(texts[j + found[1]:])):
            return found[0], False
    for j, w in enumerate(texts[:-1]):                         # «عبد الله» alone is Ibn Masʿud (or Ibn ʿUmar) in the mouth of a pupil
        if w == "عبد" and texts[j + 1] == "الله" and texts[j + 2:j + 3] not in (["بن"], ["ابن"]) and (
                j and (texts[j - 1] in PUPIL_WORDS or j <= 3 and texts[j - 1] in LEAD | ANSWER)):      # later: al-Darimi
            return "عبد الله", False
    return None


# --- the report is told elsewhere ---------------------------------------------------------------
ELSEWHERE = re.compile(
    r"^(?:(?:قال|قالت|انه|يقول|في) )*(?:باسناده|بهذا الاسناد|بهذه القصه|بهذا الخبر|بهذا الحديث|بهذا(?= قال| وقال|$)|"
    r"ب?(?:نحو|مثل|معني) (?:حديث|هذا|خبر))(?= |$)")

# --- MAWQUF: raised further on --------------------------------------------------------------------
TO_HIM = re.compile(r"(?:^| )(?:ذلك [بل]رسول الله|لنبي الله|يا رسول الله)(?= |$)")      # what LATE of round A2b leaves out
RAISED = {"مرفوع", "مرفوعا", "رفعه", "يرفعه"}


def raised_later(words, companion):
    """companion: the last man is one himself; then only a clear verb counts («أصحاب رسول الله» proves nothing)."""
    ws = [w for w, _ in words]
    if a2b.LATE.search(" ".join(ws)) or TO_HIM.search(" ".join(ws)) or not companion and a2b.prophetic_signal(" ".join(ws)):
        return "further on the Prophet speaks or acts"
    for i, w in enumerate(ws):
        if w in RAISED and not a2b.NEGATIONS & set(ws[max(0, i - 2):i]) and ws[i - 1:i] != ["غير"] and ws[i + 1:i + 2] != ["الله"]:
            return "a remark says «%s»" % w
    return None


# --- MURSAL -----------------------------------------------------------------------------------------
PROPHET = r"(?:رسول الله|النبي|نبي الله)"
MENTION = re.compile(r"(?:^|(?<= ))[وفبل]?(?:حديث|احاديث|مد|بمد|صاع|بصاع|(?:ال)?حديث عن|بحديث عن) %s(?: ﷺ)?(?= |$)" % PROPHET)
PLACE = re.compile(r"(?:^|(?<= ))[وفبل]?(?:مسجد|قبر|منبر) %s(?: ﷺ)?(?= |$)" % PROPHET)      # not of a Companion: «وضع في قبر النبي قطيفة»
MEETING = re.compile(
    r"^(?:و?كان [ء-ي]+ له )?(?:عن النبي ﷺ )?(?:(?:قال|قالت) )?(?:انه|انها) (?:(?:سمع|سمعت|راي|رات|سال|سالت|اتي|اتت|بايع|بايعت|شهد|"
    r"(?:مر|دخل|وفد|قدم)(?:ت)? علي|(?:خرج|غزا|صلي|كان)(?:ت)? مع) %s|قال(?:ت)? (?:له )?يا رسول الله)"
    r"|^قال(?:ت)? يا رسول الله|(?:^| )(?:[وف]?(?:اتانا|جاءنا|امرنا|بعثنا|بعثني|دعاني|خطبنا)|بنا|الينا|علينا|لنا|لي) %s|(?:^| )وانا يومئذ غلام|%s [ء-ي]+ ونزلت معه"
    % (PROPHET, PROPHET, PROPHET + "(?: ﷺ)?"))
# «خرج سعد بن عبادة مع رسول الله», «خالد بن الوليد قال لرسول الله»: he is a figure in the story, not its source
WITH_HIM = re.compile(r"(?:مع|الي|سال|اتي|قال) [بل]?(?:رسول الله|لنبي|النبي|نبي الله)")
TELLS_OF = re.compile(r"(?:^| )(?:يخبر|يحدث|يروي) عن (?!%s)|(?:^| )من اصحاب %s" % (PROPHET, PROPHET))


def only_mentioned(zone, companion):
    rest = MENTION.sub(" ", zone)
    if not companion:
        rest = PLACE.sub(" ", rest)
    return rest != zone and not a2b.prophetic_signal(re.sub(" +", " ", rest).strip())


def same_full_name(surface, header):
    """The Companion's heading holds every one of the two or more names written: «حمزة بن عمرو», «عبادة بن الصامت»."""
    written = [n for n, _ in a2e.a2d.units(surface or "")]
    return len(written) > 1 and set(written) <= {n for n, _ in a2e.a2d.units(a2e.a2d.heading(header or ""))}


def other_father(surface, t):
    """«عبادة بن الصامت» bound to ʿUbada b. al-Walid b. ʿUbada b. al-Samit: a descendant, however well known as a teacher."""
    father = [n for n, place in a2e.a2d.units(surface) if place == "line"][:1]
    line = [n for n, place in a2e.a2d.units(a2e.a2d.heading(t.get("header") or "")) if place == "line"][:1]
    return bool(father and line and father != line)


def mursal_doubt(unit, t, surface, words, zone):
    n = len(a2e.before_the_prophet(zone) or words)
    for i in range(n):
        found = companion_name(words[:n], i)
        if found and not WITH_HIM.match(" ".join(w for w, _ in words[i + found[1]:])):
            return "a Companion, «%s», is named before the Prophet" % found[0]
    if unit.get("balagha"):
        before = [w for w, _ in words[:n]]
        return ("the balagh names its source" if any(w == "عن" and x in a2e.KIN_SOURCE for w, x in zip(before, before[1:]))
                else None)
    if ELSEWHERE.search(zone):
        return "the chain is given in another unit"
    if TELLS_OF.search(" ".join(w for w, _ in words[:n])):
        return "someone else is named as the source"
    if MEETING.search(zone):
        return "the last man speaks of his own meeting with the Prophet"
    if t and same_full_name(surface, t.get("namesake")) and (t.get("known_teacher") is not True or other_father(surface, t)):
        return "a Companion bears this full name: «%s»" % " ".join(t["namesake"].split())[:60]
    return None


# --- MAWQUF on the wrong man -----------------------------------------------------------------------------
VERDICT = re.compile(r"the scene reports a Companion's verdict \(«(.+?)»\)")


def verdict_of_another(reasons, words):
    """«قال كتب عمر بن عبد العزيز»: A2b took the first word for ʿUmar the Companion."""
    name = next((m.group(1) for m in map(VERDICT.search, reasons) if m), None)
    if name is None or name == "علي":                 # «قال علي» is safe after a verb
        return False
    found = {companion_name(words, i) for i in range(len(words))} - {None}
    return not any(n == name or n.startswith(name + " ") for n, _ in found)


# --- all together --------------------------------------------------------------------------------------
def second_look(unit, result):
    """-> (new label, reason) or None."""
    label, ev = result["label"], result["evidence"]
    if label not in ("MARFU_MURSAL", "MARFU_MUSNAD", "MAWQUF", "MAQTU") or not unit.get("text"):
        return None
    surface, chains = ev.get("terminal_surface") or "", unit.get("surface_chains") or []
    terminals = unit.get("terminals") or []
    at = next((i for i, c in enumerate(chains) if c and c[-1] == surface
               and (i >= len(terminals) or (terminals[i] or {}).get("uid") == ev["terminal_uid"])), None)
    chain = chains[at] if at is not None else []
    t = terminals[at] if at is not None and at < len(terminals) else None
    report = a2b.read_report(unit["text"], surface, chain, unit.get("book"))["words"]
    words = report[:a2b.ZONE_TOKENS]
    zone = " ".join(w for w, _ in words)
    if label in ("MARFU_MURSAL", "MARFU_MUSNAD"):
        if ev.get("speech_frame") and only_mentioned(zone, label == "MARFU_MUSNAD"):
            return "UNRESOLVED", "mention: the Prophet is only mentioned"
        doubt = mursal_doubt(unit, t, surface, words, zone) if label == "MARFU_MURSAL" else None
        return ("UNRESOLVED", "source: " + doubt) if doubt else None
    if ELSEWHERE.search(zone):
        return "UNRESOLVED", "elsewhere: the report itself is told in another unit"
    companion = ev.get("terminal_status") == "companion"
    late = raised_later(report, companion)
    if late and ev.get("terminal_status") != "author":            # Malik's own rulings quote the Prophet on the way
        return "UNRESOLVED", "raised: " + late
    if label == "MAWQUF" and verdict_of_another(ev["reasons"], words):
        return "MAQTU", "verdict: it is another man's, not the Companion's"
    found = told_of(words) if label == "MAQTU" else None
    if found:
        name, sure = found
        return ("MAWQUF" if sure else "UNRESOLVED"), "told of: the report is about the Companion «%s»" % name
    return None


def classify(unit):
    result = a2e.classify(unit)
    found = second_look(unit, result)
    if not found:
        return result
    label, reason = found
    return {**result, "label": label, "evidence": {**result["evidence"], "reasons": [*result["evidence"]["reasons"], reason]}}
