"""B29, first part: the written name behind every link of the stored chains on `main`, all eleven books.

    python tools/chain_reader/main_names.py --work DIR [--workers 12] [--books ...]      -> DIR/main_names.jsonl

`main` has a newer stack than this branch (binder fusion_v49e22, table v49kt, six_books_fused_v72).  Its files are taken with
`git show` from one fixed commit into DIR/stage, under the names its scripts open (data/canonical/MANIFEST.md there, «Staging»);
nothing is merged and nothing in the repository is written.  Its own reader and binder run on its own texts, as in its run_book
(Six Books), musnad_fusion17.main (Ahmad) and item6_fusion13.main (the other four).  A unit counts as reproduced only when all its
distinct chains are exactly the stored `bound_chains`; the others are counted and left out.  Scores are not worked out again.

One line per reproduced unit with chains: {"book", "pos", "num", "fused", "chains": [[[written, uid, clamped], ...], ...]}, as in
tools/audits/written_names.py.  `clamped`: Ahmad's section heading chose the row, not the name.  Needs numpy and scipy."""
import argparse
import contextlib
import io
import json
import os
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "audits")]
from provenance_sample import load_module  # noqa: E402

COMMIT = "3adbc448ad71a902ace9be7c25b1bb99f85378af"       # origin/main on 2026-12-28, decision 139
SIX = ("bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah")
FOUR = ("muwatta", "darimi", "ibn_khuzayma", "ibn_hibban")
CANON, ART = "data/canonical/", "data/artifacts/"
STAGE = {
    "tahdhib_merged_v49ks.jsonl": CANON + "tahdhib_merged_v49kt.jsonl", "graph_v49g2.jsonl": CANON + "graph_v49g6.jsonl",
    "fit_pass1_ent19_posteriors.json": CANON + "fit_pass1_ent22_posteriors.json", "pass2_delta_pair_rank5b.jsonl": CANON + "pass2_delta_pair_rank11.jsonl",
    "layer3_edges_ent20h.jsonl": CANON + "layer3_edges_ent24.jsonl", "header_names_v2.jsonl": CANON + "header_names_v2.jsonl",
    "tadlis_tiers_e4_flat.json": ART + "tadlis_tiers_e4_flat.json", "itemA_stub_audit.json": ART + "itemA_stub_audit.json",
    "muslim.txt": ART + "muslim.txt", "musnad_units.jsonl": ART + "ordered_131/musnad_units.jsonl",
    **{f"{b}.txt": f"{ART}ordered_131/{b}.txt" for b in SIX if b != "muslim"},
    **{f"item6_units_{b}_prod.jsonl": f"{ART}routes_137/item6_units_{b}_prod.jsonl" for b in FOUR},
    **{f"{s}.py": f"engine/{s}.py" for s in ("fusion_v49e22", "muslim_attach", "musnad_fusion17")},
    **{name: CANON + name for name in ("six_books_fused_v72.json", "musnad_ahmad_scored_v14.json", "item6_books_fused_v13.json")},
}
MUS = UNITS = None
ROWS = {}                                                  # a chain that a process has bound before: its rows


def stage(folder, commit):
    """Every input under the name the scripts open, as bytes from one commit."""
    folder.mkdir(parents=True, exist_ok=True)
    mark = folder / "commit.txt"
    if mark.exists() and mark.read_text(encoding="utf-8") != commit:
        raise ValueError(f"{folder} holds another commit")
    for name, path in STAGE.items():
        if not (folder / name).exists():
            data = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=ROOT, check=True, capture_output=True).stdout
            (folder / f"{name}.part").write_bytes(data)
            (folder / f"{name}.part").replace(folder / name)
    mark.write_text(commit, encoding="utf-8")


def start(folder):
    global MUS, UNITS
    os.chdir(folder)
    sys.path.insert(0, str(folder))
    with contextlib.redirect_stdout(io.StringIO()):
        MUS = load_module("musnad", Path(folder) / "musnad_fusion17.py")
    UNITS = {}


def lines_of(name):
    with open(name, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle]


def units_of(book):
    if book not in UNITS:
        UNITS.clear()
        UNITS[book] = MUS.fus.load_units(book) if book in SIX else lines_of("musnad_units.jsonl" if book == "ahmad" else f"item6_units_{book}_prod.jsonl")
    return UNITS[book]


def plain_rows(bound):
    return [None if x is None else int(x) for x in bound]


def bind(chain):
    key = tuple(chain)
    if key not in ROWS:
        ROWS[key] = MUS.fus.bind_chain(chain)
    return list(ROWS[key])


def read_part(job):
    """(book, first unit, last unit) -> [(written chains, their rows, section)]"""
    book, first, last = job
    fus, out = MUS.fus, []
    units = units_of(book)
    for k in range(first, min(last, len(units))):
        u, section = units[k], None
        if book in SIX:
            chains = fus.extract_all_chains(u[1])
        elif book == "ahmad":
            chains = [] if u.get("continuation") else fus.extract_all_chains(MUS.normalize_unit(u["body"][:3000])[0])
            section = u.get("section")
        else:
            chains = [] if len(u["body"]) > 20000 else u["chains"]
        bound = [bind(c) for c in chains]
        if book == "muslim":                                   # the records without a number of their own
            more = fus.attached_chains(chains, bound, fus.ROUTES.get(k, ()))
            chains, bound = chains + [c for _, c, _, _ in more], bound + [b for _, _, b, _ in more]
        out.append((chains, [plain_rows(b) for b in bound], section))
    return out


def clamp_all(units):
    """Ahmad's second pass (musnad_fusion17.main): the Companion of the section, where the last name has no row. -> [(chains, rows, clamped)]"""
    found, companion = {}, {}
    for _, bound, section in units:
        for row in {b[-1] for b in bound if b and b[-1] is not None}:
            found.setdefault(section, Counter())[row] += 1
    out = []
    for chains, bound, section in units:
        if section not in companion:
            companion[section] = MUS.resolve_section(section, found.get(section))
        pairs = [MUS.clamp_chain(b, companion[section], c, section) for c, b in zip(chains, bound)]
        out.append((chains, [plain_rows(b) for b, _ in pairs], [bool(c) for _, c in pairs]))
    return out


def unit_links(chains, bound, clamped):
    """The unit's distinct bound chains, first writing kept, as the engine does."""
    out, seen = [], set()
    for written, rows, by_section in zip(chains, bound, clamped):
        if len(written) != len(rows):
            raise ValueError("a chain changed its length in the binder")
        if tuple(rows) not in seen:
            seen.add(tuple(rows))
            out.append([[w, r, by_section and i == len(rows) - 1] for i, (w, r) in enumerate(zip(written, rows))])
    return out


def counts_of(_):
    return {book: len(units_of(book)) for book in (*SIX, "ahmad", *FOUR)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--commit", default=COMMIT)
    ap.add_argument("--books", nargs="+", choices=(*SIX, "ahmad", *FOUR), help="only these; writes main_names-<book>-<book>.jsonl, so that parts can run at the same time")
    args = ap.parse_args()
    work = args.work.resolve()
    if work == ROOT or ROOT in work.parents:
        ap.error("--work must be outside the repository")
    folder = work / "stage"
    stage(folder, args.commit)
    print("inputs ready", flush=True)
    saved = {}
    for name in ("six_books_fused_v72.json", "musnad_ahmad_scored_v14.json", "item6_books_fused_v13.json"):
        saved.update(json.loads((folder / name).read_text(encoding="utf-8"))["units"])
    saved = {book: units for book, units in saved.items() if not args.books or book in args.books}
    out, read = "-".join(["main_names", *(args.books or ())]), {}
    with ProcessPoolExecutor(args.workers, initializer=start, initargs=(folder,)) as pool:
        sizes = pool.submit(counts_of, 0).result()
        jobs = [(book, i, i + 100) for book in saved for i in range(0, sizes[book], 100)]       # one queue: no process waits for the end of a book
        for (book, *_), part in zip(jobs, pool.map(read_part, jobs)):
            read.setdefault(book, []).extend(part)
    start(folder)
    counts = {}
    with open(work / f"{out}.jsonl", "w", encoding="utf-8", newline="\n") as handle:
        for book, units in read.items():
            units = clamp_all(units) if book == "ahmad" else [(c, b, [False] * len(b)) for c, b, _ in units]
            if book in SIX:                                    # a unit without chains was never stored
                units = [u for u in units if u[0]]
            old, count = saved[book], Counter(units=len(saved[book]))
            if len(units) != len(old):
                raise ValueError(f"{book}: {len(units)} units now, {len(old)} stored")
            for pos, (unit, was) in enumerate(zip(units, old)):
                links = unit_links(*unit)
                same = [[row for _, row, _ in chain] for chain in links] == was["bound_chains"]
                count["with chains"] += bool(was["bound_chains"])
                count["not reproduced"] += not same
                if links and same:
                    handle.write(json.dumps({"book": book, "pos": pos, "num": was["num"], "fused": was["fused"], "chains": links}, ensure_ascii=False) + "\n")
            counts[book] = dict(count)
            print(book, counts[book], flush=True)
    (work / f"{out}_counts.json").write_text(json.dumps({"commit": args.commit, "books": counts}, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
