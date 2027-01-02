"""B38 and B43: names that fit their row only through the grandfather.  Read-only over data/.

    python tools/audits/written_names.py --work DIR --workers 12         (about 5 minutes, needs numpy and scipy)
    python tools/audits/skipped_father.py DIR/written_names.jsonl [--list] [--write]

B10 (wrong_bindings.py) accepts «Ahmad b. Maniʿ» for Ahmad b. al-Azhar b. Maniʿ, because people are often called after a
grandfather: Ahmad b. Hanbal is Ahmad b. Muhammad b. Hanbal.  More often another man is meant, whose father has that name.
This tool takes every link that no earlier audit marks or judges (B31, B37 and B42 judged the rows that hold two men) where the
father written is only a later ancestor in the row's heading.  Where another row opens with the same name and has that
father, the pair of name and row has a rival: those pairs with two links or more were judged first (B38), from the men before and
after in the chains, then the rest and the pairs without a rival (B43).  The verdicts stand in docs/proposals/skipped_father.tsv.  Its columns, the order of its lines and its
verdicts are those of two_man_links.tsv; «right» means here that the man is known by his grandfather's name.
«name» stands where the row's man has another first name (the row was found through a by-name or a word such as «his father»).
Pairs that are not listed are counted as «not listed»: none now.
--write fills docs/proposals/skipped_father.json and skipped_father_units.jsonl (one line per hadith, as in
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
import two_man_links as tm  # noqa: E402
from by_name_links import link_id  # noqa: E402
from no_name import DOCS  # noqa: E402
from unnamed_entries import his_entry  # noqa: E402
from unnamed_rows import dump_lines, marked  # noqa: E402
from wrong_bindings import A2D, load_table, scores  # noqa: E402

TABLE = DOCS / "skipped_father.tsv"
EARLIER = (*tm.EARLIER, "two_man_links")


def ancestors(texts):
    """(fathers, later ancestors) in the headings of a row.  A name after «بن» is a father unless another such name is just before it."""
    fathers, later = set(), set()
    for text in texts:
        previous = None
        for name, place in A2D.units(A2D.heading(text)):
            if place == "line":
                (later if previous == "line" else fathers).add(name)
            previous = place
    return frozenset(fathers), frozenset(later - fathers)


def own_and_father(name):
    """(first name, father) of a written name, or None where it has no father."""
    units = A2D.units(name)
    father = next((n for n, place in units if place == "line"), None)
    return (units[0][0], father) if father and units[0][1] == "own" else None


class Rows:
    """The rows by their first name and father."""

    def __init__(self, table):
        self.lines = [ancestors(texts) for texts in table.texts]
        self.by_father = defaultdict(set)
        for uid, (fathers, _) in enumerate(self.lines):
            if uid not in table.skip:
                for name in table.heads[uid]:
                    for father in fathers:
                        self.by_father[name, father].add(uid)

    def rivals(self, name, uid):
        """None where the father written is the row's father, or nowhere in it; else the other rows that have him as father."""
        written = own_and_father(name)
        if written is None or written[1] not in self.lines[uid][1]:
            return None
        return self.by_father.get(written, set()) - {uid}


def find(units, forms, rows, before):
    """Every unmarked link that fits through a later ancestor only -> (those with a rival, those without): key -> (name, chain)."""
    rivals, alone = {}, {}
    ask = lru_cache(maxsize=None)(rows.rivals)
    for key, chain in gn.open_links(units, before):
        written, uid, _ = chain[key[3]]
        name = forms(written)[0]
        others = ask(name, uid)
        if others is not None:
            (rivals if others else alone)[key] = (name, chain)
    return rivals, alone


def judged_before(units, forms, marks):
    """The links B31 and B37 looked at, whatever they found."""
    two = tm.rows_with_two(mb.neg.flag.read_jsonl(mb.neg.ce.FIT_INPUT))
    return set(tm.judge(tm.find(units, forms, two, marks), tm.read_table()))


def pairs_of(found):
    return Counter((name, chain[key[3]][1]) for key, (name, chain) in found.items())


def report(verdicts, rivals, alone, chains, fused, before):
    found = {**rivals, **alone}
    lines, result = gn.report(verdicts, {k: found[k] for k in verdicts}, chains, fused, before)
    listed = defaultdict(set)
    for key, (verdict, _) in verdicts.items():
        name, chain = found[key]
        listed[name, chain[key[3]][1]].add(verdict)
    more = {"links that fit through a later ancestor": len(rivals) + len(alone), "with a rival": len(rivals), "no rival": len(alone),
            "pairs with a rival": len(pairs_of(rivals)), "pairs without": len(pairs_of(alone)), "pairs listed": len(listed),
            "pairs by verdict": {"all right": sum(v == {"right"} for v in listed.values()), "all wrong": sum(v <= set(gn.WRONG) for v in listed.values()),
                                 "mixed or open": sum(v != {"right"} and not v <= set(gn.WRONG) for v in listed.values())},
            "wrong by rival": {"with a rival": sum(v[0] in gn.WRONG for k, v in verdicts.items() if k in rivals),
                               "without": sum(v[0] in gn.WRONG for k, v in verdicts.items() if k in alone)},
            "links not listed": len(found) - len(verdicts)}
    return lines, {**more, **result}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", type=Path)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    units = [json.loads(line) for line in args.names.read_text(encoding="utf-8").splitlines()]
    table, rest = load_table(), set(pl.read_table()) | his_entry()
    forms, marks = lru_cache(maxsize=None)(table.forms), marked(EARLIER)
    done = judged_before(units, forms, marked(tm.EARLIER) | rest)
    rivals, alone = find(units, forms, Rows(table), marks | rest | done)
    found = {**rivals, **alone}
    verdicts = tm.judge(found, tm.read_table(TABLE))
    if args.list:
        for key, (verdict, likely) in verdicts.items():
            chain = found[key][1]
            print(f"{verdict}\t{link_id(key)} -> {chain[key[3]][1]} => {'' if likely is None else likely} |",
                  " < ".join(f"**{w}**" if k == key[3] else w for k, (w, *_) in enumerate(chain)))
    lines, result = report(verdicts, rivals, alone, {(u["book"], u["pos"]): u["chains"] for u in units}, scores(), marks)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if args.write:
        (DOCS / "skipped_father.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        dump_lines(DOCS / "skipped_father_units.jsonl", "wrong", lines)


if __name__ == "__main__":
    main()
