"""B11: links whose written name fits the row, although another man of that name is meant.  Read-only, no rescoring.

    python tools/audits/written_names.py --work DIR            (once; the names behind the stored links)
    python tools/audits/namesake_bindings.py DIR/written_names.jsonl [--write] [--gold dev dev2] [--sample N] [--d5]

B10 (wrong_bindings.py) finds rows whose name cannot be the written one.  Here every other link is asked four questions:

    by-name     the name belongs to one man in an isnad («الزهري», «الشعبي»: `OWNER`), the row is not his
    companion   the name is a famous Companion's («عائشة», «أبو هريرة»), the row is not one
    neighbour   the biographies do not know the row's man beside the men before and after him in the chain, but
                they do know another man of the same name there
    too young   he lived at least two generations after the man who is said to have heard him (D5)

These are D5's checks `namesake` and `too_late` (round-A2e/a2_classify.py) with guards.  D5 only withholds a label,
so a false alarm costs little there; here a link is called wrong.  `--d5` counts what D5's own checks would flag.
A second row of the same man is not a wrong man (`same_man`).  Stdlib only; about a minute with 6 workers."""
import argparse
import json
import random
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "audits"))
sys.path.insert(0, str(ROOT / "explorer"))
import wrong_bindings as wb  # noqa: E402
from wrong_panel import opens_with  # noqa: E402

A2E = wb.run_a2.load(ROOT / "collaboration" / "claude_inbox" / "round-A2e" / "a2_classify.py")
FAMOUS = A2E.a2b.COMPANION_SURFACE
IBN_MASUD = "عبد الله"                   # nobody but a Companion is quoted by this name alone (D5)
# by-names that an isnad uses for one man only, after its first link: his row.  Read off the narrator table by hand
OWNER = {"الزهري": 9437, "ابن شهاب": 9437, "الشعبي": 2667, "الاوزاعي": 9760, "الاعمش": 2282, "ابو عوانه": 9608, "ابو قلابه": 2871,
         "ابن ابي مليكه": 2970, "ابن المسيب": 8870, "ابو وائل": 8993}
CHECKS = ("by-name", "companion", "neighbour", "too young")
LIFETIME = ((1, 0, 110), (2, 30, 110), (3, 60, 135), (4, 95, 150), (5, 100, 165), (6, 110, 175), (7, 135, 200), (8, 150, 215),
            (9, 175, 235), (10, 200, 265), (11, 220, 290), (12, 240, 330))      # Taqrib generation: plausible death years

SIX = set("خمدتسق")
SIGLA = re.compile(r"\s*[٠-٩\d]+\s*-\s*([^:]{1,40}):")


def books_of(marks):
    """The Six Books named by a list of sigla: «ع» is all six, «٤» the four Sunan."""
    return set().union(*(SIX if m == "ع" else set("دتسق") if m in "٤4" else {m} & SIX for m in marks))


class Judge:
    """rows: the narrator rows.  graph: (teachers, students) per row.  companions: rows of Companions."""

    def __init__(self, rows, table, graph, companions, not_companions, owners=OWNER):
        self.rows, self.table, self.companions, self.not_companions = rows, table, companions, not_companions
        self.teachers, self.students = graph
        self.owners = owners
        self.death = [r.get("med_death") for r in rows]
        # a Companion's row with a late generation carries another man's dates (Ibn ʿUmar, row 3482, those of a man who died in 224)
        self.generation = [None if u in companions else self._generation(r) for u, r in enumerate(rows)]
        self.mixed = table.broken | {u for u, texts in enumerate(table.texts) if len(texts) > 1}
        self._same = {}

    @staticmethod
    def _generation(row):
        """The Taqrib generation, unless the row carries another man's Taqrib entry: the books named in the two entries
        differ in three or more, or the row's own death year contradicts the generation."""
        taqrib, died = row.get("taqrib") or {}, row.get("med_death")
        g, sigla = taqrib.get("tabaqa"), SIGLA.match(row.get("header") or "")
        if sigla and len(books_of(re.findall("[ء-ي٤]+", sigla.group(1))) ^ books_of(taqrib.get("codes") or [])) > 2:
            return None
        if g is None or died is None:
            return g
        return next((g for n, low, high in LIFETIME if n == g and low <= died <= high), None)

    def same_man(self, a, b):
        """Can the two rows be one man written twice?  In doubt yes."""
        key = (a, b) if a < b else (b, a)
        if key not in self._same:
            self._same[key] = self._same_man(*key)
        return self._same[key]

    def _same_man(self, a, b):
        if a == b:
            return True
        for facts, far in ((self.death, 10), (self.generation, 2)):
            if facts[a] is not None and facts[b] is not None and abs(facts[a] - facts[b]) >= far:
                return False
        pa, pb = self.table.places[a], self.table.places[b]
        shared = pa["own"] & pb["own"]
        if not pa["line"] or not pb["line"]:
            return len(shared) > 1
        return bool(shared) and bool(pa["line"] & pb["line"])

    def sound(self, chain, i):
        """The row at i when its name fits and is not a famous man's, else None: a wrong row is no evidence."""
        if not 0 <= i < len(chain) or chain[i][1] is None:
            return None
        name = self.table.forms(chain[i][0])[0]
        if self.owner(chain, i) is not None or (" " in name or name == "عائشه") and name in FAMOUS and chain[i][1] in self.not_companions:
            return None
        return chain[i][1] if self.table.check(*chain[i][:2]) == "fits" else None

    def met_companions(self, uid):
        """False when he lived too late to have heard a Companion; None when nothing is known."""
        g, died = self.generation[uid], self.death[uid]
        if g is None and died is None:
            return None
        return (g or 0) <= A2E.MET_COMPANIONS and (died or 0) <= A2E.LAST_DEATH

    def owner(self, chain, i):
        """The man this by-name belongs to, when the row is not his; else None."""
        man = self.owners.get(self.table.forms(chain[i][0])[0]) if i else None
        return None if man is None or self.same_man(chain[i][1], man) else man

    def companion(self, chain, i):
        written, uid, _ = chain[i]
        name = self.table.forms(written)[0]
        last = i == len(chain) - 1
        if i == 0 or uid not in self.not_companions or name not in FAMOUS and not (last and name == IBN_MASUD):
            return False
        if any(self.same_man(uid, u) for u in self.table.fitting(name) & self.companions):
            return False
        student = self.sound(chain, i - 1)
        old = None if student is None else self.met_companions(student)
        if " " in name and name != IBN_MASUD or name == "عائشه":
            return old is not False if last else old is True
        # «علي», «جابر», «حفصة», «عبد الله»: later men bear these names too
        return last and old is True and uid not in self.teachers[student]

    def beside(self, chain, i):
        """-> [(who the biographies know in this place)] from the man before and the man after."""
        before, after = self.sound(chain, i - 1), self.sound(chain, i + 1)
        return ([self.teachers[before]] if before is not None else []) + ([self.students[after]] if after is not None else [])

    def known_here(self, uid, beside):
        return any(uid in known for known in beside)

    def neighbour(self, chain, i):
        """-> the other men of this name whom the biographies know here, if they do not know the bound man; else empty."""
        written, uid, _ = chain[i]
        beside = self.beside(chain, i)
        if not beside or uid in self.companions or uid == self.owners.get(self.table.forms(written)[0]) or self.table.check(written, uid) != "fits" or self.known_here(uid, beside):
            return frozenset()
        fits = frozenset(u for u in self.table.fitting(written) - {uid} if self.known_here(u, beside))
        if any(self.same_man(uid, u) for u in fits):
            return frozenset()                                        # he is known here, by his other row
        near = self.distance(written, uid)
        # a row with two headings is two men; «ابن وهب» is rather Wahb's son than his great-grandson
        by_names = {n for n, _ in wb.A2D.units(self.table.forms(written)[0]) if n.startswith("ال")} & self.table.places[uid]["own"]
        fits = frozenset(u for u in fits if u not in self.mixed and self.distance(written, u) <= near
                         and by_names <= self.table.places[u]["own"])           # «سعيد الجريري» is no other Saʿid
        both = frozenset(u for u in fits if all(u in known for known in beside))
        if len(beside) == 2 and both:
            return both
        # one side only: not enough for a bare given name («خالد»), the lists have too many gaps
        name = self.table.forms(written)[0]
        bare = len(name.split()) == 1 and not name.startswith("ال") or name.startswith("عبد ") and len(name.split()) == 2
        return frozenset() if bare else fits

    def one_man(self, uids):
        first = min(uids, default=None)
        return bool(uids) and all(self.same_man(first, u) for u in uids)

    def distance(self, written, uid):
        """For «ابن فلان»: how far up the row's line that ancestor stands (0 the father, or his by-name).  Else 0."""
        names = wb.A2D.units(self.table.forms(written)[0])
        if not names or names[0][1] != "line":
            return 0
        own, line = self.table.places[uid]["own"], [n for n, place in wb.A2D.units(wb.A2D.heading(self.table.texts[uid][0])) if place == "line"]
        return 0 if names[0][0] in own or names[0][0] not in line else line.index(names[0][0])

    def too_young(self, chain, i):
        uid, student = chain[i][1], self.sound(chain, i - 1)
        if student is None or uid in self.teachers[student]:
            return False
        a, b = self.generation[uid], self.generation[student]
        if a is None or b is None or a - b < A2E.GENERATIONS_YOUNGER:
            return False
        # one of the two is wrong, or a second isnad starts here: he is, if nothing in the chain supports him
        after = self.sound(chain, i + 1)
        if after is not None and (uid in self.students[after] or self.generation[after] is None or self.generation[after] <= a):
            return False
        earlier = self.sound(chain, i - 2)
        if earlier is None or student not in self.teachers[earlier]:
            return False
        # the table must hold another man of this name who is old enough
        return any(self.generation[u] is None or self.generation[u] - b < A2E.GENERATIONS_YOUNGER
                   for u in self.table.fitting(chain[i][0]) if not self.same_man(uid, u))

    def judge(self, chain, i):
        """-> (checks that fire, the men who may be meant)."""
        others = self.neighbour(chain, i)
        fired = [name for name, hit in zip(CHECKS, (
            self.owner(chain, i), self.companion(chain, i), others, self.too_young(chain, i))) if hit]
        return fired, others

    def likely(self, chain, i, others):
        """The one row that can be meant, or None: a by-name's owner, else a man whose entry opens with the name (A10)."""
        uid = chain[i][1]
        if self.owner(chain, i) is not None:
            return self.owner(chain, i)
        right = wb.right_row(self.table, chain, i, (self.teachers, self.students))[0]
        if right is None or self.same_man(uid, right):
            right = min(others) if self.one_man(others) else None
        return right if right is not None and opens_with(self.table.headers[right], chain[i][0]) else None

    def d5(self, chain, i):
        """What D5's own checks say of this link: too_late, namesake."""
        written, uid, _ = chain[i]
        if not i or chain[i - 1][1] is None:
            return []
        link = lambda w, u: {"surface": self.table.forms(w)[0], "header": self.rows[u].get("header"), "med_death": self.death[u],  # noqa: E731
                             "tabaqa": (self.rows[u].get("taqrib") or {}).get("tabaqa")}
        same = sorted((self.table.fitting(written) & self.companions) - {uid})
        t = {**link(written, uid), "before": [link(*chain[i - 1][:2])], "known_teacher": uid in self.teachers[chain[i - 1][1]],
             "namesake": self.rows[same[0]]["header"] if same else None}
        return (["d5 too_late"] if A2E.too_late(t) else []) + (["d5 namesake"] if A2E.namesake(t, t["surface"], False) else [])


def load_judge():
    rows = wb.run_a2.read_jsonl(wb.CANON / "tahdhib_merged_v49ks.jsonl")
    verdicts = wb.run_a2.b7_verdicts(rows)
    pick = lambda *which: {u for u, v in enumerate(verdicts) if v in which}  # noqa: E731
    return Judge(rows, wb.load_table(), wb.neighbours(), pick("companion"), pick("not", "no narrator"))


JUDGE = None
ENTRIES = wb.his_entry()


def start():
    global JUDGE
    JUDGE = load_judge()


def audit(job):
    """-> (book, counts, [links called wrong], {link of Bukhari: verdict}, for the gold)."""
    units, scored, with_d5 = job
    count, wrong, judged = Counter(), [], {}
    for unit in units:
        book, pos = unit["book"], unit["pos"]
        is_scored, hit = scored[pos] is not None, set()
        for c, chain in enumerate(unit["chains"]):
            used = wb.scored_part(chain)
            for i, (written, uid, clamped) in enumerate(chain):
                if uid is None or clamped:
                    continue
                in_score = is_scored and i in used
                if (book, pos, c, i) in ENTRIES:            # B17: the entry for the person written
                    count["the entry for this person (B17)"] += 1
                    continue
                if JUDGE.table.check(written, uid) == "other":
                    count["wrong by name (B10)"] += 1
                    hit |= {"any"} | ({"any scored"} if in_score else set())
                    continue
                count["asked"] += 1
                fired, others = JUDGE.judge(chain, i)
                old = JUDGE.d5(chain, i) if with_d5 else []
                count.update(old)
                likely = JUDGE.likely(chain, i, others) if fired else None
                if book == "bukhari":
                    judged[pos, c, i] = (written, uid, fired, old, likely)
                if not fired:
                    continue
                count["wrong"] += 1
                count.update(fired)
                hit |= {"new", "any"} | ({"new scored", "any scored"} if in_score else set())
                wrong.append({"book": book, "pos": pos, "chain": c, "link": i, "place": wb.position(i, len(chain)), "written": written,
                              "uid": uid, "checks": fired, "likely": likely, "scored": in_score})
        count.update("units: " + h for h in hit)
    return units[0]["book"], count, wrong, judged


def against_gold(units, judged, table, splits):
    """As in B10: the verdicts on Bukhari links read by hand (Claude's drafts).  -> (counts, false alarms and misses)."""
    digits = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
    nums = [u["num"].translate(digits) for u in json.loads((wb.CANON / wb.SCORED[0]).read_text(encoding="utf-8"))["units"]["bukhari"]]
    first = {}
    for u in units:
        if u["book"] == "bukhari":
            first.setdefault(nums[u["pos"]], u)
    count, notes = Counter(), []
    for g in (g for s in splits for g in wb.run_a2.read_jsonl(wb.OUT / "bukhari" / f"bukhari_gold_{s}.jsonl")):
        named = [(wb.A2D.units(table.one_way(n)), uid) for n, uid in zip(g["names"], g["uids"]) if uid is not None]
        unit = first.get(g["num"], {"chains": [], "pos": None})
        for c, chain in enumerate(unit["chains"]):
            for i, _ in enumerate(chain):
                written, uid, fired, old, likely = judged.get((unit["pos"], c, i), (None, None, [], [], None))
                names = wb.A2D.units(table.forms(written)[0]) if uid is not None else []
                same = {u for n, u in named if names and n and n[0] == names[0]}
                if len(same) != 1:
                    continue
                true = next(iter(same))
                kind = "right" if uid == true else "second row" if JUDGE.same_man(uid, true) else "wrong"
                count[f"{kind} row, {'flagged' if fired else 'not flagged'}"] += 1
                count.update(f"{kind} row, {k}" for k in fired + old)
                if likely is not None:
                    count["likely row " + ("right" if JUDGE.same_man(likely, true) else "wrong")] += 1
                if bool(fired) != (kind == "wrong"):
                    notes.append((g["num"], written, uid, wb.short(table.headers[uid], 45), "gold", true, fired))
    return dict(count), notes


def write(books, wrong, headers):
    pairs = defaultdict(lambda: {"books": Counter(), "checks": Counter(), "likely": Counter()})
    by_unit = defaultdict(list)
    for w in wrong:
        p = pairs[" ".join(JUDGE.table.forms(w["written"])), w["uid"]]
        p["books"][w["book"]] += 1
        p["checks"].update(w["checks"])
        p["likely"][w["likely"]] += w["likely"] is not None
        by_unit[w["book"], w["pos"]].append([w["chain"], w["link"], " ".join(w["written"].split()), w["likely"], w["checks"]])
    total = sum((c for c in books.values()), Counter())
    (wb.OUT / "namesake_bindings.json").write_text(json.dumps(
        {"total": total, "books": books, "pairs": len(pairs), "rows_wrongly_bound": len({w["uid"] for w in wrong}),
         "with_likely_row": sum(w["likely"] is not None for w in wrong), "place": Counter(w["place"] for w in wrong),
         "most_wrong_rows": wb.magnets(wrong, headers)}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    with open(wb.OUT / "namesake_bindings.tsv", "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\t".join(("links", *books, "checks", "written", "bound_uid", "bound", "likely_uid", "likely_links", "likely")) + "\n")
        for (written, uid), p in sorted(pairs.items(), key=lambda kv: (-sum(kv[1]["books"].values()), kv[0])):
            right, n = next(((u, n) for u, n in p["likely"].most_common(1) if n), (None, 0))
            handle.write("\t".join(map(str, (
                sum(p["books"].values()), *(p["books"][b] for b in books), ", ".join(k for k in CHECKS if p["checks"][k]), written, uid,
                wb.short(headers[uid]), "" if right is None else right, n or "", "" if right is None else wb.short(headers[right])))) + "\n")
    with open(wb.OUT / "namesake_bindings_units.jsonl", "w", encoding="utf-8", newline="\n") as handle:
        for (book, pos), links in by_unit.items():
            handle.write(json.dumps({"book": book, "pos": pos, "wrong": links}, ensure_ascii=False) + "\n")


def show(units, w):
    """One link with its neighbours, for reading."""
    who = lambda u: "-" if u is None else f"{u} {wb.short(JUDGE.table.headers[u], 45)} [g{JUDGE.generation[u]} d{JUDGE.death[u]}]"  # noqa: E731
    chain = units[w["book"], w["pos"]]["chains"][w["chain"]]
    parts = [("**" if j == w["link"] else "") + f"{x[0][:35]} [{who(x[1])}]" for j, x in enumerate(chain) if abs(j - w["link"]) < 2]
    return f"{w['book']} {w['pos']} {w['checks']} | {' <- '.join(parts)} | => {who(w['likely'])}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", type=Path)
    ap.add_argument("--write", action="store_true", help="write docs/proposals/namesake_bindings.{json,tsv} and namesake_bindings_units.jsonl")
    ap.add_argument("--gold", nargs="+", metavar="SPLIT")
    ap.add_argument("--sample", type=int, default=0, help="print N random links called wrong, per check")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--d5", action="store_true", help="also count D5's own checks")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    scored, units = wb.scores(), wb.run_a2.read_jsonl(args.names)
    by_book = defaultdict(list)
    for u in units:
        by_book[u["book"]].append(u)
    jobs = [(part[i:i + 2500], scored[b], args.d5) for b, part in by_book.items() for i in range(0, len(part), 2500)]
    books, wrong, judged = {b: Counter({"scored units": sum(f is not None for f in scored[b])}) for b in scored}, [], {}
    with ProcessPoolExecutor(args.workers, initializer=start) as pool:
        results = pool.map(audit, jobs)
        start()
        for book, count, found, seen in results:
            books[book].update(count)
            wrong += found
            judged.update(seen)
    print(json.dumps({"total": sum(books.values(), Counter()), "books": books}, ensure_ascii=False))
    print("likely row:", sum(w["likely"] is not None for w in wrong), "of", len(wrong))
    if args.gold:
        count, notes = against_gold(units, judged, JUDGE.table, args.gold)
        print("gold:", json.dumps(dict(sorted(count.items())), ensure_ascii=False))
        for n in notes:
            print("  ", *n, sep=" | ")
    place = {(u["book"], u["pos"]): u for u in units}
    for check in CHECKS if args.sample else ():
        of = [w for w in wrong if check in w["checks"]]
        print(f"== {check}: {len(of)}")
        for w in random.Random(args.seed).sample(of, min(args.sample, len(of))):
            print(show(place, w))
    if args.write:
        write(books, wrong, JUDGE.table.headers)


if __name__ == "__main__":
    main()
