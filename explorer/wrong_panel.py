"""A10, A11, A12, B13, A13, B15, B18, B22, B23, B28, B31, B38: links that go to the wrong man (B10, B11, D6, B13, B14, B15, B18, B22, B23, B28, B31 and B38 audits, NOT canonical), for display.

Reads docs/proposals/wrong_bindings_units.jsonl: for each hadith the links whose
written name cannot be the name of the row they go to, and the row that is likely
meant where only one fits. That row is shown only if its own entry opens with the
written name (`opens_with`): some proposals of B10 are the client, a descendant or a
namesake of the man, as Nufay', client of Umm Salama, for Umm Salama.

Reads docs/proposals/namesake_bindings_units.jsonl (B11) as well: links whose name
could be the row's, but another man is meant. Its lines carry the checks that found
the link; the check «neighbour» alone gives a false alarm about once in fifteen, so
such a link is only «probable». Its likely rows are already filtered, and `opens_with`
must not judge them: «الزهري» does not open the entry of Ibn Shihab.

Reads docs/proposals/kin_words_units.jsonl (D6): links whose written word is no name but
«his uncle», «his mother» and the like, which the engine looked up as a name. Their check
is «kin», and no likely man is known. docs/proposals/no_name_units.jsonl (B13) is the same
for words that name nobody, «a man» or «that»; their check is «nobody».

Reads docs/proposals/grandfather_links_units.jsonl (B14): the links behind «his grandfather» or «his grandmother»
that go to someone else (check «grandfather»), and the men before them who are wrong too (check «chain», shown as
a namesake). Their likely rows were chosen by hand, so `opens_with` must not judge them either.

Reads docs/proposals/phrase_links_units.jsonl (B15): links behind phrases such as «a man called Daysam» and behind pieces
of sentences, read one by one. Their checks are «name», «namesake» and «nobody», shown like the links of B10, B11 and B13;
their likely rows were chosen by hand too. docs/proposals/by_name_links_units.jsonl (B18) is the same for by-names such as
«al-Shaybani» that B11 does not know. docs/proposals/unnamed_rows_units.jsonl (B22) is the same for ordinary names
linked to an entry for unnamed people; its own check «self» says that the row opens with the person in the text, but is
about the people that person does not name. docs/proposals/given_names_units.jsonl (B23) is the same as B18's file for
one-word given names such as «al-Aswad» or «Ayyub», and docs/proposals/famous_links_units.jsonl (B28) for famous Companions such as «Ibn ʿUmar».
docs/proposals/two_man_links_units.jsonl (B31) is the same for links to rows that hold two men, such as «Muḥammad b. Jaʿfar»,
and docs/proposals/skipped_father_units.jsonl (B38) for names that fit their row only through the grandfather, such as «Aḥmad b. Manīʿ».

Reads docs/proposals/namesakes_main_marks.jsonl (B33, A28): where the newer data on `main` sends the marked links of B18, B23, B27 and
B32. `NEWER` holds what is shown of it; nothing is shown where a link was not compared or not judged there. The stored
chains and scores stay as they are; the Explorer only marks these links. A link that
is not listed can be wrong too. A line that does not fit the stored chains is left
out and counted. Stdlib only.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from itertools import groupby
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs" / "proposals"
FILES = tuple(DOCS / f"{name}_units.jsonl" for name in ("wrong_bindings", "namesake_bindings", "kin_words", "no_name", "grandfather_links", "phrase_links", "by_name_links", "unnamed_rows", "given_names", "famous_links", "two_man_links", "skipped_father"))
MAIN, MAIN_MARKS = DOCS / "namesakes_main.json", DOCS / "namesakes_main_marks.jsonl"
NEWER = ("", "likely", "right", "same", "wrong")       # the browser build stores the place in this list
KINDS = ("name", "namesake", "probable", "kin", "nobody", "grandfather", "self")      # the browser build stores the place in this list


MARKS = re.compile("[\u064B-\u0670\u06D6-\u06ED\u0640]")
FOLD = str.maketrans({"إ": "ا", "أ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي", "ة": "ه", "ؤ": "و", "ئ": "ي"})
SPEECH = {"قال", "قالت", "يقول", "تقول", "ان", "انه", "انها", "رضي", "يعني", "هو", "وهو", "عن", "في", "كان"}
ONE = {"ابي": "ابو", "ابا": "ابو", "ابن": "بن", "ابنه": "بنت"}


def words(text: str) -> list:
    """The words of a name, spelling folded and without the article («الليث» and «ليث» are one name)."""
    plain = re.sub("[^ء-ي ]", " ", MARKS.sub("", text).translate(FOLD))
    return [w[2:] if w.startswith("ال") and len(w) > 4 else ONE.get(w, w) for w in plain.split()]


def opens_with(header: str, written: str) -> bool:
    """Is the written name the row's own: does the entry open with it, father included, and hold its other words?"""
    start = header.split(":", 1)[1] if ":" in header[:40] else header
    entry, name = words(start), []
    for w in words(re.split("[-:«\"(﵀-﵏ﷺ]", written)[0]):
        if w in SPEECH or w == "علي" and name and name[-1] != "بن":      # «على المنبر», but not «الحسين بن علي»
            break
        name.append(w)
    n = 2 if name[:1] and name[0] in ("عبد", "ابو", "ام") else 1
    if len(name) > n and name[n] in ("بن", "بنت"):
        n += 3 if name[n + 1:n + 2] and name[n + 1] in ("عبد", "ابو", "ام") else 2
    return len(name) >= n and entry[:n] == name[:n] and set(name) <= set(entry)


def kind_of(checks=None) -> str:
    """The kind of a link from the checks of B11, D6, B13, B14, B15 or B22 that found it; B10's lines have none."""
    return "name" if checks in (None, ["name"]) else checks[0] if checks in (["kin"], ["nobody"], ["grandfather"], ["self"]) else "probable" if checks == ["neighbour"] else "namesake"


def newer_of(fate: str, verdict) -> str:
    """What the page says of a mark on `main`: a word of NEWER. The same row counts only where the check on `main` calls it wrong too."""
    if fate == "same wrong row":
        return "same" if verdict in ("namesake", "name", "nobody") else ""
    return {"likely row": "likely", "another row, right": "right", "another wrong row": "wrong"}.get(fate, "")


def newer_marks(report=MAIN, marks=MAIN_MARKS) -> tuple:
    """(date of the commit of `main`, {(book, pos, chain, link, written): word of NEWER})"""
    if not report.exists() or not marks.exists():
        return None, {}
    with marks.open(encoding="utf-8") as fh:
        found = {(r["book"], r["pos"], c, i, written): newer_of(fate, verdict)
                 for r in map(json.loads, fh) for c, i, written, fate, _, verdict in r["marks"]}
    return json.loads(report.read_text(encoding="utf-8"))["commit date"], found


def add(con, paths=FILES, newer=None) -> dict:
    """Fill the table wrong_links; -> counts for the index's meta table. newer: what `newer_marks` gives."""
    paths = [p for p in paths if p.exists()]
    if not paths:
        return {"wrong_links": 0}
    chains = {(b, p): json.loads(c) for b, p, c in con.execute("SELECT book, pos, chains FROM units")}
    narrators = dict(con.execute("SELECT uid, header FROM narrators"))
    (day, on_main), kept, left_out, hidden = newer or newer_marks(), [], 0, 0
    for path in paths:
        with path.open(encoding="utf-8") as fh:
            for r in map(json.loads, fh):
                stored = chains.get((r["book"], r["pos"]), [])
                for c, i, written, likely, *checks in r["wrong"]:
                    uid = stored[c][i] if c < len(stored) and i < len(stored[c]) else None
                    if uid is None or likely == uid or (likely is not None and likely not in narrators):
                        left_out += 1
                        continue
                    kind = kind_of(*checks)
                    if not checks and likely is not None and not opens_with(narrators[likely] or "", written):
                        likely, hidden = None, hidden + 1
                    then = on_main.get((r["book"], r["pos"], c, i, written)) or None
                    kept.append((r["book"], r["pos"], c, i, uid, written, likely, kind, then, then and day))
    con.executemany("INSERT INTO wrong_links VALUES (?,?,?,?,?,?,?,?,?,?)", kept)
    kinds, then = Counter(k[7] for k in kept), Counter(k[8] for k in kept)
    return {"wrong_links": len(kept), "wrong_links_units": len({k[:2] for k in kept}), "wrong_links_left_out": left_out,
            "wrong_links_likely": sum(k[6] is not None for k in kept), "wrong_links_likely_hidden": hidden,
            "wrong_links_namesake": kinds["namesake"], "wrong_links_probable": kinds["probable"],
            "wrong_links_kin": kinds["kin"], "wrong_links_nobody": kinds["nobody"],
            "wrong_links_grandfather": kinds["grandfather"], "wrong_links_self": kinds["self"],
            **{f"wrong_links_newer_{word}": then[word] for word in NEWER[1:]}}


def entry(written, likely, kind, newer):
    """A line of the packed table: the empty places at its end are left out."""
    line = [written, likely, KINDS.index(kind), NEWER.index(newer or "")]
    while len(line) > 1 and not line[-1] and not (len(line) == 2 and line[1] == 0):      # row 0 is a man
        line.pop()
    return line if len(line) > 1 else written


def pack(rows, chains: dict, day=None) -> dict:
    """The table for the browser build. rows: (book, pos, chain, link, written, likely, kind, newer) in book and position
    order; chains: {(book, pos): stored chains}; day: the date of the commit of `main`.

    -> {"d": day, "t": [name or [name, likely row or null, place in KINDS, place in NEWER] without empty places at the end, ...], the most frequent first,
        "b": {book: [[positions since the hadith before, card, place in t, card, place in t, ...], ...]}}
    A card is counted through all chains of the hadith. `unpackWrong` in explorer/web/app.js reads this.
    """
    rows = list(rows)
    table = [k for k, _ in Counter(tuple(r[4:8]) for r in rows).most_common()]
    place = {k: n for n, k in enumerate(table)}
    books: dict = {}
    before: dict = {}
    for (book, pos), links in groupby(rows, key=lambda r: r[:2]):
        line = [pos - before.get(book, 0)]
        before[book] = pos
        for _, _, c, i, *name in links:
            line += [sum(map(len, chains[book, pos][:c])) + i, place[tuple(name)]]
        books.setdefault(book, []).append(line)
    return {"d": day, "t": [entry(*line) for line in table], "b": books}
