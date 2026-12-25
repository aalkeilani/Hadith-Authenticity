"""R7: corrected («re-cut») texts beside the text the engine cut, for display.

Reads the proposals in docs/proposals/<book>/<book>_recut_units.jsonl (R2-R6,
R11; NOT canonical) and turns each changed unit into a short list of segments:

    ["=", text]             in both texts
    ["+", text]             only in the corrected text (restored)
    ["-", opening, words]   only in the old text (not part of this hadith);
                            just its opening words are kept, plus its length

Units are matched by `canonical_pos`, never by printed number. Stdlib only.

R12: Ibn Hibban's segments take 4.7 MB, more than the hosted copy has left. Its
missing passages are nearly all in the book already, attached to another unit, so
`pack` replaces words by their place in the stored texts, which the browser loads
anyway. `unpack` is the reverse; explorer/web/app.js has the same in JS.
"""
from __future__ import annotations

import json
import re
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOKS = ("muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "ibn_hibban")
PACKED = ("ibn_hibban",)
OPENING = 14      # words shown of a removed passage
MIN_SAME = 5      # a shorter match between two changes is chance («عن», «قال»)
RUN = 8           # shortest passage worth pointing to instead of writing out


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


def rows(book: str):
    """-> (canonical position, change kinds, segments, chains or None, scores or None)
    per changed unit. Scores are [stored, with the corrected chain]; only R11 has them."""
    f = ROOT / "docs" / "proposals" / book / f"{book}_recut_units.jsonl"
    if not f.exists():
        return
    with f.open(encoding="utf-8") as fh:
        for line in fh:
            r = json.loads(line)
            if r["canonical_pos"] is None or not r["change"]:
                continue
            kinds = [k for k in r["change"] if k != "introduction_label_removed"]
            chains = [r["chains_old"], r["chains_new"]] if r["chains_changed"] else None
            scores = [r["score_old"], r["score_new"]] if "score_new" in r else None
            yield r["canonical_pos"], kinds, segments(r["body_old"], r["body_new"]), chains, scores


def fold_words(text: str) -> list:
    """The spelling of the proposal files: no vowel signs, one alef, letters only."""
    s = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    s = re.sub("[إأآٱ]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    return re.sub("[^\u0621-\u064A\\s]", " ", s).split()


def word_index(words: dict) -> dict:
    """{RUN words: (position, first word)} over all stored texts of a book."""
    index = {}
    for pos, w in words.items():
        for i in range(len(w) - RUN + 1):
            index.setdefault(tuple(w[i:i + RUN]), (pos, i))
    return index


def pack_words(ws: list, words: dict, index: dict) -> list:
    """A passage as places [position, first word, count] and, where no stored text has it, plain text."""
    out, plain, i = [], [], 0
    while i < len(ws):
        hit = index.get(tuple(ws[i:i + RUN]))
        if hit is None:
            plain.append(ws[i])
            i += 1
            continue
        (pos, start), n = hit, RUN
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
