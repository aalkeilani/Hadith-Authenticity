"""R14: page re-cut of al-Darimi, Ibn Khuzayma and the Muwatta (proposal, read-only over data/).

    python tools/recut/chapter_recut.py --work DIR     # all three; DIR: scratch folder outside the repository
    python tools/recut/chapter_recut.py --work DIR --book muwatta

These exports emit two streams at the same time. One holds the numbered
hadiths; the other holds the chapter headings and the unnumbered pieces that
carry a hadith on. Each stream is in book order (the Muwatta's first stream is
sorted by hadith number instead). A hadith is therefore followed by a heading
from another page, and takes its `section` from there. Rule:

  1. tell the streams apart (`streams`);
  2. order each stream by volume and page, as emitted inside a page;
  3. merge the two page by page.

Page numbers settle step 3 unless a page holds both a heading and a hadith.
There the order is INFERRED (`merge`): a heading goes where its words fit the
hadiths after it, no chapter stays empty without need, and a loose piece follows
a hadith that is not closed. `chapter_sure` is false for the units this touches.
The Muwatta's chapters open with «حدثني يحيى، عن مالك» and go on with «وحدثني عن
مالك». The merge uses that. It also gives a check: `cue_check` runs the merge
without this formula and counts how often the two agree.

The parsers are the engine's own, with the settings that made the stored files
(docs/PROVENANCE.md). The run stops unless it reproduces the stored units.
Units are matched by the piece they start in, never by printed number.

Report: docs/proposals/chapter_sections.md. Writes docs/proposals/<book>/
<book>_recut_units.jsonl (changed units only) and <book>_recut_stats.json. Needs numpy and scipy for the scores.
"""
import argparse
import bisect
import importlib.util
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "audits"), str(ROOT / "tools" / "recut")]
import ibn_hibban_recut as ih  # noqa: E402
import matn_bleed as mb  # noqa: E402

BOOKS = ("darimi", "ibn_khuzayma", "muwatta")
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
NUMBER = re.compile(r"\s*([٠-٩]+)\s*-(?=\s)")
KITAB = re.compile(r"\s*(?:[٠-٩]+\s*-\s*)?(?:ومن\s+|من\s+)?(?:كتاب|كتب|جماع|ابواب|أبواب)\b")
BAB = re.compile(r"\s*باب\b")
NOTE = re.compile(r"(?m)^\s*([٠-٩]+)\s*-\s*قال (?:الألباني|الأعظمي)")        # the editors of Ibn Khuzayma
OPENS_CHAPTER = re.compile(r"\s*[٠-٩]+\s*-\s*(?:و?(?:حدثني|حدثنا)\s+|قال\s+)يحيى")
STOP = set("باب ذكر في من ما على عن الي ان اذا لا او و قال كان هو به له كل التي الذي بن ابن ابي ابو عبد الله النبي رسول "
           "صلي عليه وسلم غير بعد قبل عند هذا هذه ذلك دليل الدليل البيان جاء حدثنا اخبرنا حدثني مالك بلغه انه".split())

# Weights of the inferred merge, set by hand. FOOT_OF_PAGE and the two for the
# formula were added after reading 14 pages of each book (seed 2026).
EMPTY_CHAPTER, LOOSE_AFTER_HEADING, LOOSE_AFTER_CLOSED, BREAKS_SENTENCE = 0.6, 1.5, 0.8, 1.5
FOOT_OF_PAGE, FORMULA_INSIDE_CHAPTER, CHAPTER_WITHOUT_FORMULA = 0.3, 1.0, 0.3
LOOSE_FROM_PAGE_BEFORE = 0.1        # only settles ties


# ---------- the pieces ----------
def bare(text):
    return ih.MARKS.sub("", text).strip()


def kind(text):
    """bab, kitab, hadith, or loose (no number of its own at the start)."""
    text = bare(text)
    if BAB.match(text):
        return "bab"
    if KITAB.match(text):
        return "kitab"
    return "hadith" if NUMBER.match(text) else "loose"


def place(piece):
    return int(piece[0]), piece[1]


def streams(pieces):
    """-> (indexes of the hadith stream, of the heading stream), as emitted. The
    heading stream is the longest run in page order among the pieces without a
    hadith number; what does not fit it was emitted among the hadiths."""
    kinds = [kind(p[2]) for p in pieces]
    rest = [i for i, k in enumerate(kinds) if k != "hadith" and ih.LETTER.search(pieces[i][2])]
    tails, back = [], {}
    for i in rest:                                   # longest non-decreasing subsequence
        k = bisect.bisect_right([place(pieces[j]) for j in tails], place(pieces[i]))
        back[i] = tails[k - 1] if k else None
        tails[k:k + 1] = [i]
    headings, i = [], tails[-1] if tails else None
    while i is not None:
        headings.append(i)
        i = back[i]
    chosen = set(headings)
    return [i for i in range(len(pieces)) if i not in chosen and ih.LETTER.search(pieces[i][2])], headings[::-1]


# ---------- the inferred merge ----------
def words(text):
    text = re.sub("[أإآ]", "ا", bare(text)).replace("ى", "ي").replace("ة", "ه")
    out = set()
    for w in re.findall("[\u0621-\u064A]+", text):
        if w in STOP:
            continue
        w = re.sub("^(?:وال|فال|بال|كال|ال|لل)(?=..)", "", w)
        w = re.sub("(?<=...)(?:ها|هم|ات|ون|ين|ان|وا|ه)$", "", w)
        if len(w) > 1 and w not in STOP:
            out.add(w)
    return out


class Fit:
    """How well a heading's words occur in a hadith: 0 to 1, rare words count more."""

    def __init__(self, pieces):
        self.words = [words(p[2]) for p in pieces]
        seen = Counter(w for ws in self.words for w in ws)
        self.weight = {w: math.log(len(pieces) / n) for w, n in seen.items()}

    def __call__(self, heading, hadith):
        if heading is None:
            return 0.0
        total = sum(self.weight[w] for w in self.words[heading])
        return sum(self.weight[w] for w in self.words[heading] & self.words[hadith]) / total if total else 0.0


def closed(book, text):
    """Does the piece carry the editor's closing note? None where the edition has no such note."""
    if book == "darimi":
        return "[تعليق المحقق]" in bare(text)
    return bool(NOTE.search(bare(text))) or None


def merge(book, pieces, first, second, formula=True):
    """-> indexes in book order. Both streams keep their order; only the way they interleave on a page is inferred."""
    fit = Fit(pieces)
    kinds = [kind(p[2]) for p in pieces]
    unfinished = [ih.unfinished(p[2]) for p in pieces]
    is_closed = [closed(book, p[2]) for p in pieces]
    opens = [bool(OPENS_CHAPTER.match(bare(p[2]))) for p in pieces]
    pages = defaultdict(lambda: ([], []))
    for side, stream in enumerate((first, second)):
        for i in stream:
            pages[place(pieces[i])][side].append(i)

    def step(before, i):
        """Cost of piece i directly after piece `before`."""
        if before is None:
            return 0.0
        a, b = kinds[before], kinds[i]
        cost = EMPTY_CHAPTER if a == "bab" and b in ("bab", "kitab") else 0.0
        if a in ("bab", "kitab") and place(pieces[before]) != place(pieces[i]):
            cost += FOOT_OF_PAGE
        if formula and book == "muwatta" and b == "hadith":
            if a == "bab" and not opens[i]:
                cost += CHAPTER_WITHOUT_FORMULA
            elif a != "bab" and opens[i]:
                cost += FORMULA_INSIDE_CHAPTER
        if b == "loose":
            if place(pieces[before]) != place(pieces[i]):
                cost += LOOSE_FROM_PAGE_BEFORE
            own_report = book == "muwatta"           # there «وحدثني عن مالك» without a number is a report of its own
            if a in ("bab", "kitab") and not own_report:
                cost += LOOSE_AFTER_HEADING
            elif is_closed[before] and not own_report:
                cost += LOOSE_AFTER_CLOSED
        elif unfinished[before] and a not in ("bab", "kitab"):
            cost += BREAKS_SENTENCE
        return cost

    ends = {None: (0.0, None)}                       # last piece -> (cost so far, linked list of the order)
    heading = None
    for key in sorted(pages):
        left, right = pages[key]
        after = [heading]                            # chapter in force after j pieces of the heading stream
        for i in right:
            after.append(i if kinds[i] == "bab" else after[-1])
        grid = {(0, 0): ends}
        for a in range(len(left) + 1):
            for b in range(len(right) + 1):
                if a == b == 0:
                    continue
                here = {}
                for source, i, extra in (((a - 1, b), left[a - 1] if a else None, True),
                                         ((a, b - 1), right[b - 1] if b else None, False)):
                    if i is None or source not in grid:
                        continue
                    gain = fit(after[b], i) if extra and kinds[i] == "hadith" else 0.0
                    best = min(((c + step(last, i) - gain, n, path) for n, (last, (c, path))
                                in enumerate(grid[source].items())), key=lambda x: x[:2])
                    if i not in here or best[0] < here[i][0]:
                        here[i] = (best[0], (i, best[2]))
                grid[a, b] = here
        ends, heading = grid[len(left), len(right)], after[-1]
    path, order = min(ends.values(), key=lambda x: x[0])[1], []
    while path:
        order.append(path[0])
        path = path[1]
    return order[::-1]


def recut_order(book, pieces):
    return merge(book, pieces, *streams(pieces))


# ---------- chapters ----------
def heading_line(text):
    return text.strip().split("\n")[0].strip()


def chapters(pieces, order):
    """-> {piece: (chapter heading in force, the headings it could have by page number alone)}"""
    on_page = defaultdict(list)
    for i in order:
        if kind(pieces[i][2]) == "bab":
            on_page[place(pieces[i])].append(heading_line(pieces[i][2]))
    out, now, page, carried = {}, "", None, ""
    for i in order:
        if place(pieces[i]) != page:
            page, carried = place(pieces[i]), now
        if kind(pieces[i][2]) == "bab":
            now = heading_line(pieces[i][2])
        out[i] = (now, [carried, *on_page[page]])
    return out


def not_read(book, pieces):
    """Why the engine's rule (HDR_RE, SECTION_MAXLEN) passes over chapter headings, counted per heading."""
    parser, why = load_parser(book), Counter()
    for line in (heading_line(p[2]) for p in pieces if kind(p[2]) == "bab"):
        why["read" if parser.HDR_RE.match(line) and len(line) <= parser.SECTION_MAXLEN else
            "too_long" if parser.HDR_RE.match(line) else "other_spelling"] += 1
    return dict(why)


def cue_check(pieces, order):
    """Muwatta only. On pages where the merge had a choice: does «حدثني يحيى» stand exactly at the chapter starts?"""
    mixed = defaultdict(set)
    for i in order:
        mixed[place(pieces[i])].add(kind(pieces[i][2]))
    result, new_chapter = Counter(), False
    for i in order:
        k = kind(pieces[i][2])
        if k == "bab":
            new_chapter = True
        elif k in ("hadith", "loose"):
            if k == "hadith" and {"bab", "hadith"} <= mixed[place(pieces[i])]:
                result["agree" if bool(OPENS_CHAPTER.match(bare(pieces[i][2]))) == new_chapter else
                       "chapter_without_cue" if new_chapter else "cue_without_chapter"] += 1
            new_chapter = False
    return dict(result)


# ---------- units ----------
def load_parser(book):
    spec = importlib.util.spec_from_file_location(f"parse_{book}", ROOT / "engine" / f"parse_{book}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.TERMINAL_GUARD = False
    return module


def units(book, text):
    """-> parsed units with `key` (piece, order in the piece), `pieces` and `note` (an editor's grading, not a hadith)."""
    parser = load_parser(book)
    parsed, raw = parser.parse(text), parser.split_units(text)
    out, in_piece = [], Counter()
    current = int(ih.PIECE.findall(text[:text.index(raw[0]["lines"][0])])[-1])
    for unit, source in zip(parsed, raw):
        key, held, letters = (current, in_piece[current]), [], False
        in_piece[current] += 1
        for line in source["lines"]:
            mark = ih.PIECE.match(line.strip())
            if mark:
                current, letters = int(mark[1]), False
            elif not letters and ih.LETTER.search(line) and not line.startswith("####"):
                held.append(current)
                letters = True
        out.append({**unit, "key": key, "pieces": held, "note": bool(NOTE.match(bare(source["lines"][0])))})
    return out


def check_stored(book, old):
    with open(ROOT / "data" / "units" / f"item6_units_{book}_prod.jsonl", encoding="utf-8") as fh:
        stored = [json.loads(line) for line in fh if line.strip()]
    off = [s["seq"] for s, u in zip(stored, old)
           if any(s[f] != u[f] for f in ("seq", "num", "section", "body", "chains", "balagha"))]
    if len(stored) != len(old) or off:
        raise ValueError(f"{book}: does not reproduce the stored units: {len(stored)} / {len(old)}, {off[:5]}")


def section_verdict(stored, new, chapter, possible):
    """Is the stored `section` the unit's chapter? If not, why not?"""
    if stored == chapter:
        return "right"
    if stored in possible:
        return "wrong_inferred"                      # rests on the inferred order inside a page
    # `new` is the engine's own value on the re-cut text: if that is wrong too, the engine skipped the heading
    return "wrong_page_order" if new == chapter else "wrong_heading_not_read"


def compare(book, pieces, chapter_of, old, new, scored):
    """-> (changed units, {position: verdict on the stored section})"""
    after = {u["key"]: u for u in new}
    if len(after) != len(new) or set(after) != {u["key"] for u in old}:
        raise ValueError(f"{book}: units were lost or added")
    name = lambda i: f"{pieces[i][0]}/{pieces[i][1]}"  # noqa: E731
    is_heading = lambda i: kind(pieces[i][2]) in ("bab", "kitab")  # noqa: E731
    rows, verdicts = [], {}
    for pos, o in enumerate(old):
        n = after[o["key"]]
        if n["num"] != o["num"]:
            raise ValueError(f"{book}: unit {o['num']} matched to {n['num']}")
        start = o["key"][0]
        chapter, possible = chapter_of[start]
        verdict = None if kind(pieces[start][2]) == "kitab" else \
            section_verdict(o["section"], n["section"], chapter, possible)
        verdicts[pos] = verdict
        body_old, body_new = mb.squash(mb.devoc(o["body"])), mb.squash(mb.devoc(n["body"]))
        if body_old == body_new and o["chains"] == n["chains"] and o["section"] == n["section"] and verdict in (None, "right"):
            continue
        if o["note"] and body_old == body_new:       # an editor's grading stored as a unit: its section says nothing
            continue
        gained = [i for i in n["pieces"] if i not in o["pieces"]]
        lost = [i for i in o["pieces"] if i not in n["pieces"]]
        kinds = [k for k, yes in (("own_text_restored", any(not is_heading(i) for i in gained)),
                                  ("foreign_text_removed", any(not is_heading(i) for i in lost)),
                                  ("heading_in_text_changed", body_old != body_new and any(map(is_heading, gained + lost))),
                                  ("section_changed", o["section"] != n["section"])) if yes]
        row = {"status": "CANDIDATE - not canonical", "book": book, "num": int(o["num"]), "canonical_pos": pos,
               "seq": o["seq"], "starts_on": name(start), "editor_note": o["note"],
               "change": kinds or ["order" if body_old != body_new else "chapter_only"],
               "section_old": o["section"], "section_new": n["section"], "chapter": chapter,
               "chapter_sure": len(set(possible)) == 1, "section_verdict": verdict,
               "chains_changed": o["chains"] != n["chains"], "scored": scored[pos] is not None}
        if body_old != body_new or row["chains_changed"]:
            row.update({"pages_old": [name(i) for i in o["pieces"]], "pages_new": [name(i) for i in n["pieces"]],
                        "chains_old": o["chains"], "chains_new": n["chains"], "body_new": body_new, "body_old": body_old})
        rows.append({**row, "raw_old": o["body"], "raw_new": n["body"]})
    return rows, verdicts


def run(book, work):
    source, pieces = ih.load_pieces(book)
    first, second = streams(pieces)
    order = merge(book, pieces, first, second)
    if sorted(order) != [i for i, p in enumerate(pieces) if ih.LETTER.search(p[2])]:
        raise ValueError(f"{book}: pieces lost or repeated")
    old, new = units(book, ih.emitted_text(source)), units(book, ih.recut_text(pieces, order))
    check_stored(book, old)
    data = json.loads((ROOT / "data" / "canonical" / "item6_books_fused.json").read_text(encoding="utf-8"))
    scored = [u.get("fused") for u in data["units"][book]]
    chapter_of = chapters(pieces, order)
    rows, verdicts = compare(book, pieces, chapter_of, old, new, scored)
    hadith = {pos: v for pos, v in verdicts.items() if v and not old[pos]["note"]}
    after = {u["key"]: u for u in new}
    own = {"own_text_restored", "foreign_text_removed"}
    mine = [r for r in rows if own & set(r["change"])]
    stats = {
        "status": "CANDIDATE - not canonical", "book": book, "pieces": len(pieces),
        "pieces_by_kind": dict(Counter(kind(p[2]) for p in pieces)),
        "heading_stream": len(second), "units": len(old),
        "editor_notes_stored_as_units": sum(u["note"] for u in old),
        "of_these_scored": sum(u["note"] and s is not None for u, s in zip(old, scored)),
        "changed_texts": sum("body_new" in r and r["body_new"] != r["body_old"] for r in rows),
        "by_change": dict(Counter(k for r in rows for k in r["change"])),
        "own_text_changed": len(mine), "own_text_changed_and_scored": sum(r["scored"] for r in mine),
        "chains_changed": sum(r["chains_changed"] for r in rows),
        "section_checked": len(hadith), "section": dict(Counter(hadith.values())),
        "section_right_after_recut": sum(after[old[pos]["key"]]["section"] == chapter_of[old[pos]["key"][0]][0] for pos in hadith),
        "headings_by_the_engines_rule": not_read(book, pieces),
        "chapter_inferred_inside_a_page": sum(len(set(chapter_of[old[pos]["key"][0]][1])) > 1 for pos in hadith),
        "page_joins": {"broken_emitted": len(ih.broken_joins(pieces, range(len(pieces)))),
                       "broken_recut": len(ih.broken_joins(pieces, order))}}
    if book == "muwatta":
        stats["cue_check"] = cue_check(pieces, merge(book, pieces, first, second, formula=False))
    stats["scores"] = ih.score_stats(rows, scored, ih.rescore(rows, scored, work / book))
    return rows, stats


def main():
    ap = argparse.ArgumentParser(description="Page re-cut of three books (proposal).")
    ap.add_argument("--work", type=Path, required=True, help="scratch folder outside the repository")
    ap.add_argument("--book", choices=BOOKS)
    args = ap.parse_args()
    work = args.work.resolve()
    if work == ROOT or ROOT in work.parents:
        ap.error("--work must be outside the repository")
    for book in [args.book] if args.book else BOOKS:
        rows, stats = run(book, work)
        for r in rows:
            del r["raw_old"], r["raw_new"]
        out = ROOT / "docs" / "proposals" / book
        out.mkdir(parents=True, exist_ok=True)
        with open(out / f"{book}_recut_units.jsonl", "w", encoding="utf-8", newline="\n") as fh:
            fh.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
        with open(out / f"{book}_recut_stats.json", "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps(stats, ensure_ascii=False, indent=1) + "\n")
        print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
