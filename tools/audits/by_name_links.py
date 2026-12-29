"""B18: by-names with «ال» («الشيباني», «المقبري», «الأنصاري») that no earlier audit marks.  Read-only over data/.

    python tools/audits/written_names.py --work DIR --workers 12         (about 5 minutes, needs numpy and scipy)
    python tools/audits/by_name_links.py DIR/written_names.jsonl [--list] [--write]

B11 (namesake_bindings.py) knows ten by-names by hand (`OWNER`), and asks them only after a chain's first link.  Its other
checks need the biographies to know another man of the name beside the neighbours, and those lists have gaps.  B15
(phrase_links.py) left by-names out.  So a link such as «الشيباني» -> Dahhak b. Makhlad has no mark, although Abu Ishaq is meant.

A by-name is a name whose first word has «ال» and opens no entry of the biographies, or stands in `ALSO` (some entry
does open with it).  Every pair of name and row was judged from the men beside it in all its chains; the verdicts are in
docs/proposals/by_name_links.tsv.  A line with a `link` (book@position:chain:link) overrules the line of its pair.
    namesake   another man is meant (the likely row where it is clear)      nobody   the words are no name
    right      the row fits                                                 open     it could be the one meant, or I could not tell
The tool stops if the data hold a pair that is not in the table, or another number of links than the table says.
--write fills docs/proposals/by_name_links.json and by_name_links_units.jsonl (the first two verdicts, one line per hadith,
as in wrong_bindings_units.jsonl).  --list prints every link with its neighbours and its verdict.  Half a minute."""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phrase_links as pl  # noqa: E402
from no_name import DOCS  # noqa: E402
from unnamed_entries import his_entry  # noqa: E402

TABLE = DOCS / "by_name_links.tsv"
FIELDS = ("name", "row", "link", "links", "verdict", "likely")
WRONG = ("namesake", "nobody")
# by-names that also open an entry, as Table.forms writes them (some lose their «ال» there)
ALSO = set("الاعرج التيمي الانصاري الزهري الاغر الخزاعي الطفاوي النخعي التميمي المقرئ الماجشون اجلح الصغاني اليشكري النجراني الدالاني "
           "المديني سعدي عبدي مكي حضرمي".split())
EARLIER = ("wrong_bindings", "namesake_bindings", "kin_words", "no_name", "grandfather_links", "phrase_links")


def is_by_name(name, known):
    first = name.split()[0] if name else ""
    return first in ALSO or first.startswith("ال") and pl.bare(first) not in known


def link_id(key):
    book, pos, chain, link = key
    return f"{book}@{pos}:{chain}:{link}"


def find(units, forms, known, before):
    """Every bound link behind a by-name: key -> (name, chain)."""
    out = {}
    for r in units:
        for c, chain in enumerate(r["chains"]):
            for i, (written, uid, clamped) in enumerate(chain):
                key = (r["book"], r["pos"], c, i)
                if uid is not None and not clamped and key not in before and is_by_name(name := forms(written)[0], known):
                    out[key] = (name, chain)
    return out


def read_table(path=TABLE):
    """(name, row, link or "") -> (number of links, verdict, likely row or None)."""
    head, *lines = path.read_text(encoding="utf-8").splitlines()
    if tuple(head.split("\t")) != FIELDS:
        raise ValueError(f"{path.name}: other columns than {FIELDS}")
    out = {}
    for name, row, link, links, verdict, likely in (line.split("\t") for line in lines):
        likely = int(likely) if likely else None
        if verdict not in (*WRONG, "right", "open") or likely == int(row) or likely is not None and verdict != "namesake":
            raise ValueError(f"{name} {row} {link}: verdict {verdict}, likely {likely}")
        out[name, int(row), link] = (int(links), verdict, likely)
    if len(out) != len(lines):
        raise ValueError(f"{path.name}: a line stands there twice")
    return out


def judge(found, table):
    """key -> (verdict, likely row).  Stops unless the table holds exactly the links of the data."""
    out, used = {}, Counter()
    for key, (name, chain) in found.items():
        pair = (name, chain[key[3]][1])
        line = next((t for t in ((*pair, link_id(key)), (*pair, "")) if t in table), None)
        if line is None:
            raise ValueError(f"not read: {link_id(key)} {pair}")
        used[line] += 1
        out[key] = table[line][1:]
    wrong = [t for t, (links, *_) in table.items() if used[t] != links]
    if wrong:
        raise ValueError(f"another number of links than in the table: {wrong[:5]}")
    return out


def scored_with(fused, links_of, chains):
    """The scored hadiths that use one of these links."""
    from wrong_bindings import scored_part
    return {(b, p) for b, p, c, i in links_of if fused[b][p] is not None and i in scored_part(chains[b, p][c])}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", type=Path)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    from wrong_bindings import load_table, scores
    rows, fused = load_table(), scores()
    units = [json.loads(line) for line in args.names.open(encoding="utf-8")]
    headers = [" ".join(h.split()) for h in rows.headers]
    found = find(units, rows.forms, pl.name_words(headers), pl.marked_before() | set(pl.read_table()) | his_entry())
    verdicts = judge(found, read_table())
    if args.list:
        for key, (name, chain) in found.items():
            print(f"{verdicts[key][0]}\t{link_id(key)} -> {chain[key[3]][1]} [{headers[chain[key[3]][1]][:55]}] => {verdicts[key][1] or ''} |",
                  " < ".join(f"**{w}**" if k == key[3] else w for k, (w, *_) in enumerate(chain)))
    marks = {k: v for k, v in sorted(verdicts.items()) if v[0] in WRONG}
    chains = {(u["book"], u["pos"]): u["chains"] for u in units}
    scored = scored_with(fused, marks, chains)
    earlier = {(r["book"], r["pos"], w[0], w[1]) for f in EARLIER for r in map(json.loads, (DOCS / f"{f}_units.jsonl").open(encoding="utf-8"))
               for w in r["wrong"]}
    before = scored_with(fused, earlier, chains)
    books, lines, names = defaultdict(Counter), defaultdict(list), defaultdict(Counter)
    for key, (verdict, likely) in verdicts.items():
        names[found[key][0]][verdict] += 1
    for (book, pos, c, i), (verdict, likely) in marks.items():
        books[book]["links"] += 1
        lines[book, pos].append([c, i, " ".join(chains[book, pos][c][i][0].split()), likely, [verdict]])
    for book, pos in lines:
        books[book]["hadiths"] += 1
        books[book]["scored"] += (book, pos) in scored
    result = {"read": len(found), "total": dict(sum(books.values(), Counter())), "verdicts": dict(sorted(Counter(v for v, _ in verdicts.values()).items())),
              "first links": sum(k[3] == 0 for k in marks), "likely row": sum(u is not None for _, u in marks.values()),
              "scored with any marked link": {"before": len(before), "now": len(before | scored)},
              "books": {b: dict(books[b]) for b in fused if b in books},
              "names": {n: dict(c) for n, c in sorted(names.items(), key=lambda kv: (-sum(kv[1][v] for v in WRONG), kv[0])) if any(c[v] for v in WRONG)}}
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if args.write:
        (DOCS / "by_name_links.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        (DOCS / "by_name_links_units.jsonl").write_text("".join(
            json.dumps({"book": b, "pos": p, "wrong": w}, ensure_ascii=False) + "\n" for (b, p), w in lines.items()), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
