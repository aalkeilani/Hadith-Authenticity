"""A26: rows that also hold another man's biography (B26 audit, NOT canonical), for display.

Reads docs/proposals/merged_biographies_rows.jsonl (each verdict with a word said only of another man, the sentence, the man and his
row) and merged_biographies_companions.jsonl (rows that the engine marks as Companions because of words about another man).

The words become marks of the kind «man» in the table misread (see misread_panel.py); a word that is marked there already is not marked
again.  Words that are no verdict on anybody («ذو الحجة» read as «حجة», «ولهم شيخ آخر» as «شيخ») stand in merged_biographies_no_verdict.tsv,
read by hand; they get no mark.  The table other_men says whose biographies a row holds besides its own:

    name       the man, as the source heads him      row        his own row in the narrator table, or null
    companion  1 where the engine's Companion mark comes from words about him

Rows that are no person's entry (B9: «no narrator») are not listed for a Companion mark alone.  A line that does not fit the narrator
table is left out and counted.  Stdlib only.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

from misread_panel import PROPOSALS, excerpt, fits

FILE, COMPANIONS = PROPOSALS / "merged_biographies_rows.jsonl", PROPOSALS / "merged_biographies_companions.jsonl"
NO_VERDICT = PROPOSALS / "merged_biographies_no_verdict.tsv"
ARABIC_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
CUT = 60                                            # B26 stores this many letters of a name
BEFORE = re.compile(r"^(?:[\[(]?(?:تمييز|وهم)[\])]?|[خمدتسقبصفلعزي٤ ]{1,20} -|[ :\-])+\s*(?=\S)")
CALLED = re.compile(r"(?:شيخ آخر )?يقال له:? ?")
UNCLEAR = {440, 586, 2204}                           # the row's header is a piece of text that names the same man: read by hand, it cannot be told whose row it is
NOT_NAMES = {"س", "ومن الأوهام", "له صحبة قيل"}        # headings of the source that name nobody
OPEN_END = {"بن", "ابن", "بنت", "أبو", "أبي", "أبوه", "أخو", "أم", "عبد", "ابنة"}


def no_verdict(path=NO_VERDICT) -> set:
    """{(uid, group, word)} of the words that are no verdict."""
    if not path.exists():
        return set()
    with path.open(encoding="utf-8", newline="") as fh:
        return {(int(r["uid"]), int(r["group"]), r["word"]) for r in csv.DictReader(fh, delimiter="\t", quoting=csv.QUOTE_NONE)}


def man_name(name: str, header: str = "") -> str:
    """The name without sigla.  «ولهم شيخ آخر يقال له» is no name: then it is taken from his row; "" if there is none."""
    if CALLED.search(name):
        rest = CALLED.split(header)[-1] if header else name[CALLED.search(name).end():]
        name = re.split(r"[.،:]", rest)[0].strip()[:CUT]
    whole = len(name) < CUT
    words = BEFORE.sub("", name).split()
    if not whole:
        words.pop()                                 # the last word may be cut
        while words and words[-1] in OPEN_END:
            words.pop()
    return " ".join(words) + ("" if whole else " …")


def sentence(clause: str, word: str) -> str:
    """The sentence of the source; a long one is shortened to the words round the marked word."""
    clause = " ".join(clause.split()).strip(" .:،")
    return clause if len(clause) <= 100 else excerpt(clause, word, 8, 6)


def own_row(rows: list, name: str, headers: dict) -> int | None:
    """His row; where several fit, the first whose heading holds his name."""
    return next((r for r in rows if name.rstrip(" …") in headers[r]), rows[0]) if rows else None


def add(con, path=FILE, companions=COMPANIONS, words=NO_VERDICT) -> dict:
    """Fill the table other_men and add the marks to misread (after the marks of A23 and the other books, before the critics')."""
    if not path.exists():
        return {}
    table = {u: (json.loads(g or "[]"), h or "", s) for u, g, h, s in con.execute("SELECT uid, groups, header, companion_status FROM narrators")}
    headers, skip = {u: t[1] for u, t in table.items()}, no_verdict(words)
    marked = {tuple(k) for k in con.execute("SELECT uid, verdict, word FROM misread")}
    numbers: dict = {}
    marks, men, left_out, no_word, known, unclear = [], {}, 0, 0, 0, 0

    def man(uid, m, rows):
        rows = [r for r in rows if r in table]
        name = man_name(m["name"], headers[rows[0]] if rows else "")
        name = "" if name in NOT_NAMES else name
        if name and numbers.setdefault((uid, name), m.get("number")) != m.get("number") and m.get("number"):
            name += f" ({str(m['number']).translate(ARABIC_DIGITS)})"          # two namesakes in one row: the printed number tells them apart
        if name:
            men.setdefault((uid, name), [own_row(rows, name, headers), 0])
        return name

    with path.open(encoding="utf-8") as fh:
        for r in map(json.loads, fh):
            if r["uid"] not in table or not fits(table[r["uid"]][0], r):
                left_out += 1
                continue
            if r["uid"] in UNCLEAR:
                unclear += len(r["others"])
                continue
            changed = (r["stored"], r["stored_weight"]) != (r["right"], r["right_weight"])
            for f in r["others"]:
                name, key = man(r["uid"], f["man"], f["rows"]), (r["uid"], r["group"], f["phrase"])
                if key in skip:
                    no_word += 1
                elif key in marked:                 # A23 names the man shorter: one name on the page, so that it can link to his row
                    known += 1
                    if name:
                        con.execute("UPDATE misread SET meant=? WHERE uid=? AND verdict=? AND word=? AND kind='man'", (name, *key))
                else:
                    marks.append((*key, "man", sentence(f["clause"], f["phrase"]), name or None, (2 if changed else 1) if r["in_fit"] else 0, None, 0))
    flags = 0
    if companions.exists():
        with companions.open(encoding="utf-8") as fh:
            for r in map(json.loads, fh):
                if r["man"] and r["uid"] in table and r["uid"] not in UNCLEAR and table[r["uid"]][2] != "not_a_person":
                    name = man(r["uid"], r["man"], r["rows"])
                    if name:
                        men[(r["uid"], name)][1] = 1
                        flags += 1
    con.executemany("INSERT INTO misread VALUES (?,?,?,?,?,?,?,?,?)", marks)
    con.executemany("INSERT INTO other_men VALUES (?,?,?,?)", [(u, n, row, c) for (u, n), (row, c) in men.items()])
    return {"other_man_words": len(marks), "other_man_verdicts": len({m[:2] for m in marks}), "other_man_narrators": len({m[0] for m in marks}),
            "other_man_no_verdict": no_word, "other_man_known": known, "other_man_unclear": unclear, "other_man_left_out": left_out,
            "other_men_rows": len({u for u, _ in men}), "other_men": len(men), "other_men_companion_marks": flags}


def pack(rows) -> dict:
    """The table for the browser build: {uid: [[name, his row or null, companion], ...]}; an empty end is left out."""
    out: dict = {}
    for uid, name, row, companion in rows:
        out.setdefault(uid, []).append([name, row, 1] if companion else [name, row] if row is not None else [name])
    return out
