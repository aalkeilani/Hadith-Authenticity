"""B41: the biographies that the first cutting of the Tahdhib left out, as entries of their own.  Read-only.

`load_book_hybrid` in engine/extract13.py cuts the book at the titles of its table of contents.  Men without a title there (al-Zuhri, Ibn
ʿUyayna, Hisham b. ʿUrwa …) stand inside the entry of the man before.  Later steps gave them rows, so B21, B30 and B34, which go from the
entries to the rows, never saw them.  Two kinds of later entries:
  repaired   1,123 entries that engine/repair_missing_entries.py cut from one printed number to the next.  Its cut is made again here, and
             the extractor must give the stored verdicts exactly, or the tool stops;
  heading    rows that other steps added, or whose text was added to an older row: the text under the man's own printed heading.
Most of their sentences stand in the entry of the man before as well.  `mark_again` marks those, so that a clause is counted once.

  python tools/audits/later_entries.py      (counts; about 15 seconds)
"""
from __future__ import annotations

import bisect
import json
import re
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))

FIRST_MADE_UP = 9831                                         # from here on the rows were not made from the Tahdhib
NUMBER = re.compile(r"(?:^|\n)\s*([٠-٩0-9]{3,4})\s*-\s*")       # the pattern of repair_missing_entries.py
LIFE = re.compile(r"روى عن\s*:")


class Later(NamedTuple):
    header: str
    text: str
    start: int            # place in the book
    rows: frozenset       # rows of the narrator table
    parents: tuple        # entries of the first cutting in whose text it stands
    member: int | None    # its number among the stored entries; None for the kind «heading»


def repaired(book, members: list, first: int) -> dict:
    """{member: (start, end)}; stops unless each stored entry comes out as it was stored."""
    import negated_readings as neg
    x, text, places = neg.extractor(), book.text, defaultdict(list)
    marks = [(m.start(), m[1].translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))) for m in NUMBER.finditer(text)]
    for i, (start, number) in enumerate(marks):
        places[number].append((start, marks[i + 1][0] if i + 1 < len(marks) else len(text)))
    out = {}
    for m in range(first, len(members)):
        for start, end in places[members[m]["entry"]]:
            section, tuples, *_ = x.extract_entry(text[start:end])
            if section["header"][:240] == members[m]["header"] and json.loads(json.dumps(x.pool(tuples), ensure_ascii=False)) == members[m]["groups"]:
                out[m] = (start, end)
                break
        else:
            raise SystemExit(f"the repaired entry {m} ({members[m]['entry']}) does not come out as stored")
    return out


def a_new_life(book, i: int) -> bool:
    """Is heading i the beginning of a biography?  Some headings of the kind «bare» are only the top of a page in the middle of one."""
    place, kind, *_ = book.heads[i]
    return kind != "bare" or bool(LIFE.search(book.text, place, place + 400))


def man_at(book, place: int, start: int) -> int | None:
    """The man under whose heading this place stands, inside a later entry that begins at `start`."""
    i = book.heading_at(place)
    while i is not None and book.places[i] > start + 3 and not a_new_life(book, i):
        i -= 1
    return None if i is None else book.who[i]


def under_heading(book, i: int) -> tuple:
    """(start, end) of the biography that heading i opens."""
    after = next((j for j in range(i + 1, len(book.heads)) if a_new_life(book, j)), None)
    return book.places[i], len(book.text) if after is None else book.places[after]


@lru_cache(maxsize=1)
def entries() -> tuple:
    import merged_biographies as merged
    neg = merged.neg
    table = neg.flag.read_jsonl(neg.ce.FIT_INPUT)
    book = merged.Book(*merged.cut_places())
    return tuple(find(book, merged.Rows(book, table), table))


def find(book, rows, table: list) -> list:
    first, holders, by_page = len(book.entries), defaultdict(set), defaultdict(list)
    for uid, row in enumerate(table):
        for m in row.get("member_rows") or []:
            holders[m].add(uid)
    for k, (_, _, page, _, last, _) in enumerate(book.entries):
        for p in range(page, last + 1):
            by_page[p].append(k)

    def parents(start: int, end: int) -> tuple:
        pages = range(bisect.bisect_right(book.page, start) - 1, bisect.bisect_left(book.page, end))
        return tuple(k for k in sorted({k for p in pages for k in by_page[p]}) if any(a < end and start < b for a, b in book.pieces(k)))

    out = [Later(rows.members[m]["header"], book.text[a:b], a, frozenset(holders[m]), parents(a, b), m) for m, (a, b) in repaired(book, rows.members, first).items()]
    for uid, row in enumerate(table[:FIRST_MADE_UP]):
        own, mine = rows.own[uid], row.get("member_rows") or []
        if any(first <= m < len(rows.members) for m in mine):
            continue
        for i in sorted(own):
            if any(m < first and (book.own(m) == i or any(a <= book.places[i] < b for a, b in book.pieces(m))) for m in mine):
                continue                                     # one of his entries holds it already
            a, b = under_heading(book, i)
            out.append(Later(row["header"], book.text[a:b], a, frozenset([uid]), parents(a, b), None))
    return out


def key(t: dict) -> tuple:
    return " ".join(t["critic"].split()), t["scope_kind"], " ".join(t["clause"].split())


def mark_again(tuples: list, parents: tuple, first: list) -> list:
    """The verdicts of a later entry; `again` where the same clause was read in the entry of the man before."""
    seen = {key(t) for k in parents for t in first[k][1]}
    return [{**t, "again": key(t) in seen} for t in tuples]


def main() -> None:
    import merged_biographies as merged
    sys.stdout.reconfigure(encoding="utf-8")
    table, found = merged.neg.flag.read_jsonl(merged.neg.ce.FIT_INPUT), entries()
    rows = set().union(*(e.rows for e in found))
    used = {u for u in rows if any(map(merged.neg.in_fit, table[u].get("groups") or []))}
    print(json.dumps({"entries": dict(Counter("heading" if e.member is None else "repaired" for e in found)), "rows": len(rows), "rows_with_a_verdict_in_the_fit": len(used),
                      "of_them_before_row_8595": sum(u < 8595 for u in used), "in_no_entry_of_the_first_cutting": sum(not e.parents for e in found)}, indent=1))


if __name__ == "__main__":
    main()
