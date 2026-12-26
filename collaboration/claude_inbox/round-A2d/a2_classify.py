"""A2d: the A2b terminal classifier with one more check (Claude's proposal for Pax).

A chain ends with a written name and with the table row it was bound to.  The Companion status comes from
the row, so it is worth nothing when the written name cannot be that man: «وائل بن حجر» bound to his son
«عبد الجبار بن وائل بن حجر», «صفية» bound to «كنانة مولى صفية».  Then the row's facts are not used, and the
unit is UNRESOLVED unless the text itself settles the status (a famous Companion's name, «سمعت النبي ﷺ»),
as A2b already allowed for a row without facts.

    classify(unit_record) -> as in round A2b.  Each terminal may carry `header`, the row's heading in the
    Tahdhib; without it nothing is checked and the labels are A2b's.

Everything else is round-A2b/a2_classify.py, loaded from the folder beside this one.  Stdlib only."""
import importlib.util
import re
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "a2b_for_a2d", Path(__file__).resolve().parents[1] / "round-A2b" / "a2_classify.py")
a2b = importlib.util.module_from_spec(_SPEC)      # a private copy: patching it below touches no other user
_SPEC.loader.exec_module(a2b)

SON = {"بن", "ابن", "بنت", "ابنه", "ابنا"}
FATHER_OF = {"ابو", "ابي", "ابا"}
MOTHER_OF = {"ام"}
# after these words another person is named, up to the next stop or «ويقال»
RELATION = {"مولي", "مولاه", "والد", "والده", "جد", "جده", "عم", "عمه", "خال", "خاله", "اخو", "اخي", "اخا", "اخت", "اخوه",
            "زوج", "زوجه", "امراه", "صاحب", "كاتب", "حليف", "امه", "وامه", "ابوه", "وابوه", "خادم", "صهر", "سبط", "ختن",
            "ووالد", "وجد", "واخو", "وعم", "ابناء", "وصهره", "وصاحب", "ومولي"}
AGAIN = {"ويقال", "يقال", "وقيل", "قيل", "واسمه", "اسمه", "وهو", "وهي", "المعروف", "ويعرف", "يعرف", "المعروفه", "المشهور",
         "وكنيته", "كنيته", "ولقبه", "لقبه", "واسمها", "اسمها"}
BY_NAME = re.compile(r"((?:المعروف|المعروفه|المشهور|و?يعرف) )ب(?=ال|ابن |ابي |ام )")     # «يعرف بابن بحينة»
# the heading proper ends here; what follows is the biography
LIFE = {"روي", "روت", "يروي", "تروي", "روايه", "حديثه", "حديثها", "راي", "ادرك", "قال", "عن"}
# written forms that name nobody: nothing can be compared
KIN = {a2b.norm(w) + s for w in ("أبي", "أبو", "أبا", "جد", "عم", "خال", "أم", "أخي", "أخو", "أخا", "أخت", "جدت", "عمت", "خالت", "مولا",
                                 "مولات", "زوج", "ابن", "بنت", "ابنت") for s in ("ه", "ها", "هما", "هم", "ي")} | {"", "ابي", "جدي", "امي"}
UNNAMED = a2b.MUBHAM_HEADS | {"مولي", "مولاه", "امراتين", "رجلين", "رجال", "جاريه", "خادم", "فلان", "عمن", "من", "وافد",
                              "اهل", "صاحب", "بعض", "احد", "جار", "زوج", "ابنه", "اخت", "عمومه", "اشياخ", "الثقه"}
SLAVE = re.compile(r"عبد(?![ء-ي]| (?:ال|خير|ربه|مناف|شمس|يغوث|عوف|عمرو))")       # «عبد لعبد الله بن عمر», not «عبد الله»


def units(text):
    """The names of a text in order: [(name, place)].  «عبد الله» and «أبو سعيد» are one name each.
    place: own (his name, kunya or by-name), line (an ancestor: after «بن»), other (another person's)."""
    words = re.findall(r"[ء-يﷺ]+|[،,.:؛()\[\]]", BY_NAME.sub(r"\1", a2b.norm(text)))
    out, i, relation, after_son = [], 0, False, False
    while i < len(words):
        w = words[i]
        nxt = words[i + 1] if i + 1 < len(words) else ""
        if not re.match(r"[ء-يﷺ]", w):
            relation = after_son = False
        elif w in AGAIN:
            relation = after_son = False
        elif w in SON:
            after_son = True
        elif w in RELATION:
            relation, after_son = True, False
        else:
            name, step = compound(words, i, nxt)
            out.append((name, "other" if relation else "line" if after_son else "own"))
            after_son = False
            i += step
            continue
        i += 1
    return out


def compound(words, i, nxt):
    """-> (name that starts at words[i], number of words it takes)."""
    w = words[i]
    if w in FATHER_OF | MOTHER_OF and re.match(r"[ء-ي]", nxt) and nxt not in SON:      # «أبي بن كعب» is a name
        inner, step = compound(words, i + 1, words[i + 2] if i + 2 < len(words) else "")
        return ("ابو " if w in FATHER_OF else "ام ") + inner, step + 1
    if (w == "عبد" and re.match(r"[ء-ي]", nxt) and nxt not in SON) or (nxt == "الله" and w in ("عبيد", "هبه", "عبد")):
        return w + " " + nxt, 2
    return w, 1


def heading(header):
    """The row's heading without the biography that sometimes runs on from it."""
    words = a2b.norm(header).split()
    for i, w in enumerate(words):
        if i > 3 and w.strip("،,.:؛()[]") in LIFE:
            return " ".join(words[:i])
    return " ".join(words)


def name_check(surface, header):
    """-> 'fits' | 'other' (the written name cannot be this row's man) | None (nothing to compare)."""
    words = a2b.tokens(surface) or [""]
    named_so = words[0] in ("ابي", "جاريه") and len(words) > 1      # «أبي بن كعب», «أبي العالية», «جارية بن قدامة»
    if not header or (words[0] in KIN | UNNAMED and not named_so) or SLAVE.match(" ".join(words)):
        return None
    written = units(surface)
    row = units(heading(header))
    own = {n for n, place in row if place == "own"}
    line = {n for n, place in row if place == "line"}
    if not written or not own:
        return None
    if words[0] in SON:                                  # «ابن عباس»: an ancestor's name, or his own by-name
        return "fits" if written[0][0] in line | own else "other"
    first = []                                           # his own names, before the first «بن»
    for n, place in written:
        if place != "own":
            break
        first.append(n)
    if not first:
        return None
    named = [first[0]] + [n for n in first[1:] if not n.startswith("ال")]
    if not own & set(named):
        if first[0].startswith("ابو ") and not any(n.startswith("ابو ") for n in own):
            # the row gives him no kunya: another man, only if it names that kunya as someone else's
            return "other" if first[0] in {n for n, _ in units(header)} else None
        return "other"
    fathers = [n for n, place in written if place == "line"][:2]
    known = line | own | {"ام " + n[4:] for n in line if n.startswith("ابو ")}      # «زينب بنت أم سلمة», «بنت أبي سلمة»
    return "fits" if all(n in known for n in fathers) else "other"


_status = a2b.terminal_status
FROM_ROW = ("companion flag", "tabaqa", "no tabaqa, death")


def terminal_status(t, surface, *args, **kwargs):
    status, reasons = _status(t, surface, *args, **kwargs)
    from_row = bool(reasons) and reasons[0].startswith(FROM_ROW)
    if status in ("companion", "later") and from_row and name_check(surface, t.get("header")) == "other":
        if status == "companion" and a2b.norm(surface) in a2b.COMPANION_SURFACE:
            return status, ["wrong row, but the written name «%s» is itself a Companion's" % surface]
        return "unknown", reasons + ["the written name «%s» is not the bound man «%s»"
                                     % (surface, " ".join(t["header"].split())[:60])]
    return status, reasons


a2b.terminal_status = terminal_status
classify = a2b.classify
