"""R7: corrected («re-cut») texts beside the text the engine cut, for display.

Reads the proposals in docs/proposals/<book>/<book>_recut_units.jsonl (R2-R6,
R11, R13, R14; NOT canonical) and turns each changed unit into a short list of segments:

    ["=", text]             in both texts
    ["+", text]             only in the corrected text (restored)
    ["-", opening, words]   only in the old text (not part of this hadith);
                            just its opening words are kept, plus its length

Units are matched by `canonical_pos`, never by printed number. Stdlib only.

R12: Ibn Hibban's segments take 4.7 MB, more than the hosted copy has left. Its
missing passages are nearly all in the book already, attached to another unit, so
`pack` replaces words by their place in the stored texts, which the browser loads
anyway. `unpack` is the reverse; explorer/web/app.js has the same in JS.

R15: Musnad Ahmad. Its rows leave out the old text (it is the stored one), spell hamza
seats out, and may change only the Companion that the engine takes from the section.

R16: al-Darimi, Ibn Khuzayma and the Muwatta. Here `rows` gives only the units whose text
changes; their chapters are in chapter_panel.py.

R17: Muslim and the four Sunan books. Their stored texts hold the matn alone, but the proposals'
texts start at the isnad, so `pack` cannot count along the stored text. `number_words` writes every
segment as places where a stored text has the words, and otherwise as numbers in the file's word list, "w".
"""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOKS = ("muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "ibn_hibban", "ahmad", "darimi", "ibn_khuzayma", "muwatta")
PACKED = ("ibn_hibban", "ahmad", "darimi", "ibn_khuzayma", "muwatta")
NUMBERED = ("muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah")    # R17: stored texts without isnads
FORM = {"ahmad": "NFKC"}      # its proposal keeps «ؤ» and «ئ»; the others write «و» and «ي»
STORED = {"ahmad": ROOT / "data" / "units" / "musnad_units.jsonl"}   # old texts, line = canonical_pos
KIND = {"dots_removed": "chain_only",    # the same faults, under other tasks' names
        "own_text_restored": "continuation_restored", "foreign_text_removed": "foreign_continuation_removed",
        "heading_in_text_changed": "next_heading_changed"}
NOT_TEXT = ("introduction_label_removed", "section_changed", "chapter_only")
OPENING = 14      # words shown of a removed passage
MIN_SAME = 5      # a shorter match between two changes is chance («عن», «قال»)
RUN = 8           # shortest passage worth pointing to instead of writing out
RUN_NUMBERED = 5  # the same where a word costs a number, not its letters


def segments(old: str, new: str) -> list:
    a, b = old.split(), new.split()
    ops = [[tag == "equal", a[i1:i2], b[j1:j2]]
           for tag, i1, i2, j1, j2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes()]
    for k, op in enumerate(ops):
        if op[0] and 0 < k < len(ops) - 1 and len(op[1]) < MIN_SAME:
            op[0] = False
    out, gone, back = [], [], []

    def flush():
        if gone:
            out.append(["-", " ".join(gone[:OPENING]), len(gone)])
        if back:
            out.append(["+", " ".join(back)])
        gone.clear()
        back.clear()

    for same, x, y in ops:
        if same:
            flush()
            out.append(["=", " ".join(x)])
        else:
            gone.extend(x)
            back.extend(y)
    flush()
    return out


def corrected(segs: list) -> str:
    return " ".join(s[1] for s in segs if s[0] != "-")


def section_companions(r: dict):
    """[before, after]: the section whose Companion the engine put in place of a last name it
    could not match, None where it did not. None for the pair if the bound chain is unchanged."""
    if not r.get("bound_changed") or not (r.get("clamped_old") or r.get("clamped_new")):
        return None
    return [" ".join(r[f"section_{t}"].split()) if r[f"clamped_{t}"] else None for t in ("old", "new")]


def rows(book: str):
    """-> (canonical position, change kinds, segments, chains or None, scores or None, sections or None)
    per changed unit. Scores are [stored, with the corrected chain]; only R11, R13 and R14 have them,
    and a unit without a score before and after has none.
    Where only the section changes there are no segments: the text is the stored one."""
    f = ROOT / "docs" / "proposals" / book / f"{book}_recut_units.jsonl"
    if not f.exists():
        return
    stored = None
    if book in STORED:
        with STORED[book].open(encoding="utf-8") as fh:
            stored = [json.loads(line)["body"] for line in fh if line.strip()]
    with f.open(encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            if r["canonical_pos"] is None or not r["change"]:
                continue
            if "section_verdict" in r and "body_new" not in r:      # R14: only the chapter is wrong
                continue
            kinds = [KIND.get(k, k) for k in r["change"] if k not in NOT_TEXT]
            chains = [r["chains_old"], r["chains_new"]] if r["chains_changed"] else None
            scores = [r["score_old"], r["score_new"]] if "score_new" in r else None
            if "section_verdict" in r and scores == [None, None]:
                scores = None
            old = r["body_old"] if stored is None else " ".join(fold_words(stored[r["canonical_pos"]], FORM[book]))
            segs = [] if kinds == ["section_only"] else segments(old, r["body_new"])
            yield r["canonical_pos"], kinds, segs, chains, scores, section_companions(r)


def fold_words(text: str, form: str = "NFKD") -> list:
    """The spelling of the proposal files: no vowel signs, one alef, letters only."""
    s = "".join(c for c in unicodedata.normalize(form, text) if not unicodedata.combining(c))
    s = re.sub("[إأآٱ]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    return re.sub("[^\u0621-\u064A\\s]", " ", s).split()


def word_index(words: dict, run: int = RUN) -> dict:
    """{`run` words: (position, first word)} over all stored texts of a book."""
    index = {}
    for pos, w in words.items():
        for i in range(len(w) - run + 1):
            index.setdefault(tuple(w[i:i + run]), (pos, i))
    return index


def pack_words(ws: list, words: dict, index: dict, run: int = RUN) -> list:
    """A passage as places [position, first word, count] and, where no stored text has it, plain text."""
    out, plain, i = [], [], 0
    while i < len(ws):
        hit = index.get(tuple(ws[i:i + run]))
        if hit is None:
            plain.append(ws[i])
            i += 1
            continue
        (pos, start), n = hit, run
        there = words[pos]
        while i + n < len(ws) and start + n < len(there) and there[start + n] == ws[i + n]:
            n += 1
        if plain:
            out.append(" ".join(plain))
            plain = []
        out.append([pos, start, n])
        i += n
    return out + ([" ".join(plain)] if plain else [])


def pack(pos: int, segs: list, words: dict, index: dict) -> list:
    """["=", count], ["-", count] and ["+", place or text, ...]. A unit whose stored text
    does not give its segments back exactly is returned unpacked."""
    out = [["=", len(s[1].split())] if s[0] == "=" else ["-", s[2]] if s[0] == "-"
           else ["+", *pack_words(s[1].split(), words, index)] for s in segs]
    return out if unpack(pos, out, words) == segs else segs


def unpack(pos: int, packed: list, words: dict) -> list:
    out, at = [], 0
    for op, *rest in packed:
        if op == "+":
            out.append(["+", " ".join(x if isinstance(x, str) else " ".join(words[x[0]][x[1]:x[1] + x[2]]) for x in rest)])
            continue
        n = rest[0]
        held = words[pos][at:at + (n if op == "=" else min(n, OPENING))]
        out.append(["=", " ".join(held)] if op == "=" else ["-", " ".join(held), n])
        at += n
    return out


def number_words(rows: dict, words: dict) -> tuple:
    """R17 -> (rows, word list). Each segment becomes ["=" or "+", item, ...] or ["-", length, item, ...];
    an item is a place [position, first word, count] or the number of one word in the list."""
    index, count = word_index(words, RUN_NUMBERED), Counter()

    def items(text):
        out = []
        for x in pack_words(text.split(), words, index, RUN_NUMBERED):
            out += x.split() if isinstance(x, str) else [x]
        count.update(x for x in out if isinstance(x, str))
        return out

    packed = {p: [r[0], [[s[0], *s[2:], *items(s[1])] for s in r[1]], *r[2:]] for p, r in rows.items()}
    table = [w for w, _ in count.most_common()]
    at = {w: i for i, w in enumerate(table)}
    # the sign, and the length of a removed passage, are kept; only the words after them become numbers
    return {p: [r[0], [[at[x] if i and isinstance(x, str) else x for i, x in enumerate(s)] for s in r[1]], *r[2:]]
            for p, r in packed.items()}, table


def pack_book(book: str, rows: dict, bodies) -> dict:
    """recut_<book>.json from {pos: [kinds, segments, names, scores?, sections?]} and (pos, stored text) pairs."""
    words = {p: fold_words(b or "", FORM.get(book, "NFKD")) for p, b in bodies}
    if book in NUMBERED:
        numbered, table = number_words(rows, words)
        return {"w": table, **share(numbered)}
    index = word_index(words)
    return share({p: [r[0], pack(p, r[1], words, index), *r[2:]] for p, r in rows.items()})


def share(book: dict) -> dict:
    """R15: {pos: [kinds, segments, names, scores, sections]} with every kind, name and section as
    a place in one list, "t", because the same few thousand strings come back all the time."""
    count = Counter()

    def walk(x, leaf):
        return [walk(y, leaf) for y in x] if isinstance(x, list) else None if x is None else leaf(x)

    def add(x):
        count[x] += 1

    for r in book.values():
        walk([r[0], *r[2:3], *r[4:]], add)
    table = [k for k, _ in count.most_common()]
    at = {k: i for i, k in enumerate(table)}.__getitem__
    return {"t": table, **{p: [walk(r[0], at), r[1], walk(r[2], at), *r[3:4], *(walk(x, at) for x in r[4:])]
                           for p, r in book.items()}}
