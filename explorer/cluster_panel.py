"""R10: the rebuilt cross-book clusters (R9 proposal, NOT canonical), for display.

Reads docs/proposals/clusters/clusters_candidate.jsonl. Members are matched to
Explorer units by (book, position), and the number each member carries must be the
one at that position: the printed number, or `seq` in the four Item-6 books. A
cluster with a member that fails this check is left out and counted.
Stdlib only.
"""
from __future__ import annotations

import json
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "docs" / "proposals" / "clusters" / "clusters_candidate.jsonl"


def add(con, path: Path = FILE) -> dict:
    """Fill prop_clusters and prop_members; -> counts for the index's meta table."""
    if not path.exists():
        return {"prop_clusters": 0}
    at = {(b, p): (i, {str(n), str(s)}) for i, b, p, n, s in con.execute("SELECT id, book, pos, num, seq FROM units")}
    kept = members = suspect = left_out = 0
    with path.open(encoding="utf-8") as fh:
        for c in map(json.loads, fh):
            hits = [(at.get((m["book"], m["pos"])), m) for m in c["members"]]
            if any(h is None or str(m["num"]) not in h[1] for h, m in hits):
                left_out += 1
                continue
            con.execute("INSERT INTO prop_clusters VALUES (?,?,?,?)",
                        (c["cluster"], c.get("fused"), c.get("best_single"), json.dumps(c.get("book_scores") or {})))
            rows = [(c["cluster"], h[0], int(bool(m.get("chains_suspect")))) for h, m in hits]
            con.executemany("INSERT INTO prop_members VALUES (?,?,?)", rows)
            kept += 1
            members += len(rows)
            suspect += sum(r[2] for r in rows)
    return {"prop_clusters": kept, "prop_members": members, "prop_members_suspect": suspect,
            "prop_clusters_left_out": left_out}
