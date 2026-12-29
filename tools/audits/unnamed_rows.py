"""B22: ordinary names that the engine linked to an entry for unnamed people.  Read-only over data/.

    python tools/audits/written_names.py --work DIR --workers 12         (about 5 minutes, needs numpy and scipy)
    python tools/audits/unnamed_rows.py DIR/written_names.jsonl [--list] [--write]

The biographies end with entries for people a narrator leaves unnamed: «عطاء بن يسار عن بعض الصحابة … هو أبو هريرة».  In the
table these are the rows 8141-8316 and 11010-11046 (`SHARED`; 11021-11028 are ordinary entries).  Each opens with the narrator
who does not name his source, so «عطاء بن يسار» fits and B10 (wrong_bindings.py) lets the link pass, although he has a row of his own.

Here is every link to these rows that no earlier audit marks.  The verdicts are in docs/proposals/unnamed_rows.tsv, one line for a
name and row; a line with a `link` (book@position:chain:link) overrules it.  Groups of up to 65 links were read link by link; for the
three bigger ones the name leaves no choice, and the men before and a sample were read.
    name       the row is someone else (the likely row where it is clear)
    self       the row opens with this person, but is about the people he does not name (the likely row is his own)
    namesake   the name could fit the row, but another person is meant
    nobody     the words name nobody                kin       a word of kinship, looked up as a name
    entry      the row is the entry for this person, unnamed by the man before (`likely`: the person's own row)
    only       the row opens with this person, and the table has no row of his own for him
    open       I could not tell
The first five are marks, the last three get a note in the Explorer.  The 21 links of B17 (unnamed_entries.tsv) get one too.
The tool stops if the data hold a pair that is not in the table, or another number of links than the table says.
--write fills docs/proposals/unnamed_rows.json, unnamed_rows_units.jsonl (marks, as in wrong_bindings_units.jsonl) and
unnamed_rows_notes.jsonl.  --list prints every link with its neighbours and its verdict.  Half a minute."""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from by_name_links import EARLIER as BEFORE_B18, judge, link_id, scored_with  # noqa: E402
from no_name import DOCS  # noqa: E402
from unnamed_entries import read_table as entries_of_b17  # noqa: E402

TABLE = DOCS / "unnamed_rows.tsv"
FIELDS = ("name", "row", "link", "links", "verdict", "likely")
MARKS = ("name", "self", "namesake", "nobody", "kin")
NOTES = ("entry", "only", "open")
EARLIER = (*BEFORE_B18, "by_name_links")
SHARED = frozenset((*range(8141, 8317), *range(11010, 11021), *range(11029, 11047)))      # the same in both app.js files (`sharedRow`)
ROWS = SHARED | {8140, 11008, 11009}                      # B17 counted these with them: a list of by-names, two ordinary entries
LEAD = re.compile(r"^\s*(?:عن|قال)\s+")                   # «عن ابي هريره»: the reader kept the link word


def label(written, forms):
    """The name behind a link, as the table writes it."""
    return forms(LEAD.sub("", written))[0] or " ".join(written.split())


def marked(files=EARLIER):
    """The links that earlier audits mark: {(book, pos, chain, link)}."""
    return {(r["book"], r["pos"], w[0], w[1]) for f in files for r in map(json.loads, (DOCS / f"{f}_units.jsonl").read_text(encoding="utf-8").splitlines())
            for w in r["wrong"]}


def find(units, forms, before):
    """Every unmarked link to one of the rows: key -> (name, chain)."""
    out = {}
    for r in units:
        for c, chain in enumerate(r["chains"]):
            for i, (written, uid, clamped) in enumerate(chain):
                key = (r["book"], r["pos"], c, i)
                if uid in ROWS and not clamped and key not in before:
                    out[key] = (label(written, forms), chain)
    return out


def read_table(path=TABLE):
    """(name, row, link or "") -> (number of links, verdict, likely row or None)."""
    head, *lines = path.read_text(encoding="utf-8").splitlines()
    if tuple(head.split("\t")) != FIELDS:
        raise ValueError(f"{path.name}: other columns than {FIELDS}")
    out = {}
    for name, row, link, links, verdict, likely in (line.split("\t") for line in lines):
        likely = int(likely) if likely else None
        if verdict not in MARKS + NOTES or likely in SHARED or likely is not None and verdict not in ("name", "self", "namesake", "entry"):
            raise ValueError(f"{name} {row} {link}: verdict {verdict}, likely {likely}")
        out[name, int(row), link] = (int(links), verdict, likely)
    if len(out) != len(lines):
        raise ValueError(f"{path.name}: a line stands there twice")
    return out


def dump_lines(path, field, lines):
    path.write_text("".join(json.dumps({"book": b, "pos": p, field: w}, ensure_ascii=False) + "\n" for (b, p), w in sorted(lines.items())),
                    encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", type=Path)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    from wrong_bindings import load_table, scores
    rows, fused = load_table(), scores()
    units = [json.loads(line) for line in args.names.read_text(encoding="utf-8").splitlines()]
    b17 = {k: ("entry", r["own_row"] if r["own_row"] not in SHARED else None) for k, r in entries_of_b17().items() if r["verdict"] == "right"}
    before = marked()
    found = find(units, rows.forms, before | set(b17))
    verdicts = judge(found, read_table())
    if args.list:
        for key, (name, chain) in found.items():
            print(f"{verdicts[key][0]}\t{link_id(key)} -> {chain[key[3]][1]} => {verdicts[key][1] or ''} |",
                  " < ".join(f"**{w}**" if k == key[3] else w for k, (w, *_) in enumerate(chain)))
    marks = {k: v for k, v in sorted(verdicts.items()) if v[0] in MARKS}
    notes = {k: v for k, v in sorted((verdicts | b17).items()) if v[0] in NOTES}
    chains = {(u["book"], u["pos"]): u["chains"] for u in units}
    scored, scored_before = scored_with(fused, marks, chains), scored_with(fused, before, chains)
    books, mark_lines, note_lines, pairs = defaultdict(Counter), defaultdict(list), defaultdict(list), defaultdict(Counter)
    for (book, pos, c, i), (verdict, likely) in marks.items():
        name, chain = found[book, pos, c, i]
        books[book]["links"] += 1
        pairs[chain[i][1]][name] += 1
        mark_lines[book, pos].append([c, i, " ".join(chain[i][0].split()), likely, [verdict]])
    for (book, pos, c, i), (verdict, own) in notes.items():
        note_lines[book, pos].append([c, i, " ".join(chains[book, pos][c][i][0].split()), verdict, own])
    for book, pos in mark_lines:
        books[book]["hadiths"] += 1
        books[book]["scored"] += (book, pos) in scored
    result = {"read": len(found), "total": dict(sum(books.values(), Counter())), "verdicts": dict(sorted(Counter(v for v, _ in verdicts.values()).items())),
              "likely row": sum(u is not None for _, u in marks.values()), "notes": len(notes), "notes from B17": len(b17),
              "scored with any marked link": {"before": len(scored_before), "now": len(scored_before | scored)},
              "books": {b: dict(books[b]) for b in fused if b in books},
              "rows": {str(u): dict(names.most_common(4)) for u, names in sorted(pairs.items(), key=lambda kv: (-kv[1].total(), kv[0]))[:12]}}
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if args.write:
        (DOCS / "unnamed_rows.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        dump_lines(DOCS / "unnamed_rows_units.jsonl", "wrong", mark_lines)
        dump_lines(DOCS / "unnamed_rows_notes.jsonl", "notes", note_lines)


if __name__ == "__main__":
    main()
