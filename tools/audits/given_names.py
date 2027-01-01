"""B23, B27, B32, B39 and B44: one-word given names («الأسود», «الحكم», «أيوب») that go to a wrong man of that name.  Read-only over data/.

    python tools/audits/written_names.py --work DIR --workers 12         (about 5 minutes, needs numpy and scipy)
    python tools/audits/given_names.py DIR/written_names.jsonl [--late] [--list] [--write]

B11 (namesake_bindings.py) leaves a bare given name alone when the biographies know the man beside one neighbour only, and
B18 (by_name_links.py) took by-names only.  So «إبراهيم عن الأسود» goes to a man who died in 208, without a mark.

--late prints where to look: unmarked links behind a one-word name whose man lived two generations or more after the man who
is said to have heard him.  That is a question, not a verdict: in about half of them the *student* is the wrong row.
B27 added men of the same or the next generation («يحيى» for Ibn Ma'in), which no such question finds.
B32 added «سفيان» (al-Dhahabi's rule, Siyar 7:465-466: an old student who says only «Sufyan» means al-Thawri), «هشام», «عائشة» and part of «سعيد».
B39 added «علي» (a Companion at the end of a chain, a collector's teacher at its start), «يزيد», «عطاء», «عاصم» and «حجاج».
B44 read the text behind the «سفيان» and «هشام» that B32 left, and the usual rows of B39's names.
The pairs of name and row that proved wrong there, or beside them, were read from the men before and after in all their
chains.  The verdicts are in docs/proposals/given_names.tsv.  For each pair the FIRST line that fits a link counts:
    before, after   the name of the man before (the student) and after (the teacher): «a|b», «a*» for names that open so,
                    «^» and «$» for none; empty for any
    link            one link only, book@position:chain:link
    namesake   another man is meant (the likely row where it is clear)      right    the row fits
    name       the row is someone else altogether: «his father» or «ʿAʾisha» bound to a stranger (with the likely row, as above)
    open       I could not tell                                             unread   not judged: this part of the pair was not read
Last come the by-names of B11 as a chain's first link (`OWNER`), which B11 does not ask.
The tool stops if a link of a listed pair has no line, or a line fits another number of links than it says.
--write fills docs/proposals/given_names.json and given_names_units.jsonl (the first verdict, one line per hadith, as in
wrong_bindings_units.jsonl).  --list prints every link with its neighbours and its verdict.  Half a minute."""
import argparse
import json
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phrase_links as pl  # noqa: E402
from by_name_links import is_by_name, link_id, scored_with  # noqa: E402
from no_name import DOCS, words  # noqa: E402
from unnamed_entries import his_entry  # noqa: E402
from unnamed_rows import EARLIER as BEFORE_B22, ROWS as UNNAMED_ROWS, dump_lines, marked  # noqa: E402

TABLE = DOCS / "given_names.tsv"
FIELDS = ("name", "row", "before", "after", "link", "links", "verdict", "likely")
WRONG = ("namesake", "name")
VERDICTS = (*WRONG, "right", "open", "unread")
EARLIER = (*BEFORE_B22, "unnamed_rows")
FIRST = {"ابو عوانه", "ابن ابي مليكه", "ابن شهاب"}            # by-names of B11 without «ال», as a chain's first link
KIN = {"ابيه", "ابي", "ابوه", "جده", "جدي", "ابن", "عمه", "عمي", "امه"}      # looked up by another rule, or no name


@lru_cache(maxsize=None)
def fold(written):
    return " ".join(words(written))


def beside(chain, i):
    """The names before and after a link, spelling folded; «^» and «$» at the ends."""
    return fold(chain[i - 1][0]) if i else "^", fold(chain[i + 1][0]) if i + 1 < len(chain) else "$"


def fits(rule, name):
    """Does the name stand in the rule, «a|b*»?"""
    return not rule or any(name == r or r.endswith("*") and name.startswith(r[:-1]) for r in rule.split("|"))


def open_links(units, before):
    """Every bound link that no audit marks: (key, chain)."""
    for r in units:
        for c, chain in enumerate(r["chains"]):
            for i, (_, uid, clamped) in enumerate(chain):
                key = (r["book"], r["pos"], c, i)
                if uid is not None and not clamped and uid not in UNNAMED_ROWS and key not in before:
                    yield key, chain


def find(units, forms, pairs, before):
    """Every unmarked link of the listed pairs: key -> (name, chain)."""
    out = {}
    for key, chain in open_links(units, before):
        written, uid, _ = chain[key[3]]
        name = forms(written)[0]
        if (name, uid) in pairs and (key[3] == 0 or name not in FIRST):
            out[key] = (name, chain)
    return out


def read_table(path=TABLE):
    """(name, row) -> [(before, after, link, number of links, verdict, likely row or None)], in the order of the file."""
    head, *lines = path.read_text(encoding="utf-8").splitlines()
    if tuple(head.split("\t")) != FIELDS:
        raise ValueError(f"{path.name}: other columns than {FIELDS}")
    if len(set(lines)) != len(lines):
        raise ValueError(f"{path.name}: a line stands there twice")
    out = defaultdict(list)
    for name, row, before, after, link, links, verdict, likely in (line.split("\t") for line in lines):
        likely = int(likely) if likely else None
        if verdict not in VERDICTS or likely == int(row) or likely is not None and verdict not in WRONG:
            raise ValueError(f"{name} {row} {before} {after} {link}: verdict {verdict}, likely {likely}")
        out[name, int(row)].append((before, after, link, int(links), verdict, likely))
    return dict(out)


def judge(found, table):
    """key -> (verdict, likely row).  Stops unless every link has a line and every line its number of links."""
    out, used = {}, Counter()
    for key, (name, chain) in found.items():
        pair, (a, b) = (name, chain[key[3]][1]), beside(chain, key[3])
        n = next((n for n, (before, after, link, *_) in enumerate(table[pair])
                  if (not link or link == link_id(key)) and fits(before, a) and fits(after, b)), None)
        if n is None:
            raise ValueError(f"not read: {link_id(key)} {pair}")
        used[pair, n] += 1
        out[key] = table[pair][n][4:]
    wrong = [(pair, line, used[pair, n]) for pair, lines in table.items() for n, line in enumerate(lines) if used[pair, n] != line[3]]
    if wrong:
        raise ValueError(f"another number of links than in the table: {wrong[:5]}")
    return out


def generations_after(uid, student, generation, death):
    """How many generations the bound man lived after his student, by the Taqrib or by their deaths; None when unknown."""
    for facts, years in ((generation, 1), (death, 25)):
        if facts[uid] is not None and facts[student] is not None:
            return (facts[uid] - facts[student]) / years
    return None


def late(units, forms, known, before, generation, death):
    """The question that found the pairs: (name, row) -> number of unmarked links with a man two generations too late."""
    out = Counter()
    for key, chain in open_links(units, before):
        written, uid, _ = chain[key[3]]
        student = chain[key[3] - 1][1] if key[3] else None
        name = forms(written)[0]
        if student is None or len(name.split()) != 1 or name in KIN or is_by_name(name, known):
            continue
        if (generations_after(uid, student, generation, death) or 0) >= 2:
            out[name, uid] += 1
    return out


def report(verdicts, found, chains, fused, before):
    marks = {k: v for k, v in sorted(verdicts.items()) if v[0] in WRONG}
    scored, scored_before = scored_with(fused, marks, chains), scored_with(fused, before, chains)
    books, lines, pairs = defaultdict(Counter), defaultdict(list), defaultdict(Counter)
    for (book, pos, c, i), (verdict, likely) in marks.items():
        name, chain = found[book, pos, c, i]
        books[book]["links"] += 1
        pairs[f"{name} {chain[i][1]}"][str(likely)] += 1
        lines[book, pos].append([c, i, " ".join(chain[i][0].split()), likely, [verdict]])
    for unit in lines:
        books[unit[0]]["hadiths"] += 1
        books[unit[0]]["scored"] += unit in scored
    return lines, {"listed": len(found), "total": dict(sum(books.values(), Counter())),
                   "verdicts": dict(sorted(Counter(v for v, _ in verdicts.values()).items())),
                   "first links": sum(k[3] == 0 for k in marks), "likely row": sum(u is not None for _, u in marks.values()),
                   "scored with any marked link": {"before": len(scored_before), "now": len(scored_before | scored)},
                   "books": {b: dict(books[b]) for b in fused if b in books},
                   "pairs": {p: dict(c.most_common()) for p, c in sorted(pairs.items(), key=lambda kv: (-kv[1].total(), kv[0]))}}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", type=Path)
    ap.add_argument("--late", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    from wrong_bindings import load_table, scores
    units = [json.loads(line) for line in args.names.read_text(encoding="utf-8").splitlines()]
    marks_before = marked(EARLIER)
    before = marks_before | set(pl.read_table()) | his_entry()
    if args.late:
        from namesake_bindings import load_judge
        people = load_judge()
        headers = [" ".join(h.split()) for h in people.table.headers]
        asked = late(units, lru_cache(maxsize=None)(people.table.forms), pl.name_words(headers), before, people.generation, people.death)
        print("too late:", asked.total(), "links,", len(asked), "pairs")
        for (name, uid), n in asked.most_common():
            print(f"{n}\t{name} -> {uid} [{headers[uid][:60]}]")
        return
    rows, fused, table = load_table(), scores(), read_table()
    found = find(units, lru_cache(maxsize=None)(rows.forms), table, before)
    verdicts = judge(found, table)
    if args.list:
        for key, (name, chain) in found.items():
            print(f"{verdicts[key][0]}\t{link_id(key)} -> {chain[key[3]][1]} => {verdicts[key][1] or ''} |",
                  " < ".join(f"**{w}**" if k == key[3] else w for k, (w, *_) in enumerate(chain)))
    lines, result = report(verdicts, found, {(u["book"], u["pos"]): u["chains"] for u in units}, fused, marks_before)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if args.write:
        (DOCS / "given_names.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        dump_lines(DOCS / "given_names_units.jsonl", "wrong", lines)


if __name__ == "__main__":
    main()
