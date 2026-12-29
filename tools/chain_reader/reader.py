"""B20: a trial chain reader.  It stands beside `extract_all_chains` (engine/fusion_v49e10.py) and replaces nothing.

The engine's reader takes a name only if it recognises what comes after it.  This one works the other way round:

  1. a name is what follows a link word («عن», «حدثنا», «سمعت» ...); a comma, a full stop or a speech word ends it;
  2. there is no 30-letter stop before «رسول الله»;
  3. the chain ends where the report begins;
  4. «وحدثنا» and «ح» begin a new route; a route that breaks off there gets its other names from the route behind it
     («حدثنا A، حدثنا B. ح وحدثنا C، كلاهما عن D»), or is left out if the text does not show where they meet;
  5. men named side by side («محمد بن جعفر وحجاج، قالا») give one chain each.

    Chains(reader, judge).read(text) -> {"chains": [[name, ...], ...], "end": why the last route ends, "left_out": routes left out}

`reader` and `judge` are the classes of tools/audits/short_chains.py and middle_names.py: they know from the biographies
which words are names, and tell the words of an isnad from those of a report.  The text must be normalised by the engine (`norm`)."""
import re
import sys
from itertools import islice, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "audits"))
import short_chains as sc  # noqa: E402
from middle_names import HAWALA, TOGETHER, same_man  # noqa: E402
from no_name import no_name  # noqa: E402

LIMIT = 4000                                                     # letters read of one text
CHAINS_PER_ROUTE = 8
MEN = 12                                                         # as the engine: no chain holds more names
TOLD = sc.TOLD + "|حدثاهم|حدثوه|اخبراه|حدثناه|حدثنيه|اخبرناه|اخبرنيه|ثنا|حدثكم|اخبركم"
READ_TO = r"قرات علي|قرانا علي|قري علي"                          # «قرات علي مالك»
ASKED = "سالت|سالنا"                                             # «سالت انسا»: a link only before a famous Companion
LINK = re.compile(rf"(?<![ء-ي])([وف]?)({sc.PLAIN[3:-1]}|{TOLD}|{READ_TO}|{ASKED})(?![ء-ي])")
LOOSE = ("حدثنا", "حدثني", "اخبرنا", "اخبرني", "عن")
ONE_HEARER = ("حدثني", "اخبرني", "حدثتني", "اخبرتني")
STRICT = ("عن", "سمعت", "سمع", "سمعنا", "سمعا")                  # no person behind one of these: the report has begun
ONLY_FILL = re.compile(rf"{sc.GAP}(?:{sc.FILL}{sc.GAP})*\Z")
SPEAKER = re.compile(r"(?<![ء-ي])[وف]?قال\s+(?=[ء-ي])")          # «قال زهير: حدثنا», «قال ابن شهاب: واخبرني»
SPEAKS = re.compile(rf"{sc.GAP}(?:{sc.FILL}{sc.GAP})*?(?:قال|زعم|ذكر|ان)\s+(?=[ء-ي])")      # «قال: قال سالم: سمعت», «زعم عطاء انه سمع»
SAID = re.compile(rf"{sc.GAP}(?:{sc.FILL}{sc.GAP})*(ان|{sc.SPOKE})(?![ء-ي]){sc.GAP}")      # as in short_chains.py, but the last «قال» counts: «قال: قالت عائشه»
TOLD_HIM = re.compile(rf"{sc.GAP}(?:{sc.FILL}{sc.GAP})*(?:قلت|قلنا|قيل)\s+ل(?=[ء-ي]{{3}})")             # «قلت لابن عمر: حدثني»
WIFE = re.compile(r"[^ء-ي]*(?:زوج|ام المؤمنين)(?:\s+(?:النبي|رسول الله))?[^ء-ي]*(?:صلي الله عليه وسلم)?")      # «عائشه زوج النبي قالت»
ASKS_HIM = re.compile(r"\s*:\s*ا?(?:سمعت|حدثك|حدثكم)(?![ء-ي])")          # «قلت لعمرو بن دينار: سمعت جابرا»
SPEAKS_ON = re.compile(rf"(?:\s+وغيره)?{sc.GAP}(?:(?:انه|انها|قال|قالت|يقول|يحدث){sc.GAP})*[وف]?(?:{sc.PLAIN}|{ASKED})(?![ء-ي])")
VERB_LAST = re.compile(r"(?:قال|قال لنا)[\s:]+((?:[ء-ي]+ ){1,5})$")
SAYS = re.compile(r"[\s،.]*(?:قال[\s:]+)?قال\s+((?:[ء-ي]+ ?){1,5})[،:]?\s*")
GOES_ON = re.compile(rf"[\s،.]*(?:(?:قال|انه)[\s:،.]*)?(?:{sc.PLAIN})(?![ء-ي])")
RECITES = re.compile(r"[^ء-ي]*(?:يقرا|قرا)(?![ء-ي])")              # «سمعت هشام بن حكيم يقرا»: he stands in the report
HEAD_READ = re.compile(r"[^ء-ي]*(?:و?قال\s+)?(?=[ء-ي])")           # «الحارث بن مسكين قراءه عليه وانا اسمع»
AND = re.compile(r"[\s،,.؛]*(?:\([^()]{0,60}\)[\s،,.؛]*)?و\s?(?=[ء-ي]{2})")
MEANT = re.compile(r"[\s،:(\-]*(?:يعني|يعنيان|و?هو)\s*:?\s*((?:ابن|بن)\s+(?:(?:ابي|ابو|عبد)\s+)?[ء-ي]+|ال[ء-ي]{3,}ي)(?![ء-ي])[\s)\-]*")
NOT_IN_NAME = set("المعني معني واللفظ اللفظ قراءه املاء بمكه بالبصره بالكوفه بمصر ببغداد ونسخته نحو نحوا جميعا كلاهما كلهم وقال وقالا وقالوا او كذا وكذا سنه اخبركم حدثكم حديث ح يذكر تذكر يزعم تزعم فيما بما بمثل بمعناه يقرا حدثاهم حدثاه حدثوه اخبراه واخرون واخر وغيره قرات وانا يبلغ يرفع قوله الي يقولان يقولون الرجل الناس القوم فقلت فقال سمعته بمعني هو هي هم ما وحدثنا وحدثني واخبرنا واخبرني".split()) | set(re.findall("[ء-ي]+", f"{sc.PLAIN[3:-1]}|{TOLD}|{ASKED}"))
MARKS = re.compile(r"[،؛.:؟!\"«»(\[\-#﴿]")
PARENT = {"بن", "ابن", "ابو", "ابي", "ابا", "ام", "بنت", "ابنه", "عبد", "عبيد", "مولي", "ال"}
KIN = sc.KIN | {"عمتي", "خالتي", "خالي", "جدتي", "اختي"}
KIN_NAMED = KIN - {"ابي"}


def open_brackets(text):
    """A bracket that holds a link word belongs to the isnad: «(قال عبد: اخبرنا. وقال ابن رافع: حدثنا عبد الرزاق)»."""
    text = re.sub(r"\(\s*ح\s*\)", " ح ", text)
    return re.sub(r"\(([^()]{0,300})\)", lambda m: " . " + m.group(1) + " . " if LINK.search(m.group(1)) else m.group(), text)


def words_at(text, limit=14):
    """As `name_at` in short_chains.py, for longer names, and with «علي» inside a name: «الحسن بن علي»."""
    words, end = [], 0
    for m in sc.WORD.finditer(text[:250]):
        w = m.group()
        ali = w == "علي" and (not words or words[-1] in PARENT) or w == "عليه" and words[-1:] in (["ابن"], ["بن"])     # «ابن عليه»
        if (MARKS.search(text[end:m.start()]) if words else re.search(r"[؟!\"«»﴿#]", text[:m.start()])) or w in NOT_IN_NAME or w in sc.AFTER_NAME and not ali or len(words) == limit:
            break
        words.append(w)
        end = m.end()
    return words, end


class Chains:
    def __init__(self, reader, judge, uses):
        """uses: how many biographies open with this name (`Table.uses`)."""
        self.reader, self.judge, self.uses = reader, judge, uses

    # ------------------------------------------------------------ one name

    def common(self, word):
        return max(self.uses[word], self.uses[word[2:]] if word[:2] == "ال" else 0)

    def ism(self, word):
        """«سمعت انسا» -> «انس»: the case ending is no part of the name."""
        return word[:-1] if len(word) > 3 and word[-1] == "ا" and self.uses[word[:-1]] > self.uses[word] else word

    def person(self, words, link, after):
        """As `Reader.person`; also a by-name that opens no biography («الحميدي», «غندر»), if the isnad goes on behind it."""
        if kind := self.reader.person(words, link) or words and words[0] in KIN and "kin":
            return kind
        if words and words[0] not in sc.PROPHET and link in LOOSE and 1 < len(words) < 7 and not no_name(" ".join(words)) and ("بن" in words or re.fullmatch("ال[ء-ي]{3,}ي", words[-1])):
            return "name"                                        # «عن هبيب الغفاري»: no biography opens with him
        if not words or words[0] in sc.PROPHET or len(words) > 4 or no_name(" ".join(words)) or link not in LOOSE:
            return None
        return "name" if GOES_ON.match(after) else None

    def men(self, words):
        """The words behind a link word -> the men they name: «محمد بن بشار وابن المثني» are two."""
        for i in range(1, len(words)):
            w = words[i]
            my_father = i == 1 and words[0] == "ابي" and self.common(w[1:]) > self.common(w)       # «حدثنا ابي ووكيع»
            if w[0] != "و" or len(w) < 3 or words[i - 1] in PARENT and not my_father:
                continue
            rest = [w[1:], *words[i + 1:]]
            if (rest[0] in PARENT or self.common(self.ism(rest[0])) > self.common(w) or not self.reader.is_name(w) and self.reader.is_name(self.ism(rest[0]))) and self.reader.person(rest, "سمع"):
                return self.men(words[:i]) + self.men(rest)
        if len(words) > 1 and words[0] in KIN_NAMED:             # «عن جده ابي برده»: he is named
            words = words[1:] if words[1] in PARENT or self.reader.is_name(self.ism(words[1])) else words[:1]
        words = ["ابي", *words[1:]] if words[0] == "ابا" and len(words) > 1 else [self.ism(words[0]), *words[1:]]
        return [" ".join(words)]

    def name(self, text, at, link):
        """-> (men, where the name ends), or ([], at) when no person stands there."""
        words, end = words_at(text[at:])
        if not self.person(words, link, text[at + end:at + end + 60]) or RECITES.match(text, at + end):
            return [], at
        if (i := next((i for i, w in enumerate(words) if w in sc.PROPHET), None)) is not None:
            if words[i - 1] not in ("مولي", "صاحب", "خادم", "زوج"):
                return [], at                                    # «عن حجه النبي»
            words = words[:i - 1]
        if not words:
            return [], at
        men, at = self.men(words), at + end
        if meant := MEANT.match(text, at):                       # «يزيد (وهو ابن كيسان)», «سفيان، يعني ابن حسين»
            extra = re.sub(r"^ابن ", "بن ", meant.group(1))
            if " بن " not in men[-1] and extra.split()[-1] not in men[-1].split():
                men[-1] += " " + extra
            at = meant.end()
        return men, at

    def group(self, text, at, link):
        """A name and the men beside him: «محمد بن بشار، ومحمد بن المثني»."""
        men, at = self.name(text, at, link)
        stop = False
        while men and (more := AND.match(text, at)):
            if LINK.match(text, more.end() - 1) or LINK.match(text, more.end()):
                break
            stop = stop or "." in more.group()
            others, end = self.name(text, more.end(), "سمع")
            if not others or self.reader.person(others[0].split(), "سمع") != "name":
                break
            men, at = men + others, end
        self.stopped = stop                                      # did a full stop stand between them?
        return men, at

    # ------------------------------------------------------------ the routes

    def said(self, text, at, route):
        """«ان ابن عمر قال», «قالت عائشه»: famous Companions; anyone in «ان نافعا اخبره»."""
        if step := TOLD_HIM.match(text, at):
            words, end = words_at(text[step.end():])
            if self.reader.companion(words) or ASKS_HIM.match(text, step.end() + end) and self.reader.person(words, "سمع") == "name":
                return self.name(text, step.end(), "سمع")
        if step := SAID.match(text, at):
            words, end = words_at(text[step.end():])
            after = WIFE.sub("", text[step.end() + end:step.end() + end + 100], count=1) if WIFE.match(text, step.end() + end) else text[step.end() + end:step.end() + end + 100]
            told = re.match(rf"{sc.GAP}(?:-[^-]{{0,60}}-{sc.GAP})?(?:({TOLD})|{sc.SPOKE}|سمع)(?![ء-ي])", after)
            known = self.reader.companion(words) or words and (words[0] in PARENT or self.common(words[0])) and self.judge.a_companion(words)      # not «قال: اتيت عائشه»
            if words and (known and (told or step.group(1) != "ان") or told and told.group(1) and self.reader.person(words, "سمع") in ("name", "kin")):
                return self.name(text, step.end(), "سمع")
            if words in (["عبد", "الله"], ["ابي"]) and len(route) > 2 and step.group(1) == "قال" and re.match(r"\s*:(?!\s*قال ابي)", after):
                return self.name(text, step.end(), "سمع")        # «عن شقيق قال: قال عبد الله: …»: Ibn Masʿud; «معاويه بن قره قال: قال ابي»
        if len(route) > 1 and (step := SPEAKS.match(text, at)):  # not behind the first men: «قال زهير: حدثنا» takes one of them up again
            men, end = self.name(text, step.end(), "سمع")
            words = men[0].split() if men else []
            if len(men) == 1 and self.reader.person(words, "سمع") == "name" and self.goes_on(text, end) and not any(self.named(words, m) for r in route for m in r["men"]):
                return men, end
        return [], at

    def goes_on(self, text, at):
        """«قال اسحاق: سمعت», «قال اسحاق: قال انس»."""
        said = re.compile(r"\s*[:،]\s*قالت?\s+").match(text, at)
        return SPEAKS_ON.match(text, at) or said and self.reader.companion(words_at(text[said.end():])[0])

    @staticmethod
    def named(words, man):
        """Does «ابن رافع» take up «محمد بن رافع»?"""
        return same_man(words, man.split()) or words[-1] in man.split() and words[-1] != "الله" and len(words) <= 2

    def speaker(self, gap, route):
        """The place in the route of the man who speaks on: «قال ابن شهاب: واخبرني»."""
        found = None
        for m in SPEAKER.finditer(gap):
            words = words_at(gap[m.end():])[0]
            if words and self.reader.person(words, "سمع"):
                found = next(((i, n) for i in range(len(route) - 1, -1, -1) for n in route[i]["men"] if self.named(words, n)), found)
        return found

    def routes(self, text):
        """-> ([[{"men", "together"}, ...], ...], why the last one ends).  All routes but the last break off."""
        done, route, at, why, spoke, note = [], [], 0, "text", False, False
        head = HEAD_READ.match(text)
        if head and not LINK.match(text, head.end()):
            men, end = self.name(text, head.end(), "سمع")
            if men and re.match(r"[^ء-ي]*(?:قراءه|فيما قري)|\s*:[^ء-ي]*(?:حدثنا|حدثني|اخبرنا|اخبرني)|\s*،\s*عن(?![ء-ي])", text[end:end + 40]):
                route, at = [{"men": men, "together": False}], end
        while True:
            if route:
                men, end = self.said(text, at, route)
                if men:
                    route.append({"men": men, "together": False})
                    at, spoke = end, True
                    continue
            link = LINK.search(text, at)
            if not link:
                rest = text[at:]
                why = "text" if not re.search("[ء-ي]", rest) else "report"
                break
            gap = re.sub(r"-[^-]{0,80}-", " ", text[at:link.start()])          # «- قال يحيي: املاه علي هشام -»
            if "##" in gap:
                why = "page"
                break
            anew, verb = link.group(1) == "و" and not spoke, link.group(2)      # «قال الزهري: واخبرني» goes on from al-Zuhri
            spoke = False
            turn = bool(HAWALA.search(gap))
            if route:
                companion = any(self.judge.a_companion(m.split()) for m in route[-1]["men"])
                if not turn and (self.judge.report(gap) or companion and not ONLY_FILL.match(gap) and not anew):
                    why = "report"
                    break
            elif self.judge.report(gap):
                why = "report"
                break
            men, end = self.group(text, link.end(), verb)
            note = note or "في حديثه" in gap                     # «قال بهز في حديثه عن حماد: قال: حدثنا اسحاق»: the same men once more
            if note and men and route and self.again(men, route):
                at = end
                continue
            if not men and verb in LOOSE[:4] and (before := VERB_LAST.search(gap)) and self.reader.person(before.group(1).split(), "سمع") == "name" and words_at(before.group(1))[0] == before.group(1).split() \
                    and not any(self.named(before.group(1).split(), m) for r in route for m in r["men"]):
                route.append({"men": self.men(before.group(1).split()), "together": False})       # «قال: عمرو بن مره اخبرني»
                at, spoke = link.end(), True
                continue
            if verb in ASKED and not (men and route and self.judge.a_companion(men[0].split())):
                why = "report"
                break
            if len(men) > 1 and route and self.judge.a_companion(men[0].split()) and (more := re.match(rf"{sc.GAP}(?:عن|حدثنا)(?![ء-ي])", text[end:])) and self.name(text, end + more.end(), "عن")[0]:
                route, why = [*route, {"men": men[:1], "together": False}], "second route"     # «عن ابن عمر. وايوب، عن نافع»: whose pupil Ayyub was is not said
                break
            if not men:
                if verb in STRICT or re.match(r"[^ء-ي]*(?:رسول|النبي|نبي)(?![ء-ي])", text[link.end():]):
                    why = "report"
                    break
                if turn and route:
                    done.append(route)
                    route = []
                at = link.end()                                  # «حدثه، انه سمع», «قال يحيي: اخبرنا. وقال الاخران: حدثنا»
                continue
            says = SAYS.fullmatch(gap) if verb == "عن" and route else None
            if says and self.reader.person(says.group(1).split(), "سمع") == "name" and words_at(says.group(1))[0] == says.group(1).split() and not any(self.named(says.group(1).split(), m) for r in route for m in r["men"]):
                route = [*route, {"men": self.men(says.group(1).split()), "together": False}]       # «حدثنا عبد الرحمن، قال حماد، عن عمار»
                gap = ""
            both = bool(TOGETHER.search(gap)) and bool(route)
            here = {"men": men, "apart": self.stopped and text[:at].count("،") > text[:at].count("."), "all": both, "together": both and len(route[-1]["men"]) == 1, "stop": "." in gap and verb in LOOSE[:4]}
            back = self.speaker(gap, route) if route and not turn else None
            if back and re.search(r":\s*قال\s*:?[\s\-]*$", gap):   # «قال مسدد: قال: حدثنا علي»: how he worded the same link
                back = None
                if self.again(men, route[-1:]):
                    at = end
                    continue
            if back and back[0] < len(route) - 2 and self.again(men, route):
                why = "report"                                   # «قال محمد بن رمح: سمعت الليث يقول»: a remark
                break
            if back and back[0] == len(route) - 2 and (route[-1].get("all") or self.again(men, route[-1:])):
                at = end                                         # «جميعا عن ابن عليه. قال زهير: حدثنا اسماعيل»: the same teacher once more
                continue
            if turn:
                if route:
                    done.append(route)
                route = [here]
            elif back and back[0] < len(route) - 1:
                i, who = back
                if len(route[i]["men"]) > 1:                     # «قال زهير: حدثنا X. وقال ابن نمير: حدثنا Y»: each has his own teacher
                    old = {**route[i], "men": [m for m in route[i]["men"] if m != who]}
                    done.append([*route[:i], old, *route[i + 1:]])
                else:
                    done.append(route)
                route = [*route[:i], {**route[i], "men": [who]}, here]
            elif route and anew and verb == "عن" and companion and (more := re.match(rf"{sc.GAP}عن(?![ء-ي])", text[end:])) and self.name(text, end + more.end(), "عن")[0]:
                why = "second route"                             # «عن جابر وعن ابي صالح، عن ابي هريره»: whose teacher Abu Salih was is not said
                break
            elif route and anew and verb == "عن":
                done.append(route)
                route = [*route[:-1], here]                      # «عن عطاء، وعن مجاهد»: both taught the man before
            elif len(route) > 1 and anew and verb in ONE_HEARER and re.search(r"(?<![ء-ي])قال[\s:]*$", gap):
                same = next((k for k, place in enumerate(route) if self.again(men, [place])), None)
                keep = same if same is not None else len(route) - 1 if "." in gap else len(route)
                if keep < len(route):                            # «ايوب، عن ابي قلابه. قال: وحدثني القاسم»: Ayyub speaks on
                    done.append(route)
                route = [*route[:keep], here]                    # «عن الزهري، قال: واخبرني عروه»: al-Zuhri speaks
            elif route and anew:
                done.append(route)
                route = [here]
            elif len(route) > 1 and len(route[-1]["men"]) > 1 and self.again(men, [*route[:-1], {"men": route[-1]["men"][:1]}]):
                # «محمد بن جعفر، حدثنا شعبه. وحجاج، حدثنا شعبه»: Hajjaj stands beside Muhammad b. Ja'far, not beside Shu'ba
                # («سفيان، عن مجاهد. وبشير، عن مجاهد»: beside Sufyan's pupil in the same way)
                first = [*route[:-1], {**route[-1], "men": route[-1]["men"][:1]}]
                k = next(k for k, place in enumerate(first) if self.again(men, [place]))
                done.append(first)
                route = [*route[:max(k - 1, 0)], {**route[-1], "men": route[-1]["men"][1:]}, here]
            elif len(route) > 1 and route[-1].get("apart") and verb in LOOSE[:4] and not both:
                done.append([*route[:-1], {**route[-1], "men": route[-1]["men"][:1]}])
                route = [{**route[-1], "men": route[-1]["men"][1:]}, here]       # «وكيع، حدثنا ابو سفيان. وابن جعفر، حدثنا عوف»
            else:
                route = [*route, here]
            at = end
            if len(route) >= MEN:
                why = "limit"
                break
        done = [r for r in [*done, route] if r]
        if len(done) == 1:                                       # «قبيصه، حدثنا سفيان. حدثني محمد بن بشار، حدثنا ابن مهدي، عن سفيان»: a lost «ح»
            for i in range(1, len(route) - 2):
                if route[i + 1].get("stop") and any(self.again(route[i]["men"], [r]) for r in route[i + 2:]):
                    return [route[:i + 1], route[i + 1:]], why
        return done, why

    @staticmethod
    def again(men, places):
        return any(same_man(a.split(), b.split()) for a in men for place in places for b in place["men"])

    def tail(self, route, later):
        """The names a broken route shares with a later one, or None."""
        for k, place in enumerate(later):
            if self.again(route[-1]["men"], [place]):
                return later[k + 1:]
        return next((later[k:] for k, place in enumerate(later) if k and place["together"]), None)

    def read(self, text):
        routes, why = self.routes(open_brackets(text[:LIMIT]))
        whole, left_out = [], 0
        for route in reversed(routes):
            if whole:
                rest = next((t for later in whole if (t := self.tail(route, later)) is not None), None)
                if rest is None and not any(self.judge.a_companion(m.split()) for m in route[-1]["men"]):
                    left_out += 1
                    continue
                route = [*route, *(rest or [])]
            whole.insert(0, route)
        chains = []
        for route in whole:
            for names in islice(product(*(place["men"] for place in route)), CHAINS_PER_ROUTE):
                names = [n for i, n in enumerate(names) if not i or n != names[i - 1]][:MEN]
                if len(names) > 1 and names not in chains:
                    chains.append(names)
        return {"chains": chains, "end": why, "left_out": left_out}
