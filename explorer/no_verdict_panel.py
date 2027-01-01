"""A29: words that the table holds as a critic's verdict and that are no verdict on the narrator (B34 audit, NOT canonical), for display.

Reads docs/proposals/no_verdict_words_rows.jsonl: the verdict, the word, why it is none, and the passage.  Each word becomes a mark in the
table misread (see misread_panel.py), with one of these kinds:

    month       «في ذي الحجة», the month, read as «حجة»       pilgrimage  «حج ستين حجة», or a year of a life
    namesake    «ولهم شيخ آخر يقال له»: another man's entry     story       an old man, an unnamed shaykh, somebody's teacher
    name        «سليمان بن أبي شيخ»                            argument    «ما رأيت أحدا يتكلم فيه بحجة»
    hadith      «وإسناده ضعيف»                                 sense       «فاختلط سيفه», he drew his sword
    open        asked, and not answered with yes («فسكت»)

Three kinds of B34 say what a kind of A23 or A24 says already: others, denied, and piece (the letters stand inside another word).

One mark per word: a word that A23, A24 or A26 has marked keeps that mark.  A mark of B30 («these are the words of another critic») gives
way, because nobody said the word of him: give `words()` to misread_panel.add_critics.  A line that does not fit the narrator table is left
out and counted.  Stdlib only.
"""
from __future__ import annotations

import json

from merged_panel import sentence
from misread_panel import PROPOSALS

FILE = PROPOSALS / "no_verdict_words_rows.jsonl"
KIND = {"month": "month", "pilgrimage": "pilgrimage", "namesake": "namesake", "story": "story", "name": "name", "argument": "argument", "hadith": "hadith",
        "other sense": "sense", "question": "open", "others": "others", "denied": "denied", "letters": "piece"}


def read(path=FILE) -> list:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def words(path=FILE) -> frozenset:
    """{(uid, group, word)} of the words that are no verdict."""
    return frozenset((r["uid"], r["group"], r["phrase"]) for r in read(path))


def effect(row) -> int:
    """2 the stored values use the word, 1 they would be the same without it, 0 the model did not use the verdict."""
    return 0 if not row["in_fit"] else 2 if row["changes"] else 1


def add(con, path=FILE) -> dict:
    """Add the marks to misread: after those of A23, A24 and A26, before the critics'."""
    rows = read(path)
    if not rows:
        return {}
    groups = {u: json.loads(g or "[]") for u, g in con.execute("SELECT uid, groups FROM narrators")}
    marked = {tuple(k) for k in con.execute("SELECT uid, verdict, word FROM misread")}
    kept, known, left_out = [], 0, 0
    for r in rows:
        g, key = dict(enumerate(groups.get(r["uid"], []))).get(r["group"], {}), (r["uid"], r["group"], r["phrase"])
        if (g.get("critic"), g.get("scope_kind")) != (r["critic"], r["scope"]) or r["phrase"] not in g.get("phrases", ()):
            left_out += 1
        elif key in marked:
            known += 1
        else:
            kept.append((*key, KIND[r["kind"]], sentence(r["clause"], r["phrase"]), None, effect(r), None, 0))
    con.executemany("INSERT INTO misread VALUES (?,?,?,?,?,?,?,?,?)", kept)
    return {"no_verdict_words": len(kept), "no_verdict_verdicts": len({k[:2] for k in kept}), "no_verdict_narrators": len({k[0] for k in kept}),
            "no_verdict_known": known, "no_verdict_left_out": left_out}
