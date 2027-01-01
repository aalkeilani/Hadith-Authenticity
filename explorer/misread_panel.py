"""A23, A24, A27 (and A29, no_verdict_panel.py): critics' words that the source does not say of this narrator (B21, B25 and B30 audits, NOT canonical), for display.

Reads docs/proposals/negated_readings_rows.jsonl (B21: the verdicts whose words were read against the sentence, with that sentence)
and negated_readings_about.tsv (A23: the cases read by hand).  Each word gets one of these kinds:

    denied   «ليس بثقة» read as «ثقة»              inside   «لا يكتب حديثه» read as «يكتب حديثه»
    doubted  «ما أظنه ثقة»                         others   the sentence does not say it of him («عن غير ثقة»)
    asked    a question, answered otherwise        named    said of another man, who is named (his father, his son)
    man      the sentence stands in the biography of another man, which the engine joined to this row
    piece    «رواه» read as «واه»: the letters stand inside another word (A24)
    critic   «وقال النسائي: ضعيف» stored under Abu Hatim: the word is said of him, but by the critic who is named (A24, A27)
    asker    the same: the stored critic asked or reported, another one answered (A27)
    joined   the same: the stored critic is several names in one, «النسائي. وقال أبو حاتم» (A27)

A24 adds the other books (negated_books_rows.jsonl, with the book).  A27 takes the words under the wrong critic from B30
(wrong_critic_rows.jsonl, with the passage) and no longer from B25; they are not in doubt themselves, so a word can have such a mark
beside another one («ليس بثقة», stored as «ثقة» and under the wrong man).  made is 1 on a row put together from several books by name (B25: «cross-book row»): the verdict may be
about another man.  A word that A23 has marked in the same verdict is not marked again.

effect says what the stored memory and honesty owe to the word: 2 they use it, 1 they would be the same without it, 0 the model did
not use this verdict.  The stored words, readings and values stay as they are.  A line that does not fit the narrator table is left
out and counted.  Stdlib only.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path

PROPOSALS = Path(__file__).resolve().parent.parent / "docs" / "proposals"
FILE, ABOUT = PROPOSALS / "negated_readings_rows.jsonl", PROPOSALS / "negated_readings_about.tsv"
BOOKS_FILE, CRITIC_FILE = PROPOSALS / "negated_books_rows.jsonl", PROPOSALS / "wrong_critic_rows.jsonl"
KINDS = ("denied", "inside", "doubted", "others", "asked", "named", "man", "piece", "critic", "asker", "joined")
CRITIC_KIND = {"asked": "asker", "name": "joined"}          # B30's other kinds are all «critic»
CROSS = ["cross-book row"]
VOWELS = re.compile("[\u064b-\u0652\u0670]")
WEAK, CALLED_WEAK = "ضعيف", "ضعفه"              # B25 keeps only the text before this verb («لم ي», «ما»); read in the source, all four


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
    con.executemany("INSERT INTO misread VALUES (?,?,?,?,?,?,?,NULL,0)", kept)
    return {"misread_words": len(kept), "misread_verdicts": len({k[:2] for k in kept}), "misread_narrators": len({k[0] for k in kept}),
            "misread_left_out": left_out}


def excerpt(window, word, before=6, after=4) -> str:
    """The words of the source round the false word, «…» where the text is cut."""
    words = window.split()
    at = [i for i, w in enumerate(words) if word.split()[0] in VOWELS.sub("", w)]
    if not at:                                       # a verb: the window stops before it
        return " ".join(words[-before:]) + ("" if words[-1] == "ي" else " ") + CALLED_WEAK if word == WEAK else window
    a, b = max(0, at[0] - before), min(len(words), at[-1] + len(word.split()) + after)
    cut = b < len(words) or (len(window) >= 60 and window[-1] not in ".،:؟")      # the extractors stop after 70 to 90 letters
    return ("… " if a else "") + " ".join(words[a:b]).strip(" .:،") + (" …" if cut else "")


def add_books(con, path=BOOKS_FILE) -> dict:
    """A24: the words misread in the other books."""
    if not path.exists():
        return {}
    groups, kept, left_out = {u: json.loads(g) for u, g in con.execute("SELECT uid, groups FROM narrators")}, [], 0
    marked = {tuple(k) for k in con.execute("SELECT uid, verdict, word FROM misread")}
    with path.open(encoding="utf-8") as fh:
        for r in map(json.loads, fh):
            g = dict(enumerate(groups.get(r["uid"], []))).get(r["group"], {})
            if (g.get("critic"), g.get("phrases"), g.get("obs_2d")) != (r["critic"], r["phrases"], r["stored"]):
                left_out += 1
                continue
            r["stored_weight"] = round(float(g.get("fit_weight") or 1.0), 4)
            for f in r["false"]:
                key = (r["uid"], r["group"], f["phrase"])
                if key not in marked:
                    marked.add(key)
                    kept.append((*key, f["how"], excerpt(f["window"], f["phrase"]), None, effect(r, f["how"]), f["book"], int(r["sources"] == CROSS)))
    con.executemany("INSERT INTO misread VALUES (?,?,?,?,?,?,?,?,?)", kept)
    return {"misread_books_words": len(kept), "misread_books_verdicts": len({k[:2] for k in kept}), "misread_books_narrators": len({k[0] for k in kept}),
            "misread_books_left_out": left_out}


def add_critics(con, path=CRITIC_FILE, skip=frozenset()) -> dict:
    """A27: words stored under another critic than the one who says them.  Left out: words about another man (A26 marks them), words
    that the stored critic says as well, and those in `skip`, which are no verdict at all (A29)."""
    if not path.exists():
        return {}
    groups = {u: json.loads(g) for u, g in con.execute("SELECT uid, groups FROM narrators")}
    others = {tuple(k) for k in con.execute("SELECT uid, verdict, word FROM misread WHERE kind IN ('man', 'named')")}
    kept, his, about, none, left_out = [], 0, 0, 0, 0
    with path.open(encoding="utf-8") as fh:
        for r in map(json.loads, fh):
            g, key = dict(enumerate(groups.get(r["uid"], []))).get(r["group"], {}), (r["uid"], r["group"], r["phrase"])
            if (g.get("critic"), g.get("scope_kind")) != (r["critic"], r["scope"]) or r["phrase"] not in g.get("phrases", ()):
                left_out += 1
            elif r["about_another_man"] or key in others:
                about += 1
            elif key in skip:
                none += 1
            elif r["he_says_it_too"]:                # then the word stands rightly under him as well
                his += 1
            else:
                kept.append((*key, CRITIC_KIND.get(r["kind"], "critic"), " ".join(r["passage"].split()).strip(" .:،"), "، ".join(r["to"]), 2 if r["in_fit"] else 0, None, 0))
    con.executemany("INSERT INTO misread VALUES (?,?,?,?,?,?,?,?,?)", kept)
    return {"other_critic_words": len(kept), "other_critic_verdicts": len({k[:2] for k in kept}), "other_critic_narrators": len({k[0] for k in kept}),
            "other_critic_he_says_it_too": his, "other_critic_another_man": about, "other_critic_no_verdict": none, "other_critic_left_out": left_out}


def pack(rows) -> dict:
    """The table for the browser build: {uid: [[verdict, word, kind, sentence, name or null, effect, book or null, made], ...]}; the
    last two are left out where they are empty."""
    out: dict = {}
    for uid, *mark in rows:
        while len(mark) > 6 and not mark[-1]:
            mark.pop()
        out.setdefault(uid, []).append(mark)
    return out
