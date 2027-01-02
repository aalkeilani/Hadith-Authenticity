"""B33, B40 and B45: the verdicts of B18, B23, B27, B32, B39 and B44 on short names against the stored chains of `main`.  Report only; read-only over data/.

    python tools/chain_reader/main_names.py --work DIR                     (the written names of main; numpy, scipy)
    python tools/audits/written_names.py --work DIR2                       (those of this branch; numpy, scipy)
    python tools/chain_reader/namesakes_main.py --work DIR --here DIR2/written_names.jsonl [--list N] [--write]      (half a minute)

Which links behind these names go to a wrong man on `main`?  The table of `main` must have the same heading in every row, or the
tool stops.  A link is judged by the first of these that knows its name and row:
    1. docs/proposals/namesakes_main.tsv: what only `main` has, or what the older rules left open there (B40: every pair with 8 links or more; B45: the rest)
    2. docs/proposals/given_names.tsv (B23, B27, B32, B39, B44), with its rules for the men before and after
    3. docs/proposals/by_name_links.tsv (B18), per name and row
Lines of 2 and 3 that hold for one link only are left out: the places on `main` are others.  A link nobody knows is «not read».
The columns of namesakes_main.tsv: `book`, `before`, `after` and `link` (book@position:chain:link) may be empty; the first line that
fits counts, and the tool stops when a line fits another number of links than it says.  Its verdicts:
    namesake     another man is meant (the likely row where it is clear)         right   the row fits
    second row   another entry of the right man (his usual row)                  open    I could not tell
The second question: what became of the links the Explorer marks (given_names_units.jsonl, by_name_links_units.jsonl)?  A mark is
compared where `main` has the same written name beside the same man (before or after) in a hadith of the same book and printed
number, and gives all such links one row.  The others are «not compared»: `main` cuts most chains and many units differently.
The fate of each mark goes to namesakes_main_marks.jsonl (chain, link, written name, fate, row and verdict on `main`; A28: the Explorer shows it).
--list N   prints N wrong links at random, for reading by eye
--write    fills namesakes_main.json, namesakes_main_units.jsonl and namesakes_main_marks.jsonl"""
import argparse
import json
import random
import subprocess
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(Path(__file__).resolve().parent), str(ROOT / "tools" / "audits"), str(ROOT / "explorer")]
import by_name_links as bn  # noqa: E402
import famous  # noqa: E402
import given_names as gn  # noqa: E402
from no_name import DOCS  # noqa: E402

TABLE = DOCS / "namesakes_main.tsv"
FIELDS = ("name", "row", "book", "before", "after", "link", "links", "verdict", "likely")
WRONG = ("namesake", "name", "nobody")
VERDICTS = ("namesake", "second row", "right", "open")
NOT_READ = "not read"
SOURCES = ("main", "given names", "by-names")
MARKS = ("given_names_units.jsonl", "by_name_links_units.jsonl")
FATES = ("same wrong row", "likely row", "another wrong row", "another row, right", "another row, not judged", "no row", "not compared")
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def read_table(path=TABLE):
    """(name, row) -> [(book, before, after, link, number of links, verdict, likely row or None)], in the order of the file."""
    head, *lines = path.read_text(encoding="utf-8").splitlines()
    if tuple(head.split("\t")) != FIELDS:
        raise ValueError(f"{path.name}: other columns than {FIELDS}")
    out = defaultdict(list)
    for name, row, book, before, after, link, links, verdict, likely in (line.split("\t") for line in lines):
        likely = int(likely) if likely else None
        if verdict not in VERDICTS or likely == int(row) or (likely is not None and verdict not in VERDICTS[:2]) or (verdict == "second row" and likely is None):
            raise ValueError(f"{name} {row}: verdict {verdict}, likely {likely}")
        out[name, int(row)].append((book, before, after, link, int(links), verdict, likely))
    return dict(out)


class Judge:
    """The three tables, in their order."""

    def __init__(self, own, given, by_name):
        self.own, self.given = own, {pair: [line for line in lines if not line[2]] for pair, lines in given.items()}
        self.by_name = {(name, row): line[1:] for (name, row, link), line in by_name.items() if not link}
        self.names = {name for name, _ in (*own, *given)} | {name for name, *_ in by_name}
        self.used = Counter()

    def verdict(self, key, name, chain):
        """-> (source, verdict, likely row)"""
        i = key[3]
        pair, (a, b) = (name, chain[i][1]), gn.beside(chain, i)
        for n, (book, before, after, link, _, verdict, likely) in enumerate(self.own.get(pair, ())):
            if (not book or book == key[0]) and (not link or link == bn.link_id(key)) and gn.fits(before, a) and gn.fits(after, b):
                self.used[pair, n] += 1
                return SOURCES[0], verdict, likely
        if i == 0 or name not in gn.FIRST:
            for before, after, _, _, verdict, likely in self.given.get(pair, ()):
                if gn.fits(before, a) and gn.fits(after, b):
                    return SOURCES[1], NOT_READ if verdict == "unread" else verdict, likely
        if pair in self.by_name:
            return SOURCES[2], *self.by_name[pair]
        return None, NOT_READ, None

    def check(self):
        """Stops when a line of namesakes_main.tsv fitted another number of links than it says."""
        other = [(pair, line, self.used[pair, n]) for pair, lines in self.own.items() for n, line in enumerate(lines) if self.used[pair, n] != line[4]]
        if other:
            raise ValueError(f"another number of links than in {TABLE.name}: {other[:5]}")


def find(units, forms, names):
    """Every bound link behind one of the names: (unit, chain number, place, name, chain)."""
    for u in units:
        for c, chain in enumerate(u["chains"]):
            for i, (written, uid, clamped) in enumerate(chain):
                if uid is not None and not clamped and (name := forms(written)[0]) in names:
                    yield u, c, i, name, chain


def judge_all(units, forms, judge):
    """key -> (unit, name, chain, source, verdict, likely row).  Words for relatives count only where a table knows the row."""
    out = {}
    for u, c, i, name, chain in find(units, forms, judge.names):
        key = u["book"], u["pos"], c, i
        found = judge.verdict(key, name, chain)
        if found[0] or name not in gn.KIN:
            out[key] = (u, name, chain, *found)
    return out


def fate(here_row, likely, seen):
    """What `main` makes of a marked link.  seen: None (not compared), or (row or None, verdict)."""
    if seen is None:
        return FATES[6]
    row, verdict = seen
    if row is None:
        return FATES[5]
    if row == here_row:
        return FATES[0]
    if row == likely:
        return FATES[1]
    return FATES[2] if verdict in WRONG else FATES[3] if verdict in ("right", "second row") else FATES[4]


def places(book, num, chain, i):
    """Where a link is looked for: its name with the man before, and with the man after."""
    name, (before, after) = gn.fold(chain[i][0]), gn.beside(chain, i)
    return [(book, str(num).translate(DIGITS), name, side, other) for side, other in (("before", before), ("after", after)) if other not in "^$"]


def follow_marks(here, nums, there, judged):
    """The marks of the Explorer on `main`: (book, position, chain, link) here -> (written, fate, row on `main` or None, verdict there or None).
    nums: book -> printed number by position."""
    where = defaultdict(dict)
    for u in there:
        for c, chain in enumerate(u["chains"]):
            for i, (_, row, clamped) in enumerate(chain):
                if not clamped:
                    key = u["book"], u["pos"], c, i
                    for place in places(u["book"], u["num"], chain, i):
                        where[place][key] = row, judged[key][4] if key in judged else None
    chains, out = {(u["book"], u["pos"]): u["chains"] for u in here}, {}
    for unit in (json.loads(line) for name in MARKS for line in (DOCS / name).read_text(encoding="utf-8").splitlines()):
        for c, i, written, likely, _ in unit["wrong"]:
            chain, book = chains[unit["book"], unit["pos"]][c], unit["book"]
            seen = [found for place in places(book, nums[book][unit["pos"]], chain, i) for found in where.get(place, {}).values()]
            one = seen[0] if seen and len({row for row, _ in seen}) == 1 else None
            out[book, unit["pos"], c, i] = (written, fate(chain[i][1], likely, one), *(one or (None, None)))
    return out


def numbers():
    """The printed number of every unit of this branch's stored books."""
    from wrong_bindings import CANON, SCORED
    return {book: [u["num"] for u in units] for name in SCORED for book, units in json.loads((CANON / name).read_text(encoding="utf-8"))["units"].items()}


def day_of(commit):
    """The date of a commit, as its author's clock had it."""
    return subprocess.run(["git", "-C", str(ROOT), "show", "-s", "--format=%cs", commit], capture_output=True, text=True, check=True).stdout.strip()


def ordered(counts):
    return dict(sorted(counts.items(), key=lambda kv: (-kv[1], str(kv[0]))))


def summary(units, judged, heads):
    from wrong_bindings import scored_part
    wrong = {k: v for k, v in judged.items() if v[4] in WRONG}
    pairs, books, total = defaultdict(Counter), defaultdict(Counter), Counter()
    for (book, pos, c, i), (u, name, chain, source, verdict, likely) in judged.items():
        pairs[name, chain[i][1]][verdict, likely] += 1
        total[verdict if verdict not in WRONG else "wrong"] += 1
        books[book]["links"] += 1
        books[book]["wrong"] += verdict in WRONG
    hadiths = {k[:2] for k in wrong}
    scored = {k[:2] for k, v in wrong.items() if v[0]["fused"] is not None and k[3] in scored_part(v[2])}
    bad = [{"name": name, "row": row, "heading": heads[row][:60], "wrong": sum(n for (v, _), n in found.items() if v in WRONG),
            "meant": ordered({str(row): n for (v, row), n in found.items() if v in WRONG}), "other": ordered({v: n for (v, _), n in found.items() if v not in WRONG})}
           for (name, row), found in pairs.items() if any(v in WRONG for v, _ in found)]
    return {"links": len(judged), "verdicts": ordered(total), "wrong by table": ordered(Counter(v[3] for v in wrong.values())),
            "hadiths with a wrong link": len(hadiths), "of them scored with it": len(scored), "scored hadiths": sum(u["fused"] is not None for u in units),
            "likely row": sum(v[5] is not None for v in wrong.values()),
            "books": {b: dict(n) for b, n in books.items()},
            "pairs": sorted(bad, key=lambda p: (-p["wrong"], p["name"], p["row"]))}


def show(key, value):
    u, name, chain, source, verdict, likely = value
    return f"{bn.link_id(key)} {chain[key[3]][1]} => {likely} ({source}) | " + " < ".join(("**%s**" if k == key[3] else "%s") % " ".join(w.split()) for k, (w, *_) in enumerate(chain))


def main():
    from famous_main import table_of_main
    from wrong_bindings import load_table
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("--here", required=True, type=Path)
    ap.add_argument("--list", type=int, default=0)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    heads = table_of_main(args.work / "stage")[1]
    if heads != famous.headings():
        raise ValueError("the table of main has other headings: the rows of the verdicts no longer fit")
    there, here = ([json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] for path in (args.work / "main_names.jsonl", args.here))
    judge = Judge(read_table(), gn.read_table(), bn.read_table())
    judged = judge_all(there, lru_cache(maxsize=None)(load_table().forms), judge)
    judge.check()
    followed, marks = follow_marks(here, numbers(), there, judged), defaultdict(Counter)
    for written, what, *_ in followed.values():
        marks[gn.fold(written)][what] += 1
    fates = sum(marks.values(), Counter())
    commit = json.loads((args.work / "main_names_counts.json").read_text(encoding="utf-8"))["commit"]
    result = {"status": "a check of main, nothing canonical", "commit": commit, "commit date": day_of(commit),
              **summary(there, judged, heads),
              "marks of the Explorer": {"marks": fates.total(), **{f: fates[f] for f in FATES}},
              "marks by name": {n: ordered(c) for n, c in sorted(marks.items(), key=lambda kv: (-kv[1].total(), kv[0])) if c.total() >= 20}}
    print(json.dumps(result, ensure_ascii=False, indent=1))
    wrong = {k: v for k, v in judged.items() if v[4] in WRONG}
    for key in random.Random(33).sample(sorted(wrong), min(args.list, len(wrong))):
        print(show(key, wrong[key]))
    if args.write:
        (DOCS / "namesakes_main.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        lines = defaultdict(list)
        for (book, pos, c, i), (u, _, chain, _, _, likely) in wrong.items():
            lines[book, pos, u["num"]].append([c, i, " ".join(chain[i][0].split()), chain[i][1], likely])
        with open(DOCS / "namesakes_main_units.jsonl", "w", encoding="utf-8", newline="\n") as handle:
            for (book, pos, num), found in lines.items():
                handle.write(json.dumps({"book": book, "pos": pos, "num": num, "wrong": found}, ensure_ascii=False, separators=(",", ":")) + "\n")
        lines = defaultdict(list)
        for (book, pos, c, i), found in sorted(followed.items()):
            lines[book, pos].append([c, i, *found])
        with open(DOCS / "namesakes_main_marks.jsonl", "w", encoding="utf-8", newline="\n") as handle:
            for (book, pos), found in lines.items():
                handle.write(json.dumps({"book": book, "pos": pos, "marks": found}, ensure_ascii=False, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
