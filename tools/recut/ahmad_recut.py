"""R13: page re-cut of the Musnad of Ahmad (proposal, read-only over data/).

    python tools/recut/ahmad_recut.py --work DIR      # DIR: scratch folder outside the repository

The export (data/texts/musnad_ahmad_raw.txt) jumps between volumes, so a hadith
that crosses a page break is often followed by a page of another volume, or
stops. A page number occurs once in each volume, so the rule is short:

  1. order the pages by volume, then page;
  2. leave out pages without a letter (rows of dots for footnote-only pages);
  3. leave out what stands before the first hadith of a volume (title page,
     list of manuscripts, preface), but keep a page that opens with a «مسند X»
     heading. Sorted, these pages would trail the last hadith of the volume before.

The units are cut by the engine's own script (engine/musnad_segment.py), run
unmodified on a copy of the text. Chains, clamping to the section's Companion
and scores come from engine/musnad_fusion7.py, also from a copy. The run stops
unless the emitted order gives exactly the stored units. Units are matched by
the page they start on, never by printed number.

Writes docs/proposals/ahmad/: ahmad_recut_units.jsonl (changed units only) and
ahmad_recut_stats.json. Needs numpy and scipy.
"""
import argparse
import bisect
import contextlib
import io
import json
import os
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "audits"), str(ROOT / "tools" / "recut")]
import ibn_hibban_recut as ih  # noqa: E402
import matn_bleed as mb  # noqa: E402
import recut  # noqa: E402

BOOK = "musnad_ahmad"
OUT = ROOT / "docs" / "proposals" / "ahmad"
UNITS = ROOT / "data" / "units" / "musnad_units.jsonl"
SCORES = ROOT / "data" / "canonical" / "musnad_ahmad_scored_v4.json"
FIELDS = ("num", "section", "body", "continuation")
WORKERS = 5                                  # each holds the engine in memory
PAGE = re.compile(r"--- \[صفحة \d+\] ---")
# a page index as two private-use characters, which the segmenter leaves alone
TAG = re.compile("([\uE000-\uE0FF])([\uE100-\uE1FF])")
# the segmenter's own unit pattern, on devocalised text
STARTS_UNIT = re.compile(r"(?m)^\s*[0-9٠-٩]{1,5}\s*-\s+(?=قال|حدثن|اخبرنا|انبانا|وحدثن|واخبرنا|قرات|سمعت|املي|كتب|وقال)")
SECTION = re.compile(r"\s*مسند\s+(?!الامام احمد)[^\n،]{3,60}\s*$")
HEADING = re.compile(r"\s*(?:(?:اول|بقيه|تتمه|ومن|من)\s+)*(?:مسند|حديث|احاديث)\s[^،:\"]{3,150}$")

# any heading that names whose hadiths follow; the segmenter knows only «مسند X»
OWNER = re.compile(r"(?m)^[^\S\n]*((?:(?:اول|بقيه|تتمه|ومن|من)\s+)*(?:مسند|حديث|احاديث)[^\S\n][^\n،:\"]{3,150})$")


def folded(text):
    """Without vowels, one spelling for alif, ya and ta marbuta, like the stored units."""
    return re.sub("[أإآ]", "ا", mb.devoc(text)).replace("ى", "ي").replace("ة", "ه")


def tag(index):
    return chr(0xE000 + index // 200) + chr(0xE100 + index % 200)


def untag(match):
    return (ord(match[1]) - 0xE000) * 200 + ord(match[2]) - 0xE100


def front_matter(pieces):
    """-> indexes of the pages before the first hadith of their volume, «مسند X» headings excepted."""
    volumes = defaultdict(list)
    for i, (volume, _, text) in enumerate(pieces):
        if ih.LETTER.search(text):
            volumes[volume].append(i)
    out = set()
    for indexes in volumes.values():
        for i in sorted(indexes, key=lambda i: pieces[i][1]):
            text = folded(pieces[i][2])
            if STARTS_UNIT.search(text):
                break
            if not SECTION.fullmatch(text.strip().split("\n")[0]):
                out.add(i)
    return out


def recut_order(pieces):
    repeated = [k for k, n in Counter(p[:2] for p in pieces if ih.LETTER.search(p[2])).items() if n > 1]
    if repeated:
        raise ValueError(f"page numbers repeat inside a volume: {repeated[:5]}")
    front = front_matter(pieces)
    keep = [i for i, p in enumerate(pieces) if ih.LETTER.search(p[2]) and i not in front]
    return sorted(keep, key=lambda i: (int(pieces[i][0]), pieces[i][1]))


def emitted_text(source):
    index = iter(range(10 ** 9))
    return PAGE.sub(lambda m: tag(next(index)) + m[0], source)


def recut_text(pieces, order):
    return "".join(f"\n{tag(i)}--- [صفحة {pieces[i][1]}] ---{pieces[i][2]}" for i in order)


def segment(text, folder):
    """Run engine/musnad_segment.py on `text` in `folder`. -> its variables."""
    folder.mkdir(parents=True, exist_ok=True)
    helper = (ROOT / "engine" / "six_books_fusion10.py").read_text(encoding="utf-8")
    (folder / "six_books_fusion10.py").write_text(helper, encoding="utf-8")
    (folder / f"{BOOK}_raw.txt").write_text(text, encoding="utf-8")
    source = (ROOT / "engine" / "musnad_segment.py").read_text(encoding="utf-8")
    space, home = {"__name__": "musnad_segment"}, os.getcwd()
    try:
        os.chdir(folder)
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(source, "musnad_segment.py", "exec"), space)
    finally:
        os.chdir(home)
    return space


def cut(text, folder):
    """-> units in text order, with `key` (page index, order on the page) and
    `parts` [(page index, the unit's text on that page)]."""
    plain, space = segment(TAG.sub("", text), folder)["units"], segment(text, folder)
    out, on_page, current, at = [], Counter(), None, 0
    headings = [(m.start(1), " ".join(m[1].split())) for m in OWNER.finditer(space["txt"])]
    starts = [at for at, _ in headings]
    for match, unit, clean in zip(space["ms"], space["units"], plain):
        for t in TAG.finditer(space["txt"], at, match.start(1)):
            current = untag(t)
        at, key = match.start(1), (current, on_page[current])
        above = bisect.bisect_left(starts, at)
        on_page[current] += 1
        parts, page, last = [], current, 0
        for t in list(TAG.finditer(unit["body"])) + [None]:
            piece = unit["body"][last:t.start() if t else None]
            if mb.squash(piece):
                parts.append((page, piece))
            if t:
                page, last = untag(t), t.end()
        if TAG.sub("", unit["body"]).strip() != clean["body"] or unit["num"] != clean["num"]:
            raise ValueError(f"page tags changed the cut at unit {clean['num']}")
        out.append({**clean, "key": key, "parts": parts,
                    "heading": headings[above - 1][1] if above else None})
    if len(plain) != len(space["units"]):
        raise ValueError("page tags changed the number of units")
    return out


def load_stored():
    with open(UNITS, encoding="utf-8") as fh:
        units = [json.loads(line) for line in fh if line.strip()]
    scored = json.loads(SCORES.read_text(encoding="utf-8"))["units"]["ahmad"]
    if len(units) != len(scored):
        raise ValueError("stored units and scores differ in length")
    return units, scored


def in_stored_order(old, stored):
    """The segmenter writes its units sorted by number (stable). Stops unless they are the stored ones."""
    old = sorted(old, key=lambda u: u["num"])
    off = [i for i, (o, s) in enumerate(zip(old, stored)) if any(o[f] != s[f] for f in FIELDS)]
    if off or len(old) != len(stored):
        raise ValueError(f"does not reproduce the stored units: {len(old)} / {len(stored)}, {off[:5]}")
    return old


# ---------- the engine's chains and scores ----------
def load_engine(folder):
    global MUS
    from provenance_sample import load_module
    os.chdir(folder)
    sys.path.insert(0, str(folder))
    with contextlib.redirect_stdout(io.StringIO()):
        MUS = load_module("musnad", folder / "musnad_fusion7.py")


def score(unit, bind):
    """What musnad_fusion7.main does for one unit. -> chains, bound chains, score, clamped chains."""
    from provenance_sample import unique
    chains = [] if unit["continuation"] else MUS.fus.extract_all_chains(MUS.normalize_unit(unit["body"][:3000])[0])
    companion = MUS.resolve_section(unit["section"]) if chains else None
    pairs = [MUS.clamp_chain(bind(c), companion) for c in chains]
    bound = unique([list(b) for b, _ in pairs])
    return {"chains": chains, "bound": bound, "fused": MUS.fus.fuse_unit(bound)[0] if bound else None,
            "clamped": sum(c for _, c in pairs)}


def score_pair(pair):
    """Old and new version of one unit. None if neither its text nor its section's Companion changed."""
    old, new = pair
    if " ".join(old["body"].split()) == " ".join(new["body"].split()) and old["continuation"] == new["continuation"] \
            and MUS.resolve_section(old["section"]) == MUS.resolve_section(new["section"]):
        return None
    done = {}

    def bind(chain):                             # binding is the slow part: each chain once
        key = tuple(chain)
        if key not in done:
            done[key] = list(MUS.fus.bind_chain(chain))
        return list(done[key])
    return score(old, bind), score(new, bind)


def same(a, b):
    return a is None and b is None or None not in (a, b) and abs(a - b) < 1e-9


def score_all(pairs, work):
    from provenance_sample import prepare
    folder, missing = prepare(work, "fusion_v49e10.py", [])
    print("inputs not in the repository:", missing, file=sys.stderr)
    slim = [tuple({f: u[f] for f in FIELDS} for u in pair) for pair in pairs]
    with ProcessPoolExecutor(WORKERS, initializer=load_engine, initargs=(folder,)) as pool:
        return list(pool.map(score_pair, slim, chunksize=20))


# ---------- comparison ----------
def kinds_of(old, new, front):
    before, after = dict(old["parts"]), dict(new["parts"])
    gained = [t for i, t in after.items() if i not in before]
    lost = {i: t for i, t in before.items() if i not in after}
    heading = lambda t: bool(HEADING.fullmatch(t.strip()))  # noqa: E731
    return [k for k, yes in (
        ("pages_restored", any(not heading(t) for t in gained)),
        ("foreign_pages_removed", any(not heading(t) and i not in front for i, t in lost.items())),
        ("front_matter_removed", any(i in front for i in lost)),
        ("next_heading_changed", any(map(heading, [*gained, *(t for i, t in lost.items() if i not in front)])))) if yes]


def compare(pieces, pairs, results_old, results_new, front):
    name = lambda i: f"{pieces[i][0]}/{pieces[i][1]}"  # noqa: E731
    rows = []
    for (pos, o, n), was, now in zip(pairs, results_old, results_new):
        body_old, body_new = mb.squash(o["body"]), mb.squash(n["body"])
        if body_old == body_new and was["bound"] == now["bound"]:
            continue
        kinds = kinds_of(o, n, front)
        if not kinds:         # same words: a row of dots inside the isnad stopped the name reader, or only the clamp moved
            kinds = ["order" if body_old != body_new else "dots_removed" if was["chains"] != now["chains"] else "section_only"]
        rows.append({"status": "CANDIDATE - not canonical", "book": "ahmad", "num": o["num"], "canonical_pos": pos,
                     "starts_on": name(o["key"][0]), "change": kinds,
                     "chains_changed": was["chains"] != now["chains"], "bound_changed": was["bound"] != now["bound"],
                     "chains_old": was["chains"], "chains_new": now["chains"],
                     "bound_old": was["bound"], "bound_new": now["bound"],
                     "section_old": o["section"], "section_new": n["section"],
                     "heading_new": n["heading"], "clamped_old": was["clamped"], "clamped_new": now["clamped"],
                     "pages_old": [name(i) for i, _ in o["parts"]], "pages_new": [name(i) for i, _ in n["parts"]],
                     "old_len": len(body_old), "new_len": len(body_new),
                     "score_old": was["fused"], "score_new": now["fused"], "body_new": body_new})
    return rows


def main():
    ap = argparse.ArgumentParser(description="Page re-cut of the Musnad of Ahmad (proposal).")
    ap.add_argument("--work", type=Path, required=True, help="scratch folder outside the repository")
    work = ap.parse_args().work.resolve()
    if work == ROOT or ROOT in work.parents:
        ap.error("--work must be outside the repository")

    source, pieces = ih.load_pieces(BOOK)
    if TAG.search(source):
        raise ValueError("the source uses the characters of the page tags")
    order, front = recut_order(pieces), front_matter(pieces)
    stored, scored = load_stored()
    with ProcessPoolExecutor(2) as pool:
        old, new = pool.map(cut, [emitted_text(source), recut_text(pieces, order)], [work / "cut-old", work / "cut-new"])
    old = in_stored_order(old, stored)
    after = {u["key"]: u for u in new}
    keys = {u["key"] for u in old}
    if keys != set(after) or len(after) != len(old):
        raise ValueError(f"units lost {sorted(keys - set(after))[:9]} or added {sorted(set(after) - keys)[:9]}")
    if any(o["num"] != after[o["key"]]["num"] for o in old):
        raise ValueError("a unit was matched to another number")

    pairs = [(pos, o, after[o["key"]]) for pos, o in enumerate(old)]
    pairs = [(pos, o, n) for pos, o, n in pairs if any(o[f] != n[f] for f in FIELDS)]
    kept = [(p, r) for p, r in zip(pairs, score_all([p[1:] for p in pairs], work)) if r]
    pairs, was, now = [p for p, _ in kept], [r[0] for _, r in kept], [r[1] for _, r in kept]
    differ = sum(not same(r["fused"], scored[pos]["fused"]) or r["bound"] != scored[pos]["bound_chains"]
                 for (pos, _, _), r in zip(pairs, was))
    rows = compare(pieces, pairs, was, now, front)

    own = {"pages_restored", "foreign_pages_removed", "front_matter_removed"}
    fused = [s["fused"] for s in scored]
    top = sorted((i for i, s in enumerate(fused) if s is not None), key=lambda i: -fused[i])[:100]
    changed_bound = {r["canonical_pos"] for r in rows if r["bound_changed"]}
    number = lambda us: recut.continuity([{"num": u["num"]} for u in us])  # noqa: E731
    emitted = sorted(old, key=lambda u: u["key"])
    stats = {
        "status": "CANDIDATE - not canonical", "book": "ahmad", "pages": len(pieces),
        "pages_without_letters_left_out": sum(not ih.LETTER.search(p[2]) for p in pieces),
        "front_matter_pages_left_out": len(front), "units_old": len(old), "units_new": len(new),
        "changed_units": len(rows), "changed_texts": sum(not {"section_only", "dots_removed"} & set(r["change"]) for r in rows),
        "by_change": dict(Counter(k for r in rows for k in r["change"])),
        "own_text_changed": sum(bool(own & set(r["change"])) for r in rows),
        "own_text_changed_and_scored": sum(bool(own & set(r["change"])) and r["score_old"] is not None for r in rows),
        "longer": sum(r["new_len"] > r["old_len"] for r in rows),
        "shorter": sum(r["new_len"] < r["old_len"] for r in rows),
        "chars_old": sum(r["old_len"] for r in rows), "chars_new": sum(r["new_len"] for r in rows),
        "chains_changed": sum(r["chains_changed"] for r in rows),
        "chains_longer": sum(r["chains_changed"] and max(map(len, r["chains_new"]), default=0)
                             > max(map(len, r["chains_old"]), default=0) for r in rows),
        "bound_chains_changed": len(changed_bound),
        "top_100_scores_on_a_changed_chain": len(changed_bound & set(top)),
        "section_value_changed": sum(o["section"] != after[o["key"]]["section"] for o in old),
        "clamped_chains_in_compared_units": {"old": sum(r["clamped"] for r in was), "new": sum(r["clamped"] for r in now)},
        "hadith_number_continuity": {"emitted": number(emitted), "recut": number(new)},
        "page_joins": {"joins": len(order) - 1, "broken_emitted": len(ih.broken_joins(pieces, range(len(pieces)))),
                       "broken_recut": len(ih.broken_joins(pieces, order))},
        "units_recomputed": len(pairs), "scores": ih.score_stats(rows, fused, differ)}
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "ahmad_recut_units.jsonl", "w", encoding="utf-8", newline="\n") as fh:
        fh.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    with open(OUT / "ahmad_recut_stats.json", "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(stats, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
