"""B19: names left out in the middle of a chain.  Six Books and Ahmad, read-only over data/ and engine/, no rescoring.

B16 (short_chains.py) found 9,691 chains where the text between two stored names holds a link word and a name that the chain
does not have.  Here every place between two stored names is judged by what the text there says:

    gap      one isnad goes on, and a man of it is missing             «يزيد، قال: أخبرنا [سفيان]، يعني ابن حسين، عن الزهري»
    joined   a second route begins; the man before it did not hear it  «حسن، حدثنا [ابن لهيعة]، قال: وحدثنا يحيى بن غيلان»
    run-on   the report begins there; what follows is another isnad or words of the report   «عن ثابت، عن [أنس]، قال: واصل النبي … تابعه …»
    same     the man left out is the next stored name: nothing missing «محمد بن جعفر، حدثنا [شعبة]. وحجاج، حدثنا شعبة»
    start    a man is missing before the first stored name            «حدثنا [محمد بن جعفر] وحجاج، قالا: حدثنا شعبة»
    beside   he is a second teacher beside the next one: nothing missing «عن [عطاء]، وعن مجاهد»

    python tools/audits/written_names.py --work DIR --workers 12         (about 5 minutes, needs numpy and scipy)
    python tools/audits/middle_names.py DIR/written_names.jsonl [--write] [--sample KIND --n N --seed S]

A run-on is looked for behind every stored name, also where no name is left out.  Places after it are not judged: the isnad is over.
--write fills docs/proposals/middle_names.json (counts) and middle_names_units.jsonl, one line per hadith:
{"book", "pos", "middle": [[chain, link before the place, kind, [names left out]], ...]}, without «same» and «beside».
About half a minute; needs numpy and scipy, because it loads the engine's own reader."""
import argparse
import json
import random
import re
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import short_chains as sc  # noqa: E402
from no_name import DOCS  # noqa: E402
from wrong_bindings import load_table, scored_part, scores  # noqa: E402

KINDS = ("run-on", "joined", "gap", "start", "same", "beside")
FAULTS = KINDS[:4]
MARKS = ("wrong_bindings", "namesake_bindings", "kin_words", "no_name", "grandfather_links", "phrase_links", "by_name_links")

BRACKETS = re.compile(r"\([^()]{0,120}\)|-[^-]{0,80}-|#+[^#]*#+|\[[^\[\]]{0,40}\]")
PROPHET = re.compile(r"ﷺ|رسول الله|النبي(?![ء-ي])")
QUOTE = re.compile("[\"“«﴿]")
WORD = re.compile(r"[ء-ي]+")
# words an isnad may hold between two names; everything else that is no name counts as text of the report
ISNAD = set("و ح قال قالا قالوا قالت يقول يعني وهو هو وهي ابن بن بنت ابنه ابو ابي ابا ام مولي عبد عبيد حدثنا حدثني حدثه حدثهم اخبرنا اخبرني اخبره اخبرهم انبانا انباني سمعت سمع "
            "عن وعن ان انه انها جميعا كلاهما كلهم كليهما وكلاهما المعني معني واحد وقال وقالا وقالوا وحدثنا وحدثني واخبرنا واخبرني اللفظ واللفظ لفظ حديثه حديث وهذا هذا لفظه له في علي "
            "الاخرون الاخر بهذا الاسناد وغيره غيره واخرون املاء قراءه عليه وانا اسمع من كتابه كتاب جده ابيه عمه اخيه امه جدته ابوه صاحب اخو اخي زوج يحدث يخبر ذكر قالوا رضي الله عنه عنهما عنها".split())
TOGETHER = re.compile(r"(?:قالا|قالوا|كلاهما|كليهما|جميعا|كلهم|سمعا|سمعوا|ثلاثتهم|اربعتهم)(?![ء-ي])")
SECOND = re.compile(r"[^ء-ي]*(?:يعني [ء-ي ]+[،,-]\s*)?و(?!هو |هي |كان |كانت |هذا |اسمه|اللفظ|لفظ|المعني|قد |وهم )(?=[ء-ي]{2})")          # «. وحجاج،», «، ويعقوب،»


HAWALA = re.compile(r"(?<![ء-ي])ح(?![ء-ي])")
# a rest that holds one of these tells a story, whatever names stand in it
STORY = re.compile(r"(?<![ء-ي])[وف]?(?:كنت|كنا|قلت|قلنا|سالت|سالنا|سئل|رايت|رايته|دخلت|دخلنا|اتيت|اتينا|جاء|جاءت|قدم|قدمت|قدمنا|خرج|خرجت|خرجنا|بعث|بعثني|نزل|نزلت|نهي|امر|امرنا|امرني|"
                   r"صليت|كتب|لقيت|سالته|احدثك|ذكر نحو|ذكر الحديث|لما|باب|الباب|مثل حديث|لم يذكر|اصح|روي|رواه|تابعه|قالت? ?: (?:كان|كانت))(?![ء-ي])")
SPEECH = re.compile(rf"(?<![ء-ي])(?:{sc.SPOKE})(?![ء-ي])(.*)")
NOTE = {"هو", "وهو", "يعني", "انا", "بذلك", "به", "بنحو", "بهذا", "نحوه", "او", "كل", "كلهم", "كلاهما"}       # «هو ابن القاسم -» is a man all the same
KIN_OF = {"عم", "خال", "اخ", "جد", "مولي", "خادم"}               # «عم له يقال له …»
ALIAS = [("عبد الله", "ابن مبارك")]                              # one man under two names (as `plain_name` gives them) where they stand side by side


# All places where «وعن» follows the man left out and no rule decides were read by eye.  These are no second teacher of the same man.
HAND = {**dict.fromkeys([("muslim", 1797, 2), ("nasai", 3219, 3), ("nasai", 81, 4), ("nasai", 974, 4), ("ibnmajah", 230, 4), ("ibnmajah", 1265, 4), ("ibnmajah", 1308, 3),
                         ("abudawud", 2035, 3), ("abudawud", 2197, 3), ("ahmad", 24756, 2), ("ahmad", 11073, 2), ("ahmad", 9606, 2), ("bukhari", 4574, 2),
                         ("bukhari", 1688, 2), ("bukhari", 4891, 3)], "joined"), ("tirmidhi", 2880, 2): "run-on",
        ("ahmad", 15893, 0): "gap", ("ahmad", 15893, 1): "joined", ("ahmad", 26565, 0): "gap"}


def places(text, chain_re):
    """As `ends` in short_chains.py, with the link word before each name: [(names, what ended it, text after, between, links, the text before the first name)]."""
    out = []
    for seg, whole in zip(re.split(sc.HAWALA, text), sc.ends_by_segment(text, chain_re)):
        if whole:
            got, _ = sc.walk(seg, chain_re)
            out.append((*whole, [link_word(seg[g[1]:g[2]]) for g in got], seg[:got[0][1]]))
    return out


def link_word(piece):
    """"عن", "told" or "third" («حدث ابن شهاب», «يحدث»): how the reader came to this name."""
    if re.match(r"(?:قال[:\s]*)?حدث\s", piece):
        return "third"
    return "عن" if re.match(r"(?:قال[:\s]*)?عن\s", piece) else "told"


def read_book(job):
    folder, book = job
    import written_names as wn
    wn.load_engine(folder)
    fus = wn.MUS.fus
    return book, [[] if text is None else places(fus.norm(text), fus.CHAIN_RE) for text in sc.stored_texts(wn, book)]


def load_places(books, workers):
    from provenance_replay import prepare
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        folder, _ = prepare(Path(tmp), "fusion_v49e10.py", [])
        with ProcessPoolExecutor(workers) as pool:
            return dict(pool.map(read_book, [(folder, b) for b in books]))


# ---------------------------------------------------------------- one place between two names

def plain_name(words):
    words = sc.fold(sc.name_at(re.sub(r"^عن\s+", "", " ".join(words)))[0])
    return [w[2:] if w[:2] == "ال" and len(w) > 4 else w for w in words]


def same_man(a, b):
    """Do two written names agree word by word as far as the shorter one goes?"""
    a, b = plain_name(a), plain_name(b)
    if any({" ".join(a[:2]), " ".join(b[:2])} == set(pair) for pair in ALIAS):
        return True
    n = min(len(a), len(b))
    if n == 1 and (a[0] in sc.KIN or b[0] in sc.KIN):
        return False                                             # «his father» twice is seldom the same man
    return n > 0 and a[:n] == b[:n] and not (n == 1 and a[0] in ("ابو", "ابن", "ام", "عبد"))


class Judge:
    def __init__(self, reader, usual=frozenset()):
        """usual: words that open a chain's first or second name so often that they are names, whatever the biographies say («غندر»)."""
        self.reader, self.usual = reader, usual

    def a_companion(self, words):
        return self.reader.companion(words) or len(words) > 1 and self.reader.only_companions(" ".join(sc.fold(words)))

    def foreign(self, text):
        """Words that belong neither to an isnad nor to a name."""
        out = []
        for word in WORD.findall(BRACKETS.sub(" ", text)):
            bare = word[1:] if word[0] == "و" and len(word) > 3 else word
            nisba = bare[:2] == "ال" and bare[-1] == "ي"
            if not (nisba or {word, bare} & ISNAD or self.reader.is_name(bare) or bare[-1] == "ا" and self.reader.is_name(bare[:-1])):
                out.append(word)
        return out

    def report(self, text):
        """Is this the text of a report, not of an isnad?"""
        plain = BRACKETS.sub(" ", text)
        if PROPHET.search(plain) or STORY.search(plain):
            return True
        strange = len(self.foreign(text))
        return strange >= 4 or strange >= 2 and bool(QUOTE.search(plain))

    def piece(self, name):
        """Is this stored «name» a piece of the report, or does it hold one («عائشة قالت: من»)?"""
        words = sc.name_at(re.sub(r"^عن\s+", "", name))[0]
        if not words:
            words = WORD.findall(name)[:1]
        said = SPEECH.search(BRACKETS.sub(" ", name))
        return self.nobody(words, name) or bool(said and self.foreign(said.group(1)))

    def nobody(self, words, name):
        return self.reader.person(words, "سمع") is None and not set(WORD.findall(name)[:2]) & (NOTE | KIN_OF | self.usual)

    def lost(self, text):
        """The names the text goes on with, as in B16, without «وقال الآخران»."""
        return [(words, kind) for words, kind in self.reader.follow(text) if words[0] not in ("وقال", "وقالا", "وقالوا", "قال")]

    def rest(self, text):
        """The text between two stored names after the names left out there."""
        lost = self.lost(text)
        at = 0
        for words, _ in lost:
            found = re.compile(r"[^ء-ي]+".join(map(re.escape, words))).search(text, at)
            at = found.end() if found else at
        return lost, text[at:]

    def place(self, text, link, following, before=()):
        """-> (kind or None, names left out).  following, before: the stored names after and before this place."""
        lost, rest = self.rest(text)
        if self.report(rest) or self.nobody(WORD.findall(following[0])[:3], following[0]):
            return "run-on", lost
        if before and re.search(r"\sو$", before[-1]) and link == "told":
            return "joined", lost                                # «وكيع (ح) و|حدثنا»: the reader kept the sign of a new route in the name
        if not lost:
            return None, []
        beside_him = [words for m in re.finditer(r"(?<![ء-ي])و(?=[ء-ي]{2})", rest) if (words := sc.name_at(rest[m.end():])[0])]
        if same_man(lost[0][0], following[0].split()) or SECOND.match(rest) and beside_him and same_man(beside_him[0], following[0].split()):
            return "same", lost                                  # also «وكيع، حدثنا إسرائيل، وشريك. وحجاج، حدثنا شريك»
        if any(plain_name(b.split()) == plain_name(following[0].split()) for b in before):
            return "joined", lost                                # a man who stands in the chain already: another route starts from him
        anew = re.search(r"[^ء-ي]و\s*(?:قال[:\s]*)?$", " " + rest)       # «، وعن مجاهد», «، قال: وحدثنا يحيى»
        if anew and link == "third":
            return "gap", lost                                   # «عن صالح، وحدث ابن شهاب»
        if anew:
            # «عن أنس، وعن ثابت»: nobody comes after a Companion, and where the man left out comes later both routes meet in him
            apart = link != "عن" or len(lost) > 1 or self.a_companion(lost[-1][0]) or any(same_man(lost[-1][0], f.split()) for f in following)
            return ("joined" if apart else "beside"), lost
        if HAWALA.search(rest) and re.search(r"[^ء-ي]و", rest):
            return "joined", lost
        again = list(re.finditer(r"(?<![ء-ي])" + r"[^ء-ي]+".join(map(re.escape, lost[-1][0][:2 if len(lost[-1][0]) > 1 and len(lost[-1][0][0]) < 5 else 1])) + r"(?![ء-ي])", rest))
        if again and len(self.foreign(rest[again[-1].end():])) == 0 and len(WORD.findall(rest[again[-1].end():])) <= 6:
            return "gap", lost                                   # «حدثنا هشام. ووكيع عن هشام، المعنى، حدثني أبي»: both heard the man left out
        if (second := SECOND.match(rest)) and not TOGETHER.search(rest):
            # «حدثنا إبراهيم، ويعقوب، حدثنا أبي»: a new route.  «أخبرنا معمر، وابن جريج، عن الزهري»: two men at one place.
            return ("joined" if link == "told" or "." in second.group() else "gap"), lost
        return "gap", lost

    def chain(self, names, between, links, head=""):
        """-> [(place, kind, names left out)] up to the first run-on.  Place -1 is before the first name."""
        out = [(-1, "start", [" ".join(w) for w, _ in lost])] if (lost := self.lost(head)) else []
        for i, text in enumerate(between):
            if i and self.piece(names[i]):                       # the report has begun inside this «name»
                out.append((i, "run-on", []))
                break
            kind, lost = self.place(text, links[i + 1], names[i + 1:], names[:i + 1])
            if kind:
                out.append((i, kind, [" ".join(w) for w, _ in lost]))
            if kind == "run-on":
                break
        return out


# ---------------------------------------------------------------- counting

def marked_links():
    """Every chain on which B10 to B18 mark a link: {(book, pos, chain)}."""
    out = set()
    for name in MARKS:
        for line in (DOCS / f"{name}_units.jsonl").read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            out |= {(row["book"], row["pos"], w[0]) for w in row["wrong"]}
    return out


def count_all(units, texts, judge, fused, marks):
    counts, chains = defaultdict(Counter), []
    for unit in units:
        book, pos = unit["book"], unit["pos"]
        if book not in texts:
            continue
        found, count, seen, clean = texts[book][pos], counts[book], set(), []
        for c, chain in enumerate(unit["chains"]):
            written = [w for w, _, _ in chain]
            src = next((f for f in found if f[0] == written), None) or next((f for f in found if sc.same_chain(written, f[0])), None)
            if src is None:
                count["chains not found again"] += 1
                continue
            _, why, tail, between, links, head = src
            verdict, _, _, holes = sc.judge(judge.reader, written, why, tail, between)
            got = [(i, HAND.get((book, pos, i), k) if k == "beside" else k, lost) for i, k, lost in judge.chain(written, between, links, head)]
            kinds = {k for _, k, _ in got}
            used = scored_part(chain) if fused[book][pos] is not None else range(0)
            touched = {k for i, k, _ in got if len(used) and i + 1 in used}
            worst = next((k for k in KINDS if k in kinds), None)
            faultless = verdict in ("whole", "joins") and not kinds & set(FAULTS)
            broken = faultless and verdict == "whole" and not WORD.search(tail) and not judge.a_companion(sc.name_at(written[-1])[0])
            whole = faultless and verdict == "whole" and not broken
            count["no fault here, but the route ends at «ح» and its last men stand behind another"] += faultless and verdict == "joins"
            count["no fault here, but the stored text stops after the last name, who is no Companion"] += broken
            count["chains"] += 1
            count["chains of B16's estimate"] += bool(holes)
            if holes:
                count[f"B16's estimate: {worst or 'nothing left out'}"] += 1
            elif "run-on" in kinds:
                count["run-on, not in B16's estimate"] += 1
            for k in kinds:
                count[f"chains with: {k}"] += 1
            count["chains with any fault here"] += bool(kinds & set(FAULTS))
            ended = any(k == "run-on" and lost for _, k, lost in got)
            count["run-on with a man left out before the report"] += ended
            count["run-on with a man left out before the report, not called short by B16"] += ended and verdict != "short"
            count["chains short (B16) or with any fault here"] += verdict == "short" or bool(kinds & set(FAULTS))
            count["chains neither short nor faulty here"] += whole
            count["chains neither short nor faulty here, no link marked"] += whole and (book, pos, c) not in marks
            seen |= {("hadiths", k) for k in kinds} | {("scored", k) for k in touched}
            if len(used):
                clean.append(whole)
            chains.append({"book": book, "pos": pos, "chain": c, "written": written, "between": [*between, head], "places": got, "holes": holes, "verdict": verdict, "whole": whole, "tail": tail})
        for what, k in seen:
            count[f"{'hadiths with' if what == 'hadiths' else 'scored hadiths that use'}: {k}"] += 1
        count["hadiths with any fault here"] += any(w == "hadiths" and k in FAULTS for w, k in seen)
        count["scored hadiths that use any fault here"] += any(w == "scored" and k in FAULTS for w, k in seen)
        count["scored hadiths"] += fused[book][pos] is not None
        count["scored hadiths whose chains have no fault"] += bool(clean) and all(clean)
    return {b: dict(c) for b, c in counts.items()}, chains


def usual_words(units):
    seen = Counter(ws[0] for u in units for chain in u["chains"] for w, _, _ in chain[:2] if (ws := WORD.findall(w)))
    return frozenset(w for w, n in seen.items() if n >= 5)


def show(ch, kind):
    print(f"\n{ch['book']} @{ch['pos']}.{ch['chain']} {ch['verdict']} | {' < '.join(ch['written'])}")
    for i, k, lost in ch["places"]:
        if k == kind:
            text = " ".join(ch["between"][i].split())
            print(f"   [{i}] {k} {lost}: «{text[:170]}{' … ' + text[-50:] if len(text) > 220 else text[170:]}»")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", type=Path)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--sample", choices=KINDS, action="append", default=[])
    ap.add_argument("--n", type=int, default=25)
    ap.add_argument("--seed", type=int, default=19)
    ap.add_argument("--workers", type=int, default=7)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    units = [json.loads(line) for line in args.names.open(encoding="utf-8")]
    texts = load_places(sc.BOOKS, args.workers)
    counts, chains = count_all(units, texts, Judge(sc.make_reader(load_table()), usual_words(units)), scores(), marked_links())
    for kind in args.sample:
        print(f"\n===== {kind}")
        for ch in random.Random(args.seed).sample([c for c in chains if any(k == kind for _, k, _ in c["places"])], args.n):
            show(ch, kind)
    text = json.dumps({"books": counts, "total": dict(sorted(sum(map(Counter, counts.values()), Counter()).items()))}, ensure_ascii=False, indent=1)
    print(text[text.index('"total"'):])
    if args.write:
        (DOCS / "middle_names.json").write_text(text + "\n", encoding="utf-8", newline="\n")
        lines = defaultdict(list)
        for ch in chains:
            for i, kind, lost in ch["places"]:
                if kind in FAULTS:
                    lines[ch["book"], ch["pos"]].append([ch["chain"], i, kind, lost])
        (DOCS / "middle_names_units.jsonl").write_text("".join(
            json.dumps({"book": b, "pos": p, "middle": m}, ensure_ascii=False) + "\n" for (b, p), m in lines.items()), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
