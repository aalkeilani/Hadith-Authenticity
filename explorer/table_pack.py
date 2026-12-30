"""A25: smaller files for the browser build, with nothing left out.

Three kinds of files said the same strings again and again: the section heading stood in
every hadith of a chapter (texts_<book>.json), every critic's verdict was written out in
full (verdicts.json), and the names of Bukhari's candidate chains stood there up to three
times (cand_bukhari.json). Here each is written once, and numbers point to it.

`unpackSections`, `unpackVerdicts` and `unpackCandidates` in explorer/web/app.js read the
files. Every `pack_` function reads its own result back and stops the export if a value
differs. Stdlib only.
"""
from __future__ import annotations

import json
from collections import Counter

USUAL_SCOPE = "GLOBAL"      # of 27,441 verdicts 27,104 have it and no teacher, so it is left out
CHECK = ("text_names", "missing_canon", "unbound_cand")


def same(packed, back, rows):
    """The packed file, if it gives the rows back exactly."""
    if back != rows:
        raise ValueError("a packed file does not give its values back")
    return packed


def pack_sections(rows: list) -> list:
    """[[section, body, note?], ...] with 0 for a section that is the same as in the row before."""
    out, before = [], None
    for section, *rest in rows:
        out.append([0 if section == before else section, *rest])
        before = section
    return same(out, unpack_sections(out), rows)


def unpack_sections(packed: list) -> list:
    out, section = [], ""
    for s, *rest in packed:
        section = section if s == 0 else s
        out.append([section, *rest])
    return out


class Table:
    """A list of values, the most frequent first, so that the common ones have short numbers."""

    def __init__(self, values):
        self.list = [json.loads(k) for k, _ in Counter(map(self.key, values)).most_common()]
        self.place = {self.key(v): i for i, v in enumerate(self.list)}

    @staticmethod
    def key(value) -> str:
        return json.dumps(value, ensure_ascii=False)

    def __call__(self, value) -> int:
        return self.place[self.key(value)]


def pack_verdicts(rows: list) -> dict:
    """[[[critic, phrases, readings, scope, teacher], ...] of each narrator, ...]
    -> {"t": strings and lists, "v": [[critic, phrases, readings, scope?, teacher?] as places in t, ...],
        "r": [[places in v] of each narrator, ...]}"""
    def parts(v):
        return v[:3] if v[3:] == [USUAL_SCOPE, None] else v

    every = Table(v for r in rows for v in r)
    table = Table(x for v in every.list for x in parts(v))
    packed = {"t": table.list, "v": [[table(x) for x in parts(v)] for v in every.list], "r": [[every(v) for v in r] for r in rows]}
    return same(packed, unpack_verdicts(packed), rows)


def unpack_verdicts(packed: dict) -> list:
    full = [[packed["t"][i] for i in v] for v in packed["v"]]
    full = [v if len(v) == 5 else [*v, USUAL_SCOPE, None] for v in full]
    return [[full[i] for i in r] for r in packed["r"]]


def pack_candidates(rows: dict) -> dict:
    """{number: [chains, names of each chain, score, low point, {the three fields of CHECK}]}
    -> {"t": names, "c": {number: [chains, names, score, low point, count, missing, unbound]}}, names as places in t."""
    table = Table(x for _, names, _, _, check in rows.values() for x in [*sum(names, []), *check[CHECK[1]], *check[CHECK[2]]])

    def places(xs):
        return [table(x) for x in xs]

    packed = {"t": table.list, "c": {k: [chains, [places(n) for n in names], score, low, check[CHECK[0]], places(check[CHECK[1]]), places(check[CHECK[2]])]
                                     for k, (chains, names, score, low, check) in rows.items()}}
    return same(packed, unpack_candidates(packed), rows)


def unpack_candidates(packed: dict) -> dict:
    def of(xs):
        return [packed["t"][i] for i in xs]

    return {k: [chains, [of(n) for n in names], score, low, dict(zip(CHECK, (count, of(missing), of(unbound))))]
            for k, (chains, names, score, low, count, missing, unbound) in packed["c"].items()}
