"""B8: who the biographies call a Companion (B7 audit, NOT canonical), for display.

Reads docs/proposals/companion_flag_rows.jsonl, which lists every row the engine
marks as a Companion (`is_sahabi`) and every Companion or disputed man it does not
mark. The result is one code per listed row; the stored mark itself stays in
`is_sahabi`, because the stored scores were computed with it. A line whose mark or
name does not fit the narrator table is left out and counted. Stdlib only.
"""
from __future__ import annotations

import json
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "docs" / "proposals" / "companion_flag_rows.jsonl"

# (the engine marks the row, B7's verdict) -> code shown by the Explorer
STATUS = {
    (True, "companion"): "companion",
    (False, "companion"): "companion_unmarked",
    (True, "not"): "not_companion",
    (True, "no narrator"): "not_a_person",
    (True, "disputed"): "disputed",
    (False, "disputed"): "disputed_unmarked",
    (True, "unknown"): "undecided",
}
IS_COMPANION = ("companion", "companion_unmarked")


def add(con, path: Path = FILE) -> dict:
    """Fill narrators.companion_status; -> counts for the index's meta table."""
    if not path.exists():
        return {"companion_rows": 0}
    at = {u: (bool(f), h) for u, f, h in con.execute("SELECT uid, is_sahabi, header FROM narrators")}
    kept, left_out = [], 0
    with path.open(encoding="utf-8") as fh:
        for r in map(json.loads, fh):
            flag, header = at.get(r["uid"], (None, ""))
            code = STATUS.get((r["flag"], r["verdict"]))
            if code is None or flag is not r["flag"] or not header.strip().startswith(r["header"].strip()):
                left_out += 1
                continue
            kept.append((code, r["uid"]))
    con.executemany("UPDATE narrators SET companion_status=? WHERE uid=?", kept)
    counts = {f"companion_status_{c}": sum(k[0] == c for k in kept) for c in STATUS.values()}
    return {"companion_rows": len(kept), "companion_rows_left_out": left_out, **counts}
