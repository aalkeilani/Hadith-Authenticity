"""R6: Muslim re-cut by record (proposal, read-only over data/).

    git show HEAD:data/artifacts/muslim.txt > TEXT_DIR/muslim.txt
    TEXT_DIR=/tmp/texts python3 tools/recut/muslim_recut.py

(On Windows run the `git show` line in cmd, not PowerShell 5.1, which
re-encodes the output.)

Uses the R1 rule (docs/proposals/muslim/README.md): one page marker opens one
record, records are ordered by page and hadith number, and a unit's text is its
own record. The text is divided into segments:

  hadith         a record, or a repeat route («م (150) وحدثنا …») inside one
  continuation   no hadith number and no isnad: joined to the hadith it continues
  heading        chapter and book titles
  introduction   Muslim's own introduction (pages 3-35)
  preface        the publisher's preface (pages 1-2)

Every letter of the export lands in exactly one segment; the run stops if not.
Cases no rule settles were read by eye and are listed in HAND. HAND goes by
record index, so the run also stops if the export is not the one that was read.

Writes to docs/proposals/muslim/:
  muslim_recut_units.jsonl    the engine's units, cleaned
  muslim_new_records.jsonl    hadith records the engine never cut as units
  muslim_other_text.jsonl     headings, introduction, preface
  muslim_position_map.tsv     every hadith in book order, with its old positions
  muslim_recut_stats.json
"""
import hashlib
import json
import os
import re
from collections import Counter
from pathlib import Path

import muslim_records as mr
from matn_bleed import AR, cut, squash

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "proposals" / "muslim"
SHA256 = "634fa9e5d53b817b29ddd8ffa847b0159c8f2af7e5bc881ad4fb84d312576dd3"
VERB = r"(?:حدث|حجدث|اخبرن|انبان|سمعت)"
OWN = re.compile(rf"^\W*(?:م\b[\s\d-]*)?(?:ح\s+)?(?:و\s*)?{VERB}")
# Muslim himself, or the book's transmitters (Abu Ishaq, Abu Ahmad), start a new report
OWN_VOICE = re.compile(r"^\W*(?:(?:قال ابراهيم: )?قال (?:مسلم|ابو اسحاق|ابو احمد|الشيخ ابو احمد)|ورواه الليث)\b")
# a second hadith inside a record: «م (150) وحدثنا», «م 2 - (1873) حدثنا», «(2920 - م) حدثني», «14 - (692) وحدثنيه»
INNER = re.compile(rf"(?:(?m:^)[ \t]*م\s*\d*\s*-?\s*\((?P<a>\d+)\)|\((?P<b>\d+) - م\)|(?m:^)[ \t]*\((?P<c>\d+)(?= و?{VERB})"
                   rf"|(?P<n>\d+)\s*-\s*\((?P<d>\d+)\))\s*(?=و?{VERB}|قال ابو اسحاق)")
REPEAT_K = re.compile(r"^\W*-?\s*\((\d+)\)")
REFERS_BACK = re.compile(r"بهذا الاسناد|هذا الاسناد|\b(?:بمثله|مثله|نحوه|بنحوه|بمثل|بنحو|بمعنى|باسناد)\b")
# read by eye; keys and values are record indexes in the export
HAND = {
    # markers with a misprint or an unusual form -> (hadith number, serial)
    "marks": {248: (None, 104), 692: (None, 151), 703: (None, 155), 3864: (106, 730), 6599: (510, 1396),
              6668: (61, 1486), 6798: (25, 1697), 6842: (94, 1869), 6952: (56, 2195), 7433: (69, 2914),
              7446: (107, 2934)},
    # record -> the record it follows, where the export's own order does not show it
    "after": {692: 333, 723: 721, 2010: 4946, 2011: 4954, 3543: 6681, 3568: 6690, 4691: 4694, 4692: 4696, 4693: 4695,
              4946: 2009, 4954: 4952, 6799: 4047, 6874: 4598, 6881: 4694, 6990: 5261, 7033: 5369, 7035: 5370,
              7345: 6082, 7362: 6117, 7441: 6418, 7470: 6498},
    # records that continue the one before although no rule sees it: 6990 has no
    # marker; 4691 opens «وحدثني», but the speaker is Yahya b. Abi Kathir
    "continues": {4691, 6990},
    # hadiths with their own number whose isnad starts in the record before
    "needs_previous": {730, 1296, 5222, 5333, 5346, 6048, 6661, 7055},
}
NO_HAND = {"marks": {}, "after": {}, "continues": set(), "needs_previous": set()}


def refine(recs, hand):
    """Correct the serial of «N - م-2 - (S)» and add the hand-read markers."""
    out = []
    for r in recs:
        r = {**r, "start": body_start(r)}
        if r["kind"] == "repeat_n":
            m = REPEAT_K.match(r["text"][r["start"]:])
            if m:
                r = {**r, "s": int(m.group(1)), "start": r["start"] + m.end()}
        if r["i"] in hand["marks"]:
            n, s = hand["marks"][r["i"]]
            start = r["start"] or re.match(r"[\s\d/()-]*", r["text"]).end()
            r = {**r, "n": n, "s": s, "start": start, "kind": "numbered" if n else "serial_only"}
        # the rest of a marker like «(2914/ 2913)», or its closing bracket
        r["start"] += re.match(r"(?:\s*/\s*\d+)?\s*\)|", r["text"][r["start"]:]).end()
        out.append(r)
    return out


def body_start(r):
    """End of the record's own marker (what stands before the marker is a heading)."""
    if r["kind"] == "unmarked":
        return 0
    hits = [m for _, rx in mr.MARKS for m in [rx.search(r["text"])] if m]
    return min(hits, key=lambda m: (m.start(), -m.end())).end()


def role(r, hand):
    if r["i"] in hand["continues"]:
        return "continuation"
    if r["kind"] == "unmarked":
        return "preface" if r["page"] < 3 else "introduction" if r["page"] <= 35 else "heading"
    text = r["text"][r["start"]:]
    if r["kind"] == "numbered" or r["i"] in hand["marks"] or OWN.match(text) or OWN_VOICE.match(text):
        return "hadith"
    return "continuation"


def segments(r, hand):
    """-> the record's segments, in the order they stand in it."""
    what, text, start = role(r, hand), r["text"], r["start"]
    seg = lambda k, kind, a, b, n, s: {"id": f"{r['i']:04d}{k}", "rec": r["i"], "page": f"{r['juz']}/{r['page']}",  # noqa: E731
                                       "role": kind, "marker": r["kind"], "n": n, "s": s, "text": text[a:b]}
    out = []
    head = re.search(r"\d+[\s\d/-]*(?:م[\s\d-]*)?\(?\d*\)?[\s\d/-]*$", text[:start])
    if start and squash(text[:start]) not in ("", "م"):
        out.append(seg("h", "heading", 0, head.start() if head else start, None, None))
    if what != "hadith":
        return out + [seg("", what, start, len(text), r["n"], r["s"])]
    cuts = [(start, start, r["n"], r["s"])]
    for m in INNER.finditer(text, start):
        if m.start() > start:
            serial = next(int(m.group(g)) for g in "abcd" if m.group(g))
            cuts.append((m.start(), m.end(), int(m.group("n")) if m.group("n") else None, serial))
    for k, (_, a, n, s) in enumerate(cuts):
        b = cuts[k + 1][0] if k + 1 < len(cuts) else len(text)
        out.append(seg("" if k == 0 else "bcdefgh"[k - 1], "hadith", a, b, n, s))
        if k:
            out[-1]["marker"] = "numbered" if n else "inside_a_record"
    return out


def with_leads(r, ss):
    """Give each segment the marker that stands before it, and check that the
    record holds nothing else."""
    out, rest = [], r["text"]
    for s in ss:
        a = rest.index(s["text"])
        out.append({**s, "lead": rest[:a]})
        if squash(rest[:a]) not in ("", "م"):
            raise ValueError(f"record {r['i']}: text outside every segment")
        rest = rest[a + len(s["text"]):]
    if squash(rest):
        raise ValueError(f"record {r['i']}: text after the last segment")
    return out


def place(recs, hand):
    """mr.ordered(), with four corrections. A record without a hadith number
    follows the record emitted before it when it continues that record, or shares
    its serial (also across a page turn, where mr.ordered() moves it down the
    page). If no numbered record carries its serial it follows the nearest lower
    serial. HAND decides the rest."""
    order = mr.ordered(recs)
    after = dict(hand["after"])
    numbered = {}
    for r in recs:
        if r["n"] is not None:
            numbered.setdefault(r["page"], []).append(r)
    for r in recs[1:]:
        if r["i"] in after:
            continue
        prev = recs[r["i"] - 1]
        near = r["page"] - prev["page"] in (0, 1)
        if role(r, hand) == "continuation":
            if not near:
                raise ValueError(f"record {r['i']} continues a record that is not the one emitted before it")
            after[r["i"]] = prev["i"]
        elif r["n"] is None and r["s"] is not None:
            if near and prev["s"] == r["s"]:
                after[r["i"]] = prev["i"]
                continue
            carried = any(q["s"] == r["s"] for p in range(r["page"] - 3, r["page"] + 1) for q in numbered.get(p, ()))
            lower = [q for q in numbered.get(r["page"], ()) if 0 < r["s"] - q["s"] <= 10]
            if carried:
                continue
            if prev["page"] == r["page"] and prev["s"] is not None and 0 <= r["s"] - prev["s"] <= 10:
                after[r["i"]] = prev["i"]
            elif lower:
                after[r["i"]] = max(lower, key=lambda q: (q["s"], q["n"]))["i"]
    ids = [r["i"] for r in order if r["i"] not in after]
    children = {}
    for child, parent in after.items():
        children.setdefault(parent, []).append(child)
    out = []

    def add(i):
        out.append(i)
        # what continues the record comes before its sister routes
        for c in sorted(children.get(i, ()), key=lambda c: (
                role(recs[c], hand) != "continuation", recs[c]["s"] or 0, c not in hand["after"], c)):
            add(c)
    for i in ids:
        add(i)
    if sorted(out) != list(range(len(recs))):
        raise ValueError("records lost or repeated while ordering")
    return [recs[i] for i in out], after


def engine_units(txt, recs, segs):
    """The engine's units on the emitted text, each with the segments it holds."""
    tagged = cut(mr.tag(recs, recs), "numbered")
    plain = cut(txt, "numbered")
    if [(n, squash(b)) for n, b in plain] != [(n, squash(b)) for n, b in tagged]:
        raise ValueError("record tags changed the unit cut")
    flat = [s for r in recs for s in segs[r["i"]]]
    at = {s["id"]: k for k, s in enumerate(flat)}
    starts, rec, seen = [], mr.held(tagged[0][1])[0], Counter()
    for num, body in tagged:
        mine = [s for s in segs[rec] if s["role"] == "hadith" and s["n"] == int(num.translate(AR))]
        starts.append(at[mine[min(seen[rec], len(mine) - 1)]["id"]])
        if not squash(body).startswith(squash(flat[starts[-1]]["text"])[:60]):
            raise ValueError(f"unit {num} does not open like segment {flat[starts[-1]]['id']}")
        held = mr.held(body)
        rec = held[-1] + 1 if held else rec
    out = []
    for k, (num, body) in enumerate(plain):
        holds = flat[starts[k]:starts[k + 1] if k + 1 < len(starts) else len(flat)]
        if squash(body) != squash(holds[0]["text"] + "".join(f" {s['lead']} {s['text']}" for s in holds[1:])):
            raise ValueError(f"unit {num} (position {k}) is not the sum of its segments")
        out.append({"num": int(num.translate(AR)), "body": body, "holds": holds})
    return out


def as_engine(text):
    """What the engine's load_units strips before it reads a chain."""
    return re.sub(r"\(\d+\)", " ", re.sub(r"\(¬\d+\)", " ", text))


def ascii_digits(chains):
    """Page numbers inside a chain are Arabic digits in one text and ASCII in the other."""
    return [[name.translate(AR) for name in c] for c in chains]


def stored_positions(units, chains):
    """The canonical list is the engine's units minus those without a chain."""
    with open(ROOT / "data" / "units" / "matn_units.jsonl", encoding="utf-8") as fh:
        stored = [r for r in map(json.loads, fh) if r["book"] == "muslim"]
    kept = [k for k, c in enumerate(chains) if c]
    if [units[k]["num"] for k in kept] != [int(r["num"].translate(AR)) for r in stored]:
        raise ValueError("canonical Muslim list does not line up with the engine's units")
    return {k: r["idx"] for k, r in zip(kept, stored)}


def change(holds, own):
    lost = [s for s in holds if s["id"] not in {o["id"] for o in own}]
    gained = [o for o in own if o["id"] not in {s["id"] for s in holds}]
    names = {"hadith": "other_hadiths_removed", "continuation": "foreign_continuation_removed", "heading": "headings_removed",
             "introduction": "introduction_removed", "preface": "introduction_removed"}
    return sorted({names[s["role"]] for s in lost} | ({"continuation_restored"} if gained else set())), lost


def build(txt, hand, chains_of, positions_for):
    recs = refine(mr.records(txt), hand)
    segs = [with_leads(r, segments(r, hand)) for r in recs]
    units = engine_units(txt, recs, segs)
    order, after = place(recs, hand)
    book = [s for r in order for s in segs[r["i"]]]
    own, host = {}, None
    for s in book:                      # a continuation joins the hadith it follows
        if s["role"] == "hadith":
            own[s["id"]], host = [s], s["id"]
        elif s["role"] == "continuation":
            own[host].append(s)
    chains = [ascii_digits(chains_of(u["body"])) for u in units]
    positions = positions_for(units, chains)
    by_start = {u["holds"][0]["id"]: k for k, u in enumerate(units)}
    rows, new, places = [], [], []
    for s in (x for x in book if x["role"] == "hadith"):
        text = "\n".join(x["text"] for x in own[s["id"]])
        base = {"status": "CANDIDATE - not canonical", "id": s["id"], "page": s["page"], "num": s["n"], "serial": s["s"]}
        got = ascii_digits(chains_of(as_engine(text)))
        k = by_start.get(s["id"])
        if k is None:
            previous = s["rec"] in hand["needs_previous"]
            new.append({**base, "marker": s["marker"], "follows": places[-1]["id"] if places else None,
                        "isnad": "starts_in_previous" if previous else "own", "refers_back": bool(REFERS_BACK.search(text)),
                        "joined": [x["id"] for x in own[s["id"]][1:]], "chains": got, "body": squash(text)})
        else:
            u = units[k]
            kinds, lost = change(u["holds"], own[s["id"]])
            row = {**base, "engine_pos": k, "canonical_pos": positions.get(k), "change": kinds,
                   "joined": [x["id"] for x in own[s["id"]][1:]], "chains_changed": bool(kinds) and got != chains[k],
                   "body_new": squash(text)}
            if kinds:
                row.update(removed=[x["id"] for x in lost], chains_old=chains[k], chains_new=got, body_old=squash(u["body"]))
            rows.append(row)
        places.append({"id": s["id"], "engine_pos": k, "canonical_pos": positions.get(k), "page": s["page"], "num": s["n"],
                       "serial": s["s"], "marker": s["marker"], "changed": k is not None and bool(rows[-1]["change"])})
    other = [{"id": s["id"], "page": s["page"], "role": s["role"], "text": squash(s["text"])}
             for s in book if s["role"] not in ("hadith", "continuation")]
    rows.sort(key=lambda r: r["engine_pos"])
    return {"recs": recs, "order": order, "after": after, "segs": segs, "own": own, "units": units,
            "rows": rows, "new": new, "other": other, "places": places}


def steps(places):
    n = [p["num"] for p in places if p["num"] is not None]
    s = [p["serial"] for p in places if p["serial"] is not None]
    return {"number_back": sum(b < a for a, b in zip(n, n[1:])), "serial_back": sum(b < a for a, b in zip(s, s[1:])),
            "number_same_or_next": sum(b - a in (0, 1) for a, b in zip(n, n[1:])), "number_pairs": len(n) - 1}


def summary(b):
    rows, new = b["rows"], b["new"]
    changed = [r for r in rows if r["change"]]
    roles = Counter(s["role"] for ss in b["segs"] for s in ss)
    emitted = [{"num": s["n"], "serial": s["s"]} for ss in b["segs"] for s in ss if s["role"] == "hadith"]
    return {
        "status": "CANDIDATE - not canonical", "records": len(b["recs"]), "segments": dict(roles),
        "engine_units": len(rows), "engine_units_in_canonical_list": sum(r["canonical_pos"] is not None for r in rows),
        "changed_units": len(changed), "changed_units_in_canonical_list": sum(r["canonical_pos"] is not None for r in changed),
        "by_change": dict(Counter(k for r in changed for k in r["change"])),
        "changed_only_by_headings": sum(r["change"] == ["headings_removed"] for r in changed),
        "chains_changed": sum(r["chains_changed"] for r in rows),
        "units_that_gain_a_first_chain": sum(r["chains_changed"] and not r["chains_old"] for r in rows),
        "units_that_lose_every_chain": sum(r["chains_changed"] and not r["chains_new"] for r in rows),
        "chars_old": sum(len(r.get("body_old", r["body_new"])) for r in rows), "chars_new": sum(len(r["body_new"]) for r in rows),
        "continuations_joined": sum(len(o) - 1 for o in b["own"].values()),
        "new_records": len(new), "new_by_marker": dict(Counter(r["marker"] for r in new)),
        "new_isnad": dict(Counter(r["isnad"] for r in new)), "new_refers_back": sum(r["refers_back"] for r in new),
        "new_with_an_extracted_chain": sum(bool(r["chains"]) for r in new),
        "placed_by_rule_added_in_R6": len(set(b["after"]) - set(HAND["after"])), "placed_by_hand": len(HAND["after"]),
        "order": {"emitted": steps(emitted), "recut": steps(b["places"])}}


def write(b, stats):
    OUT.mkdir(parents=True, exist_ok=True)
    for name, rows in (("muslim_recut_units", b["rows"]), ("muslim_new_records", b["new"]), ("muslim_other_text", b["other"])):
        with open(OUT / f"{name}.jsonl", "w", encoding="utf-8", newline="\n") as fh:
            fh.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    cols = ["book_pos", "id", "engine_pos", "canonical_pos", "page", "num", "serial", "marker", "changed"]
    with open(OUT / "muslim_position_map.tsv", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\t".join(cols) + "\n")
        for k, p in enumerate(b["places"]):
            vals = {**p, "book_pos": k, "changed": int(p["changed"])}
            fh.write("\t".join("" if vals[c] is None else str(vals[c]) for c in cols) + "\n")
    with open(OUT / "muslim_recut_stats.json", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(stats, ensure_ascii=False, indent=1) + "\n")


def main():
    import no_chain_units
    src = Path(os.environ.get("TEXT_DIR", "/tmp/texts")) / "muslim.txt"
    if not src.exists():
        raise SystemExit(f"{src} not found; see the docstring")
    if hashlib.sha256(src.read_bytes()).hexdigest() != SHA256:
        raise SystemExit(f"{src} is not the export the hand-read cases refer to")
    extract = no_chain_units.engine_functions()["extract_all_chains"]
    b = build(src.read_text(encoding="utf-8"), HAND, extract, stored_positions)
    stats = summary(b)
    write(b, stats)
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
