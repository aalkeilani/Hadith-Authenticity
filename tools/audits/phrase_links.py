"""B15: links behind phrases that hold a name without opening with it, and behind pieces of sentences.  Read-only over data/.

The chain reader (fusion_v49e10.py) sometimes takes more than a name: «رجل يقال له ديسم», «من سمع أبا هريرة يقول»,
«أنه سمع جابرا», «لبس الحرير والديباج».  B13 (no_name.py) marks only phrases whose every word it knows.  Here are the rest.

    python tools/audits/written_names.py --work DIR --workers 12         (about 5 minutes, needs numpy and scipy)
    python tools/audits/phrase_links.py DIR/written_names.jsonl [--list] [--write]

Two groups of bound links that no earlier audit marks:
    «opens»   the phrase opens like «a man» and goes on (`holds_a_name` in no_name.py)
    «pieces»  its first word opens no entry of the biographies and follows no «son of» there (by-names such as «الأعمش» left out)
Every link was read by hand; the verdicts are in docs/proposals/phrase_links.tsv:
    name       someone is named, and the row is someone else (the likely row where it is clear)
    namesake   the row has the name, but another man is meant
    nobody     the words name nobody, and the row cannot be the one meant
    right      the row fits            open   the row could be the one meant, or I could not tell
The tool stops if the data hold a link that is not in the table, or the table one that is not in the data.
--write fills docs/proposals/phrase_links.json and phrase_links_units.jsonl (the first three verdicts, one line per hadith,
as in wrong_bindings_units.jsonl).  --list prints every link with its neighbours."""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from grandfather_links import marked_before as marked_by_four  # noqa: E402
from no_name import DOCS, ROOT, holds_a_name, no_name, words  # noqa: E402
from unnamed_entries import his_entry  # noqa: E402

TABLE = DOCS / "phrase_links.tsv"
FIELDS = ("group", "book", "pos", "chain", "link", "written", "row", "verdict", "likely")
WRONG = ("name", "namesake", "nobody")
OF = {"بن", "بنت", "ابو", "ابي", "ام"}
OPEN_NAMES = OF | {"ابن", "ابا", "ابنه", "عبد"}
# with «ال» only these open a piece of a sentence; the others are by-names and tribes
AL = set("الصلاه الاجتماع القراءه الممر المنبر الكلام الليله الحج الاناء الركعتين الصور اليتيم الثقات الاسلميه البيع".split())
# names in the accusative, and by-names without «ال»
NAMES = set("بندار غندر عارم شباب دحيم لوين مطرفا مجاهدا طاووسا جسر فليت عبيدا غالبا شبيبا مهاجرا سالما بشيرا رميح".split())


def bare(word):
    return word[2:] if word.startswith("ال") and len(word) > 4 else word


def name_words(headers):
    """The words that open an entry, or stand behind «son of», «father of» in one."""
    out = set(map(bare, OPEN_NAMES))
    for header in headers:
        ws = words(header.split(":", 1)[1] if ":" in header[:40] else header)
        out |= {bare(b) for a, b in zip([None, *ws], ws) if a is None or a in OF}
    return out


def group_of(written, known):
    """"opens", "pieces" or None (an ordinary name, or a phrase of B13)."""
    ws = words(written)
    if not ws or no_name(written):
        return None
    if holds_a_name(written):
        return "opens"
    first = ws[0]
    return "pieces" if bare(first) not in known and first not in NAMES and (first in AL or not first.startswith("ال")) else None


def marked_before():
    """The links B10 to B14 mark: {(book, pos, chain, link)}."""
    lines = (DOCS / "grandfather_links_units.jsonl").read_text(encoding="utf-8").splitlines()
    return marked_by_four() | {(r["book"], r["pos"], w[0], w[1]) for r in map(json.loads, lines) for w in r["wrong"]}


def find(units, known, before):
    """Every link of the two groups: key -> (group, chain)."""
    out = {}
    for r in units:
        for c, chain in enumerate(r["chains"]):
            for i, (written, uid, clamped) in enumerate(chain):
                key = (r["book"], r["pos"], c, i)
                if uid is not None and not clamped and key not in before and (group := group_of(written, known)):
                    out[key] = (group, chain)
    return out


def read_table(path=TABLE):
    """key -> {group, written, row, verdict, likely}."""
    head, *lines = path.read_text(encoding="utf-8").splitlines()
    if tuple(head.split("\t")) != FIELDS:
        raise ValueError(f"{path.name}: other columns than {FIELDS}")
    out = {}
    for line in lines:
        r = dict(zip(FIELDS, line.split("\t")))
        key = (r.pop("book"), *(int(r.pop(k)) for k in ("pos", "chain", "link")))
        out[key] = {**r, "row": int(r["row"]), "likely": int(r["likely"]) if r["likely"] else None}
    if len(out) != len(lines):
        raise ValueError(f"{path.name}: a link stands there twice")
    return out


def check(found, table):
    """Stops unless the table holds exactly the links of the data, with the same words and rows."""
    if set(found) != set(table):
        raise ValueError(f"not read: {sorted(set(found) - set(table))[:5]}; not in the data: {sorted(set(table) - set(found))[:5]}")
    for key, (group, chain) in found.items():
        written, uid, _ = chain[key[3]]
        t = table[key]
        if (t["group"], t["written"], t["row"]) != (group, " ".join(written.split()), uid):
            raise ValueError(f"{key}: the table has other words or another row")
        if t["verdict"] not in (*WRONG, "right", "open") or t["likely"] == uid or t["likely"] is not None and t["verdict"] not in WRONG[:2]:
            raise ValueError(f"{key}: verdict {t['verdict']}, likely {t['likely']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", type=Path)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    from wrong_bindings import scored_part, scores
    rows = (ROOT / "data" / "canonical" / "tahdhib_merged_v49ks.jsonl").read_text(encoding="utf-8").splitlines()
    headers = [" ".join((json.loads(line).get("header") or "").split()) for line in rows]
    found = find(map(json.loads, args.names.open(encoding="utf-8")), name_words(headers), marked_before() | his_entry())
    if args.list:
        for (book, pos, c, i), (group, chain) in found.items():
            print(f"{group}\t{book}@{pos}:{c}:{i} -> {chain[i][1]} [{headers[chain[i][1]][:55]}] |",
                  " < ".join(f"**{w}**" if k == i else w for k, (w, *_) in enumerate(chain)))
    table = read_table()
    check(found, table)
    fused = scores()
    count, books, lines, scored = Counter(), defaultdict(Counter), defaultdict(list), set()
    for key, (group, chain) in sorted(found.items()):
        book, pos, c, i = key
        t = table[key]
        count[f"{group}, {t['verdict']}"] += 1
        if t["verdict"] in WRONG:
            books[book]["links"] += 1
            count["likely row"] += t["likely"] is not None
            lines[book, pos].append([c, i, t["written"], t["likely"], [t["verdict"]]])
            if fused[book][pos] is not None and i in scored_part(chain):
                scored.add((book, pos))
    for book, pos in lines:
        books[book]["hadiths"] += 1
        books[book]["scored"] += (book, pos) in scored
    total = dict(sum(books.values(), Counter()))
    result = {"read": len(found), "total": total, "books": {b: dict(n) for b, n in books.items()}, "verdicts": dict(sorted(count.items()))}
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if args.write:
        (DOCS / "phrase_links.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        (DOCS / "phrase_links_units.jsonl").write_text("".join(
            json.dumps({"book": b, "pos": p, "wrong": w}, ensure_ascii=False) + "\n" for (b, p), w in lines.items()), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
