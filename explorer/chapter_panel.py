"""R16: the right chapter for al-Darimi, Ibn Khuzayma and the Muwatta, for display.

Reads R14's proposal (docs/proposals/<book>/<book>_recut_units.jsonl, NOT canonical).
Every unit gets one state:

    right             the stored section is the unit's chapter
    page_order        wrong: it comes from another page
    heading_not_read  wrong: the engine passed over the unit's own heading
    inferred          wrong only if the inferred order inside a page is right
    note              not a hadith: a grading by the editors of Ibn Khuzayma
    title             not a hadith: a book title («كتاب ...»)

The proposal lists changed units only. A hadith it leaves out has the right section
(`compare` in tools/recut/chapter_recut.py). An editors' grading is left out unless its
text changes, so the two last states are read from the stored text, by R14's own rules
(`NOTE`, `KITAB`; a test compares them). Units go by `canonical_pos`. Stdlib only.
"""
from __future__ import annotations

import bisect
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOKS = ("darimi", "ibn_khuzayma", "muwatta")
WRONG = {"wrong_page_order": "page_order", "wrong_heading_not_read": "heading_not_read", "wrong_inferred": "inferred"}
STATES = ("right", *WRONG.values(), "note", "title")
NOTE = re.compile(r"\s*[٠-٩]+\s*-\s*قال (?:الألباني|الأعظمي)")
TITLE = re.compile(r"\s*(?:[٠-٩]+\s*-\s*)?(?:ومن\s+|من\s+)?(?:كتاب|كتب|جماع|ابواب|أبواب)\b")


def what(body: str):
    """note, title, or None for a hadith."""
    line = "".join(c for c in unicodedata.normalize("NFC", body.split("\n")[0]) if not unicodedata.combining(c))
    return "note" if NOTE.match(line) else "title" if TITLE.match(line) else None


def source(book: str) -> Path:
    return ROOT / "docs" / "proposals" / book / f"{book}_recut_units.jsonl"


def rows(book: str, units: list):
    """units: [(section, body), ...] in position order -> (position, state, chapter or None, sure) per unit.
    The chapter is given only where the stored section is not it. `sure`: the page numbers alone settle it."""
    if not source(book).exists():
        return
    with source(book).open(encoding="utf-8") as fh:
        listed = {r["canonical_pos"]: r for r in map(json.loads, fh)}
    for pos, (section, body) in enumerate(units):
        other, r = what(body), listed.get(pos)
        if r and r["section_old"] != section:
            raise ValueError(f"{book} {pos}: the proposal was made for another section")
        if other or r is None or r["section_verdict"] == "right":
            yield pos, other or "right", None, None
        else:
            yield pos, WRONG[r["section_verdict"]], r["chapter"], r["chapter_sure"]


def pack(got: list, units: list) -> dict:
    """For the browser build. {"s": one digit per unit, 2 * state + sure, "t": headings, "u": the heading
    of each unit that has one, in order}. Most headings stand in the stored texts already, which the
    browser loads anyway, so a heading is a unit whose section it is, or a place [unit, first
    character, length] in a text, or, where neither has it, plain text."""
    sections, starts, at = {}, [], 0
    for pos, (section, body) in enumerate(units):
        sections.setdefault(section, pos)
        starts.append(at)
        at += len(body) + 1
    everything = "\0".join(body for _, body in units)

    def place(heading):
        if heading in sections:
            return sections[heading]
        i = everything.find(heading)
        if i < 0:
            return heading
        pos = bisect.bisect_right(starts, i) - 1
        return [pos, i - starts[pos], len(heading)]

    table, used = {}, []
    for _, _, chapter, _ in got:
        if chapter is not None:
            used.append(table.setdefault(chapter, len(table)))
    return {"s": "".join(format(2 * STATES.index(state) + bool(sure), "x") for _, state, _, sure in got),
            "t": [place(h) for h in table], "u": used}
