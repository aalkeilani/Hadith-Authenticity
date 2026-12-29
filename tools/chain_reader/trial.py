"""B20: read, bind and score the Six Books and Ahmad again with the trial reader (reader.py), beside the stored scores.

    python tools/chain_reader/trial.py [--write] [--workers 14] [--dump FILE]         (about 5 minutes, one with a filled --cache; needs numpy and scipy)

Both readers get the same texts (the ones the engine read), the engine's own binder (`bind_chain`), Ahmad's section clamp and
the engine's own `fuse_unit`, all from a scratch copy of engine/fusion_v49e10.py and musnad_fusion7.py.  First the old reader is
run through the same steps: its chains and scores must be the stored ones, every one, or the tool stops.

--write fills docs/proposals/chain_reader/: summary.json and one file per book, one line per hadith whose text the engine read:
{"pos", "chains": [[[written, row, clamped], ...], ...], "score", "stored", "end", "left_out"}.  A proposal; nothing canonical changes."""
import argparse
import json
import statistics
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[1] / "audits")]
import short_chains as sc  # noqa: E402
import written_names as wn  # noqa: E402
from kin_words import kin_word  # noqa: E402
from middle_names import Judge  # noqa: E402
from no_name import DOCS, no_name  # noqa: E402
from provenance_replay import prepare  # noqa: E402
from provenance_sample import stored_json  # noqa: E402
from reader import Chains  # noqa: E402
from wrong_bindings import load_table, scored_part  # noqa: E402

OUT = DOCS / "chain_reader"
SIX = ("bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah")
# six Companions who often stand last, as the texts write them, and their own rows
OWN_ROW = {"عائشه": 8417, "ابو هريره": 7302, "ابن عباس": 9106, "عبد الله بن عباس": 9106, "انس": 574, "انس بن مالك": 574,
           "ابن عمر": 3482, "عبد الله بن عمر": 3482, "جابر": 8647, "جابر بن عبد الله": 8647}
READER = None


# ---------------------------------------------------------------- the work, in several processes

def start(folder):
    global READER
    wn.load_engine(folder)
    table = load_table()
    reader = sc.make_reader(table)
    READER = Chains(reader, Judge(reader), table.uses)


def read_part(job):
    """-> [(old chains, what the new reader gives)] for some texts."""
    fus = wn.MUS.fus
    return [([], None) if text is None else (fus.extract_all_chains(text), READER.read(fus.norm(text))) for text in job]


def fuse_part(job):
    """-> [score, number of chains used] per hadith, as run_book does."""
    out = []
    for chains in job:
        score, _, _, used = wn.MUS.fus.fuse_unit(chains)
        out.append((score, used))
    return out


def in_parts(pool, work, items, size):
    parts = [items[i:i + size] for i in range(0, len(items), size)]
    return [x for part in pool.map(work, parts) for x in part]


def saved_units():
    out = dict(stored_json("six_books_fused_v61.json")["units"])
    out["ahmad"] = stored_json("musnad_ahmad_scored_v4.json")["units"]["ahmad"]
    return out


def bind_all(pool, chains, cache):
    """{chain: rows}.  cache: a file with the rows of an earlier run; it holds as long as data/ and engine/ do not change."""
    known = {}
    if cache and cache.exists():
        known = {tuple(c): b for c, b in json.loads(cache.read_text(encoding="utf-8"))}
    missing = sorted(chains - set(known))
    known.update(zip(missing, in_parts(pool, wn.bind, missing, 100)))
    if cache and missing:
        cache.write_text(json.dumps(list(known.items()), ensure_ascii=False), encoding="utf-8")
    return known, len(missing)


def run(workers, cache=None):
    """-> {book: [{"old", "new": [[(written, row, clamped)]], "old_score", "score", "end", "left_out"} per hadith]}"""
    began = time.time()
    say = lambda what: print(f"{time.time() - began:5.0f} s  {what}", file=sys.stderr, flush=True)  # noqa: E731
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        folder, _ = prepare(Path(tmp), "fusion_v49e10.py", [])
        with ProcessPoolExecutor(workers, initializer=start, initargs=(folder,)) as pool:
            texts = dict(zip(sc.BOOKS, pool.map(book_texts, sc.BOOKS)))
            say("texts loaded")
            keys = [(b, i) for b in sc.BOOKS for i in range(len(texts[b]))]
            read = in_parts(pool, read_part, [texts[b][i] for b, i in keys], 150)
            say("read")
            distinct = {tuple(c) for old, new in read for c in [*old, *(new["chains"] if new else [])]}
            rows, new_ones = bind_all(pool, distinct, cache)
            say(f"{len(distinct)} distinct chains, {new_ones} of them bound now")
            sections = [u.get("section") for u in wn.units_of("musnad_units.jsonl")]
            names = sorted({s for s in sections if s})
            companion = dict(zip(names, pool.submit(wn.section_rows, names).result()))
            links = []
            wn.load_engine(folder)                               # for `clamp`
            for (book, i), (old, new) in zip(keys, read):
                clamp = (lambda b, c=companion.get(sections[i]): wn.clamp(b, c)) if book == "ahmad" else None
                links.append([wn.unit_links(chains, [rows[tuple(c)] for c in chains], clamp) for chains in (old, new["chains"] if new else [])])
            only_rows = [[[uid for _, uid, _ in chain] for chain in unit] for pair in links for unit in pair]
            scores = in_parts(pool, fuse_part, only_rows, 400)
            repaired = []
            for _, new in links:
                rows_ = [put_right(c) for c in new]
                repaired.append([r for i, r in enumerate(rows_) if r not in rows_[:i]])
            repaired = in_parts(pool, fuse_part, repaired, 400)
            say("scored")
    out = {b: [] for b in sc.BOOKS}
    for n, ((book, _), (_, new)) in enumerate(zip(keys, read)):
        out[book].append({"old": links[n][0], "new": links[n][1], "old_score": scores[2 * n][0], "score": scores[2 * n + 1][0], "repaired": repaired[n][0],
                          "end": new["end"] if new else None, "left_out": new["left_out"] if new else 0, "read": new is not None})
    return out


def own_row(written):
    """The row of one of the six Companions, or None."""
    return OWN_ROW.get(" ".join(sc.fold(written.split())))


def put_right(chain):
    """The rows of a chain, with the last man on his own row if he is one of the six."""
    rows = [uid for _, uid, _ in chain]
    return [*rows[:-1], own_row(chain[-1][0]) or rows[-1]]


def book_texts(book):
    return sc.stored_texts(wn, book)


def check_stored(books):
    """The old reader must give the stored chains and scores."""
    count, wrong = Counter(), []
    for book, saved in saved_units().items():
        if len(saved) != len(books[book]):
            raise ValueError(f"{book}: {len(books[book])} hadiths now, {len(saved)} stored")
        for pos, (now, was) in enumerate(zip(books[book], saved)):
            score, old = now["old_score"], was.get("fused")
            same = [[r for _, r, _ in c] for c in now["old"]] == was["bound_chains"] and (score is None) == (old is None) and (old is None or abs(score - old) <= 1e-9)
            count["hadiths"] += 1
            count["with a score"] += old is not None
            if not same:
                wrong.append((book, pos))
    if wrong:
        raise ValueError(f"the old reader does not give the stored result: {len(wrong)} hadiths, {wrong[:5]}")
    return dict(count)


# ---------------------------------------------------------------- the comparison

def longest(chains):
    """Links of the longest chain that enters the score."""
    return max((len(scored_part(c)) for c in chains), default=0)


def quantiles(xs):
    xs = sorted(xs)
    return [round(xs[int(q * (len(xs) - 1))], 3) for q in (.1, .5, .9)] if xs else None


def link_counts(units, table, side):
    count = Counter()
    for unit in units:
        for chain in unit[side]:
            count["chains"] += 1
            for written, uid, clamped in chain:
                count["names"] += 1
                if uid is None:
                    count["unbound"] += 1
                elif not clamped:
                    count["links"] += 1
                    count["a man the name cannot be (B10)"] += table.check(written, uid) == "other"
                    count["a word of kinship looked up as a name (B12)"] += bool(kin_word(written))
                    count["a word that names nobody (B13)"] += bool(no_name(written))
    return dict(count)


def weak_links(units, table):
    """Scored hadiths with a link that the engine finds next to impossible (P_link below 0.1, mostly because the teacher's row
    has a later death year than the pupil's), and the teachers' rows that cause it most often in the trial."""
    out, rows = {}, Counter()
    for name, side, score in (("stored", "old", "old_score"), ("trial", "new", "score")):
        n = 0
        for u in units:
            pairs = {(c[j][1], c[j + 1][1]) for c in u[side] for j in list(scored_part(c))[:-1]} if u[score] is not None else ()
            weak = [t for s, t in pairs if s != t and wn.MUS.fus.hop_params(s, t)[0] < .1]
            n += bool(weak)
            if side == "new":
                rows.update(set(weak))
        out[name] = n
    out["teachers' rows in the trial"] = [[uid, n, " ".join(table.headers[uid].split())[:50]] for uid, n in rows.most_common(8)]
    return out


def last_men(units, table):
    """How often does the binder give the six Companions their own rows when they stand last?"""
    out = {}
    for name, side in (("stored", "old"), ("trial", "new")):
        rows = {}
        for u in units:
            for chain in u[side]:
                if (own := own_row(chain[-1][0])) and not chain[-1][2]:
                    rows.setdefault(own, Counter())[chain[-1][1]] += 1
        out[name] = {"chains that end with one of the six": sum(map(sum, (c.values() for c in rows.values()))), "on his own row": sum(c[own] for own, c in rows.items()),
                     "each": {next(n for n, r in OWN_ROW.items() if r == own): {"chains": sum(c.values()), "own row": c[own], "most frequent other rows": [
                         [uid, n, " ".join(table.headers[uid].split())[:60] if uid is not None else "no row"] for uid, n in c.most_common(4) if uid != own][:3]} for own, c in rows.items()}}
    wrong = [u for u in units if u["score"] is not None and any((own := own_row(c[-1][0])) and not c[-1][2] and c[-1][1] != own for c in u["new"])]
    out["scored hadiths of the trial with one of the six on a wrong row"] = len(wrong)
    return out


def kin_only(lost):
    """How many hadiths lose their score only because «his father» or «his grandfather» has no row?"""
    words = {"ابيه", "ابي", "اباه", "جده", "جدي", "جدته", "جدها"}
    return sum(bool(open_ := {w for c in u["new"] for w, uid, _ in c if uid is None}) and open_ <= words for u in lost)


def compare(units, table):
    both = [(u["old_score"], u["score"]) for u in units if u["old_score"] is not None and u["score"] is not None]
    groups = {"longer": [], "same": [], "shorter": []}
    for u in units:
        if u["old_score"] is not None and u["score"] is not None:
            d = longest(u["new"]) - longest(u["old"])
            groups["longer" if d > 0 else "same" if not d else "shorter"].append(u["score"] - u["old_score"])
    fixed = [(u["old_score"], u["score"], u["repaired"]) for u in units if None not in (u["old_score"], u["score"], u["repaired"])]
    lost = [u for u in units if u["old_score"] is not None and u["score"] is None]
    return {
        "hadiths": sum(u["read"] for u in units),
        "scored: stored": sum(u["old_score"] is not None for u in units), "scored: trial": sum(u["score"] is not None for u in units),
        "scored in both": len(both), "gain a score": sum(u["old_score"] is None and u["score"] is not None for u in units), "lose the score": len(lost),
        "lose it: a name in the chain has no row": sum(any(uid is None for c in u["new"] for _, uid, _ in c) for u in lost),
        "lose it: only «his father» or «his grandfather» has no row": kin_only(lost),
        "lose it: no chain of two names is left": sum(not u["new"] for u in lost),
        "score up by more than 0.01": sum(b - a > .01 for a, b in both), "score down by more than 0.01": sum(b - a < -.01 for a, b in both),
        "score up by more than 0.1": sum(b - a > .1 for a, b in both), "score down by more than 0.1": sum(b - a < -.1 for a, b in both),
        "stored p10, p50, p90": quantiles([u["old_score"] for u in units if u["old_score"] is not None]),
        "trial p10, p50, p90": quantiles([u["score"] for u in units if u["score"] is not None]),
        "both: stored p50": quantiles([a for a, _ in both])[1], "both: trial p50": quantiles([b for _, b in both])[1],
        "by the longest chain in the score": {k: {"hadiths": len(v), "median change": round(statistics.median(v), 3) if v else None} for k, v in groups.items()},
        "links: stored": link_counts(units, table, "old"), "links: trial": link_counts(units, table, "new"),
        "with the six Companions on their own rows: hadiths, p50 stored, trial, repaired": [len(fixed), *(round(statistics.median(x), 3) for x in zip(*fixed))],
        "the last man, six Companions": last_men(units, table),
        "scored hadiths with a link the engine finds next to impossible": weak_links(units, table),
        "names in a chain, mean: stored, trial": [round(statistics.mean(map(len, cs)), 2) for side in ("old", "new") if (cs := [c for u in units for c in u[side]])],
        "routes left out": sum(u["left_out"] for u in units), "why the last route ends": dict(Counter(u["end"] for u in units if u["read"]).most_common()),
    }


def names_read(units, gold):
    """The reader alone, without the binder: do the written names of a chain agree with the hand-read ones, man by man?"""
    nums, out = sc.bukhari_nums(), {}
    same = lambda a, b: (n := min(len(a), len(b))) > 0 and a[:n] == b[:n]  # noqa: E731
    of = {"KIN:father": "ابيه", "KIN:grandfather": "جده"}
    for name, side in (("stored", "old"), ("trial", "new")):
        first = {}
        for num, unit in zip(nums, units):
            first.setdefault(num, unit[side])
        whole = 0
        for g in gold:
            hand = [bare(of.get(n, n)) for n in g["names"]]
            whole += any(len(c) == len(hand) and all(same(bare(w), h) for (w, _, _), h in zip(c, hand)) for c in first.get(g["num"], []))
        out[name] = f"{whole}/{len(gold)}"
    return out


def bare(name):
    words = sc.plain(name).split()
    return ["ابيه"] if words == ["ابي"] else [w[2:] if w[:2] == "ال" and len(w) > 4 else w for w in words]


def gold_scores(units, splits):
    """Against the hand-read chains of Bukhari, by tools/bukhari/measure.py."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bukhari"))
    import measure
    gold = [g for s in splits for g in measure.load_gold(s)]
    nums, out = sc.bukhari_nums(), {"names read as in the hand-read chain": names_read(units, gold)}
    for name, side in (("stored", "old"), ("trial", "new")):
        chains = {}
        for num, unit in zip(nums, units):
            chains.setdefault(num, [[uid for _, uid, _ in c] for c in unit[side]])
        out[name] = measure.score(chains, gold)
    return out


def short_number(x):
    return None if x is None else round(x, 5)


def write(books, summary):
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for book, units in books.items():
        with open(OUT / f"{book}.jsonl", "w", encoding="utf-8", newline="\n") as handle:
            for pos, u in enumerate(units):
                if u["read"]:
                    row = {"pos": pos, "chains": [[[w, r, *([True] if cl else [])] for w, r, cl in c] for c in u["new"]],
                           "score": short_number(u["score"]), "stored": short_number(u["old_score"]), "end": u["end"], "left_out": u["left_out"]}
                    handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--workers", type=int, default=14)
    ap.add_argument("--cache", type=Path, help="keep the binder's results here, so that a second run binds only new chains")
    ap.add_argument("--dump", type=Path, help="the whole result as one JSON file, for a closer look")
    ap.add_argument("--heldout", action="store_true", help="also the held-out hand-read chains; for the final report only")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    books = run(args.workers, args.cache)
    if args.dump:
        args.dump.write_text(json.dumps(books, ensure_ascii=False), encoding="utf-8")
    table = load_table()
    summary = {"status": "a trial, not canonical", "the old reader gives the stored chains and scores": check_stored(books),
               "books": {b: compare(units, table) for b, units in books.items()}, "all seven": compare([u for us in books.values() for u in us], table),
               "Bukhari, hand-read chains (dev, dev2)": gold_scores(books["bukhari"], ("dev", "dev2"))}
    if args.heldout:
        summary["Bukhari, hand-read chains (held out)"] = gold_scores(books["bukhari"], ("heldout", "heldout2"))
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    if args.write:
        write(books, summary)


if __name__ == "__main__":
    main()
