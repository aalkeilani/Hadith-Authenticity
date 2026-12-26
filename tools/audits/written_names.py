"""B10, first part: the written name behind every stored link, all eleven books.  Read-only over data/ and engine/.

The scored files keep only row numbers.  The written names are recovered by running the engine's own code
(fusion_v49e10.py, musnad_fusion7.py, from a scratch copy) on the stored texts: extract the chains, bind
them, and pair each written name with its row.  A unit is used only if the binder gives exactly the stored
`bound_chains`; the others are counted and left out.

    python tools/audits/written_names.py --work DIR [--workers 8]      -> DIR/written_names.jsonl

One line per unit with chains: {"book", "pos", "chains": [[[written, uid, clamped], ...], ...]}, in the
order of the stored `bound_chains`.  `clamped`: Ahmad's section heading chose the row, not the name.
Needs numpy and scipy.  66,239 distinct chains took about 4 minutes with 12 workers."""
import argparse
import contextlib
import io
import json
import os
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from provenance_replay import prepare, stored  # noqa: E402
from provenance_sample import load_module, stored_json  # noqa: E402

MUS = None


def load_engine(folder):
    global MUS
    os.chdir(folder)
    sys.path.insert(0, str(folder))
    with contextlib.redirect_stdout(io.StringIO()):
        MUS = load_module("musnad", Path(folder) / "musnad_fusion7.py")


def units_of(name):
    lines = stored(name).read_text(encoding="utf-8").splitlines()
    return [json.loads(line) for line in lines if line.strip()]


def book_chains(book):
    """-> (book, [(written chains, section)] in the order of the stored units)."""
    fus = MUS.fus
    if book in fus.BOOKS:                       # a unit without chains was never stored
        return book, [(c, None) for _num, body in fus.load_units(book) if (c := fus.extract_all_chains(body))]
    if book == "ahmad":
        return book, [([], None) if u.get("continuation") else
                      (fus.extract_all_chains(MUS.normalize_unit(u["body"][:3000])[0]), u.get("section"))
                      for u in units_of("musnad_units.jsonl")]
    return book, [([] if len(u["body"]) > 20000 else u["chains"], None) for u in units_of(f"item6_units_{book}_prod.jsonl")]


def bind(chains):
    return [[None if x is None else int(x) for x in MUS.fus.bind_chain(c)] for c in chains]


def section_rows(sections):
    return [MUS.resolve_section(s) for s in sections]


def clamp(bound, companion):
    """As clamp_chain in musnad_fusion7.py. -> (bound, clamped)."""
    out, clamped = MUS.clamp_chain(bound, companion)
    return list(out), clamped


def pair(written, bound, clamped=False):
    """-> [[written name, row, clamped]] for one chain."""
    if len(written) != len(bound):
        raise ValueError("a chain changed its length in the binder")
    last = len(bound) - 1
    return [[w, b, clamped and i == last] for i, (w, b) in enumerate(zip(written, bound))]


def unit_links(chains, bound_chains, clamp_with=None):
    """The unit's distinct bound chains, first writing kept, as the engine does."""
    out, seen = [], set()
    for written, bound in zip(chains, bound_chains):
        bound, clamped = clamp_with(bound) if clamp_with else (bound, False)
        if tuple(bound) not in seen:
            seen.add(tuple(bound))
            out.append(pair(written, bound, clamped))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    work = args.work.resolve()
    folder, missing = prepare(work, "fusion_v49e10.py", [])
    print("inputs not in the repository:", missing, flush=True)
    saved = {}
    for name in ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json"):
        saved.update(stored_json(name)["units"])
    counts = {}
    with ProcessPoolExecutor(args.workers, initializer=load_engine, initargs=(folder,)) as pool:
        books = dict(pool.map(book_chains, saved))
        distinct = sorted({tuple(c) for units in books.values() for chains, _ in units for c in chains})
        print("distinct chains:", len(distinct), flush=True)
        parts = [distinct[i:i + 200] for i in range(0, len(distinct), 200)]
        bound = dict(zip(distinct, (b for part in pool.map(bind, parts) for b in part)))
        sections = sorted({s for _, s in books["ahmad"] if s})
        companion = dict(zip(sections, pool.submit(section_rows, sections).result()))
    load_engine(folder)
    with open(work / "written_names.jsonl", "w", encoding="utf-8", newline="\n") as handle:
        for book, units in books.items():
            old, count = saved[book], Counter(units=len(saved[book]))
            if len(units) != len(old):
                raise ValueError(f"{book}: {len(units)} units now, {len(old)} stored")
            for pos, ((chains, section), was) in enumerate(zip(units, old)):
                clamp_with = (lambda b, c=companion.get(section): clamp(b, c)) if book == "ahmad" else None
                links = unit_links(chains, [bound[tuple(c)] for c in chains], clamp_with)
                same = [[uid for _, uid, _ in chain] for chain in links] == was["bound_chains"]
                count["with chains"] += bool(was["bound_chains"])
                count["not reproduced"] += not same
                if links and same:
                    handle.write(json.dumps({"book": book, "pos": pos, "chains": links}, ensure_ascii=False) + "\n")
            counts[book] = dict(count)
            print(book, counts[book], flush=True)
    (work / "written_names_counts.json").write_text(json.dumps(counts, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
