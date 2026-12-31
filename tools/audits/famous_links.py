"""B28: famous Companions of the stored chains who stand on a wrong row and carry no mark.  Read-only over data/.

    python tools/audits/written_names.py --work DIR --workers 12         (about 5 minutes, needs numpy and scipy)
    python tools/audits/famous_links.py DIR/written_names.jsonl [--list] [--write]

B24 (tools/chain_reader/famous.py) made a table of 117 famous Companions with their own rows and counted the last links of the
stored chains that go elsewhere.  This tool lists them, in three places of a chain:
    last     the last man of the chain
    on       the last man of the stored chain, but the text goes on with more names (B16)
    middle   with another man after him («ابن عمر عن حفصة»); never the first two links, where nobody met a Companion
Not every such link is wrong: «جابر» before «عامر» is al-Juʿfi, and a few Companions have two rows.  So each pair of name and
row was judged from the men beside it, and the verdicts stand in docs/proposals/famous_links.tsv.  For each pair the FIRST line that
fits a link counts:
    place       one of the three; empty for any          before   the name of the man before (the student): «a|b», «a*»; empty for any
    link        one link only, book@position:chain:link
    name        the row is someone else altogether       namesake   the name could be the row's, but another man is meant
    right       the row is the man meant, or a second row of the Companion             open   I could not tell
The tool stops if a link has no line, or a line fits another number of links than it says.
--write fills docs/proposals/famous_links.json and famous_links_units.jsonl (the first two verdicts, one line per hadith, as in
wrong_bindings_units.jsonl).  --list prints every link with its neighbours and its verdict.  Half a minute."""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools" / "audits"), str(ROOT / "tools" / "chain_reader"), str(ROOT / "explorer")]
import famous  # noqa: E402
import given_names as gn  # noqa: E402
import phrase_links as pl  # noqa: E402
from by_name_links import link_id, scored_with  # noqa: E402
from no_name import DOCS  # noqa: E402
from unnamed_entries import his_entry  # noqa: E402
from unnamed_rows import dump_lines, marked  # noqa: E402
from wrong_panel import FOLD, MARKS  # noqa: E402

TABLE = DOCS / "famous_links.tsv"
FIELDS = ("name", "row", "place", "before", "link", "links", "verdict", "likely")
PLACES = ("last", "on", "middle")
WRONG = ("name", "namesake")
SPELLING = {letter: to for letter, to in FOLD.items() if chr(letter) not in "ئؤ"}          # the table of Companions writes «عائشه ام المؤمنين»
EARLIER = (*gn.EARLIER, "given_names")


def plain(written):
    """The name as the table of Companions spells it.  Darimi, the Muwatta, Ibn Khuzayma and Ibn Hibban keep «ة» and «أ»; famous.plain
    alone does not see «أبو هريرة» there, so B24's counts for the stored chains lack such names in these four books."""
    return famous.plain(MARKS.sub("", written).translate(SPELLING))


def goes_on():
    """(book, position, chain) of the stored chains that stop before the text does (B16)."""
    lines = (DOCS / "short_chains_units.jsonl").read_text(encoding="utf-8").splitlines()
    return {(r["book"], r["pos"], s[0]) for r in map(json.loads, lines) for s in r["short"]}


def find(units, companions, before, going_on):
    """Every unmarked link of a famous name that is not on his own row: key -> (name, place, chain)."""
    out = {}
    for r in units:
        for c, chain in enumerate(r["chains"]):
            names = [plain(link[0]) for link in chain]
            for i, (_, uid, clamped) in enumerate(chain):
                key = (r["book"], r["pos"], c, i)
                if uid is None or clamped or key in before:
                    continue
                own = famous.own_row(names[:i + 1], companions)
                if own is not None and own != uid:
                    out[key] = (names[i], "middle" if i + 1 < len(chain) else "on" if key[:3] in going_on else "last", chain)
    return out


def read_table(path=TABLE):
    """(name, row) -> [(place, before, link, number of links, verdict, likely row or None)], in the order of the file."""
    head, *lines = path.read_text(encoding="utf-8").splitlines()
    if tuple(head.split("\t")) != FIELDS:
        raise ValueError(f"{path.name}: other columns than {FIELDS}")
    out = defaultdict(list)
    for name, row, place, before, link, links, verdict, likely in (line.split("\t") for line in lines):
        likely = int(likely) if likely else None
        if verdict not in (*WRONG, "right", "open") or place not in ("", *PLACES) or likely == int(row) or likely is not None and verdict not in WRONG:
            raise ValueError(f"{name} {row} {place} {before} {link}: verdict {verdict}, likely {likely}")
        out[name, int(row)].append((place, before, link, int(links), verdict, likely))
    return dict(out)


def judge(found, table):
    """key -> (verdict, likely row).  Stops unless every link has a line and every line its number of links."""
    out, used = {}, Counter()
    for key, (name, place, chain) in found.items():
        pair, student = (name, chain[key[3]][1]), plain(chain[key[3] - 1][0])
        n = next((n for n, (where, before, link, *_) in enumerate(table.get(pair, ()))
                  if where in ("", place) and link in ("", link_id(key)) and gn.fits(before, student)), None)
        if n is None:
            raise ValueError(f"not read: {link_id(key)} {pair} {place}")
        used[pair, n] += 1
        out[key] = table[pair][n][4:]
    other = [(pair, line, used[pair, n]) for pair, lines in table.items() for n, line in enumerate(lines) if used[pair, n] != line[3]]
    if other:
        raise ValueError(f"another number of links than in the table: {other[:5]}")
    return out


def report(verdicts, found, chains, fused, before):
    marks = {k: v for k, v in sorted(verdicts.items()) if v[0] in WRONG}
    scored, scored_before = scored_with(fused, marks, chains), scored_with(fused, before, chains)
    books, lines, pairs = defaultdict(Counter), defaultdict(list), defaultdict(Counter)
    for (book, pos, c, i), (verdict, likely) in marks.items():
        name, _, chain = found[book, pos, c, i]
        books[book]["links"] += 1
        pairs[f"{name} {chain[i][1]}"][str(likely)] += 1
        lines[book, pos].append([c, i, " ".join(chain[i][0].split()), likely, [verdict]])
    for unit in lines:
        books[unit[0]]["hadiths"] += 1
        books[unit[0]]["scored"] += unit in scored
    places = {p: Counter(verdicts[k][0] for k, (_, where, _) in found.items() if where == p) for p in PLACES}
    return lines, {"listed": len(found), "total": dict(sum(books.values(), Counter())),
                   "verdicts": dict(sorted(Counter(v for v, _ in verdicts.values()).items())),
                   "places": {p: dict(sorted(n.items())) for p, n in places.items()},
                   "likely row": sum(u is not None for _, u in marks.values()),
                   "scored with any marked link": {"before": len(scored_before), "now": len(scored_before | scored)},
                   "books": {b: dict(books[b]) for b in fused if b in books},
                   "pairs": {p: dict(c.most_common()) for p, c in sorted(pairs.items(), key=lambda kv: (-kv[1].total(), kv[0]))}}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", type=Path)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    from wrong_bindings import scores
    units = [json.loads(line) for line in args.names.read_text(encoding="utf-8").splitlines()]
    marks_before, fused = marked(EARLIER), scores()
    found = find(units, famous.read_table(), marks_before | set(pl.read_table()) | his_entry(), goes_on())
    verdicts = judge(found, read_table())
    if args.list:
        for key, (_, place, chain) in found.items():
            print(f"{verdicts[key][0]}\t{place}\t{link_id(key)} -> {chain[key[3]][1]} => {verdicts[key][1] or ''} |",
                  " < ".join(f"**{w}**" if k == key[3] else w for k, (w, *_) in enumerate(chain)))
    lines, result = report(verdicts, found, {(u["book"], u["pos"]): u["chains"] for u in units}, fused, marks_before)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if args.write:
        (DOCS / "famous_links.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        dump_lines(DOCS / "famous_links_units.jsonl", "wrong", lines)


if __name__ == "__main__":
    main()
