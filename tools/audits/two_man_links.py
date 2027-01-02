"""B31, B37 and B42: which man do the chains mean where a row holds two?  Read-only over data/.

    python tools/audits/written_names.py --work DIR --workers 12         (about 5 minutes, needs numpy and scipy)
    python tools/audits/two_man_links.py DIR/written_names.jsonl [--list] [--write]

B26 (merged_biographies.py) found rows that hold a second man: his verdicts, or his whole entry.  This tool takes those rows and
the links to them that no earlier audit marks.  The names were judged from the men before and after in the chains, the most used
first (B31), then every pair of name and row with two links or more (B37), then the rest, and the rows B41 added (B42); the verdicts stand in docs/proposals/two_man_links.tsv.  For each pair of name and row the FIRST line that fits a link counts:
    book            one book only; empty for any
    before, after   the name of the man before (the student) and after (the teacher): «a|b», «a*», «^» and «$» for none
    link            one link only, book@position:chain:link
    right      the row's own man is meant
    second     the other man is meant, and his biography stands in this row; he has no row, or an empty one, of his own
    namesake   somebody else is meant (the likely row where the table has one)
    name       the written name cannot be the row's man at all (with the likely row, as above)
    open       I could not tell                         unread   this part of the pair was not judged
Only «namesake» and «name» are marked in the Explorer.  The tool stops if a link of a listed pair has no line, or a line fits
another number of links than it says.  Pairs that are not listed are counted as «not listed»:
none now, but merged_biographies.py can add rows, so run this tool again after it.  An empty name stands for «عن X», from which the cleaning leaves nothing: such links have a line each.
--write fills docs/proposals/two_man_links.json and two_man_links_units.jsonl (one line per hadith, as in
wrong_bindings_units.jsonl).  --list prints every listed link with its neighbours and its verdict.  Under a minute."""
import argparse
import json
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import given_names as gn  # noqa: E402
import merged_biographies as mb  # noqa: E402
import phrase_links as pl  # noqa: E402
from by_name_links import link_id  # noqa: E402
from no_name import DOCS  # noqa: E402
from unnamed_entries import his_entry  # noqa: E402
from unnamed_rows import dump_lines, marked  # noqa: E402

TABLE = DOCS / "two_man_links.tsv"
FIELDS = ("name", "row", "book", "before", "after", "link", "links", "verdict", "likely")
VERDICTS = (*gn.WRONG, "right", "second", "open", "unread")
EARLIER = (*gn.EARLIER, "given_names", "famous_links")


def rows_with_two(table):
    """The rows that hold another man's verdicts (B26) or join two men whom the edition numbers separately."""
    lines = (DOCS / "merged_biographies_rows.jsonl").read_text(encoding="utf-8").splitlines()
    rows = mb.Rows(mb.Book(*mb.cut_places()), table)
    return {json.loads(line)["uid"] for line in lines} | {uid for uid, joined in enumerate(rows.joined) if joined}


def find(units, forms, rows, before):
    """Every unmarked link to one of the rows: key -> (name, chain)."""
    return {key: (forms(chain[key[3]][0])[0], chain) for key, chain in gn.open_links(units, before) if chain[key[3]][1] in rows}


def read_table(path=TABLE):
    """(name, row) -> [(book, before, after, link, number of links, verdict, likely row or None)], in the order of the file."""
    head, *lines = path.read_text(encoding="utf-8").splitlines()
    if tuple(head.split("\t")) != FIELDS:
        raise ValueError(f"{path.name}: other columns than {FIELDS}")
    out = defaultdict(list)
    for name, row, book, before, after, link, links, verdict, likely in (line.split("\t") for line in lines):
        likely = int(likely) if likely else None
        if verdict not in VERDICTS or likely == int(row) or likely is not None and verdict not in gn.WRONG:
            raise ValueError(f"{name} {row} {before} {after} {link}: verdict {verdict}, likely {likely}")
        out[name, int(row)].append((book, before, after, link, int(links), verdict, likely))
    return dict(out)


def first_line(lines, key, chain):
    """The place of the first line that fits this link, or None."""
    a, b = gn.beside(chain, key[3])
    return next((n for n, (book, before, after, link, *_) in enumerate(lines)
                 if book in ("", key[0]) and link in ("", link_id(key)) and gn.fits(before, a) and gn.fits(after, b)), None)


def judge(found, table):
    """key -> (verdict, likely row) for the listed pairs.  Stops unless every link has a line and every line its number of links."""
    out, used = {}, Counter()
    for key, (name, chain) in found.items():
        pair = name, chain[key[3]][1]
        if pair not in table:
            continue
        n = first_line(table[pair], key, chain)
        if n is None:
            raise ValueError(f"not read: {link_id(key)} {pair}")
        used[pair, n] += 1
        out[key] = table[pair][n][5:]
    other = [(pair, line, used[pair, n]) for pair, lines in table.items() for n, line in enumerate(lines) if used[pair, n] != line[4]]
    if other:
        raise ValueError(f"another number of links than in the table: {other[:5]}")
    return out


def report(verdicts, found, chains, fused, before, rows):
    """gn.report for the listed links, with the rows and links that were not listed."""
    lines, result = gn.report(verdicts, {k: found[k] for k in verdicts}, chains, fused, before)
    mixed = defaultdict(set)
    for key, (verdict, _) in verdicts.items():
        mixed[found[key][1][key[3]][1]].add(verdict)
    more = {"rows with two men": len(rows), "of them with an unmarked link": len({c[k[3]][1] for k, (_, c) in found.items()}),
            "unmarked links": len(found), "rows listed": len(mixed), "links not listed": len(found) - len(verdicts),
            "rows by what their links mean": {"their own man only": sum(v == {"right"} for v in mixed.values()),
                                              "never their own man": sum("right" not in v and bool(v & {*gn.WRONG, "second"}) for v in mixed.values()),
                                              "both": sum("right" in v and bool(v & {*gn.WRONG, "second"}) for v in mixed.values())}}
    return lines, {**more, **result}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", type=Path)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    from wrong_bindings import load_table, scores
    units = [json.loads(line) for line in args.names.read_text(encoding="utf-8").splitlines()]
    before, rows = marked(EARLIER), rows_with_two(mb.neg.flag.read_jsonl(mb.neg.ce.FIT_INPUT))
    found = find(units, lru_cache(maxsize=None)(load_table().forms), rows, before | set(pl.read_table()) | his_entry())
    verdicts = judge(found, read_table())
    if args.list:
        for key, (verdict, likely) in verdicts.items():
            chain = found[key][1]
            print(f"{verdict}\t{link_id(key)} -> {chain[key[3]][1]} => {likely or ''} |",
                  " < ".join(f"**{w}**" if k == key[3] else w for k, (w, *_) in enumerate(chain)))
    lines, result = report(verdicts, found, {(u["book"], u["pos"]): u["chains"] for u in units}, scores(), before, rows)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if args.write:
        (DOCS / "two_man_links.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        dump_lines(DOCS / "two_man_links_units.jsonl", "wrong", lines)


if __name__ == "__main__":
    main()
