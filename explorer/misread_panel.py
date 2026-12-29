"""A23: critics' words that the source does not say of this narrator (B21 audit, NOT canonical), for display.

Reads docs/proposals/negated_readings_rows.jsonl (B21: the verdicts whose words were read against the sentence, with that sentence)
and negated_readings_about.tsv (A23: the cases read by hand).  Each word gets one of these kinds:

    denied   «ليس بثقة» read as «ثقة»              inside   «لا يكتب حديثه» read as «يكتب حديثه»
    doubted  «ما أظنه ثقة»                         others   the sentence does not say it of him («عن غير ثقة»)
    asked    a question, answered otherwise        named    said of another man, who is named (his father, his son)
    man      the sentence stands in the biography of another man, which the engine joined to this row

effect says what the stored memory and honesty owe to the word: 2 they use it, 1 they would be the same without it, 0 the model did
not use this verdict.  The stored words, readings and values stay as they are.  A line that does not fit the narrator table is left
out and counted.  Stdlib only.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

PROPOSALS = Path(__file__).resolve().parent.parent / "docs" / "proposals"
FILE, ABOUT = PROPOSALS / "negated_readings_rows.jsonl", PROPOSALS / "negated_readings_about.tsv"
KINDS = ("denied", "inside", "doubted", "others", "asked", "named", "man")


def by_hand(path=ABOUT) -> dict:
    """{(uid, group): {kind, phrase, name, note}}; kind «right» means that the engine's word is right after all."""
    if not path.exists():
        return {}
    with path.open(encoding="utf-8", newline="") as fh:
        return {(int(r["uid"]), int(r["group"])): r for r in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)}


def effect(row, kind) -> int:
    if not row["in_fit"]:
        return 0
    changed = (row["stored"], row["stored_weight"]) != (row["right"], row["right_weight"])
    return 2 if changed or kind in ("man", "named") else 1


def marks(row, hand) -> list:
    """The marks of one verdict: (word, kind, sentence, name of the man meant or None, effect), one per word."""
    if hand and hand["kind"] == "right":
        return []
    out = {}
    for f in row["false"]:
        kind = hand["kind"] if hand else f["how"]
        word = (hand and hand["phrase"]) or f["phrase"]
        out.setdefault(word, (word, kind, " ".join(f["clause"].split()).strip(" ."), (hand and hand["name"]) or None, effect(row, kind)))
    return list(out.values())


def fits(groups, row) -> bool:
    """Is this the same verdict in the narrator table: critic, words, scope and value?"""
    if not 0 <= row["group"] < len(groups):
        return False
    g = groups[row["group"]]
    return (g.get("critic"), g.get("phrases"), g.get("scope_kind"), g.get("obs_2d")) == (row["critic"], row["phrases"], row["scope"], row["stored"])


def add(con, path=FILE, about=ABOUT) -> dict:
    """Fill the table misread; -> counts for the index's meta table."""
    if not path.exists():
        return {"misread_words": 0}
    groups, hand = {u: json.loads(g) for u, g in con.execute("SELECT uid, groups FROM narrators")}, by_hand(about)
    kept, left_out = [], 0
    with path.open(encoding="utf-8") as fh:
        for r in map(json.loads, fh):
            if fits(groups.get(r["uid"], []), r):
                kept += [(r["uid"], r["group"], *m) for m in marks(r, hand.get((r["uid"], r["group"])))]
            else:
                left_out += 1
    con.executemany("INSERT INTO misread VALUES (?,?,?,?,?,?,?)", kept)
    return {"misread_words": len(kept), "misread_verdicts": len({k[:2] for k in kept}), "misread_narrators": len({k[0] for k in kept}),
            "misread_left_out": left_out}


def pack(rows) -> dict:
    """The table for the browser build: {uid: [[verdict, word, kind, sentence, name or null, effect], ...]}."""
    out: dict = {}
    for uid, *mark in rows:
        out.setdefault(uid, []).append(mark)
    return out
