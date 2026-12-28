"""B10: how many links of a chain go to a man the written name cannot be?  Read-only, no rescoring.

    python tools/audits/written_names.py --work DIR            (once; the names behind the stored links)
    python tools/audits/wrong_bindings.py DIR/written_names.jsonl [--write] [--gold dev dev2] [--sample N]

The judgement is `name_check` of collaboration/claude_inbox/round-A2d/a2_classify.py (D4).  The Six Books and
Ahmad are cut by a rougher name reader than the four books of D4, so a written name is first cleaned here:
speech words at its end, «يعني» and «هو», and two men joined by «و» (wrong only if neither fits).
21 links whose row is the entry for the person written, though it opens with another man, count as fitting (B17,
unnamed_entries.py).
Stdlib only."""
import argparse
import functools
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "a2"))
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import run_a2  # noqa: E402
from companion_effect import used_part  # noqa: E402
from unnamed_entries import his_entry  # noqa: E402

A2D = run_a2.load(ROOT / "collaboration" / "claude_inbox" / "round-A2d" / "a2_classify.py")
A2D.units = functools.lru_cache(maxsize=None)(A2D.units)          # this copy only: a heading is read many times
A2D.heading = functools.lru_cache(maxsize=None)(A2D.heading)
CANON = ROOT / "data" / "canonical"
OUT = ROOT / "docs" / "proposals"
SCORED = ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json")
# where the name proper ends and the report or a remark begins
END = re.compile(r"\s(?:و?قالا?|و?قالت|و?قالوا|يقول|تقول|انه|انها|انهما|ان|رضي|رضوان|رحمه|عليه|عليهما|في|كلاهما|كلهم|جميعا|"
                 r"و?اللفظ|و?هذا|بهذا|نحوه|مثله|يرفعه|يبلغ|كان|كانت|بمكه|بالكوفه|بالبصره|قراءه|املاء|غير|من|عن)(?=[\s:]|$).*|\s-\s.*|[﵀-﵏ﷺ«\"“:(].*")
# «... روى له أبو داود. - ع: إسماعيل بن جعفر»: the end of one entry and the heading of the next in one row
NEXT_ENTRY = re.compile(r"\s-\s*(?:(?:خت|بخ|مد|تم|سي|عس|فق|قد|خد|كن|مق|[عخمدتسقلرصف٤])\s*)+:\s*(?=[ء-ي])")
REMARK = re.compile(r"(?<=\s)(?:يعني|و?هو|و?هي|و?اسمه|المعني)(?=\s|$)")


class Table:
    """The narrator rows, with the names each heading gives."""

    def __init__(self, headers, skip=(), broken=()):
        """skip: rows that are no man.  broken: rows whose heading is not their man's (never judged)."""
        self.headers, self.skip, self.broken = headers, set(skip), set(broken)
        self.article = self._both_ways(headers)
        self.texts = [self._texts(h) for h in headers]            # the heading, or the two headings of a row
        self.places = [self._places(t) for t in self.texts]
        self.by_name = {"own": defaultdict(set), "line": defaultdict(set)}
        for uid, places in enumerate(self.places):
            if uid not in self.skip:
                for place in ("own", "line"):
                    for name in places[place]:
                        self.by_name[place][name].add(uid)
        self.heads = [set().union(*map(self._head, t)) for t in self.texts]
        self.uses = Counter(n for head in self.heads for n in head)      # how many rows open with this name
        self.check = functools.lru_cache(maxsize=None)(self._check)
        self.fitting = functools.lru_cache(maxsize=None)(self._fitting)
        self.forms = functools.lru_cache(maxsize=None)(self._forms)

    def _both_ways(self, headers):
        """Given names that also occur with «ال», as «ليث بن سعد» for «الليث بن سعد»: they are one name."""
        given = {n for h in headers for n in self._head(h)}
        used = {n for h in headers for n, _ in A2D.units(A2D.heading(h or ""))}
        both = sorted(n[2:] for n in used if n.startswith("ال") and n[2:] in given and len(n) > 4)
        return re.compile(r"(?<![ء-ي])ال(%s)(?![ء-ي])" % "|".join(both)) if both else re.compile(r"(?!)()")

    def one_way(self, text):
        return self.article.sub(r"\1", A2D.a2b.norm(text or ""))

    def _texts(self, header):
        text = self.one_way(header)
        second = NEXT_ENTRY.search(text)
        return [text, text[second.end():]] if second and not re.match(r"\s*[٠-٩\d]", text) else [text]

    @staticmethod
    def _places(texts):
        out = {"own": set(), "line": set(), "other": set()}
        for text in texts:
            for name, place in A2D.units(A2D.heading(text)):
                out[place].add(name)
        return out

    @staticmethod
    def _head(header):
        """The names a heading opens with, before the first «بن» or remark, without the sigla of the books."""
        out = []
        for name, place in A2D.units(A2D.heading(header or "")):
            if place != "own":
                break
            if len(name) > 2:
                out.append(name)
        return set(out[:1]) | {n for n in out if n.startswith(("ابو ", "ام "))}

    def _forms(self, written):
        """The written name, cleaned; two forms when two men are joined by «و»."""
        name = " ".join(REMARK.sub("", END.sub("", " " + self.one_way(written) + " ")).split())
        words = name.split()
        for i, w in enumerate(words):
            joined = i and w.startswith("و") and len(w) > 2 and words[i - 1] not in A2D.SON | A2D.FATHER_OF | A2D.MOTHER_OF
            if joined and (self.uses[w[1:]] > self.uses[w] or w[1:] in A2D.SON | A2D.FATHER_OF
                           or not self._is_name(w) and self._is_name(w[1:])):
                return (" ".join(words[:i]), *self._forms(" ".join([w[1:], *words[i + 1:]])))
        return (name,)

    def _is_name(self, word):
        return word in self.by_name["own"] or word in self.by_name["line"]

    def _check(self, written, uid):
        """-> 'fits' | 'other' | None, for a whole written link."""
        if uid in self.broken:
            return None
        found = [A2D.name_check(form, text) for form in self.forms(written) if form for text in self.texts[uid]]
        return "fits" if "fits" in found else None if None in found or not found else "other"

    def kind(self, written, uid):
        """How a wrong row holds the written name: his own (then the father differs), an ancestor's, another person's, not at all."""
        firsts = [u[0][0] for form in self.forms(written) if (u := A2D.units(form))]
        places = self.places[uid]
        for place, label in (("own", "same name, other father"), ("line", "ancestor"), ("other", "other person")):
            if any(n in places[place] for n in firsts):
                return label
        rest = {n for n, _ in A2D.units(self.one_way(self.headers[uid]))}
        return "named later in the entry" if any(n in rest for n in firsts) else "name not there"

    def _fitting(self, written):
        """Every row the written name can be (one man only; joined names are left out)."""
        forms = self.forms(written)
        names = A2D.units(forms[0]) if len(forms) == 1 else []
        if not names:
            return frozenset()
        first, place = names[0]
        found = self.by_name["own"].get(first, set())
        if place == "line":
            found = found | self.by_name["line"].get(first, set())
        elif self.uses[first] and not first.startswith("ال"):      # a given name must open the heading, not come up in a remark
            found = {u for u in found if first in self.heads[u]}
        fathers = [n for n, where in names[place == "line":] if where == "line"][:2]
        return frozenset(u for u in found if self.check(written, u) == "fits" and all(n in self.places[u]["line"] for n in fathers))


def neighbours():
    """row -> (his teachers, his students) in the graph."""
    teachers, students = defaultdict(set), defaultdict(set)
    for g in run_a2.read_jsonl(CANON / "graph_v49g2.jsonl"):
        for t in g.get("teachers", []):
            teachers[g["row"]].add(t)
            students[t].add(g["row"])
    return teachers, students


def right_row(table, chain, i, graph):
    """-> (row, how) when one row only can be meant: by the name alone, or among the known teachers of the man
    before and students of the man after (rows that both links support come first)."""
    fits = table.fitting(chain[i][0])
    if len(fits) == 1:
        return next(iter(fits)), "name"
    teachers, students = graph
    good = lambda j: 0 <= j < len(chain) and chain[j][1] is not None and table.check(*chain[j][:2]) == "fits"  # noqa: E731
    near = [fits & known for known in ([teachers[chain[i - 1][1]]] if good(i - 1) else [])
            + ([students[chain[i + 1][1]]] if good(i + 1) else [])]
    both = set.intersection(*map(set, near)) if near else set()
    either = set().union(*near)
    for found in (both, either):
        if len(found) == 1:
            return next(iter(found)), "name and neighbour"
    return None, "several" if fits else "none"


def position(i, length):
    return "first" if i == 0 else "last" if i == length - 1 else "middle"


def scored_part(chain):
    """Indexes of the links that enter the score."""
    n = len(used_part([uid for _, uid, _ in chain]))
    if not n:
        return range(0)
    start = len(chain)
    while start and chain[start - 1][1] is not None:
        start -= 1
    return range(start, len(chain))


def scores():
    out = {}
    for name in SCORED:
        for book, units in json.loads((CANON / name).read_text(encoding="utf-8"))["units"].items():
            out[book] = [u.get("fused") for u in units]
    return out


def audit(units, table, graph, fused):
    """-> (counts per book, wrong pairs, every wrong link)."""
    books, pairs, wrong, entries = defaultdict(Counter), {}, [], his_entry()
    for book, scored in fused.items():
        books[book]["scored units"] = sum(f is not None for f in scored)
    for unit in units:
        book, count, is_scored = unit["book"], books[unit["book"]], fused[unit["book"]][unit["pos"]] is not None
        hit = scored_hit = False
        for c, chain in enumerate(unit["chains"]):
            used = scored_part(chain)
            for i, (written, uid, clamped) in enumerate(chain):
                if uid is None:
                    count["unbound"] += 1
                    continue
                if clamped:                       # the section heading chose this row
                    count["from the section"] += 1
                    continue
                found, place = table.check(written, uid), position(i, len(chain))
                if found == "other" and (book, unit["pos"], c, i) in entries:
                    found = "fits"
                    count["the entry for this person"] += 1
                count["links"] += 1
                count[f"{place} {found or 'not judged'}"] += 1
                if found != "other":
                    continue
                hit, in_score = True, is_scored and i in used
                scored_hit |= in_score
                key = " ".join(table.forms(written)), uid
                kind = table.kind(written, uid)
                right, how = right_row(table, chain, i, graph)
                count[f"kind {kind}"] += 1
                count[f"right row: {how}"] += 1
                p = pairs.setdefault(key, {"kind": kind, "books": Counter(), "right": Counter()})
                p["books"][book] += 1
                p["right"][right] += right is not None
                wrong.append({"book": book, "pos": unit["pos"], "chain": c, "link": i, "place": place, "written": written,
                              "uid": uid, "kind": kind, "right": right, "how": how, "scored": in_score})
        count["units with a wrong link"] += hit
        count["scored units with a wrong link"] += scored_hit
    return {b: dict(c) for b, c in books.items()}, pairs, wrong


def short(header, n=90):
    return " ".join((header or "").split())[:n]


def write_pairs(pairs, headers, books, path):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\t".join(("links", *books, "kind", "written", "bound_uid", "bound", "likely_uid", "likely_links", "likely")) + "\n")
        for (written, uid), p in sorted(pairs.items(), key=lambda kv: (-sum(kv[1]["books"].values()), kv[0])):
            right, n = next(((u, n) for u, n in p["right"].most_common(1) if n), (None, 0))
            row = (sum(p["books"].values()), *(p["books"][b] for b in books), p["kind"], written, uid, short(headers[uid]),
                   "" if right is None else right, n or "", "" if right is None else short(headers[right]))
            handle.write("\t".join(map(str, row)) + "\n")


def write_units(wrong, path):
    """One line per unit: {"book", "pos", "wrong": [[chain, link, written, likely row or null], ...]}."""
    by_unit = defaultdict(list)
    for w in wrong:
        by_unit[w["book"], w["pos"]].append([w["chain"], w["link"], " ".join(w["written"].split()), w["right"]])
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        for (book, pos), links in by_unit.items():
            handle.write(json.dumps({"book": book, "pos": pos, "wrong": links}, ensure_ascii=False) + "\n")


def magnets(wrong, headers, n=15):
    """The rows that take the most links meant for another man."""
    links, names = Counter(w["uid"] for w in wrong), defaultdict(Counter)
    for w in wrong:
        names[w["uid"]][w["written"]] += 1
    return [{"uid": u, "header": short(headers[u], 70), "wrong_links": c, "written": [k for k, _ in names[u].most_common(3)]}
            for u, c in links.most_common(n)]


def load_table():
    rows = run_a2.read_jsonl(CANON / "tahdhib_merged_v49ks.jsonl")
    report = json.loads((OUT / "front_matter_rows_audit.json").read_text(encoding="utf-8"))
    broken = {r["uid"] for r in report["rows"] if r["class"] == "fragment_data"}       # B3: real data, wrong heading
    empty = {i for i, r in enumerate(rows) if not (r.get("teachers_n") or r.get("students_n") or r.get("groups"))}
    merged = {i for i, r in enumerate(rows) if r.get("merged_into") is not None}
    skip = {r["uid"] for r in report["rows"]} | merged | empty           # never proposed as the right row
    return Table([r.get("header") or "" for r in rows], skip, broken)


def against_gold(units, table, wrong, splits):
    """The check against Bukhari chains read by hand (K1, Claude's drafts).  A written name is paired with the
    gold name that starts the same way; names that match no gold name, or a man without a row, are left out."""
    digits = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
    nums = [u["num"].translate(digits) for u in json.loads((CANON / SCORED[0]).read_text(encoding="utf-8"))["units"]["bukhari"]]
    gold = {g["num"]: g for s in splits for g in run_a2.read_jsonl(OUT / "bukhari" / f"bukhari_gold_{s}.jsonl")}
    first = {}
    for u in units:
        if u["book"] == "bukhari":
            first.setdefault(nums[u["pos"]], u)
    likely, count, notes = {(w["pos"], w["chain"], w["link"]): w["right"] for w in wrong if w["book"] == "bukhari"}, Counter(), []
    for num, g in gold.items():
        named = [(A2D.units(table.one_way(n)), uid) for n, uid in zip(g["names"], g["uids"]) if uid is not None]
        for c, chain in enumerate(first[num]["chains"] if num in first else []):
            for i, (written, uid, _) in enumerate(chain):
                names = A2D.units(table.forms(written)[0])
                same = {u for n, u in named if names and n and n[0] == names[0]}
                if uid is None or len(same) != 1:
                    continue
                true, found, right = next(iter(same)), table.check(written, uid), likely.get((first[num]["pos"], c, i))
                count[f"{'right' if uid == true else 'wrong'} row, {found}"] += 1
                if found == "other" and right is not None:
                    count["proposed row right" if right == true else "proposed row wrong"] += 1
                if (uid == true) != (found == "fits") or right not in (None, true):
                    notes.append((num, written, uid, found, true, right))
    return dict(count), notes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", type=Path)
    ap.add_argument("--write", action="store_true", help="write docs/proposals/wrong_bindings.{json,tsv} and wrong_bindings_units.jsonl")
    ap.add_argument("--gold", nargs="+", metavar="SPLIT", help="compare with the hand-read Bukhari drafts (dev dev2)")
    ap.add_argument("--sample", type=int, default=0, help="print N random wrong links")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    table, fused, units, graph = load_table(), scores(), run_a2.read_jsonl(args.names), neighbours()
    books, pairs, wrong = audit(units, table, graph, fused)
    total = dict(sum((Counter(c) for c in books.values()), Counter()))
    print(json.dumps({"total": total, "books": books}, ensure_ascii=False, indent=1))
    if args.gold:
        count, notes = against_gold(units, table, wrong, args.gold)
        print("gold:", json.dumps(count, ensure_ascii=False))
        for num, written, uid, found, true, right in notes:
            print(" ", num, "|", written, "|", uid, short(table.headers[uid], 50), "|", found, "| gold", true, "| proposed", right)
    for w in random.Random(2026).sample(wrong, args.sample):
        print(w["book"], w["pos"], w["place"], "|", w["written"], "|", w["uid"], short(table.headers[w["uid"]], 70), "| ->",
              w["right"] if w["right"] is not None else w["how"], short(table.headers[w["right"]], 45) if w["right"] is not None else "")
    if args.write:
        (OUT / "wrong_bindings.json").write_text(
            json.dumps({"total": total, "books": books, "pairs": len(pairs), "rows_wrongly_bound": len({w["uid"] for w in wrong}),
                        "most_wrong_rows": magnets(wrong, table.headers)}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        write_pairs(pairs, table.headers, list(fused), OUT / "wrong_bindings.tsv")
        write_units(wrong, OUT / "wrong_bindings_units.jsonl")


if __name__ == "__main__":
    main()
