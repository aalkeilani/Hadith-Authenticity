"""A21: faults of reading at the start of a stored chain or inside it (B19 audit, NOT canonical), for display.

Reads docs/proposals/middle_names_units.jsonl: for each hadith of the Six Books and Musnad Ahmad the places where a chain does not
follow the text, with the names left out there.  link is the card before the place, -1 before the first card.  The kinds:

    start    the first name or names are missing          gap      a name is left out between two cards
    joined   a second route begins between two cards      run-on   the isnad is over; the later cards are no part of it

The stored chains and scores stay as they are.  The names are no cards: the engine never looked them up.  The other four books were
not checked.  A line that does not fit the stored chains is left out and counted.  Stdlib only.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "docs" / "proposals" / "middle_names_units.jsonl"
KINDS = ("start", "gap", "joined", "run-on")          # the order is part of the packed code (`unpackMiddle` in explorer/web/app.js)


def fits(chains, chain, link, kind) -> bool:
    """Is there such a place: before the first card for «start», between two cards for the others?"""
    if not 0 <= chain < len(chains) or kind not in KINDS:
        return False
    return (link == -1 and len(chains[chain]) > 0) if kind == "start" else 0 <= link < len(chains[chain]) - 1


def add(con, path=FILE) -> dict:
    """Fill the table middle_names; -> counts for the index's meta table."""
    if not path.exists():
        return {"middle_names": 0}
    chains = {(b, p): json.loads(c) for b, p, c in con.execute("SELECT book, pos, chains FROM units")}
    kept, left_out = [], 0
    with path.open(encoding="utf-8") as fh:
        for r in map(json.loads, fh):
            stored = chains.get((r["book"], r["pos"]), [])
            for chain, link, kind, names in r["middle"]:
                if fits(stored, chain, link, kind):
                    kept.append((r["book"], r["pos"], chain, link, kind, json.dumps(names, ensure_ascii=False)))
                else:
                    left_out += 1
    con.executemany("INSERT INTO middle_names VALUES (?,?,?,?,?,?)", kept)
    return {"middle_names": len(kept), "middle_names_units": len({k[:2] for k in kept}), "middle_names_left_out": left_out}


def pack(rows) -> dict:
    """The table for the browser build. rows: (book, pos, chain, link, kind, names as JSON) in book, position, chain and link order.

    -> {"t": [name, or [name, name, ...], ...], the most frequent first, "b": {book: [code, place in t, code, place in t, ...]}}
    code: ((positions since the line before * 32 + chain) * 32 + link + 1) * 4 + kind.
    """
    rows = list(rows)
    table = [k for k, _ in Counter(r[5] for r in rows).most_common()]
    place = {k: n for n, k in enumerate(table)}
    books: dict = {}
    before: dict = {}
    for book, pos, chain, link, kind, names in rows:
        if chain > 31 or link > 30:
            raise ValueError(f"{book} @{pos}: chain {chain}, link {link} does not fit the code")
        gap = pos - before.get(book, 0)
        before[book] = pos
        books.setdefault(book, []).extend((((gap * 32 + chain) * 32 + link + 1) * 4 + KINDS.index(kind), place[names]))
    lists = map(json.loads, table)
    return {"t": [n[0] if len(n) == 1 else n for n in lists], "b": books}
