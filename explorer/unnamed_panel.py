"""B22: notes on links to an entry for unnamed people that carry no «wrong person» mark (NOT canonical), for display.

The biographies end with entries for people whom a narrator leaves unnamed.  In the table such a row opens with that narrator and can
hold several entries, so a card with the right person on it shows the heading of someone else.  Reads
docs/proposals/unnamed_rows_notes.jsonl (tools/audits/unnamed_rows.py).  Kinds:

    entry   the row is the entry for the person in the text; own is that person's own row, where there is one
    only    the row opens with the person in the text, and the table has no row of his own for him
    open    not clear

The links that go to such a row wrongly are marks: wrong_panel.py reads them from unnamed_rows_units.jsonl.  A line that does not fit the
stored chains is left out and counted.  Stdlib only.
"""
from __future__ import annotations

import json
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "docs" / "proposals" / "unnamed_rows_notes.jsonl"
KINDS = ("entry", "only", "open")


def add(con, path=FILE) -> dict:
    """Fill the table row_notes; -> counts for the index's meta table."""
    if not path.exists():
        return {"row_notes": 0}
    chains = {(b, p): json.loads(c) for b, p, c in con.execute("SELECT book, pos, chains FROM units")}
    narrators = {u for (u,) in con.execute("SELECT uid FROM narrators")}
    kept, left_out = [], 0
    with path.open(encoding="utf-8") as fh:
        for r in map(json.loads, fh):
            stored = chains.get((r["book"], r["pos"]), [])
            for c, i, written, kind, own in r["notes"]:
                uid = stored[c][i] if c < len(stored) and i < len(stored[c]) else None
                if uid is None or kind not in KINDS or own == uid or own is not None and own not in narrators:
                    left_out += 1
                else:
                    kept.append((r["book"], r["pos"], c, i, uid, written, kind, own))
    con.executemany("INSERT INTO row_notes VALUES (?,?,?,?,?,?,?,?)", kept)
    return {"row_notes": len(kept), "row_notes_left_out": left_out}


def pack(rows) -> dict:
    """The table for the browser build: {book: {position: [[chain, link, written, kind, own row or null], ...]}}."""
    out: dict = {}
    for book, pos, *note in rows:
        out.setdefault(book, {}).setdefault(pos, []).append(note)
    return out
