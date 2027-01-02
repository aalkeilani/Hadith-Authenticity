"""B30: verdicts of Tahdhib al-Kamal that are stored under the wrong critic, and what that did to the scores.  Read-only.

engine/extract13.py gives every word of a passage to the critic who opens it.  Six things go wrong:
  glued     «قال البخاري: فيه كلام. وقال النسائي: ضعيف»: a short statement without a word of the lexicon is taken for a bare name and
            joined to the next one, so al-Nasaʾi's word goes to al-Bukhari;
  asked     «قال ابن أبي حاتم: سألت أبي عنه، فقال: ثقة»: the word goes to the man who asked, not to the one who answered;
  added     «زاد أبو حاتم: لا بأس به» after a statement of several critics;
  name      two men in one name, «النسائي. وقال أبو حاتم», stored as a critic of his own;
  father    «عبد الله بن أحمد بن حنبل، عن أبيه» is stored as Abu Hatim: the engine knows one father only;
  listed    «وذكره ابن حبان في الثقات، وقال: يخطئ» goes to the critic before Ibn Hibban: the engine cuts at «وقال » only, not at «وقال:».
This tool runs the extractor again (the output must be the stored extraction), follows who is speaking at the place where each word
stands, moves the word to him, and works out the narrators and the hadiths again as B21 did: alone, and with the corrections of
B21 and B25.

  python tools/audits/wrong_critic.py [--write] [--no-scores] [--other-table FILE] [--sample N]      (about 1 minute; scores need numpy, scipy)
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import merged_biographies as merged  # noqa: E402
import negated_books as books  # noqa: E402

neg = merged.neg
OUT = neg.ROOT / "docs" / "proposals" / "wrong_critic.json"
OUT_ROWS = neg.ROOT / "docs" / "proposals" / "wrong_critic_rows.jsonl"

# ---------------------------------------------------------------- names

ALIAS = {"أبو حاتم الرازي": "أبو حاتم", "أبو زرعة الرازي": "أبو زرعة", "العجلي": "أحمد بن عبد الله العجلي", "الدراقطني": "الدارقطني", "العقيلي": "أبو جعفر العقيلي",
         "يعقوب بن شيبة السدوسي": "يعقوب بن شيبة", "إبراهيم بن يعقوب السعدي": "إبراهيم بن يعقوب الجوزجاني", "أبو رزعة": "أبو زرعة", "يحيى ين معين": "يحيى بن معين",
         "يحيي بن معين": "يحيى بن معين", "ابن معين": "يحيى بن معين",
         "يحيى ابن معين": "يحيى بن معين", "أبو زكريا يحيى بن معين": "يحيى بن معين", "أبو زكريا": "يحيى بن معين", "ابن المديني": "علي بن المديني", "علي ابن المديني": "علي بن المديني",
         "ابن خراش": "عبد الرحمن بن يوسف بن خراش", "أحمد": "أحمد بن حنبل", "أبو عبد الله أحمد بن حنبل": "أحمد بن حنبل", "ابن سعد": "محمد بن سعد",
         "أبو الحسن الدارقطني": "الدارقطني", "أبو عبد الرحمن النسائي": "النسائي", "أبو داود السجستاني": "أبو داود", "محمد بن إسماعيل البخاري": "البخاري",
         "محمد بن إسماعيل": "البخاري", "ابن عدي": "أبو أحمد بن عدي", "ابن أبي حاتم": "عبد الرحمن بن أبي حاتم", "الحافظ أبو بكر الخطيب": "أبو بكر الخطيب",
         "الخطيب": "أبو بكر الخطيب", "أبو عبيد الأجري": "أبو عبيد الآجري", "أبو حاتم بن حبان": "ابن حبان", "الساجي": "زكريا بن يحيى الساجي",
         "مسلم بن الحجاج": "مسلم", "ابن نمير": "محمد بن عبد الله بن نمير", "الجوزجاني": "إبراهيم بن يعقوب الجوزجاني", "الأزدي": "أبو الفتح الأزدي",
         "ابن يونس": "أبو سعيد بن يونس", "يحيى بن سعيد القطان": "يحيى بن سعيد", "يحيى القطان": "يحيى بن سعيد", "دحيما": "دحيم", "ابن حان": "ابن حبان",
         "صالح بن محمد جزرة": "صالح بن محمد الأسدي", "الحاكم أبا عبد الله": "الحاكم أبو عبد الله", "صالح بن محمد البغدادي": "صالح بن محمد الأسدي", "صالح بن محمد": "صالح بن محمد الأسدي",
         "صالح بن محمد الحافظ": "صالح بن محمد الأسدي", "عبد الرحمن بن إبراهيم دحيم": "دحيم", "الدارمي": "عثمان بن سعيد الدارمي",
         "مالكا": "مالك", "محمد بن عمر": "الواقدي", "محمد بن عمر الواقدي": "الواقدي", "عبد الرحمن بن إبراهيم": "دحيم", "الواقدي وكاتبه محمد بن سعد": "محمد بن سعد", "محمد بن عبد الله بن عمار": "محمد بن عبد الله بن عمار الموصلي", "ابن عمار": "محمد بن عبد الله بن عمار الموصلي"}
# «my father»: whose son is speaking
FATHER = [(re.compile(r"^(?:ابنه )?(?:أبو محمد |أبو )?عبد الرحمن (?:بن|ابن) أبي حاتم|^ابن أبي حاتم|^عبد الرحمن$"), "أبو حاتم"),
          (re.compile(r"^(?:عبد الله|صالح) (?:بن|ابن) أحمد|^عبد الله$"), "أحمد بن حنبل"), (re.compile(r"^عبد الله (?:بن|ابن) علي (?:بن|ابن) المديني"), "علي بن المديني"),
          (re.compile(r"^(?:محمد|جعفر) (?:بن|ابن) (?:عثمان|أبي عثمان)"), None)]
PUPILS_OF_AHMAD = re.compile(r"المروذي|الأثرم|الميموني|حنبل بن إسحاق|أبو طالب|مهنا|الفضل بن زياد|بن هانئ|الخلال")
PUPILS_OF_IBN_MAIN = re.compile(r"الدوري|الدارمي|بن الجنيد|أبي خيثمة|الغلابي|بن محرز|البادا|إسحاق بن منصور|معاوية بن صالح|بن أبي مريم|بن الهيثم|المفضل بن غسان|عبد الخالق بن منصور|بن أبي عثمان الطيالسي|عبد الله بن شعيب")
TAIL = re.compile(r"\s+(?:أيضا|في موضع آخر|في موضع|مرة(?: أخرى)?|في رواية.*|في كتاب.*|في الكنى.*|الحافظ|مرارا|غير مرة|بعد ذلك|وغيره|فيه|عنه|يعني.*)$")
SAME = re.compile(r"^(?:أيضا|في|مرة|غير|بعد|عنه|هو|فيه|وغيره|له|لي|لنا|لهم|لها|ثم|ذلك|هذا|لل|ل[^ ]+ )")
CASE = [(re.compile(r"^أبا |^أبي (?=\S)"), "أبو "), (re.compile(r"^أباه$|^أبيه$|^أبي$|^والدي$"), "أبي")]


def one_name(raw: str) -> str:
    """The name in its usual form: no notes, «أبو» in every case, one spelling for one critic."""
    name = re.sub(r"\([^)]*\)|[()\[\]]", " ", raw)
    name = " ".join(name.replace("،", " ").split()).strip(" .-:")
    for _ in range(3):
        name = TAIL.sub("", name)
    for pattern, usual in CASE:
        name = pattern.sub(usual, name)
    name = re.sub(r"^لأبي (?=\S)", "أبو ", name)
    return ALIAS.get(name, name)


def names_in(raw: str, opener: str) -> list:
    """The critics a stretch of text names: «أبو زرعة ، وأبو حاتم» are two, and «الدوري عن يحيى بن معين» is Yahya."""
    out = []
    raw = re.sub(r"\([^)]*\)", " ", raw)
    parts = re.split(r"\s*،\s*و(?=[اأإدمشعيصبتوز])|\s*،\s*(?!\s*عن\b)(?=أبو|ال|ابن|دحيم)|\s+و(?=أبو |أبا |أبي |ابن |ال|يحيى |أحمد |دحيم|إبراهيم |عثمان )", raw)
    pupils = [bool(PUPILS_OF_IBN_MAIN.search(p) or PUPILS_OF_AHMAD.search(p)) and not re.search(r"\sعن\s", p) for p in parts]
    for i, part in enumerate(parts):
        if pupils[i] and i + 1 < len(parts) and (pupils[i + 1] or re.search(r"\sعن\s", parts[i + 1])):
            continue                                     # «إسحاق بن منصور، وأحمد بن سعد عن يحيى»: two pupils and one critic
        teller, *source = re.split(r"\s*،?\s+عن\s+", part.strip())
        name = one_name(source[-1] if source else teller)
        if name == "أبي":
            speaker = one_name(teller) if source else one_name(opener)
            name = next((f for p, f in FATHER if p.search(speaker)), None)
        elif name == "يحيى" and PUPILS_OF_IBN_MAIN.search(teller if source else opener):
            name = "يحيى بن معين"
        elif name == "أبو عبد الله" and PUPILS_OF_AHMAD.search(teller if source else opener):
            name = "أحمد بن حنبل"
        if name:
            out.append(name)
    return list(dict.fromkeys(out))


# ---------------------------------------------------------------- who is speaking

SAID = r"(?P<said>(?:و|ف|ثم )?(?:كذلك |كذا |هكذا )?قال(?: لي| لنا)?|و?زاد)\s+(?P<who>[^:؟!]{2,95}?|[^:؟!.]{96,150}?)\s*:"
ASKED = r"(?P<asked>و?(?:سألت|سمعت|سألنا|سمعنا|سئل|ذاكرت)|(?:و|ف)?(?:قلت|قيل) (?=ل))(?=\s*(?P<whom>[^:؟!،.]{1,60}))"
BARE = r"(?P<bare>(?:و|ف)?(?:قال|قالا|قلت|فقلت|قيل له|فقيل له|(?:يقول|يقولان)(?: (?:في|ل)[^:؟!.]{1,50}?)?|يحلف [^:؟!.]{1,60}?))\s*:"
USED = r"(?:و|ف)?كان (?P<used>[^:.،؟]{3,40}?)\s+يقول\s*:"
LISTED = r"و?ذكره (?P<listed>(?:أبو حاتم )?(?:محمد )?(?:بن|ابن) حبان|[^:؟!،.]{3,40}?(?= في (?:الطبقة|الكبير|الصغير|الضعفاء|كتاب)))"
TOLD = r"عن (?P<told>[^:؟!،.]{3,60}?)\s+أنه (?P<told_how>سئل|قال)(?=\s*[^\s])"     # «عن يحيى بن معين أنه سئل عن صدقة، فقال: …»
FROM = r"وعن (?P<source>يحيى(?: بن معين)?|أبيه|أحمد بن حنبل|علي بن المديني|أبي زرعة|أبي حاتم)\s*:"
MENTIONED = r"(?<=: )ذكر (?P<mentioned>أحمد بن حنبل|أبو عبد الله|أبي|يحيى(?: بن معين)?)(?=\s)"      # «ذكر أبي محمد بن كثير فضعفه، وقال: …»
EVENT = re.compile(r"(?:^|(?<=[\s.،(\-]))(?:" + "|".join((BARE, SAID, USED, ASKED, LISTED, FROM, TOLD, MENTIONED)) + ")")
CUT = re.compile(r"\s+(?:عن|عنه|عنها|يقول|يقولان|يحلف|يسأل|سئل|وسئل|وقيل|قال|قلت|فقال|وذكرا?|ذكر|عمن|غير|ما|من|أيما|هل|وأنا|وهو|يذكر|يثني|يوثق|يضعف|يحسن)(?=\s|$).*$")
NOT_A_NAME = re.compile(r"\.|\bثقة\b|\bروى\b|\bحدثنا\b|\bأخبرنا\b|\bحدثني\b|\bسمعت\b|\bسألت\b|رسول الله|النبي|\bكان\b|\bقلت\b|\bقال\b")
MEANT = re.compile(r"(?:ه|ته|له|لهم)?\s*[،\-]?\s*يعني\s*:?\s*(?P<whom>[^:؟!،.\-]{2,40})")      # «وسألته، يعني يحيى بن معين، عن …»
SECOND = re.compile(r"\s*،\s*و(?P<whom>(?:أبا|أبي|يحيى|أحمد|علي|محمد) [^:؟!،.]{2,40})")
STUDENTS = re.compile(r"روى عنه\s*:|روى له (?:البخاري|مسلم|أبو داود|الترمذي|النسائي|ابن ماج|الجماعة|الباقون)|ومن الأوهام")
SOMEBODY = "?"                                           # somebody else speaks, and the text does not let us say who

# B36: places that no rule above can follow, read by eye.  The pattern ends where the word begins.
HAND = [(re.compile(p + r"$"), man) for p, man in (
    (r"شهدت ابن عيينة ومعه ابن وهب\..{0,80}هذا عبد الله بن وهب ", "سفيان بن عيينة"),
    (r"حكايته عن الدارقطني\s*[;؛]\s*أنه ", "الدارقطني"),
    (r"وجدت في كتاب أبي بخط يده\. قلت له: يعني يحيى بن معين: ابن عرعرة؟ - فقال: ", "يحيى بن معين"),
    (r"وذكر له، يعني ليحيى بن معي[دن] .{0,330}", "يحيى بن معين"),
    (r"وقال المفضل بن غسان الغلابي : حدثنا يحيى بن معين، عن أبي المنذر من تجار أهل واسط، ", "يحيى بن معين"),
    (r"أن أبا عبد الله قيل له: أيما أحب إليك حماد بن زيد أو حماد بن سلمة؟ قال: ما منهما إلا ", "أحمد بن حنبل"),
    (r"قلت: إن أبا مسهر قال: أنبل أصحاب مكحول ثابت بن ثوبان، .{0,90}فلم يدفعه عن ", "دحيم"),
    (r"وقول يحيى بن معين \(هو ", "يحيى بن معين"),
    (r"سئل أبي عن حديث: تبني مدينةقال: ما حدث به إنسان ", "أحمد بن حنبل"),
    (r"حدثنا أبو داود الطيالسي، قال: حدثنا صاحب لنا يقال له أشرس من أهل الري ", SOMEBODY))]


NOBODY = {"غيره", "مرة", "أبي", "يحيى", "", "بعضهم", "أبو أحمد", "رجل", "شيخ", "الشيخ", "الحسن", "عبد الله", "عبد الرحمن", "محمد", "سفيان", "الحافظ", "أبو محمد", "أبو بكر",
          "أبو علي", "أبو القاسم", "أبو الحسن", "أبو عبد الله", "أبو جعفر", "له", "لهم", "لها", "علي", "إسحاق", "صالح", "أبو عبيد",
          "زاد", "في موضع آخر", "مرة أخرى", "عمرو", "إبراهيم", "يعقوب", "عباس", "عثمان", "حنبل", "أيوب", "ابن أبي مريم", "غير واحد"}


def one_of(short: str, before: str) -> list:
    """«زاد عثمان»: the man of the statement before whom the short name means, or his teacher if he only hands it on."""
    words = set(short.split()) - {"بن", "ابن", "أبو"}
    last = re.split(r"\s+عن\s+", before)                    # «عباس الدوري ، وأحمد بن سعد عن يحيى»: the teacher stands after the last pupil
    for part in re.split(r"\s*،\s*و|\s+و(?=[اأإعمحصي])", before):
        teller, *teacher = re.split(r"\s*،?\s+عن\s+", part)
        if words and words <= set(teller.split()) | set(one_name(teller).split()):
            return names_in(last[-1], "") if len(last) == 2 and before.find(part) < before.rfind(" عن ") else names_in(part, "")
        if words and teacher and words <= set(teacher[-1].split()):
            return names_in(teacher[-1], "")
    return names_in(short, "") if len(short.split()) > 1 or short.startswith("ال") else []


def my_father(before: str, now: list, answer: list | None) -> list:
    """«سمعت أبي يقول» where the son is not named beside it: he who opened the passage, or the man already quoted as the father."""
    if found := names_in("أبي", before.split(" عن ")[0].strip(" ،")):
        return found
    if set(answer or now) & {"أحمد بن حنبل", "أبو حاتم", "علي بن المديني"} and not answer:
        return now
    return ["أبو حاتم"] if (answer or now) == ["أبو زرعة"] else [SOMEBODY]      # «سألت أبا زرعة عنه … وسألت أبي»: only Ibn Abi Hatim asks both


def speakers(text: str, place: int, opener: list) -> tuple:
    """-> (the men speaking at this place of the passage, how the speech came to them): 'opener', 'glued', 'asked', 'added', 'listed',
    'question', 'unclear'."""
    for pattern, man in HAND:
        if pattern.search(text[:place]):
            return ([man], "asked") if man != SOMEBODY else ([], "unclear")
    now, how, asker, answer, before, way, since, spoke, last, outer = list(opener), "opener", None, None, "", "asked", 0, 0, 0, None
    for m in EVENT.finditer(text[:place + 1]):
        if m.end() > place:
            break
        between, last = text[last:m.start()], m.end()
        if m["said"]:
            who = m["who"].strip(" ،.")
            if m.start() < 3:                            # the opening of the passage: the engine's own reading of the name
                before = who
                continue
            if SAME.search(who + " "):
                continue
            who = re.split(r"\.\s*(?=وقال )", who)[-1].removeprefix("وقال ")
            if NOT_A_NAME.search(who):
                now, how, answer = [], "unclear", None
                continue
            if "زاد" in m["said"]:
                found = one_of(who, before)
                if how == "opener" and set(found) == set(now):       # «Yahya: …; ʿUthman added:» is Yahya again
                    continue
                now, how = found, "added"
            elif opener == ["محمد بن سعد"] and now == opener and one_name(who) in ("الواقدي", "الزهري"):
                now, how = [], "unclear"                 # «قال محمد بن عمر: مات سنة أربع ومئة، وكان ثقة»: the date is al-Waqidi's, the verdict may be Ibn Saʿd's
            else:
                outer = (answer, asker) if answer and m["said"] == "قال" else None        # the man asked quotes another: «فقال: قال وكيع: … قلت: فما تقول أنت؟»
                now, how, before = names_in(who, now[0] if now else ""), "glued", who
            answer, asker, spoke = None, None, m.end()
        elif m["listed"] and re.match(r"في |أيضا", m["listed"]) and way == "listed" and answer:
            continue                                     # «ذكره محمد بن سعد في الكبير … وذكره في الصغير»: still he
        elif m["listed"]:
            lister = "ابن حبان" if m["listed"].endswith("حبان") else one_name(m["listed"])
            asker, answer, way, since = None, [lister], "listed", m.end()
        elif m["mentioned"]:
            found = names_in(m["mentioned"], one_name(before)) or (my_father(before, now, answer) if m["mentioned"] == "أبي" else [])
            if found:
                asker, answer, way = asker or now, found, "asked"
        elif m["told"]:
            found = names_in(m["told"], "") or (my_father(before, now, answer) if re.search(r"(?:^|عن )أبي$", m["told"]) else [SOMEBODY])
            if m["told_how"] == "قال":
                now, how, answer = found, "asked", None
            else:
                asker, answer, way = asker or now, found, "asked"
        elif m["used"]:                                  # «كان أبو نعيم يقول: …»
            found = names_in(m["used"], (asker or now or [""])[0])
            now, how, answer = ([], "unclear", None) if NOT_A_NAME.search(m["used"]) else (found, "asked", None)
        elif m["source"]:
            now, how, answer = names_in(m["source"], one_name(before.split(" عن ")[0].strip(" ،"))), "glued", None
        elif m["asked"]:
            whom = CUT.sub("", " " + m["whom"].strip()).strip()
            whom = re.sub(r"^(?:و|ف)?ل(?=[^ ]{3})", "", whom) if "قلت" in m["asked"] or "قيل" in m["asked"] else whom
            whom = re.sub(r"^ل(?=أبي)", "", whom)
            if re.match(r"\s*عنه[اأ]?\s+(?=أب|ال|يحيى|أحمد|علي|ابن|محمد)", m["whom"]):          # «وسئل عنه أبو يحيى الأزهري، فقال: …»
                whom = CUT.sub("", " " + re.sub(r"^\s*عنها?\s+", "", m["whom"])).strip()
            told = re.findall(r"(?:أخبرنا|حدثنا|حدثني|أخبرني|أخبرناه) ((?:عبد الله|صالح) بن أحمد)", text[:m.start()])
            found = names_in(re.sub(r"^لدارقطني", "الدارقطني", whom), told[-1] if told else (asker or now or [""])[0])
            saying, meant = "قلت" in m["asked"] or "قيل" in m["asked"], MEANT.match(text, m.end())
            if whom == "أبي" and not found:
                found = my_father(before, now, answer)
            elif not whom and not saying and re.match(r"\s*يقول", text[m.end():]):
                found = [SOMEBODY]                       # «فقال: سمعت يقول: هو ضعيف»: the name is lost in print
            elif meant and (named := names_in(CUT.sub("", " " + meant["whom"]).strip(), "")):
                found, whom = named, meant["whom"]
            elif whom.split()[:1] in (["له"], ["لهم"], ["لها"], ["ه"]) or not whom or not found:       # «سألته عنه», «قلت له»
                if saying and how != "question" and re.match(r"\s*ل(?:ه|هم|ها)\s*(?:[،-]?\s*يعني[^:]{0,40})?:", text[m.end():]):         # the question itself is nobody's verdict; then the same man goes on
                    answer, way = (answer, way) if answer else (now, how)
                    now, how = [], "question"
                continue
            if (second := SECOND.match(text, m.end("whom"))) and re.search(r"\s(?:ف?قالا|يقولان)\s*:", text[second.end():second.end() + 90]):
                found = list(dict.fromkeys(found + names_in(CUT.sub("", " " + second["whom"]).strip(), "")))      # «سألت أبي، وأبا زرعة عنه، فقالا: …»
            asker, answer, way = asker or now, found, "asked"
            if saying:
                now, how = asker, "question"
        else:
            word = re.sub(r"^(يقول|يقولان|يحلف) .*", r"\1", m["bare"].lstrip("وف")).replace("يحلف", "يقول")
            if not answer and word == "قال" and STUDENTS.search(text[spoke:m.start()]):
                now, how = [], "unclear"                 # «روى عنه: أبو داود، وقال: …»: one of those named says it
            elif how == "question" and (quoted := re.fullmatch(r"\s*إن (?P<who>[^:؟.،]{3,40}?)\s*", between)) and word in ("قال", "يقول"):
                now, how = names_in(quoted["who"], "") or [SOMEBODY], "asked"        # «فقلت: إن يحيى بن معين قال: … قال: ما أعلم منه إلا خيرا»
            elif answer and word in ("قال", "قالا", "يقول", "يقولان"):
                if way == "listed" and re.search(r"روى|\.\s.*\.", text[since:m.start()]):
                    now, how, answer = [], "unclear", None               # «… روى له الترمذي، وقال:»
                else:
                    now, how = answer, way
            elif word in ("قلت", "قيل له") and outer and not answer:
                (answer, asker), way, outer = outer, "asked", None
                now, how = asker or [], "question"
            elif answer and word in ("قلت", "قيل له"):
                now, how = asker or [], "question"
    if how == "question" and answer and re.search(r"(?:^|\s)فقال\s", text[last:place]):       # «قلت لأبي زرعة: … أو علي بن عاصم، فقال علي بن غراب هو صدوق»
        now, how = answer, way
    return now, how


def places_of(text: str, clause: str, phrase: str) -> list:
    """Where the phrase stands in the clause, as places of the passage."""
    at = max(text.find(clause), 0)
    end = at + len(clause)
    found = [m.start() for m in re.finditer(re.escape(phrase), text[at:end])]
    return [at + p for p in found] or [p for p in [text.find(phrase, at)] if p >= 0]


def no_verdict(text: str, place: int, phrase: str) -> bool:
    """«في ذي الحجة» is a month and «ولهم شيخ آخر» another man of the name: the extractor takes both for words of praise."""
    return phrase == "حجة" and text[:place].endswith(("ذي ال", "ذي ")) or phrase == "شيخ" and text[place:].startswith("شيخ آخر")


def cause(passage: str, how: str) -> str:
    """Why the engine gave the word to the first speaker."""
    x = neg.extractor()
    if how != "glued":
        return how
    pieces = [p for p in x.SEG_SPLIT.split(passage) if p and p.strip()]
    first = pieces[0].strip() if pieces else ""
    if re.search(r"(سألت|قلت له|قيل له|ذكروا عند|سئل عن)", first) and not any(p in first for p in x.PHRASES):
        return "a question joined to the next statement"
    return "a short statement taken for a bare name" if len(first) <= 70 else "other"


def father_of(critic: str, via: str | None, text: str) -> str | None:
    """«عبد الله بن أحمد بن حنبل، عن أبيه» is stored as Abu Hatim: the engine takes every «his father» for him."""
    if one_name(critic) != "أبو حاتم" or not via or not re.search(r"عن (?:أبيه|أبي)\s*:", text[:len(via) + 60]):
        return None
    father = next((f for p, f in FATHER if p.search(one_name(via))), "?")
    return None if father == "أبو حاتم" else father


def judge(t: dict, known: set) -> list:
    """[(phrase, men who say it, how)] for the words of a verdict that its critic does not say himself."""
    if not t.get("segment"):                             # «وثقه النسائي»: the critic is named with the word
        return []
    text, clause = " ".join(t["segment"].split()), " ".join(t["clause"].split())
    stored, two = names_in(t["critic"], t.get("via") or ""), None
    if re.search(r"\.?\s*\(?وقال ", t["critic"]):
        two = names_in(re.split(r"\(?وقال ", t["critic"])[-1], "")
        two = two if set(two) <= known else None
    father, out = father_of(t["critic"], t.get("via"), text), []
    for phrase in dict.fromkeys(t["phrases"]):
        places = places_of(text, clause, phrase)
        if places and all(no_verdict(text, p, phrase) for p in places):
            out.append((phrase, [], "no verdict"))
            continue
        said = [speakers(text, p, two or stored) for p in places]
        if not said or any(how == "opener" for _, how in said):
            if two and said:
                out.append((phrase, two, "name"))
            elif father:
                out.append((phrase, [father], "father"))
            continue
        men, how = said[0]
        men = [m for m in men if m]
        if how == "question" or how == "unclear" or not men or not set(men) <= known:
            out.append((phrase, men, "question" if how == "question" else "unclear"))
        elif not set(men) & ({father} if father else set(stored)):
            out.append((phrase, men, how))
    return out


# ---------------------------------------------------------------- from the book to the table

def eligible_names() -> tuple:
    """-> (critics whose verdicts the fit takes, critics it has parameters for)"""
    listed = json.loads((neg.ART / "critic_whitelist.json").read_text(encoding="utf-8"))
    params = json.loads(neg.ce.PARAMS.read_text(encoding="utf-8"))
    return set(listed["whitelist"]) - set(listed["relator_only"]) - set(listed["bio_only"]), set(params["mem"]["critics"]) | set(params["hon"]["critics"])


def known_critics(table: list) -> set:
    count = Counter(one_name(g["critic"]) for r in table for g in r.get("groups") or [])
    return {c for c, n in count.items() if n >= 2 and len(c.split()) <= 7 and "وقال" not in c} - NOBODY


def passages() -> list:
    """[(header, verdicts with their passage)] per entry; stops unless the stored extraction comes out."""
    x, extract, out = neg.extractor(), merged.extractor_with_sentences(), []
    stored = neg.flag.read_jsonl(neg.ART / "tahdhib_stage1_v13_raw.jsonl")
    files = [str(neg.ART / f) for f in ("tahdhib_pages.jsonl", "tahdhib_toc.jsonl")]
    for _no, _title, text, _notes, reference in x.load_book_hybrid(*files):
        if not reference:
            section, tuples, *_ = extract(text)
            old = stored[len(out)]
            if old["header"] != section["header"][:120] or old["groups"] != json.loads(json.dumps(x.pool(tuples), ensure_ascii=False)):
                raise SystemExit(f"the extractor does not give the stored entry {len(out)}")
            out.append((old["header"], tuples))
    if len(out) != len(stored):
        raise SystemExit("entries missing")
    later = neg.later_entries                            # B41
    return out + [(e.header, later.mark_again(extract(e.text)[1], e.parents, out)) for e in later.entries()]


REMAP = {"عبد الله بن أحمد بن حنبل": "أحمد بن حنبل", "صالح بن أحمد بن حنبل": "أحمد بن حنبل", "عباس الدوري": "يحيى بن معين", "حنبل بن إسحاق": "أحمد بن حنبل",
         "أبو بكر المروذي": "أحمد بن حنبل", "أبو طالب": "أحمد بن حنبل", "أبو بكر الأثرم": "أحمد بن حنبل", "مهنا بن يحيى الشامي": "أحمد بن حنبل"}


def persons(critic: str) -> set:
    """One critic under all his spellings; the engine later put some pupils' names under their teachers (pipeline_finalize.py)."""
    names = set(names_in(critic, ""))
    return names | {REMAP[n] for n in names if n in REMAP}


def in_row(row: dict, critic: str, phrase: str | None, scope: str) -> list:
    who = {" ".join(critic.split())} if "وقال" in critic else persons(critic)
    out = []
    for i, g in enumerate(row.get("groups") or []):
        his = {" ".join(g["critic"].split())} if "وقال" in g["critic"] else persons(g["critic"])
        if g["scope_kind"] == scope and his & who and (phrase is None or phrase in g["phrases"]):
            out.append(i)
    return out


def find(entries: list, table: list) -> tuple:
    """-> (verdicts to move, counts, every judged word)"""
    known, eligible = known_critics(table), eligible_names()[0]
    uids_of, own, every = neg.rows_of_entries(entries, table), defaultdict(set), []
    for k, (header, tuples) in enumerate(entries):
        for t in tuples:
            wrong = {p: (men, how) for p, men, how in judge(t, known)}
            for phrase in dict.fromkeys(t["phrases"]):
                if phrase not in wrong:
                    for uid in uids_of[k]:
                        own[(uid, phrase, t["scope_kind"])] |= persons(t["critic"])
                    continue
                men, how = wrong[phrase]
                every.append({"entry": k, "header": " ".join(header.split())[:60], "critic": t["critic"], "said_by": men, "how": how, "phrase": phrase, "scope": t["scope_kind"],
                              "clause": " ".join(t["clause"].split())[:130], "passage": " ".join(t["segment"].split()), "uids": sorted(uids_of[k]), "again": t.get("again", False)})
    moves, count = {}, Counter()
    for e in every:
        count[f"words: {e['how']}"] += not e["again"]
        if e["how"] in ("question", "unclear", "no verdict") or not set(e["said_by"]) <= known:
            continue
        placed = False
        for uid in e["uids"]:
            row = table[uid]
            for i in in_row(row, e["critic"], e["phrase"], e["scope"]):
                placed, g = True, row["groups"][i]
                if "وقال" not in g["critic"] and persons(g["critic"]) & set(e["said_by"]):
                    count["right already: a later step put the pupil's name under his teacher"] += 1
                    continue
                key = (uid, i, e["phrase"])
                if key in moves:
                    moves[key]["to"] = list(dict.fromkeys(moves[key]["to"] + e["said_by"]))
                    continue
                if merged.from_other_books(g):
                    count["left alone: another book gives the first critic a verdict too"] += 1
                    continue
                keeps = bool(persons(g["critic"]) & own[(uid, e["phrase"], e["scope"])]) if "وقال" not in g["critic"] else False
                moves[key] = {"uid": uid, "group": i, "critic": g["critic"], "scope": e["scope"], "phrase": e["phrase"], "how": neg.reading(e["phrase"], e["clause"]),
                              "to": list(e["said_by"]), "kind": e["how"], "cause": cause(e["passage"], e["how"]), "in_fit": neg.in_fit(g),
                              "he_says_it_too": keeps, "clause": e["clause"], "passage": passage_part(e)}
        count["words in the table" if placed else "words not in the table"] += not e["again"]
    foreign = {(r["uid"], r["group"], f["phrase"]) for r in neg.flag.read_jsonl(merged.OUT_ROWS) for f in r["others"]}
    for m in moves.values():
        m["about_another_man"] = (m["uid"], m["group"], m["phrase"]) in foreign
        m["held"] = [c for c in m["to"] if in_row(table[m["uid"]], c, m["phrase"], m["scope"])]
        m["not_in_the_fit_there"] = [c for c in m["to"] if spelling(c, eligible) is None]
    return sorted(moves.values(), key=lambda m: (m["uid"], m["group"], m["phrase"])), dict(count), every


def words_that_are_no_verdict(every: list, table: list) -> dict:
    """The month «ذو الحجة» and «شيخ آخر», where they stand in the table as a critic's word."""
    at = sorted({(u, i, e["phrase"]) for e in every if e["how"] == "no verdict" for u in e["uids"] for i in in_row(table[u], e["critic"], e["phrase"], e["scope"])})
    return {"words": dict(Counter(e["phrase"] for e in every if e["how"] == "no verdict" and not e["again"])), "in_the_table": len(at), "in_the_fit": sum(neg.in_fit(table[u]["groups"][i]) for u, i, _ in at),
            "in_the_fit_by_word": dict(Counter(p for u, i, p in at if neg.in_fit(table[u]["groups"][i]))),
            "nothing_else_in_the_verdict": sum(table[u]["groups"][i]["phrases"] == [p] for u, i, p in at), "row_group_word": [list(a) for a in at]}


def other_forms(entries: list, known: set) -> dict:
    """Two rarer forms that no rule here follows: the critic named after the word («قاله النسائي»), or without a colon («وقال أبو حاتم ليس بالقوي»)."""
    name = "|".join(sorted(map(re.escape, known), key=lambda c: -len(c)))
    after, bare = [], []
    for header, tuples in entries:
        for t in tuples:
            if not t.get("segment") or t.get("again"):
                continue
            text, clause = " ".join(t["segment"].split()), " ".join(t["clause"].split())
            for phrase in dict.fromkeys(t["phrases"]):
                at = next(iter(places_of(text, clause, phrase)), None)
                if at is None:
                    continue
                case = {"header": " ".join(header.split())[:60], "critic": t["critic"][:60], "phrase": phrase, "text": text[max(0, at - 80):at + 60]}
                if re.match(r"[^.:]{0,40}?\sقاله\s+[^.:،]{3,40}", text[at:]):
                    after.append(case)
                m = re.search(r"\sو?قال (?:" + name + r")\s+(?!:)[^:.]{0,30}$", text[:at])
                if m and m.start() > 3:
                    bare.append(case)
    return {"named_after_the_word": after, "without_a_colon": bare}


def passage_part(e: dict) -> str:
    """The passage up to the word; its beginning and its end if it is long."""
    at = e["passage"].find(e["clause"])
    head = e["passage"][:max(at, 0) + len(e["clause"])]
    return head if len(head) <= 260 else head[:90] + " … " + head[-165:]


def spelling(name: str, eligible: set) -> str | None:
    """The spelling of the critic under which the fit takes his verdicts."""
    if name in eligible:
        return name
    return next((c for c in sorted(eligible) if one_name(c) == name), None)


# ---------------------------------------------------------------- the table with the words moved

def corrected_table(table: list, moves: list, before: list, reducer) -> dict:
    """{row: its new form}.  `before`: corrections of B21 and B25, applied first."""
    eligible = eligible_names()[0]
    rows = {}
    for c in before:
        rows[c["uid"]] = rows.get(c["uid"]) or {**table[c["uid"]], "groups": [dict(g) for g in table[c["uid"]]["groups"]]}
        rows[c["uid"]]["groups"][c["group"]].update(phrases=c["right_phrases"], obs_2d=c["right"], fit_weight=c["right_weight"])
    for uid in {m["uid"] for m in moves}:
        rows[uid] = rows.get(uid) or {**table[uid], "groups": [dict(g) for g in table[uid]["groups"]]}
    for m in moves:
        groups = rows[m["uid"]]["groups"]
        source = groups[m["group"]]
        if m["about_another_man"]:                       # B26: nothing to give to this narrator's critics
            continue
        word = m["phrase"] if m["how"] is None else neg.NOT_TRUST if m["phrase"] == neg.TRUST and m["how"] == "denied" else None
        for critic in m["to"] if word else []:           # a denied word arrives as the text has it («ليس بثقة»)
            name = spelling(critic, eligible)
            give(groups, m["scope"], name or critic, word, name is not None, reducer)
        gone = {m["phrase"], word} & set(source["phrases"])
        if not m["he_says_it_too"] and gone:
            left = [p for p in source["phrases"] if p not in gone]
            value, weight = reducer.value(source["critic"], left)
            source.update(phrases=left, obs_2d=value, fit_weight=weight)
    return rows


def give(groups: list, scope: str, critic: str, word: str, eligible: bool, reducer) -> None:
    """Put the word into the critic's own verdict, or make him one."""
    mine = [g for g in groups if g["scope_kind"] == scope and "وقال" not in g["critic"] and one_name(critic) in persons(g["critic"])]
    if any(word in g["phrases"] for g in mine):
        return
    if not mine:
        value, weight = reducer.value(critic, [word])
        groups.append({"critic": critic, "scope_kind": scope, "phrases": [word], "obs_2d": value, "fit_weight": weight, "grm_eligible": eligible, "semantics": []})
        return
    g = next((g for g in mine if neg.in_fit(g)), mine[0])
    phrases = [*g["phrases"], word]
    if (g.get("obs_2d") or [None, None]) == reducer.value(g["critic"], g["phrases"])[0]:
        value, weight = reducer.value(g["critic"], phrases)
    else:                                                # a value from another book's scale: only a lower word changes it
        new = reducer.value(g["critic"], [word])[0]
        value = [min((v for v in pair if v is not None), default=None) for pair in zip(g.get("obs_2d") or [None, None], new)]
        weight = g.get("fit_weight") or 1.0
    g.update(phrases=phrases, obs_2d=value, fit_weight=weight)


def effect(job: tuple) -> tuple:
    """Narrators and scores for one set of corrections (in a process of its own)."""
    name, moves, before, scores = job
    table, params = neg.flag.read_jsonl(neg.ce.FIT_INPUT), json.loads(neg.ce.PARAMS.read_text(encoding="utf-8"))
    rows = corrected_table(table, moves, before, neg.Reducer())
    change = {u: {a: {"old": neg.axis_mean(table[u], a, params), "new": neg.axis_mean(r, a, params)} for a in ("mem", "hon")} for u, r in rows.items()}
    change = {u: v for u, v in change.items() if any((v[a]["old"] is None) != (v[a]["new"] is None) or abs((v[a]["new"] or 0) - (v[a]["old"] or 0)) > 1e-9 for a in v)}
    out = {"rows": len(rows), **books.narrators_moved(change)}
    by_size = sorted(change, key=lambda u: (change[u]["mem"]["new"] or 0) - (change[u]["mem"]["old"] or 0))
    for label, uids in (("largest_falls_of_memory", by_size[:8]), ("largest_rises_of_memory", by_size[::-1][:8])):
        out[label] = [{"uid": u, "header": table[u]["header"].strip()[:60], **{a: [round(change[u][a][k] or 0, 2) for k in ("old", "new")] for a in ("mem", "hon")}} for u in uids]
    if scores:
        out["hadiths"] = {k: v for k, v in neg.hadiths(change, set()).items() if k != "with_a_man_called_not_trustworthy"}
    return name, out


def earlier_corrections() -> list:
    """The corrected verdicts of B21 (after A23) and B25, as `negated_books.measure` puts them together."""
    table, reducer = neg.flag.read_jsonl(neg.ce.FIT_INPUT), neg.Reducer()
    verdicts = [v for name in books.BOOKS for v in books.judged(name)] + books.judged_tt()
    first = books.tahdhib_side(neg.replay(), table)
    false, said, _lost = books.gather(verdicts, table)
    cases, _kept = books.cases_of(false, said, first, table, reducer, books.book_values())
    return cases + books.b21_cases(first, cases, said, table, reducer)


# ---------------------------------------------------------------- report

def other_table(path: Path, moves: list, table: list) -> dict:
    """Do the same verdicts stand under the same critics in another version of the table (same row numbers)?"""
    rows, found, used, kinds = neg.flag.read_jsonl(path), 0, 0, Counter()
    for m in moves:
        twins = [g for g in rows[m["uid"]].get("groups") or [] if g["critic"] == m["critic"] and g["scope_kind"] == m["scope"] and m["phrase"] in g["phrases"]]
        found += bool(twins)
        used += any(map(neg.in_fit, twins))
        kinds[m["kind"]] += bool(twins)
    return {"words": len(moves), "about_the_man_himself_and_in_the_fit_there": sum(not m["about_another_man"] and any(neg.in_fit(g) for g in rows[m["uid"]].get("groups") or []
            if g["critic"] == m["critic"] and g["scope_kind"] == m["scope"] and m["phrase"] in g["phrases"]) for m in moves), "same_word_under_the_same_critic_there": found, "used_by_the_fit_there": used, "by_kind": dict(kinds)}


def against_b25(moves: list) -> dict:
    """B25's 546 clauses: which of them are found here again."""
    mine = {(m["uid"], m["group"], m["phrase"]) for m in moves}
    old = [(p["uid"], p["group"], c["phrase"]) for c in neg.flag.read_jsonl(books.OUT_MOVED) for p in c["places"]]
    return {"places_in_b25": len(set(old)), "found_again": len(set(old) & mine), "new_here": len(mine - set(old))}


def summary(moves: list, count: dict) -> dict:
    really = [m for m in moves if not m["he_says_it_too"]]
    lone, his = [m for m in moves if m["to"]], [m for m in moves if not m["about_another_man"]]
    return {"counts": count, "moves": len(moves), "rows": len({m["uid"] for m in moves}), "verdicts": len({(m["uid"], m["group"]) for m in moves}),
            "in_the_fit": sum(m["in_fit"] for m in moves), "by_kind": dict(Counter(m["kind"] for m in moves).most_common()),
            "in_the_fit_by_kind": dict(Counter(m["kind"] for m in moves if m["in_fit"]).most_common()),
            "by_cause": dict(Counter(m["cause"] for m in moves if m["kind"] == "glued").most_common()),
            "the_first_critic_says_it_too": len(moves) - len(really), "the_right_critic_has_the_word_already": sum(len(m["held"]) == len(m["to"]) for m in lone),
            "said_by_a_critic_the_fit_does_not_take": sum(len(m["not_in_the_fit_there"]) == len(m["to"]) for m in lone), "about_another_man_b26_not_moved": sum(m["about_another_man"] for m in moves),
            "about_the_man_himself": {"words": len(his), "verdicts": len({(m["uid"], m["group"]) for m in his}), "rows": len({m["uid"] for m in his}), "in_the_fit": sum(m["in_fit"] for m in his),
                                      "in_the_fit_by_kind": dict(Counter(m["kind"] for m in his if m["in_fit"]).most_common())}, "denied_words": sum(m["how"] == "denied" for m in moves),
            "most_frequent": [{"kind": k, "stored_under": a, "said_by": b, "words": n} for (k, a, b), n in
                              Counter((m["kind"], m["critic"], " + ".join(m["to"])) for m in moves).most_common(25)],
            "against_b25": against_b25(moves)}


def measure(table: list, scores: bool, other: Path | None) -> tuple:
    kinds = {"next_critic": ("glued", "added", "name", "listed"), "asked": ("asked",), "father": ("father",)}
    with ProcessPoolExecutor(7) as pool:
        waiting = pool.submit(earlier_corrections)           # the seven other books, while this process reads the Tahdhib
        entries = passages()
        moves, count, every = find(entries, table)
        # words of critics whom the fit leaves out are often no verdicts at all («مذاهب الحديث» read as «ذاهب الحديث»): moved to a critic of
        # the fit they would count for the first time, so they are measured apart
        used = [m for m in moves if m["in_fit"]]
        jobs = [pool.submit(effect, ("alone", used, [], scores)), pool.submit(effect, ("also_words_the_fit_never_used", moves, [], scores)),
                *(pool.submit(effect, (f"{k}_alone", [m for m in used if m["kind"] in v], [], scores)) for k, v in kinds.items())]
        result = {**summary(moves, count), "no_verdict": words_that_are_no_verdict(every, table), "forms_not_followed": other_forms(entries, known_critics(table))}
        earlier = waiting.result()
        jobs += [pool.submit(effect, ("b21_and_b25", [], earlier, scores)), pool.submit(effect, ("with_b21_and_b25", used, earlier, scores))]
        result["effect"] = dict(j.result() for j in jobs)
    if other:
        result["other_table"] = other_table(other, moves, table)
    return result, moves, every


def show(sample: list) -> None:
    for i, m in enumerate(sample, 1):
        print(f"{i}. [{m['kind']}] {m['critic']} -> {' + '.join(m['to'])} | {m['phrase']}\n    {m['passage']}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help="write the two files in docs/proposals")
    ap.add_argument("--no-scores", action="store_true")
    ap.add_argument("--other-table", type=Path, help="another version of the narrator table, same row numbers")
    ap.add_argument("--sample", type=int, help="print this many random cases to read, and stop")
    ap.add_argument("--kind", help="with --sample: only this kind")
    ap.add_argument("--seed", type=int, default=30)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    table = neg.flag.read_jsonl(neg.ce.FIT_INPUT)
    if args.sample:
        moves, count, _ = find(passages(), table)
        print(json.dumps(summary(moves, count), ensure_ascii=False, indent=1))
        pool = [m for m in moves if args.kind in (None, m["kind"])]
        return show(random.Random(args.seed).sample(pool, min(args.sample, len(pool))))
    result, moves, _ = measure(table, not args.no_scores, args.other_table)
    text = json.dumps(result, ensure_ascii=False, indent=1)
    print(text)
    if args.write:
        OUT.write_text(text + "\n", encoding="utf-8", newline="\n")
        OUT_ROWS.write_text("".join(json.dumps({"header": table[m["uid"]]["header"].strip()[:60], **m}, ensure_ascii=False) + "\n" for m in moves), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
