"""R11: page re-cut of Sahih Ibn Hibban (proposal, read-only over data/).

    python tools/recut/ibn_hibban_recut.py                    # texts and chains
    python tools/recut/ibn_hibban_recut.py --score --work DIR # scores as well (numpy, scipy)
    python tools/recut/ibn_hibban_recut.py --faults           # count the fault in five books

The export (data/texts/ibn_hibban_raw.txt) runs two passes over the book at
the same time: one emits the pieces that open with a heading, the other the
pieces that carry a text on from the page before. A hadith that crosses a page
break is therefore followed by whatever piece was emitted next, often from
another volume. Rule:

  1. order the pieces by volume, then page;
  2. on one page, the piece that carries on the page before comes first, then
     the pieces that open with a heading or a number, as emitted. The other way
     round if the last hadith of the page is unfinished, the page before is
     finished and the next page does not carry anything on;
  3. leave out pieces without a letter (rows of dots for footnote-only pages);
  4. a piece emitted twice stays, next to its twin, so that no unit is lost.

The parser is the engine's own (engine/parse_ibn_hibban.py) with the settings
that made the stored file (docs/PROVENANCE.md). The run stops unless it
reproduces the stored units exactly. Units are matched by the piece they start
in, never by printed number.

Writes docs/proposals/ibn_hibban/: ibn_hibban_recut_units.jsonl (changed units
only) and ibn_hibban_recut_stats.json. --faults only prints.
"""
import argparse
import bisect
import importlib.util
import json
import os
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "audits"), str(ROOT / "tools" / "recut")]
import matn_bleed as mb  # noqa: E402
import recut  # noqa: E402

BOOK = "ibn_hibban"
TEXTS = ROOT / "data" / "texts"
OUT = ROOT / "docs" / "proposals" / BOOK
WORKERS = 4
MARKS = re.compile("[\u064B-\u0652\u0670\u0640]")
PIECE = re.compile(r"--- \[صفحة (\d+)\] ---")
HADITH_NO = re.compile(r"^\s*([٠-٩]+)\s*-\s*(?=[اأح][خد][بث])", re.M)
LETTER = re.compile("[\u0621-\u064A]")
# «بَابِ الْحُجْرَةِ» (genitive) is the middle of a sentence, not a heading
MID_SENTENCE = re.compile("\\s*بَابِ ")
OPENS = re.compile(r"\s*(?:[٠-٩]+\s*-|ذكر(?!نا|ت)|(?:باب|كتاب|فصل|نوع)\b|المجلد )")
STRAY = re.compile(r"(?:\s*\n\s*[٠-٩]+\s*-)+\s*$")     # «٢ -» of a footnote after the last line
# a piece that stops here is certainly unfinished: a comma, «قال:», or a word that needs the next one
UNFINISHED = re.compile("(?:[،,]|قال[ت]?:?|يقول:?|(?:و|ف)?(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا|عن|بن|ابن|ابي|ابو|عبد|ان|من|الي|علي|في))$")


def load_pieces(book):
    """-> (source text, [(volume, page, text)]) in emitted order."""
    txt = (TEXTS / f"{book}_raw.txt").read_text(encoding="utf-8").replace("[صفحة None]", "[صفحة 0]")
    return txt, recut.split_pages(txt)


def opens_new(text):
    return bool(OPENS.match(MARKS.sub("", text))) and not MID_SENTENCE.match(text)


def recut_order(pieces):
    """-> indexes of the pieces in book order."""
    by_page = defaultdict(list)
    for i, (volume, page, text) in enumerate(pieces):
        if LETTER.search(text):
            by_page[int(volume), page].append(i)
    pages = []
    for key in sorted(by_page):
        carried = [i for i in by_page[key] if not opens_new(pieces[i][2])]
        first, opening = {}, [i for i in by_page[key] if opens_new(pieces[i][2])]
        for i in opening:                       # a twin has the same hadith number
            number = HADITH_NO.search(MARKS.sub("", pieces[i][2]))
            first[i] = number[1] if number else i
        place = {n: k for k, n in reversed(list(enumerate(first.values())))}
        pages.append((carried, sorted(opening, key=lambda i: place[first[i]])))
    order = []
    for k, (carried, opening) in enumerate(pages):
        after = pages[k + 1] if k + 1 < len(pages) else ([], [])
        # the hadith that opens on this page also ends on it, and nothing was left open before it
        ends_here = (carried and opening and unfinished(pieces[opening[-1]][2]) and not after[0]
                     and order and not unfinished(pieces[order[-1]][2]))
        order += opening + carried if ends_here else carried + opening
    return order


def unfinished(text):
    text = re.sub(r"[\s٠-٩()¬]+$", "", MARKS.sub("", STRAY.sub("", text.strip())))
    last = re.sub("[أإآ]", "ا", text[-40:]).replace("ى", "ي").split()
    return bool(last) and bool(UNFINISHED.fullmatch(last[-1]) or last[-1][-1] in "،,")


def broken_joins(pieces, order):
    """Joins where a piece is certainly unfinished and the next opens a new
    heading. Uses no page or hadith number, so it checks the order independently."""
    order = [i for i in order if LETTER.search(pieces[i][2])]
    return [(a, b) for a, b in zip(order, order[1:]) if unfinished(pieces[a][2]) and opens_new(pieces[b][2])]


def load_parser():
    spec = importlib.util.spec_from_file_location("parse_ibn_hibban", ROOT / "engine" / "parse_ibn_hibban.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.TERMINAL_GUARD = False
    return module


def emitted_text(source):
    """The source with each page number replaced by the piece's index. The
    parser skips both alike, and each unit then shows which pieces it holds."""
    index = iter(range(10 ** 9))
    return PIECE.sub(lambda _: f"--- [صفحة {next(index)}] ---", source)


def recut_text(pieces, order):
    return "".join(f"\n--- [صفحة {i}] ---\n{pieces[i][2].strip()}" for i in order)


def units(text):
    """-> parsed units with `key` (piece, order in the piece) and `pieces`."""
    parser = load_parser()
    parsed, raw = parser.parse(text, split_undashed=True), parser.split_units(text, True)
    out, in_piece = [], Counter()
    current = int(PIECE.findall(text[:text.index(raw[0]["lines"][0])])[-1])
    for unit, source in zip(parsed, raw):
        key, held, letters = (current, in_piece[current]), [], False
        in_piece[current] += 1
        for line in source["lines"]:
            mark = PIECE.match(line.strip())
            if mark:
                current, letters = int(mark[1]), False
            elif not letters and LETTER.search(line) and not line.startswith("####"):
                held.append(current)
                letters = True
        out.append({**unit, "key": key, "pieces": held})
    return out


def check_stored(old):
    path = ROOT / "data" / "units" / f"item6_units_{BOOK}_prod.jsonl"
    with open(path, encoding="utf-8") as fh:
        stored = [json.loads(line) for line in fh if line.strip()]
    fields = ("seq", "num", "section", "body", "chains", "balagha")
    off = [s["seq"] for s, u in zip(stored, old) if any(s[f] != u[f] for f in fields)]
    if len(stored) != len(old) or off:
        raise ValueError(f"does not reproduce the stored units: {len(stored)} / {len(old)}, {off[:5]}")


def compare(pieces, old, new, scored):
    after = {u["key"]: u for u in new}
    if len(after) != len(new) or set(after) != {u["key"] for u in old}:
        raise ValueError("units were lost or added")
    name = lambda i: f"{pieces[i][0]}/{pieces[i][1]}"  # noqa: E731
    rows = []
    for pos, o in enumerate(old):
        n = after[o["key"]]
        if n["num"] != o["num"]:
            raise ValueError(f"unit {o['num']} matched to {n['num']}")
        body_old, body_new = mb.squash(mb.devoc(o["body"])), mb.squash(mb.devoc(n["body"]))
        if body_old == body_new and o["chains"] == n["chains"]:
            continue
        gained = [i for i in n["pieces"] if i not in o["pieces"]]
        lost = [i for i in o["pieces"] if i not in n["pieces"]]
        heading = lambda i: opens_new(pieces[i][2])  # noqa: E731  (it gives the unit only its heading)
        kinds = [k for k, yes in (("pages_restored", [i for i in gained if not heading(i)]),
                                  ("foreign_pages_removed", [i for i in lost if not heading(i)]),
                                  ("next_heading_changed", [i for i in gained + lost if heading(i)]),
                                  ("chain_only", body_old == body_new)) if yes]
        rows.append({"status": "CANDIDATE - not canonical", "book": BOOK, "num": int(o["num"]),
                     "canonical_pos": pos, "seq": o["seq"], "starts_on": name(o["key"][0]),
                     "change": kinds or ["order"], "chains_changed": o["chains"] != n["chains"],
                     "chains_old": o["chains"], "chains_new": n["chains"],
                     "pages_old": [name(i) for i in o["pieces"]], "pages_new": [name(i) for i in n["pieces"]],
                     "old_len": len(body_old), "new_len": len(body_new), "scored": scored[pos] is not None,
                     "body_new": body_new, "body_old": body_old,
                     "raw_old": o["body"], "raw_new": n["body"]})
    return rows


def stored_scores():
    data = json.loads((ROOT / "data" / "canonical" / "item6_books_fused.json").read_text(encoding="utf-8"))
    return [u.get("fused") for u in data["units"][BOOK]]


def load_engine(folder):
    global FUS
    from provenance_sample import load_module
    os.chdir(folder)
    sys.path.insert(0, str(folder))
    FUS = load_module("fus", folder / "fusion_v49e10.py")


def score(job):
    chains, letters = job
    if not chains or letters > 20000:           # item6_fusion.py leaves these out
        return None
    from provenance_sample import unique
    return FUS.fuse_unit(unique([list(FUS.bind_chain(c)) for c in chains]))[0]


def rescore(rows, scored, work):
    """Bind and fuse old and new chains with the engine's functions, on a copy
    of the engine in `work`. -> how many old chains do not give the stored score."""
    from provenance_sample import prepare
    folder, missing = prepare(work.resolve(), "fusion_v49e10.py", [])
    print("inputs not in the repository:", missing, file=sys.stderr)
    todo = [r for r in rows if r["chains_changed"]]
    jobs = [(r["chains_old"], len(r["raw_old"])) for r in todo] + [(r["chains_new"], len(r["raw_new"])) for r in todo]
    with ProcessPoolExecutor(WORKERS, initializer=load_engine, initargs=(folder,)) as pool:
        got = list(pool.map(score, jobs, chunksize=40))
    for r in rows:
        r["score_old"] = r["score_new"] = scored[r["canonical_pos"]]
    differ = 0
    for r, again, new in zip(todo, got, got[len(todo):]):
        was, r["score_new"] = r["score_old"], new
        differ += not (again is None and was is None or None not in (again, was) and abs(again - was) < 1e-9)
    return differ


def median(values):
    values = sorted(values)
    half = len(values) // 2
    return None if not values else values[half] if len(values) % 2 else (values[half - 1] + values[half]) / 2


def score_stats(rows, scored, differ):
    moved = {r["canonical_pos"]: r["score_new"] for r in rows}
    both = [(r["score_old"], r["score_new"]) for r in rows if None not in (r["score_old"], r["score_new"])]
    after = [moved.get(i, s) for i, s in enumerate(scored)]
    return {"old_chains_not_giving_the_stored_score": differ,
            "score_changed": sum(abs(a - b) > 1e-9 for a, b in both),
            "up": sum(b - a > 1e-9 for a, b in both), "down": sum(a - b > 1e-9 for a, b in both),
            "changed_by_more_than_0.1": sum(abs(a - b) > 0.1 for a, b in both),
            "gain_a_score": sum(r["score_old"] is None and r["score_new"] is not None for r in rows),
            "lose_the_score": sum(r["score_old"] is not None and r["score_new"] is None for r in rows),
            "scored_before": sum(s is not None for s in scored), "scored_after": sum(s is not None for s in after),
            "book_median_before": median([s for s in scored if s is not None]),
            "book_median_after": median([s for s in after if s is not None])}


def jumps(pieces):
    """Emitted neighbours that are not neighbours in the book: another volume,
    a step back, or a step over a page that the export does hold."""
    pages = sorted({(int(v), p) for v, p, _ in pieces})
    rank = {key: i for i, key in enumerate(pages)}
    at = [rank[int(v), p] for v, p, _ in pieces]
    return {i + 1 for i, (a, b) in enumerate(zip(at, at[1:])) if b - a not in (0, 1)}


def folded(text):
    """Letters only, one spelling: the Ahmad units are stored normalised."""
    return mb.squash(mb.devoc(text)).replace(" ", "")


def fault_count(book):
    """Stored units of one book that run over a jump in the page order. A unit
    is found by its first letters after the unit before it; no parser needed."""
    pieces = [p for p in load_pieces(book)[1] if LETTER.search(p[2])]
    name = "musnad_units.jsonl" if book == "musnad_ahmad" else f"item6_units_{book}_prod.jsonl"
    with open(ROOT / "data" / "units" / name, encoding="utf-8") as fh:
        stored = [json.loads(line) for line in fh if line.strip()]
    letters = [folded(p[2]) for p in pieces]
    starts = [0]
    for piece in letters:
        starts.append(starts[-1] + len(piece))
    text, bad = "".join(letters), jumps(pieces)
    cuts = sorted({starts[i] for i in bad})
    after_jump = {starts[i]: i for i in sorted(bad)}
    cursor = reach = missed = 0
    crossing, heading = 0, 0
    for unit in stored:
        body = folded(unit["body"])
        at = text.find(body[:60], cursor, reach + 3000) if len(body) >= 25 else -1
        if at < 0:
            missed += 1
            reach += len(body)
            continue
        k = bisect.bisect_right(cuts, at)
        if k < len(cuts) and cuts[k] < at + len(body):
            crossing += 1
            heading += opens_new(pieces[after_jump[cuts[k]]][2])
        cursor, reach = at + 1, at + len(body)
    cut_off = sum(unfinished(pieces[i - 1][2]) for i in bad)
    return book, {"pieces_with_letters": len(pieces), "jumps": len(bad), "unfinished_pieces_before_a_jump": cut_off, "units": len(stored),
                  "units_over_a_jump": crossing, "of_these_a_heading_follows": heading, "units_not_located": missed}


def faults():
    books = ("musnad_ahmad", BOOK, "ibn_khuzayma", "darimi", "muwatta")
    with ProcessPoolExecutor(WORKERS) as pool:
        return dict(pool.map(fault_count, books))


def main():
    ap = argparse.ArgumentParser(description="Page re-cut of Ibn Hibban (proposal).")
    ap.add_argument("--score", action="store_true", help="also bind and score the changed chains")
    ap.add_argument("--work", type=Path, help="scratch folder outside the repository, for --score")
    ap.add_argument("--faults", action="store_true", help="only count units that run over a page jump")
    args = ap.parse_args()
    if args.faults:
        print(json.dumps(faults(), indent=1))
        return
    if args.score and (args.work is None or ROOT in args.work.resolve().parents):
        ap.error("--score needs --work, a folder outside the repository")

    source, pieces = load_pieces(BOOK)
    order = recut_order(pieces)
    with ProcessPoolExecutor(2) as pool:
        old, new = pool.map(units, [emitted_text(source), recut_text(pieces, order)])
    check_stored(old)
    scored = stored_scores()
    rows = compare(pieces, old, new, scored)
    # numbered chapter headings are units too; only units with an isnad carry a hadith number
    number = lambda us: recut.continuity([{"num": int(u["num"])} for u in us if u["chains"]])  # noqa: E731
    everything = range(len(pieces))
    stats = {
        "status": "CANDIDATE - not canonical", "book": BOOK, "pieces": len(pieces),
        "pieces_without_letters_left_out": len(pieces) - len(order),
        "pages_with_several_pieces": sum(n > 1 for n in Counter(p[:2] for p in pieces).values()),
        "units_old": len(old), "units_new": len(new), "changed_units": len(rows),
        "changed_texts": sum("chain_only" not in r["change"] for r in rows),
        "by_change": dict(Counter(k for r in rows for k in r["change"])),
        "own_text_changed": sum(bool({"pages_restored", "foreign_pages_removed"} & set(r["change"])) for r in rows),
        "own_text_changed_and_scored": sum(r["scored"] and bool(
            {"pages_restored", "foreign_pages_removed"} & set(r["change"])) for r in rows),
        "longer": sum(r["new_len"] > r["old_len"] for r in rows),
        "shorter": sum(r["new_len"] < r["old_len"] for r in rows),
        "chars_old": sum(r["old_len"] for r in rows), "chars_new": sum(r["new_len"] for r in rows),
        "chains_changed": sum(r["chains_changed"] for r in rows),
        "chains_changed_and_scored": sum(r["chains_changed"] and r["scored"] for r in rows),
        "changed_and_scored": sum(r["scored"] for r in rows),
        "hadith_number_continuity": {"emitted": number(old), "recut": number(new)},
        "page_joins": {"joins": len(order) - 1, "broken_emitted": len(broken_joins(pieces, everything)),
                       "broken_recut": len(broken_joins(pieces, order))}}
    if args.score:
        stats["scores"] = score_stats(rows, scored, rescore(rows, scored, args.work))
    for r in rows:
        del r["raw_old"], r["raw_new"]
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / f"{BOOK}_recut_units.jsonl", "w", encoding="utf-8", newline="\n") as fh:
        fh.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    with open(OUT / f"{BOOK}_recut_stats.json", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(stats, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
