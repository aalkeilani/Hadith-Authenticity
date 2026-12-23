"""R1: what the repeated page numbers in the Muslim export are, and which
re-cut rule is safe (report only, read-only).

    git show HEAD:data/artifacts/muslim.txt > /tmp/muslim.txt
    MUSLIM_TEXT=/tmp/muslim.txt python3 tools/recut/muslim_records.py

A page marker in this export opens one RECORD (usually one hadith), not one
page. This script classifies the records, shows what the engine's unit cut and
the present page re-cut (tools/bukhari/pages.py) do to them, and tests a
record order. Writes docs/proposals/muslim/muslim_records_stats.json.
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "bukhari"), str(ROOT / "tools" / "audits")]
import pages  # noqa: E402
from matn_bleed import AR, cut, devoc, keyed, squash  # noqa: E402

OUT = ROOT / "docs" / "proposals" / "muslim" / "muslim_records_stats.json"
# marker forms, on devocalised text with ASCII digits, at the start of a line
MARKS = [
    ("numbered", re.compile(r"(?m)^\s*(\d+)\s*[-_]?\s*\(?\s*(\d+)\)?\s*(?=و?(?:حدث|اخبر|انبا|سمع|قال))")),
    ("numbered", re.compile(r"(?m)^\s*(\d+)\s*-\s*\((\d+)\)")),
    # «N - م - (S)»: a repeat of hadith N.  «k م - (S)»: the k-th unnumbered
    # variant under serial S; k is a counter, not a hadith number.
    ("repeat_n", re.compile(r"(?m)^\s*(\d+)\s*-\s*م\s*\d*\s*-?\s*\(?(\d+)")),
    ("variant_k", re.compile(r"(?m)^\s*(\d+)\s*م\s*\d*\s*-?\s*\(?(\d+)")),
    ("serial_only", re.compile(r"(?m)^\s*()\((\d+)\)\s*-(?!\s*\(?\s*(?:باب|كتاب|ابواب))")),
]
ISNAD = re.compile(r"^\W*و?(?:حدثن|اخبرن|انبان|سمعت)")


def records(txt):
    """-> list of dicts, one per page marker, in emitted order."""
    out = []
    for juz, page, text in pages.split_pages(txt):
        if page is None:
            continue
        d = devoc(text).translate(AR)
        hits = [(m.start(), -m.end(), k, m) for k, rx in MARKS for m in [rx.search(d)] if m]
        r = {"i": len(out), "juz": juz, "page": page, "raw": text, "text": d, "kind": "unmarked", "n": None, "s": None, "k": None}
        if hits:
            _, _, k, m = min(hits, key=lambda h: h[:2])
            r.update(kind=k, n=int(m.group(1)) if m.group(1) and k != "variant_k" else None, s=int(m.group(2)),
                     k=int(m.group(1)) if k == "variant_k" else None,
                     heading=bool(d[:m.start()].strip()), own_isnad=bool(ISNAD.search(d[m.end():])))
        out.append(r)
    return out


def ordered(recs):
    """Record order: page, then hadith number within the kitab; «N - م» after N;
    a record without a hadith number («(S) -», «k م - (S)», headings, the
    introduction) stays after the record emitted just before it on that page
    when they share a serial, else after the page's last record of its serial."""
    by_page = defaultdict(list)
    for r in recs:
        by_page[(r["juz"], r["page"])].append(r)
    out = []
    for pg in sorted(by_page):
        rs = by_page[pg]
        start = min((r["s"] for r in rs if r["n"] == 1 and r["kind"] == "numbered"), default=None)
        key = {r["i"]: (start is not None and r["s"] >= start, r["n"], r["kind"] == "repeat_n", 0, r["i"])
               for r in rs if r["n"] is not None}
        prev = None
        for r in rs:
            if r["i"] not in key:
                same = [q for q in rs if q["i"] in key and q["s"] == r["s"] and r["s"] is not None]
                if r["k"] is not None:                  # follow the variants already placed
                    same = [q for q in same if q["n"] is None] or same
                if prev is not None and (prev in same or r["s"] is None):
                    a = key[prev["i"]]
                elif same:
                    a = max(key[q["i"]] for q in same)
                else:
                    a = (False, 0, False, 0, 0)         # nothing to anchor to: top of page
                key[r["i"]] = a[:3] + (1, r["i"])
            prev = r
        out += sorted(rs, key=lambda r: key[r["i"]])
    return out


def order_quality(recs):
    ns = [r["n"] for r in recs if r["n"] is not None]
    ss = [r["s"] for r in recs if r["s"] is not None]
    return {"number_steps_backward": sum(b < a for a, b in zip(ns, ns[1:])),
            "number_steps_same_or_next": sum(b - a in (0, 1) for a, b in zip(ns, ns[1:])),
            "serial_steps_backward": sum(b < a for a, b in zip(ss, ss[1:])),
            "pairs": len(ns) - 1}


def tag(recs, order):
    """Text with an ASCII tag per record, so a unit shows which records it holds."""
    return "".join(f"\n--- [صفحة {r['page']}] ---\n" + r["raw"].rstrip() + f" @@{r['i']}@@ " for r in order)


def held(body):
    return [int(x) for x in re.findall(r"@@(\d+)@@", body)]


def main():
    txt = Path(os.environ.get("MUSLIM_TEXT", "/tmp/muslim.txt")).read_text(encoding="utf-8")
    recs = records(txt)
    kinds = Counter(r["kind"] for r in recs)
    per_page = Counter(Counter((r["juz"], r["page"]) for r in recs).values())
    st = {"records": len(recs), "distinct_pages": len({(r["juz"], r["page"]) for r in recs}),
          "records_per_page": dict(sorted(per_page.items())), "kinds": dict(kinds),
          "serial_only_with_own_isnad": sum(r["kind"] == "serial_only" and r["own_isnad"] for r in recs),
          "records_with_inline_page_turn": sum("⦗" in r["raw"] for r in recs),
          "unmarked_after_page_35": [[r["i"], r["juz"], r["page"], squash(r["text"])[:70]] for r in recs
                                     if r["kind"] == "unmarked" and r["page"] > 35]}
    # 1. what each engine unit holds, in emitted order
    units = cut(tag(recs, recs), "numbered")
    assert len(units) == len(cut(txt, "numbered"))
    comp = [held(b) for _, b in units]
    extra = Counter()
    for h in comp:
        extra.update(recs[i]["kind"] + ("_own_isnad" if recs[i].get("own_isnad") else "") for i in h[1:])
    st["engine_units"] = {"units": len(units), "one_record": sum(len(h) == 1 for h in comp),
                          "several_records": sum(len(h) > 1 for h in comp),
                          "no_record_end_two_markers_in_one_record": sum(not h for h in comp),
                          "extra_records_swallowed": dict(extra),
                          "units_whose_extra_record_is_from_another_page_out_of_sequence": sum(
                              any(recs[b]["page"] - recs[a]["page"] not in (0, 1) for a, b in zip(h, h[1:])) for h in comp)}
    # 2. what the present re-cut drops
    new_txt, _ = pages.recut(tag_raw(txt, recs))
    kept = set(held(new_txt))
    gone = [r for r in recs if r["i"] not in kept]
    st["present_recut_drops"] = {"records": len(gone), "kinds": dict(Counter(
        r["kind"] + ("_own_isnad" if r.get("own_isnad") else "") for r in gone)),
        "characters": sum(len(squash(r["text"])) for r in gone),
        "on_pages_above_35": sum(r["page"] > 35 for r in gone)}
    # 3. units changed: present re-cut, page sort without drops, proposed order
    base = keyed(cut(txt, "numbered"))
    page_sort = sorted(recs, key=lambda r: (r["juz"], r["page"], r["i"]))
    prop = ordered(recs)
    assert sorted(r["i"] for r in prop) == list(range(len(recs)))
    plain = lambda rs: "".join("\n" + r["raw"] + "\n" for r in rs)
    st["units_changed_vs_emitted"] = {}
    for name, t in (("present_recut", pages.recut(txt)[0]), ("page_sort_no_drop", plain(page_sort)),
                    ("proposed_order", plain(prop))):
        k = keyed(cut(t, "numbered"))
        st["units_changed_vs_emitted"][name] = {"units": sum(1 for _ in k), "changed": sum(
            squash(base[x]) != squash(k[x]) for x in k if x in base), "compared": sum(x in base for x in k)}
    # the same comparison, keyed by the record a unit starts in (numbers repeat
    # per kitab, so the k-th-occurrence key shifts when units move)
    st["units_changed_keyed_by_record"] = {}
    b0 = by_record(recs, recs)
    b1 = {h[0]: h for _, b in cut(new_txt, "numbered") for h in [held(b)] if h}
    st["units_changed_keyed_by_record"]["present_recut"] = {
        "compared": len(b0), "changed": sum(b0[k] != b1.get(k) for k in b0)}
    for name, o in (("page_sort_no_drop", page_sort), ("proposed_order", prop)):
        b1 = by_record(recs, o)
        st["units_changed_keyed_by_record"][name] = {"compared": len(b0), "changed": sum(b0[k] != b1.get(k) for k in b0)}
    st["order"] = {"emitted": order_quality(recs), "page_sort_no_drop": order_quality(page_sort),
                   "proposed_order": order_quality(prop)}
    # 4. cutting at records instead: one unit per hadith record
    hadith = [r for r in recs if r["kind"] != "unmarked"]
    st["cut_at_records"] = {
        "hadith_records": len(hadith),
        "starting_with_own_isnad": sum(r["own_isnad"] for r in hadith),
        "continuing_the_previous_record": sum(not r["own_isnad"] for r in hadith)}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(st, ensure_ascii=False, indent=1))
    return recs, comp, gone, prop


def tag_raw(txt, recs):
    it = iter(recs)
    out, pos, cur = [], 0, None
    for m in pages.PAGE_RE.finditer(txt):
        out.append(txt[pos:m.start()].rstrip() + (f" @@{cur['i']}@@ " if cur else "") + "\n\n")
        cur = next(it) if m.group(3) else None
        out.append(m.group(0))
        pos = m.end()
    out.append(txt[pos:] + (f" @@{cur['i']}@@ " if cur else ""))
    return "".join(out)


def by_record(recs, order):
    """unit -> the records it holds, keyed by the first of them."""
    return {h[0]: h for _, b in cut(tag(recs, order), "numbered") for h in [held(b)] if h}


if __name__ == "__main__":
    main()
