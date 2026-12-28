"""A14: stored chains that end before the isnad of the text does (B16 audit, NOT canonical), for display.

Reads docs/proposals/short_chains_units.jsonl: for each hadith of the Six Books and Musnad Ahmad the chains that stop too early,
with the names the text goes on with. The stored chains and scores stay as they are; the Explorer writes the names behind the
last card. The audit does not list names left out in the middle of a chain (B19), and it did not check the other four books.
A chain with «heading» got its last person from the section heading of the Musnad, in place of the last name read there, so
one of the names left out may be in the chain after all. A line that does not fit the stored chains is left out and counted.
Stdlib only.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "docs" / "proposals" / "short_chains_units.jsonl"


def add(con, path=FILE) -> dict:
    """Fill the table short_chains; -> counts for the index's meta table."""
    if not path.exists():
        return {"short_chains": 0}
    chains = {(b, p): json.loads(c) for b, p, c in con.execute("SELECT book, pos, chains FROM units")}
    kept, left_out = [], 0
    with path.open(encoding="utf-8") as fh:
        for r in map(json.loads, fh):
            stored = chains.get((r["book"], r["pos"]), [])
            for c, _cause, names, *more in r["short"]:
                if c < len(stored) and names:
                    kept.append((r["book"], r["pos"], c, json.dumps(names, ensure_ascii=False), int("heading" in more)))
                else:
                    left_out += 1
    con.executemany("INSERT INTO short_chains VALUES (?,?,?,?,?)", kept)
    return {"short_chains": len(kept), "short_chains_units": len({k[:2] for k in kept}), "short_chains_left_out": left_out,
            "short_chains_heading": sum(k[4] for k in kept)}


def pack(rows) -> dict:
    """The table for the browser build. rows: (book, pos, chain, names as JSON, heading) in book, position and chain order.

    -> {"t": [name, or [name, name, ...], ...], the most frequent first, "b": {book: [code, place in t, code, place in t, ...]}}
    code: positions since the line before, for a first chain without «heading»; else -1 - (positions * 64 + chain * 2 + heading).
    `unpackShort` in explorer/web/app.js reads this.
    """
    rows = list(rows)
    table = [k for k, _ in Counter(r[3] for r in rows).most_common()]
    place = {k: n for n, k in enumerate(table)}
    books: dict = {}
    before: dict = {}
    for book, pos, chain, names, heading in rows:
        if chain > 31:
            raise ValueError(f"{book} @{pos}: chain {chain} does not fit the code")
        gap = pos - before.get(book, 0)
        before[book] = pos
        books.setdefault(book, []).extend((-1 - (gap * 64 + chain * 2 + heading) if chain or heading else gap, place[names]))
    lists = map(json.loads, table)
    return {"t": [n[0] if len(n) == 1 else n for n in lists], "b": books}
