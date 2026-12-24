"""R8: the right text for each Six Books unit in the Explorer (proposal, read-only over data/).

    git show HEAD:data/artifacts/<book>.txt > TEXT_DIR/<book>.txt     (all six)
    TEXT_DIR=/tmp/texts python3 tools/recut/unit_texts.py

(On Windows run the `git show` line in cmd, not PowerShell 5.1, which
re-encodes the output.)

engine/matn_extract.py wrote data/units/matn_units.jsonl. It looks a unit's body
up by printed number and keeps the first body with that number, so every later
unit with the same number shows the first one's text. This tool

  1. repeats that lookup with the engine's own functions and stops unless it
     gives every stored text back exactly;
  2. takes each unit's body by position instead (the engine's cut minus the
     units without a chain, as in tools/audits/no_chain_units.py);
  3. in Muslim, ends the body where the unit's own record ends (R6), because the
     engine's cut runs on into other hadiths;
  4. applies the engine's matn step, unchanged, to that body (if nothing is left,
     the opening of the body is shown instead).

Writes docs/proposals/unit_texts/: unit_texts.jsonl (only the units whose text
differs from the stored one) and unit_texts_stats.json.
"""
import ast
import json
import os
import re
import sys
import types
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "audits"), str(ROOT / "tools" / "recut")]
from no_chain_units import KINDS, engine_functions  # noqa: E402

OUT = ROOT / "docs" / "proposals" / "unit_texts"
FOLD = str.maketrans("ؤئ", "وي")


def borrow(script, names, ns):
    """Run only the named functions and constants of an engine script."""
    src = (ROOT / "engine" / script).read_text(encoding="utf-8")
    for n in ast.parse(src).body:
        if getattr(n, "name", None) in names or (isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in names):
            exec(ast.get_source_segment(src, n), ns)
    return ns


def matn_step():
    """matn_extract.py: matn_of, then its cut at commentary and its quote window."""
    fus = borrow("six_books_fusion.py", {"devoc", "norm", "VERBS", "CHAIN_RE"}, {"re": re, "unicodedata": unicodedata})
    ns = borrow("cluster_matn.py", {"matn_of"}, {"re": re, "fus": types.SimpleNamespace(**fus)})

    def step(body):          # the main loop of matn_extract.py, same expressions
        matn = ns["matn_of"](body) if body else ""
        matn = re.split(r'قال ابو عيسي|قال ابو داود|قال ابو عبد الرحمن|قال محمد بن اسماعيل|قال الشيخ|##########|\* \* \*', matn)[0]
        qm = re.search(r'["“«](.{20,900}?)["”»]', matn, re.S)
        return qm.group(1) if qm else matn[:600]
    return step


def letters(s):
    return re.sub(r"[^\u0621-\u063A\u0641-\u064A]", "", re.sub("[إأآٱ]", "ا", s).replace("ى", "ي").replace("ة", "ه").translate(FOLD))


def end_at(body, own):
    """The part of `body` that spells `own`; the run stops if it does not open with it."""
    want, n = letters(own), 0
    if not letters(body).startswith(want):
        raise ValueError("unit does not open with its own record")
    for k, ch in enumerate(body):
        if n == len(want):
            # keep closing punctuation, so a quoted saying keeps its end
            return body[:k + re.match(r"[^\w(]*", body[k:]).end()]
        n += len(letters(ch))
    return body


def cut_units(book, text_dir, eng):
    """-> (all units, the units with a chain), each [(number, body)]."""
    eng["BOOKS"] = {book: (str(text_dir / f"{book}.txt"), KINDS[book])}
    units = eng["load_units"](book)
    return units, [u for u in units if eng["extract_all_chains"](u[1])]


def muslim_own(text_dir, eng, kept):
    """Muslim bodies that end with the unit's own record, plus restored continuations."""
    import muslim_recut as mc
    txt = (text_dir / "muslim.txt").read_text(encoding="utf-8")
    # chains only decide which units are stored; the engine's answer is known here
    b = mc.build(txt, mc.HAND, eng["extract_all_chains"], mc.stored_positions)
    out = list(kept)
    for r in b["rows"]:
        k = r["canonical_pos"]
        if k is None:
            continue
        first, *more = b["own"][r["id"]]
        body = end_at(kept[k][1], mc.as_engine(first["text"]))
        out[k] = (kept[k][0], "\n".join([body] + [mc.as_engine(s["text"]) for s in more]))
    return out


def stored_texts():
    out = {}
    with open(ROOT / "data" / "units" / "matn_units.jsonl", encoding="utf-8") as fh:
        for r in map(json.loads, fh):
            out.setdefault(r["book"], []).append(r)
    return out


def compare(book, units, kept, bodies, stored, step):
    """-> (rows for units whose text changes, counts)."""
    if [n for n, _ in kept] != [r["num"] for r in stored] or [r["idx"] for r in stored] != list(range(len(stored))):
        raise ValueError(f"{book}: the cut does not line up with the stored list")
    first = {}
    for n, body in units:
        first.setdefault(n, body)
    if any(step(first[r["num"]]) != r["matn"] for r in stored):
        raise ValueError(f"{book}: the stored texts are not reproduced")
    rows, of_other, whole = [], 0, 0
    for k, r in enumerate(stored):
        other = kept[k][1] != first[r["num"]]
        of_other += other
        text = step(bodies[k][1])
        if not text.strip() and other:      # the step took the whole hadith for isnad: show its opening
            text = " ".join(bodies[k][1].split())[:600]
            whole += 1
        if text != r["matn"]:
            rows.append({"book": book, "pos": k, "num": r["num"], "why": "other_hadith" if other else "ran_on", "text": text})
    return rows, {"units": len(stored), "stored_texts_reproduced": len(stored), "text_looked_up_from_another_unit": of_other,
                  "text_changed": len(rows), "of_these_another_hadith": sum(r["why"] == "other_hadith" for r in rows),
                  "of_these_ran_on": sum(r["why"] == "ran_on" for r in rows), "shown_from_the_opening": whole,
                  "new_text_empty": sum(not r["text"].strip() for r in rows)}


def main():
    d = Path(os.environ.get("TEXT_DIR", "/tmp/texts"))
    missing = [b for b in KINDS if not (d / f"{b}.txt").exists()]
    if missing:
        raise SystemExit(f"missing in {d}: {', '.join(missing)}; see the docstring")
    eng, step, stored = engine_functions(), matn_step(), stored_texts()
    rows, stats = [], {}
    for book in KINDS:
        units, kept = cut_units(book, d, eng)
        bodies = muslim_own(d, eng, kept) if book == "muslim" else kept
        got, stats[book] = compare(book, units, kept, bodies, stored[book], step)
        rows += got
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "unit_texts.jsonl", "w", encoding="utf-8", newline="\n") as fh:
        fh.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    with open(OUT / "unit_texts_stats.json", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps({"status": "PROPOSAL - not canonical", "books": stats}, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
