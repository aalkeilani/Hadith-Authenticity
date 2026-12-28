"""B17: marks of B10 on rows that are the entry for the very person the text names.  Read-only over data/.

The biographies end with entries for people a narrator does not name: «نافع مولى ابن عمر عن امرأة ابن عمر هي صفية بنت أبي عبيد».
In the table these are the rows 8140-8330 and 11008-11046, often ten people in one heading.  B10 (wrong_bindings.py) compares
the written name with the one the heading opens with, so «نافع < صفية بنت أبي عبيد» was called wrong, though the row is hers.

    python tools/audits/written_names.py --work DIR --workers 12         (about 5 minutes, needs numpy and scipy)
    python tools/audits/unnamed_entries.py DIR/written_names.jsonl [--list]

A link is a candidate if B10's check refuses its row, the row is one of these, and one part of the heading (split at «[]» and «•»)
opens with a name of the man before.  Every candidate was read by hand; the verdicts are in docs/proposals/unnamed_entries.tsv:
    right    that part is about the man before, and the person it stands for is the one written: B10 does not mark the link
    kept     someone else is meant: the mark stays
own_row is the person's own entry, where there is one.  The tool stops if the data hold a candidate that is not in the table, or
the table one that is not in the data.  wrong_bindings.py, namesake_bindings.py and phrase_links.py read `his_entry`."""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

DOCS = Path(__file__).resolve().parents[2] / "docs" / "proposals"
TABLE = DOCS / "unnamed_entries.tsv"
FIELDS = ("book", "pos", "chain", "link", "before", "written", "row", "verdict", "own_row", "why")
ROWS = (*range(8140, 8331), *range(11008, 11047))
SIGLA = re.compile(r"^[\s\-]*(?:\[?[ء-ي٤]{1,2}\]?\s+)*?(?=[ء-ي]{3})")          # the signs of the books before a name
OPENER_ENDS = re.compile(r"\s(?:عن|حدثني|حدثنا|قال|بلغني|أخبرني|سمعت)[\s:]|[.،]")


def read_table(path=TABLE):
    """key -> {before, written, row, verdict, own_row, why}."""
    head, *lines = path.read_text(encoding="utf-8").splitlines()
    if tuple(head.split("\t")) != FIELDS:
        raise ValueError(f"{path.name}: other columns than {FIELDS}")
    out = {}
    for line in lines:
        r = dict(zip(FIELDS, line.split("\t")))
        key = (r.pop("book"), *(int(r.pop(k)) for k in ("pos", "chain", "link")))
        if key in out or r["verdict"] not in ("right", "kept"):
            raise ValueError(f"{path.name}: {key} stands there twice, or has no verdict")
        out[key] = {**r, "row": int(r["row"]), "own_row": int(r["own_row"]) if r["own_row"] else None}
    return out


def his_entry(path=TABLE):
    """The links whose row is the entry for the person written: {(book, pos, chain, link)}."""
    return frozenset(k for k, r in read_table(path).items() if r["verdict"] == "right")


def openers(header):
    """The man each part of a heading opens with."""
    return [OPENER_ENDS.split(SIGLA.sub("", part))[0].strip() for part in re.split(r"\[\]|•", header)]


def find(units, table, units_of):
    """Every candidate: key -> (man before, written name, row)."""
    own = lambda text: {n for n, place in units_of(table.one_way(text)) if place == "own"}  # noqa: E731
    opened = {uid: set().union(*map(own, openers(table.headers[uid]))) for uid in ROWS}
    out = {}
    for unit in units:
        for c, chain in enumerate(unit["chains"]):
            for i, (written, uid, clamped) in enumerate(chain):
                if not i or clamped or uid not in opened or table.check(written, uid) != "other":
                    continue
                before = chain[i - 1][0]
                if any(n in opened[uid] for form in table.forms(before) for n, _ in units_of(form) if len(n) > 2):
                    out[unit["book"], unit["pos"], c, i] = (" ".join(before.split()), " ".join(written.split()), uid)
    return out


def check(found, table):
    """Stops unless the table holds exactly the candidates of the data, with the same words and rows."""
    if set(found) != set(table):
        raise ValueError(f"not read: {sorted(set(found) - set(table))[:5]}; not in the data: {sorted(set(table) - set(found))[:5]}")
    for key, link in found.items():
        if link != tuple(table[key][k] for k in ("before", "written", "row")):
            raise ValueError(f"{key}: the table has other words or another row")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", type=Path)
    ap.add_argument("--list", action="store_true", help="print the candidates as lines for the table, and do not check it")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    import wrong_bindings as wb                             # not at the top: it imports this module
    found = find(wb.run_a2.read_jsonl(args.names), wb.load_table(), wb.A2D.units)
    if args.list:
        for key, link in sorted(found.items()):
            print(*key, *link, sep="\t")
        return
    table = read_table()
    check(found, table)
    print(dict(Counter(r["verdict"] for r in table.values())))


if __name__ == "__main__":
    main()
