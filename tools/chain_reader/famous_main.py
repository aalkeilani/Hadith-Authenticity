"""B29: the table of famous Companions (B24) against the stored chains of `main`.  Report only; read-only over data/.

    python tools/chain_reader/main_names.py --work DIR                     (the written names; numpy, scipy)
    python tools/chain_reader/famous_main.py --work DIR [--list N] [--write]      (a few seconds)

Which last men on `main` are not on the row of docs/proposals/chain_reader/famous_companions.tsv?  Only units whose chains
main_names.py reproduced exactly are used.  First every row of the table must have the same heading in the table of `main`, or the
tool stops.  A link that Ahmad's section heading chose is not judged by its name.
The verdicts on the others stand in famous_main.tsv, per name and row (and the man before, «a|b*»; the first line that fits counts):
    wrong        another man is meant than the row's: him of the table, or a namesake          missed   no row, although the man of the table is meant
    second row   another entry of the same Companion                  right   the row is right, the table is not          open   I could not tell
A pair without a line is counted as «not read».
--list N   prints N links of every kind at random, with all names of the chain, for reading by eye
--write    fills famous_main.json and famous_main_units.jsonl: {"book", "pos", "num", "last": [[chain, written, row, own row], ...]}"""
import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(Path(__file__).resolve().parent), str(ROOT / "tools" / "audits"), str(ROOT / "explorer")]
import famous  # noqa: E402
from famous_links import plain  # noqa: E402
from given_names import fits  # noqa: E402
from wrong_panel import FOLD, MARKS  # noqa: E402

KINDS = ("own row", "another row", "no row")
TABLE = famous.OUT / "famous_main.tsv"
FIELDS = ("name", "row", "own row", "before", "chains", "verdict", "note")
VERDICTS = ("wrong", "missed", "second row", "right", "open")
NOT_READ = "not read"


def table_of_main(folder):
    """The narrator table of `main`, and its headings folded as famous.headings does."""
    rows = [json.loads(line) for line in (folder / "tahdhib_merged_v49ks.jsonl").read_text(encoding="utf-8").splitlines()]
    return rows, [" ".join(MARKS.sub("", r.get("header") or "").translate(FOLD).split()) for r in rows]


def split_men(folder, verdicts):
    """The Companions with a second row there: the students that the graph of `main` gives to each of the two, and to both."""
    students = [set(json.loads(line)["students"]) for line in (folder / "graph_v49g2.jsonl").read_text(encoding="utf-8").splitlines()]
    pairs = sorted({(own, row) for (_, row, own), lines in verdicts.items() for line in lines if line[2] == "second row"})
    return [{"row": own, "second row": row, "students": [len(students[own]), len(students[row])], "in both": len(students[own] & students[row])} for own, row in pairs]


def is_father(name):
    return plain(name) == famous.FATHER or plain(name) in famous.SAME


def last_men(units, table):
    """(unit, chain number, chain, his row by the table, kind) of every chain that ends with a man of the table."""
    for u in units:
        for c, chain in enumerate(u["chains"]):
            if chain[-1][2]:
                continue
            own = famous.own_row([plain(link[0]) for link in chain], table)
            if own is not None:
                yield u, c, chain, own, KINDS[0] if chain[-1][1] == own else KINDS[2] if chain[-1][1] is None else KINDS[1]


def read_verdicts(path=TABLE):
    """(name, row or None, his row by the table) -> [(before, chains, verdict, note)], in the order of the file."""
    head, *lines = path.read_text(encoding="utf-8").splitlines()
    if tuple(head.split("\t")) != FIELDS:
        raise ValueError(f"{path.name}: other columns than {FIELDS}")
    out = defaultdict(list)
    for name, row, own, before, chains, verdict, note in (line.split("\t") for line in lines):
        if verdict not in VERDICTS or (verdict == "missed") > (row == "-"):
            raise ValueError(f"{name} {row}: verdict {verdict}")
        out[name, None if row == "-" else int(row), int(own)].append((before, int(chains), verdict, note))
    return dict(out)


def judge(found, verdicts):
    """The verdict of every link of `found`: the first line of its pair that fits the man before.  Stops when a line fits another number of chains than it says."""
    out, used = [], Counter()
    for _, _, chain, own, kind in found:
        pair = plain(chain[-1][0]), chain[-1][1], own
        n = None if kind == KINDS[0] else next((n for n, line in enumerate(verdicts.get(pair, ())) if fits(line[0], plain(chain[-2][0]))), None)
        used[pair, n] += 1
        out.append(None if kind == KINDS[0] else NOT_READ if n is None else verdicts[pair][n][2])
    other = [(pair, line, used[pair, n]) for pair, lines in verdicts.items() for n, line in enumerate(lines) if used[pair, n] != line[1]]
    if other:
        raise ValueError(f"another number of chains than in {TABLE.name}: {other[:8]}")
    return out


def show(u, c, chain, own):
    return f"{u['book']}@{u['pos']}:{c} -> {chain[-1][1]} (table {own}) | " + " < ".join(" ".join(link[0].split()) for link in chain)


def summary(found, verdicts, heads):
    count = lambda items: {k: n.get(k, 0) for n in [Counter(items)] for k in KINDS}  # noqa: E731
    men, pairs, books, scored = defaultdict(Counter), defaultdict(Counter), defaultdict(list), set()
    for (u, _, chain, own, kind), verdict in zip(found, verdicts):
        books[u["book"]].append(kind)
        if not is_father(chain[-1][0]):
            men[own][kind] += 1
        if kind != KINDS[0]:
            pairs[plain(chain[-1][0]), chain[-1][1], own][verdict] += 1
            if u["fused"] is not None:
                scored.add((u["book"], u["pos"]))
    off = {(u["book"], u["pos"]) for u, _, _, _, kind in found if kind != KINDS[0]}
    return {"last man": count(k for _, _, ch, _, k in found if not is_father(ch[-1][0])), "last man is «his father»": count(k for _, _, ch, _, k in found if is_father(ch[-1][0])),
            "hadiths with a last man off his row": len(off), "of them scored": len(scored), "verdicts": dict(Counter(v for v in verdicts if v).most_common()),
            "books": {b: count(ks) for b, ks in books.items()},
            "his row is a synthesis row (9831 and up)": count(k for _, _, _, own, k in found if own >= 9831),
            "men": [{"row": own, "heading": heads[own][:60], **{k: n.get(k, 0) for k in KINDS}} for own, n in sorted(men.items(), key=lambda kv: (-(kv[1].total() - kv[1][KINDS[0]]), -kv[1].total(), kv[0]))],
            "pairs": [{"name": name, "row": row, "heading": None if row is None else heads[row][:70], "own row": own, "chains": n.total(), "verdicts": dict(sorted(n.items()))}
                      for (name, row, own), n in sorted(pairs.items(), key=lambda kv: (-kv[1].total(), str(kv[0])))]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--work", required=True, type=Path)
    ap.add_argument("--list", type=int, default=0)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    rows, heads = table_of_main(args.work / "stage")
    table = famous.read_table(heads=heads)                    # stops if a heading does not fit
    here = famous.headings()
    listed = sorted({line[0] for lines in table.values() for line in lines})
    units = [json.loads(line) for line in (args.work / "main_names.jsonl").read_text(encoding="utf-8").splitlines()]
    replay = json.loads((args.work / "main_names_counts.json").read_text(encoding="utf-8"))
    found = list(last_men(units, table))
    result = {"status": "a check of main, nothing canonical", "commit": replay["commit"], "replay": replay["books"],
              "rows of the table": {"rows": len(listed), "same heading as here": sum(heads[r] == here[r] for r in listed), "merged into another": sum(rows[r].get("merged_into") is not None for r in listed)},
              "chains read": sum(len(u["chains"]) for u in units), **summary(found, judge(found, read_verdicts()), heads), "split men": split_men(args.work / "stage", read_verdicts())}
    print(json.dumps({k: v if k not in ("men", "pairs") else v[:60] for k, v in result.items()}, ensure_ascii=False, indent=1))
    if args.list:
        for kind in KINDS:
            part = [f for f in found if f[4] == kind]
            print(f"\n== {kind}")
            for f in random.Random(29).sample(part, min(args.list, len(part))):
                print(show(*f[:4]))
    if args.write:
        (famous.OUT / "famous_main.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        lines = defaultdict(list)
        for u, c, chain, own, kind in found:
            if kind != KINDS[0]:
                lines[u["book"], u["pos"], u["num"]].append([c, " ".join(chain[-1][0].split()), chain[-1][1], own])
        with open(famous.OUT / "famous_main_units.jsonl", "w", encoding="utf-8", newline="\n") as handle:
            for (book, pos, num), last in lines.items():
                handle.write(json.dumps({"book": book, "pos": pos, "num": num, "last": last}, ensure_ascii=False, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
