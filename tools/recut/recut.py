"""Track R: page re-cut of a Six Books text (proposal, read-only over data/).

    git show HEAD:data/artifacts/abudawud.txt > TEXT_DIR/abudawud.txt
    TEXT_DIR=/tmp/texts python3 tools/recut/recut.py abudawud

(On Windows run the `git show` line in cmd, not PowerShell 5.1, which
re-encodes the output.)

The export emits pages out of order and mixes in the editor's introduction.
The introduction has its own volume label, «الجزء مقدمة» or «الجزء المقدمة».
tools/bukhari/pages.py reads numeric labels only, so it files those pages
under the volume before them and has to guess which text of a repeated page
number is hadith. Here the label is read, so nothing is guessed:

  1. gather each labelled volume's pages wherever they were emitted;
  2. leave out the volume labelled as the introduction;
  3. leave out each volume's title pages: its copyright page and the pages
     before it (the run stops if one of them holds a hadith);
  4. sort the volumes and, inside each, the pages by number.

A page number that repeats inside one labelled volume stops the run: that
needs a rule of its own. So does a book listed in OTHER_RULE.
The unit cut is the engine's (tools/audits/matn_bleed.py `cut`), unchanged.
Units are matched by where they start (volume, page, order on the page).
The engine's own chain extractor runs on both texts, to count changed isnads.

Writes docs/proposals/<book>/<book>_recut_units.jsonl (changed units only)
and <book>_recut_stats.json.
"""
import argparse
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import matn_bleed as mb  # noqa: E402
import no_chain_units  # noqa: E402

BOOKS = ("abudawud", "tirmidhi", "nasai", "ibnmajah")
OTHER_RULE = {"bukhari": "use tools/bukhari/recut_report.py (K4)", "muslim": "use tools/recut/muslim_recut.py (R6)"}
INTRO = {"مقدمة", "المقدمة"}
MARK = re.compile(r"########## الجزء (\S+) ##########|--- \[صفحة (\d+)\] ---")
TAG = re.compile("\uE000(\\d+)\uE001")      # private-use tag: index of a page in `pages`
INTRO_LABEL = re.compile(r"########## الجزء (?:ال)?مقدمة ##########")


COPYRIGHT = re.compile("جميع الحقوق|حقوق الطبع")


def split_pages(txt):
    """-> [(label, page, text)] in emitted order. Text outside any page must be the file header."""
    out, label, page, pos = [], None, None, 0
    for m in list(MARK.finditer(txt)) + [None]:
        text = txt[pos:m.start() if m else len(txt)]
        if page is not None:
            out.append((label, page, text))
        elif label is not None and text.strip():
            raise ValueError(f"text outside a page in volume {label}")
        if m is None:
            break
        if m.group(1):
            label, page = m.group(1), None
        else:
            page = int(m.group(2))
        pos = m.end()
    return out


def title_pages(pages):
    """-> indexes of the publisher's pages that open a volume: its copyright page
    and the pages before it. Once the pages are sorted they would follow the last
    hadith of the volume before."""
    out = set()
    for label in {p[0] for p in pages} - INTRO:
        vol = sorted((i for i, p in enumerate(pages) if p[0] == label), key=lambda i: pages[i][1])
        last = max((k for k, i in enumerate(vol[:6]) if COPYRIGHT.search(mb.devoc(pages[i][2]))), default=-1)
        out.update(vol[:last + 1])
    with_units = [pages[i][:2] for i in out if mb.cut(pages[i][2], "numbered")]
    if with_units:
        raise ValueError(f"title pages hold hadith units: {with_units}")
    return out


def recut_order(pages):
    """-> page indexes in re-cut order, introduction and title pages left out."""
    seen = Counter((label, page) for label, page, _ in pages)
    repeated = [k for k, n in seen.items() if n > 1]
    if repeated:
        raise ValueError(f"page numbers repeat inside a volume: {repeated[:5]}")
    titles = title_pages(pages)
    keep = [i for i, (label, _, _) in enumerate(pages) if label not in INTRO and i not in titles]
    return sorted(keep, key=lambda i: (int(pages[i][0]), pages[i][1]))


def tagged(pages, order):
    return "".join(f"\n\uE000{i}\uE001\n{pages[i][2]}" for i in order)


def units(txt):
    """Cut tagged text. -> [{key, num, body, pages}]; pages = indexes that give the unit any letters."""
    pat_units = mb.cut(txt, "numbered")
    out, order_on_page, cur, pos = [], Counter(), None, 0
    clean = mb.cut(TAG.sub("", txt), "numbered")
    if [n for n, _ in clean] != [n for n, _ in pat_units]:
        raise ValueError("page tags changed the unit cut")
    # walk the devocalised text once to learn the page each unit starts on
    dev = mb.devoc(re.sub(r"\(\d+\)", " ", re.sub(r"\(¬\d+\)", " ", txt)))
    for num, body in pat_units:
        start = dev.index(body, pos) if body else pos
        for t in TAG.finditer(dev, pos, start):
            cur = int(t.group(1))
        key = (cur, order_on_page[cur])
        order_on_page[cur] += 1
        used, page, last = [], cur, 0
        for t in list(TAG.finditer(body)) + [None]:
            if mb.squash(body[last:t.start() if t else len(body)]):
                used.append(page)
            if t:
                page, last = int(t.group(1)), t.end()
        cur, pos = page, start + len(body)
        out.append({"key": key, "num": int(num.translate(mb.AR)), "body": TAG.sub("\n", body), "pages": used})
    return out


def emitted_text(txt):
    """Emitted-order text as the engine saw it, with page markers tagged. The
    engine strips numeric volume labels only, so introduction labels stay."""
    n = iter(range(10 ** 9))
    txt = re.sub(r"--- \[صفحة \d+\] ---", lambda m: f"\n\uE000{next(n)}\uE001\n", txt)
    return re.sub(r"########## الجزء \d+ ##########", "\n", txt)


def continuity(us):
    n = [u["num"] for u in us]
    pairs = list(zip(n, n[1:]))
    misprints = sum(1 for a, x, c in zip(n, n[1:], n[2:]) if c == a + 2 and x != a + 1)
    return {"backward_steps": sum(b < a for a, b in pairs), "consecutive_pairs": sum(b == a + 1 for a, b in pairs),
            "single_misnumbered_units": misprints,
            "single_missing_numbers": sum(b == a + 2 for a, b in pairs), "repeated_numbers": len(n) - len(set(n))}


# "* * *" closes a book (kitab) in the Nasai edition
SENTENCE_END = re.compile(r'(?:[.:؟!»")\]]\s*(?:\(¬\d+\)\.?\s*)*|\*)$')
OPENS_NEW = re.compile(r"\s*(?:[٠-٩\d]+\s*-|(?:باب|ابواب)\b)")


def broken_joins(pages, order):
    """Page joins where the page stops mid-sentence but the next page opens a
    new hadith or chapter. This does not use page or hadith numbers, so it
    checks the page order independently. Joins inside the introduction do not count."""
    joins = [(a, b) for a, b in zip(order, order[1:]) if not (pages[a][0] in INTRO and pages[b][0] in INTRO)]
    broken = [(a, b) for a, b in joins if not SENTENCE_END.search(pages[a][2].strip())
              and OPENS_NEW.match(re.sub("[أإآ]", "ا", mb.devoc(pages[b][2])))]
    return len(joins), broken


def canonical_positions(book, old):
    """Position in the canonical unit list (what the Explorer links use) per
    emitted unit. The stored list is the emitted list with some units left out,
    so walk both in step. {} if a stored unit cannot be placed."""
    path = ROOT / "data" / "units" / "matn_units.jsonl"
    with open(path, encoding="utf-8") as fh:
        stored = [r for r in map(json.loads, fh) if r["book"] == book]
    pos, i = {}, 0
    for r in stored:
        num = int(r["num"].translate(mb.AR))
        while i < len(old) and old[i]["num"] != num:
            i += 1
        if i == len(old):
            return {}
        pos[old[i]["key"]] = r["idx"]
        i += 1
    return pos


def engine_chains(body):
    if not hasattr(engine_chains, "extract"):
        engine_chains.extract = no_chain_units.engine_functions()["extract_all_chains"]
    return engine_chains.extract(body)


def compare(pages, old, new, positions, book, chains_of):
    before, rows = {u["key"]: u for u in old}, []
    name = lambda i: f"{pages[i][0]}/{pages[i][1]}"  # noqa: E731
    for u in new:
        o = before.get(u["key"])
        if o is None or o["num"] != u["num"]:
            raise ValueError(f"unit {u['num']} has no emitted-order match")
        ob, nb = mb.squash(o["body"]), mb.squash(u["body"])
        if ob == nb:
            continue
        gained = [i for i in u["pages"] if i not in o["pages"]]
        lost = [i for i in o["pages"] if i not in u["pages"]]
        kinds = [k for k, yes in (
            ("pages_restored", gained),
            ("foreign_pages_removed", [i for i in lost if pages[i][0] not in INTRO]),
            ("introduction_removed", [i for i in lost if pages[i][0] in INTRO]),
            ("introduction_label_removed", INTRO_LABEL.search(o["body"]))) if yes]
        chains_old, chains_new = chains_of(o["body"]), chains_of(u["body"])
        rows.append({"status": "CANDIDATE - not canonical", "book": book, "num": u["num"],
                     "canonical_pos": positions.get(u["key"]), "starts_on": name(u["key"][0]),
                     "change": kinds or ["other"], "chains_changed": chains_old != chains_new,
                     "chains_old": chains_old, "chains_new": chains_new,
                     "pages_old": [name(i) for i in o["pages"]], "pages_new": [name(i) for i in u["pages"]],
                     "old_len": len(ob), "new_len": len(nb), "body_new": nb, "body_old": ob})
    return rows


def run(book, txt, positions_for=canonical_positions, chains_of=engine_chains):
    pages = split_pages(txt)
    order = recut_order(pages)
    old, new = units(emitted_text(txt)), units(tagged(pages, order))
    engine = [mb.squash(b) for _, b in mb.cut(txt, "numbered")]
    if [mb.squash(u["body"]) for u in old] != engine:
        raise ValueError("emitted-order units differ from the engine's cut")
    positions = positions_for(book, old)
    rows = compare(pages, old, new, positions, book, chains_of)
    vols, titles = {}, title_pages(pages)
    for label in dict.fromkeys(p[0] for p in pages):
        nums = [p for l, p, _ in pages if l == label]
        vols[label] = {"pages": len(nums), "first": min(nums), "last": max(nums),
                       "missing": sorted(set(range(min(nums), max(nums) + 1)) - set(nums)),
                       "out_of_order": sum(b < a for a, b in zip(nums, nums[1:])), "left_out": label in INTRO}
    stats = {
        "status": "CANDIDATE - not canonical", "book": book, "units_old": len(old), "units_new": len(new),
        "units_only_old": len({u["key"] for u in old} - {u["key"] for u in new}),
        "canonical_units_placed": len(positions), "changed_units": len(rows),
        "changed_units_in_canonical_list": sum(r["canonical_pos"] is not None for r in rows),
        "by_change": dict(Counter(k for r in rows for k in r["change"])),
        "chains_changed": sum(r["chains_changed"] for r in rows),
        "longer": sum(r["new_len"] > r["old_len"] for r in rows),
        "shorter": sum(r["new_len"] < r["old_len"] for r in rows),
        "chars_old": sum(r["old_len"] for r in rows), "chars_new": sum(r["new_len"] for r in rows),
        "number_continuity": {"emitted": continuity(old), "recut": continuity(new)},
        "title_pages_left_out": [f"{pages[i][0]}/{pages[i][1]}" for i in sorted(titles, key=lambda i: pages[i][:2])],
        "page_joins": {k: {"joins": n, "broken": len(b)} for k, (n, b) in (
            ("emitted", broken_joins(pages, range(len(pages)))), ("recut", broken_joins(pages, order)))},
        "volumes": vols}
    return rows, stats


def main():
    ap = argparse.ArgumentParser(description="Page re-cut of a Six Books text (proposal).")
    ap.add_argument("book", choices=BOOKS + tuple(OTHER_RULE))
    book = ap.parse_args().book
    if book in OTHER_RULE:
        ap.error(f"{book}: {OTHER_RULE[book]}")
    src = Path(os.environ.get("TEXT_DIR", "/tmp/texts")) / f"{book}.txt"
    if not src.exists():
        ap.error(f"{src} not found; see the docstring")
    rows, stats = run(book, src.read_text(encoding="utf-8"))
    out = ROOT / "docs" / "proposals" / book
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"{book}_recut_units.jsonl", "w", encoding="utf-8", newline="\n") as fh:
        fh.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    with open(out / f"{book}_recut_stats.json", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(stats, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps({k: v for k, v in stats.items() if k != "volumes"}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()