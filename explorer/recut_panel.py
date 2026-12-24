"""R7: corrected («re-cut») texts beside the text the engine cut, for display.

Reads the proposals in docs/proposals/<book>/<book>_recut_units.jsonl (R2-R6;
NOT canonical) and turns each changed unit into a short list of segments:

    ["=", text]             in both texts
    ["+", text]             only in the corrected text (restored)
    ["-", opening, words]   only in the old text (not part of this hadith);
                            just its opening words are kept, plus its length

Units are matched by `canonical_pos`, never by printed number. Stdlib only.
"""
from __future__ import annotations

import json
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BOOKS = ("muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah")
OPENING = 14      # words shown of a removed passage
MIN_SAME = 5      # a shorter match between two changes is chance («عن», «قال»)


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
    """-> (canonical position, change kinds, segments, chains or None) per changed unit."""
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
            yield r["canonical_pos"], kinds, segments(r["body_old"], r["body_new"]), chains
