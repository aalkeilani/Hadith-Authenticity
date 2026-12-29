"""B16: chains that stop before the last name of the isnad.  Six Books and Ahmad, read-only over data/ and engine/, no rescoring.

The chain reader (`extract_all_chains`, engine/fusion_v49e10.py) takes a name only if it can see what comes after it: another
«عن» or «حدثنا», «رسول الله», «ﷺ», or a quotation.  The last man is usually followed by something else («عن أبي هريرة، قال: كان …»),
so he is not taken.  A second rule ends the chain when «رسول الله» or «ﷺ» comes within 30 letters after a name.

    python tools/audits/written_names.py --work DIR --workers 12         (about 5 minutes, needs numpy and scipy)
    python tools/audits/short_chains.py DIR/written_names.jsonl [--write] [--sample N --seed S [--whole]]

The reader is run again here step by step, to know where in the text each stored chain ends and why.  `follow` then reads what
the text says directly after that place.  A chain is called short only if the next words are a link word and a name.

--write fills docs/proposals/short_chains.json (counts) and short_chains_units.jsonl, one line per hadith:
{"book", "pos", "short": [[chain, cause, [the names left out]], ...]}, with "heading" as a fourth item where Ahmad's section heading
chose the last row.  --sample prints N random short chains (with --whole:
chains called whole) and their text.  About a minute; needs numpy and scipy, because it loads the engine's own reader."""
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
from no_name import DOCS, no_name  # noqa: E402
from wrong_bindings import A2D, CANON, load_table, run_a2, scored_part, scores  # noqa: E402

BOOKS = ("bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "ahmad")
TAIL = 400                                                       # letters of text kept after the end of a chain
RULE, UNSEEN, LIMIT = "30-letter rule", "end of the name not seen", "limit of 12 names or 1200 letters"
JOINS = "a route that ends at «ح»"

# ---------------------------------------------------------------- what the engine's reader did

HAWALA = r"\sح\s+(?=و?(?:قال[:\s]*)?(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا|حثنا))"      # its line 73


def walk(seg, chain_re):
    """The reader's own loop (lines 77-86) with places: -> ([(name, start, end)], what ended it)."""
    cut, out, why = seg[:1200], [], UNSEEN
    for m in chain_re.finditer(cut):
        name = re.sub(r"\s+", " ", (m.group(1) or m.group(2) or "").strip(" ،"))
        if len(name) >= 3 and not any(w in name for w in ("رسول", "النبي", "باب", "كتاب")):
            out.append((name, m.start(), m.end()))
        if "رسول الله" in cut[m.end():m.end() + 30] or "ﷺ" in cut[m.start():m.end() + 30]:
            why = RULE
            break
        if len(out) >= 12:
            why = LIMIT
            break
    if out and len(cut) < len(seg) and len(cut) - out[-1][2] < 60:
        why = LIMIT
    return out, why


def ends_by_segment(text, chain_re):
    """For every route of a text its chain, or None: (names, what ended it, the text after its end, [the text between its names])."""
    out = []
    segs = re.split(HAWALA, text)
    for n, seg in enumerate(segs):
        got, why = walk(seg, chain_re)
        if got and n + 1 < len(segs) and not re.search("[ء-ي]", seg[got[-1][2]:]):
            why = JOINS                                          # its other names stand once, behind the last route
        between = [seg[a[2]:b[1]] for a, b in zip(got, got[1:])]
        out.append(([g[0] for g in got], why, seg[got[-1][2]:got[-1][2] + TAIL], between) if len(got) >= 2 else None)
    return out


def ends(text, chain_re):
    """Every chain of a text."""
    return [chain for chain in ends_by_segment(text, chain_re) if chain]


def stored_texts(wn, book):
    """The texts the engine read, in the order of the stored units; None for Ahmad's continuation rows."""
    fus = wn.MUS.fus
    if book == "ahmad":
        return [None if u.get("continuation") else wn.MUS.normalize_unit(u["body"][:3000])[0] for u in wn.units_of("musnad_units.jsonl")]
    return [body for _, body in fus.load_units(book) if fus.extract_all_chains(body)]


def read_book(job):
    folder, book = job
    import written_names as wn
    wn.load_engine(folder)
    fus = wn.MUS.fus
    out = []
    for text in stored_texts(wn, book):
        found = [] if text is None else ends(fus.norm(text), fus.CHAIN_RE)
        if text is not None and not {tuple(f[0]) for f in found} <= set(map(tuple, fus.extract_all_chains(text))):
            raise ValueError(f"{book}: the reader gives other names than `walk`")
        out.append(found)
    return book, out


# ---------------------------------------------------------------- what the text says next

PROPHET = {"النبي", "رسول", "نبي", "ﷺ"}
KIN = {"ابيه", "ابي", "ابوه", "اباه", "ابيها", "ابيهما", "ابيهم", "جده", "جدي", "جدته", "جدها", "عمه", "عمي", "عمته", "امه", "امي", "امها", "اخيه", "اخي", "خاله", "خالته", "مولاه", "مولاته"}
SPOKE = "قال|قالت|قالا|قالوا|يقول|تقول|يحدث|تحدث|يخبر|تخبر"
# a verb whose object is the man before: «أن أبا هريرة حدثه، عن …»; it counts as a link only when a name follows it at once
TOLD = "حدثه|حدثهم|حدثها|حدثته|حدثتهم|حدثاه|اخبره|اخبرهم|اخبرها|اخبرته|انباه"
FILL = rf"(?:(?:{SPOKE}|{TOLD}|انه|انها|انهما|جميعا|كلاهما|كلهم|بها?|يعني|و?هو|ذلك)(?![ء-ي])|\([^()]{{0,60}}\)|-[^-]{{0,60}}-)"
PLAIN = r"(?:عن|حدثنا|حدثني|حدثتني|حدثتنا|اخبرنا|اخبرني|اخبرتني|انبانا|انباني|نباني|سمعت|سمع|سمعنا|سمعا)"
GAP = r"[^ء-ي(\-]*"
NEXT = re.compile(rf"{GAP}(?:{FILL}{GAP})*?و?({PLAIN}|{TOLD})(?![ء-ي]){GAP}")
HEARD = re.compile(rf"{GAP}(?:{FILL}{GAP})*?و?({PLAIN})(?![ء-ي]){GAP}")
SAID = re.compile(rf"{GAP}(?:{FILL}{GAP})*?(ان|{SPOKE})(?![ء-ي]){GAP}")
WORD = re.compile(r"[ء-ي]+")
# where a name ends if no comma or stop ends it
AFTER_NAME = set("قال قالت قالا قالوا يقول تقول يحدث تحدث يخبر تخبر ان انه انها انهما عن في علي وهو وهي وكان وكانت كان كانت يعني حدثه حدثهم اخبره اخبرهم حدثنا "
                 "حدثني اخبرنا اخبرني سمع سمعت يرفعه رفعه يرويه مثله نحوه بمثله بنحوه بهذا هذا زوج صاحب رضي رضوان عليه وعن ثم اذ لما حين وقد قد فقال فقالت و ف".split())
GLUED = re.compile(r"حدث(?:ه|هم|ها)?(?![ء-ي])")                 # «أبا بشر يحدث»: the reader took «حدث» for the next link and left «ي» on the name


def fold(words):
    """«أبا هريرة», «أبي هريرة» -> «ابو هريره»."""
    return ["ابو", *words[1:]] if len(words) > 1 and words[0] in ("ابا", "ابي") else list(words)


def name_at(text):
    """The name a text opens with: -> (words, where it ends).  A comma, a stop, a bracket or a word of `AFTER_NAME` ends it."""
    words, end = [], 0
    for m in WORD.finditer(text):
        ali = not words and m.group() == "علي"                   # «علي» is also «على», but not as the first word of a name
        if words and re.search(r"[،؛.:؟!\"«»(\[\-]", text[end:m.start()]) or m.group() in AFTER_NAME and not ali or len(words) == 8:
            break
        if not words and re.search(r"[؟!\"«»﴿]", text[:m.start()]):
            break
        words.append(m.group())
        end = m.end()
    return words, end


class Reader:
    """Reads on after the end of a chain.  is_name(word): does a biography know the word as somebody's name?"""

    def __init__(self, is_name, companions, only_companions=lambda name: False):
        """companions: famous names.  only_companions(name): is every man whose heading fits this name a Companion?"""
        self.is_name, self.companions, self.only_companions = is_name, companions, only_companions

    def person(self, words, link=""):
        """"name" | "kin" | "unnamed" | None for the words after a link word."""
        if not words or words[0] in PROPHET or words[:2] == ["علي", "المنبر"]:
            return None
        if words[0] in ("رجلا", "شيخا", "الناس") and not link.startswith("سمع"):      # «لا يمنعن رجلا منكم», «حدث الناس»: the report itself
            return None
        first = words[0]
        if first in KIN and (len(words) == 1 or first != "ابي" or words[1] in KIN):
            return "kin"
        if no_name(" ".join(words)) == "person" or first in ("رجل", "رجلا", "رجال", "شيخ", "شيخا", "امراه", "بعض", "غير", "من", "ناس", "نفر", "اشياخ", "عمن"):
            return "unnamed"
        if no_name(" ".join(words)) == "thing":
            return None
        if first in ("ابو", "ابي", "ابا", "ابن", "ام", "بنت", "ابنه"):
            return "name" if len(words) > 1 else None
        if first in ("عبد", "عبيد"):
            return "name"
        return "name" if self.is_name(first) or first.endswith("ا") and self.is_name(first[:-1]) else None

    def companion(self, words):
        """Does the name open with a famous Companion's (the closed list of round A2b)?"""
        ws = fold(words)
        ws = [ws[0][:-1], *ws[1:]] if ws and ws[0] in ("انسا", "جابرا", "عليا", "سعدا", "معاذا", "زيدا", "ثوبانا", "بلالا") else ws
        return any(" ".join(ws[:n]) in self.companions for n in range(1, 5)) and not (len(ws) > 1 and " ".join(ws[:2]) not in self.companions
                                                                                    and ws[1] == "بن" and " ".join(ws[:3]) not in self.companions)

    def follow(self, tail):
        """The names the text goes on with: [(words, kind)].  Empty: the chain is whole, as far as the text shows."""
        out = []
        if glued := GLUED.match(tail):
            tail = tail[glued.end():]
        while len(out) < 10:
            kind = None
            for link in (NEXT, HEARD):                           # «حدثه، انه سمع انسا»: no name behind «حدثه», so read past it
                step = link.match(tail)
                words, end = name_at(tail[step.end():]) if step else ([], 0)
                if kind := self.person(words, step.group(1)) if step else None:
                    break
            if kind is None:
                step = SAID.match(tail)                          # «أن ابن عمر قال», «قالت عائشة»: famous Companions only, the text may speak of anyone
                words, end = name_at(tail[step.end():]) if step else ([], 0)
                spoke = step and (step.group(1) != "ان" or re.match(rf"{GAP}(?:-[^-]{{0,60}}-{GAP})?(?:{SPOKE}|{TOLD}|سمع)(?![ء-ي])", tail[step.end() + end:]))
                kind = "said" if spoke and self.companion(words) else None
            if kind is None:
                return out
            out.append((words, kind))
            tail = tail[step.end() + end:]
        return out

    def swallowed(self, written):
        """«قتاده ان انسا», «نافع انه سمع ابن عمر» read as one name: does it hold a second man behind such words?"""
        m = re.search(r"[ء-ي]\s*[:،]?\s(?:ان|انه سمع|انها سمعت|سمع|سمعا|انه سال)\s+(.*)", written)
        words = name_at(m.group(1))[0] if m else []
        return bool(words) and (self.companion(words) or words[0] in KIN and words[0] != "ابي")


def make_reader(table):
    known = {n for place in ("own", "line") for n in table.by_name[place]}
    first = {n.split()[0] for n in known if n and n.split()[0] not in ("ابو", "ابن", "ام", "عبد")}
    verdicts = run_a2.b7_verdicts(run_a2.read_jsonl(CANON / "tahdhib_merged_v49ks.jsonl"))
    only = lambda name: bool(fits := table.fitting(name)) and all(verdicts[u] == "companion" for u in fits)  # noqa: E731
    surface = {" ".join(fold(s.split())) for s in A2D.a2b.COMPANION_SURFACE}
    return Reader(lambda w: w in first or "ال" + w in first or w[:2] == "ال" and w[2:] in first, surface, only)


def same_chain(written, names):
    """Is this stored chain the one with these names?  Two men joined by «و» make two chains that differ in one place."""
    return len(written) == len(names) and sum(a != b for a, b in zip(written, names)) <= 1


# ---------------------------------------------------------------- counting

def judge(reader, names, why, tail, between):
    """-> ("short" | "swallowed" | "no name" | "joins" | "whole", cause, names left out, places inside the chain where a name is left out)."""
    holes = [i for i, text in enumerate(between) if reader.follow(text)]
    last = name_at(re.sub(r"^عن\s+", "", names[-1]))[0]
    lost = reader.follow(tail)
    if reader.person(last, "سمع") is None:
        return "no name", why, [], holes
    if lost:
        return "short", why, lost, holes
    return ("swallowed" if reader.swallowed(names[-1]) else "joins" if why == JOINS else "whole"), why, [], holes


def count_all(units, texts, reader, fused):
    """-> (counts per book, [every judged chain])."""
    counts, chains = defaultdict(Counter), []
    for unit in units:
        book, pos = unit["book"], unit["pos"]
        if book not in texts:
            continue
        found, count, hit = texts[book][pos], counts[book], Counter()
        count["hadiths"] += 1
        count["hadiths with a score"] += fused[book][pos] is not None
        for c, chain in enumerate(unit["chains"]):
            written = [w for w, _, _ in chain]
            src = next((f for f in found if f[0] == written), None) or next((f for f in found if same_chain(written, f[0])), None)
            if src is None:
                count["chains not found again"] += 1
                continue
            verdict, why, lost, holes = judge(reader, written, *src[1:])
            in_score = fused[book][pos] is not None and len(scored_part(chain)) > 0
            count["chains"] += 1
            count["chains " + verdict] += 1
            count["chains with a name left out in the middle"] += bool(holes)
            count["chains short or with a name left out in the middle"] += bool(holes) or verdict == "short"
            count["short chains whose last man was set by Ahmad's section heading"] += verdict == "short" and chain[-1][2]
            hit[verdict] += 1
            hit["scored " + verdict] += in_score
            hit["hole"] += bool(holes)
            if verdict == "short":
                last, kind = lost[-1]
                role = ("a famous Companion" if reader.companion(last) else {"kin": "a relative («his father»)", "unnamed": "somebody unnamed"}.get(kind)
                        or ("a Companion by the biographies" if reader.only_companions(" ".join(last)) else "another name"))
                count[f"cause: {why}"] += 1
                count[f"last name left out: {role}"] += 1
                count["names left out: " + ("1" if len(lost) == 1 else "2" if len(lost) == 2 else "3 or more")] += 1
            chains.append({"book": book, "pos": pos, "chain": c, "verdict": verdict, "why": why, "written": written,
                           "lost": [" ".join(w) for w, _ in lost], "kinds": [k for _, k in lost], "heading": chain[-1][2], "tail": src[2], "scored": in_score, "holes": holes})
        for key, label in (("short", "hadiths with a short chain"), ("scored short", "scored hadiths that use a short chain"),
                           ("swallowed", "hadiths with a swallowed name"), ("hole", "hadiths with a name left out in the middle")):
            count[label] += bool(hit[key])
        count["hadiths where every chain is short"] += hit["short"] == len(unit["chains"])
    return {b: dict(c) for b, c in counts.items()}, chains


def plain(name):
    """As tools/bukhari/common.py `norm`, for a comparison with the K2 names and the gold."""
    s = re.sub("[\u064B-\u0670\u0640]", "", name).translate(str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه", "ئ": "ي", "ؤ": "و", "ء": None}))
    ws = " ".join(re.sub("[^ء-ي]", " ", s).split()).split()
    return " ".join(fold(ws))


def after_last(route, last):
    """The names of a hand-read or K2 route that come after this name; None if the name is not in it."""
    want = plain(last).split()
    for i in range(len(route) - 1, -1, -1):
        have = "ابيه" if route[i] == "KIN:father" else "جده" if route[i] == "KIN:grandfather" else plain(route[i])
        have = have.split()
        n = min(len(have), len(want))
        if n and have[:n] == want[:n]:
            return route[i + 1:]
    return None


def bukhari_nums():
    digits = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
    path = CANON / "six_books_fused_v61.json"
    return [u["num"].translate(digits) for u in json.loads(path.read_text(encoding="utf-8"))["units"]["bukhari"]]


def compare(chains, routes, nums):
    """Our verdict on Bukhari's first chains beside another reading of the same hadiths: Counter of (verdict, what the other says)."""
    out, notes, seen = Counter(), [], set()
    for ch in chains:
        num = nums[ch["pos"]] if ch["book"] == "bukhari" else None
        if num not in routes or ch["chain"] or num in seen:
            continue
        seen.add(num)
        rests = [r for route in routes[num] if (r := after_last(route, " ".join(name_at(ch["written"][-1])[0]))) is not None]
        other = "last name not found there" if not rests else "goes on" if min(map(len, rests)) else "ends there"
        out[ch["verdict"], other] += 1
        if (ch["verdict"], other) in (("whole", "goes on"), ("short", "ends there")):
            notes.append([num, ch["verdict"], ch["written"][-1], ch["lost"], rests[0]])
    return {f"{a} here, {b}": n for (a, b), n in sorted(out.items())}, notes


def load_texts(books, workers):
    from provenance_replay import prepare
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        folder, _ = prepare(Path(tmp), "fusion_v49e10.py", [])
        with ProcessPoolExecutor(workers) as pool:
            return dict(pool.map(read_book, [(folder, b) for b in books]))


def show(ch):
    tail = " ".join(ch["tail"][:130].split())
    print(f"{ch['book']} @{ch['pos']} [{ch['why']}] {' < '.join(ch['written'][-3:])} || {' < '.join(ch['lost'])}\n      …{tail}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", type=Path)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--sample", type=int, default=0)
    ap.add_argument("--seed", type=int, default=16)
    ap.add_argument("--whole", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    units = [json.loads(line) for line in args.names.open(encoding="utf-8")]
    texts = load_texts(BOOKS, args.workers)
    counts, chains = count_all(units, texts, make_reader(load_table()), scores())
    if args.sample:
        want = "whole" if args.whole else "short"
        for ch in random.Random(args.seed).sample([c for c in chains if c["verdict"] == want], args.sample):
            show(ch)
        return
    nums = bukhari_nums()
    k2 = json.loads((DOCS / "bukhari" / "bukhari_v2_names.json").read_text(encoding="utf-8"))
    gold = {g["num"]: [g["names"]] for s in ("dev", "dev2")
            for g in map(json.loads, (DOCS / "bukhari" / f"bukhari_gold_{s}.jsonl").read_text(encoding="utf-8").splitlines())}
    ours = {(ch["book"], ch["pos"]) for ch in chains if ch["verdict"] == "short" and name_at(ch["written"][-1])[0][-1:] in (["ابيه"], ["ابي"])
            and ch["lost"][0].split()[0] in ("جده", "جدي", "جدته", "جدها")}
    by_k2, _ = compare(chains, k2, nums)
    by_gold, notes = compare(chains, gold, nums)
    lost = Counter(" ".join(fold(ch["lost"][-1].split())) for ch in chains if ch["lost"] and ch["verdict"] == "short")
    result = {"books": counts, "total": dict(sum(map(Counter, counts.values()), Counter())), "Bukhari beside the K2 names": by_k2,
              "Bukhari beside the hand-read chains (dev, dev2)": by_gold, "hand-read chains that disagree": notes,
              "hadiths that stop at «his father» before «his grandfather» (B14 found 455)": len(ours),
              "last names left out most often": lost.most_common(40)}
    text = json.dumps(result, ensure_ascii=False, indent=1)
    print(text)
    if args.write:
        (DOCS / "short_chains.json").write_text(text + "\n", encoding="utf-8", newline="\n")
        lines = defaultdict(list)
        cause = {RULE: "rule", UNSEEN: "unseen", LIMIT: "limit", JOINS: "joins"}
        for ch in chains:
            if ch["verdict"] == "short":
                lines[ch["book"], ch["pos"]].append([ch["chain"], cause[ch["why"]], ch["lost"], *(["heading"] if ch["heading"] else [])])
        (DOCS / "short_chains_units.jsonl").write_text("".join(
            json.dumps({"book": b, "pos": p, "short": s}, ensure_ascii=False) + "\n" for (b, p), s in lines.items()), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
