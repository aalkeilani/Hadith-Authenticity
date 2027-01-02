"""A30: one name per critic (B35 audit, NOT canonical), for display.

Reads docs/proposals/critic_names_rows.jsonl: for each verdict that stands under a name which is not one critic's usual name, who is meant.
Each becomes a line in the table critic_names, with one of these kinds:

    spelling  another name of the critic («ابن عدي»)            pupil     a pupil named before his teacher
    several   several critics in one name                       second    two names run together; the words are the second man's
    father    «أبيه»: Ahmad b. Hanbal, quoted by his son        passage   only the passage shows who it is («مرة», «يحيى»)
    speaker   the passage shows that another man says it        unnamed   the source names nobody («غيره»)
    unclear   it could not be settled                           unknown   somebody the table of critics does not know
    none      no verdict of a critic

words is NULL where the line holds for every word of the verdict.  One mark per word: a word that stands in the table misread (A23 to A29)
gets no line here, so run this after them.

critic_twice holds the critics whom the model counts more than once on a narrator, with the names they stand under.  That is a fact about the
stored score, so words with another mark count there too.  A verdict that the canonical table does not hold is left out and counted.
Stdlib only.
"""
from __future__ import annotations

import json

from misread_panel import PROPOSALS

FILE = PROPOSALS / "critic_names_rows.jsonl"
KINDS = ("spelling", "pupil", "several", "second", "father", "passage", "speaker", "unnamed", "unclear", "unknown", "none")
NOBODY = {"unnamed": "unnamed", "open": "unclear", "another": "unknown", "no verdict": "none"}
FATHER = "أبيه"


def read(path=FILE) -> list:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def kind(row) -> str:
    if not row["men"]:
        return NOBODY[row["why"]]
    if row["why"] == "speaker":
        return "speaker"
    if row["kind"] != "place":
        return row["kind"]
    return "father" if row["critic"] == FATHER else "passage"


def add(con, path=FILE) -> dict:
    """Fill critic_names and critic_twice; -> counts for the index's meta table."""
    rows = read(path)
    if not rows:
        return {}
    groups = {u: json.loads(g or "[]") for u, g in con.execute("SELECT uid, groups FROM narrators")}
    marked = {tuple(k) for k in con.execute("SELECT uid, verdict, word FROM misread")}
    kept, twice, known, left_out = [], {}, 0, 0
    for r in rows:
        uid, here = r["uid"], groups.get(r["uid"], [])
        g = dict(enumerate(here)).get(r["group"], {})
        if (g.get("critic"), g.get("scope_kind")) != (r["critic"], r["scope"]) or not set(r["phrases"]) <= set(g.get("phrases", ())):
            left_out += 1
            continue
        standing = {v["critic"] for v in here}
        for man, names in r["also"].items():
            names = [n for n in names if n in standing]
            if len(names) > 1:
                twice[uid, r["scope"], man] = names
        free = [w for w in r["phrases"] if (uid, r["group"], w) not in marked]
        if not free:
            known += 1
            continue
        whole = set(free) == set(g["phrases"])
        kept.append((uid, r["group"], None if whole else json.dumps(free, ensure_ascii=False), kind(r), "، ".join(r["men"]) or None))
    con.executemany("INSERT INTO critic_names VALUES (?,?,?,?,?)", kept)
    con.executemany("INSERT INTO critic_twice VALUES (?,?,?)", [(u, man, json.dumps(names, ensure_ascii=False)) for (u, _, man), names in twice.items()])
    return {"critic_names_lines": len(kept), "critic_names_verdicts": len({k[:2] for k in kept}), "critic_names_narrators": len({k[0] for k in kept}),
            "critic_names_known": known, "critic_names_left_out": left_out, "critic_twice": len(twice), "critic_twice_narrators": len({k[0] for k in twice})}


def pack(names, twice) -> dict:
    """Both tables for the browser build: {names: {uid: [[verdict, kind, men or null, words]]}, twice: {uid: [[man, names]]}}; words only
    where the line does not hold for the whole verdict."""
    out: dict = {"names": {}, "twice": {}}
    for uid, verdict, words, how, men in names:
        out["names"].setdefault(uid, []).append([verdict, how, men, *([json.loads(words)] if words else [])])
    for uid, man, under in twice:
        out["twice"].setdefault(uid, []).append([man, json.loads(under)])
    return out
