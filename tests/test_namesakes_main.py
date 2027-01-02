"""B33, B40, B45: the verdicts on short names against the stored chains of `main` (tools/chain_reader/namesakes_main.py)."""
import json
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if not (ROOT / "engine").exists() or not (ROOT / "collaboration").exists():
    raise unittest.SkipTest("collaboration/ or engine/ not checked out")
sys.path[:0] = [str(ROOT / "tools" / "chain_reader"), str(ROOT / "tools" / "audits")]
import by_name_links as bn  # noqa: E402
import given_names as gn  # noqa: E402
import main_names as mn  # noqa: E402
import namesakes_main as nm  # noqa: E402

RESULT = json.loads((nm.DOCS / "namesakes_main.json").read_text(encoding="utf-8"))
LINES = [json.loads(line) for line in (nm.DOCS / "namesakes_main_units.jsonl").read_text(encoding="utf-8").splitlines()]


def chain(*links):
    return [[name, row, False] for name, row in links]


class TestJudge(unittest.TestCase):
    def setUp(self):
        self.judge = nm.Judge(nm.read_table(), gn.read_table(), bn.read_table())

    def verdict(self, book, i, *links, pos=99999):
        links = chain(*links)
        return self.judge.verdict((book, pos, 0, i), gn.fold(links[i][0]), links)

    def test_a_first_sufyan_depends_on_the_book(self):
        links = ("سفيان", 8880), ("عمرو", 1)
        self.assertEqual(self.verdict("ahmad", 0, *links), ("main", "namesake", 8883))
        self.assertEqual(self.verdict("muslim", 0, *links), ("main", "namesake", 8883))   # B40: 'Amr b. Dinar is Ibn 'Uyayna's teacher
        self.assertEqual(self.verdict("tirmidhi", 0, ("سفيان", 8880), ("زيد", 1))[1], nm.NOT_READ)
        self.assertEqual(self.verdict("ahmad", 0, *links, pos=4705)[1], "right")          # the text has a student before him

    def test_the_older_rules_count_where_main_has_no_line(self):
        self.assertEqual(self.verdict("ahmad", 1, ("إسماعيل", 423), ("أيوب", 615)), ("given names", "namesake", 9823))
        self.assertEqual(self.verdict("darimi", 1, ("مطرف", 1), ("الشعبي", 5563)), ("by-names", "namesake", 2667))
        self.assertEqual(self.verdict("darimi", 1, ("مطرف", 1), ("الشعبي", 5)), (None, nm.NOT_READ, None))

    def test_the_men_beside_him_decide(self):
        self.assertEqual(self.verdict("nasai", 1, ("مغيرة", 1), ("إبراهيم", 8598))[1:], ("namesake", 8601))
        self.assertEqual(self.verdict("muslim", 1, ("مالك", 1), ("نافع", 5832), ("نبيه بن وهب", 2))[1:], ("namesake", 5837))
        self.assertEqual(self.verdict("ahmad", 1, ("سريج", 1), ("نافع", 5832), ("ابن أبي مليكة", 2970))[1:], ("right", None))

    def test_the_usual_rows(self):                                               # B40
        for book, i, links, expected in (
                ("ahmad", 0, (("حجاج", 1057), ("شريك", 1)), ("namesake", 10035)),                        # Ahmad's own teacher: al-A'war
                ("darimi", 0, (("حجاج", 1057), ("حماد", 1)), ("right", None)),                          # al-Darimi's: b. al-Minhal
                ("muslim", 1, (("أبو الربيع", 1), ("حماد", 1376), ("أيوب", 2)), ("namesake", 1375)),     # al-Zahrani heard Ibn Zayd
                ("bukhari", 0, (("محمد", 5133), ("عبدة", 1)), ("namesake", 4936)),                      # Ibn Salam, as in B37
                ("ibn_khuzayma", 0, (("المخزومي", 7007), ("سفيان", 8883)), ("second row", 8855)),
                ("ahmad", 2, (("أسود", 1), ("أبو بكر", 2), ("عاصم", 2653), ("أبي صالح", 3)), ("namesake", 2635)),
                ("ahmad", 1, (("شعبة", 1), ("عاصم", 9064), ("الشعبي", 2)), ("right", None)),
                ("nasai", 1, (("الزهري", 1), ("سعيد", 8664), ("أبي هريرة", 2)), ("namesake", 8870)),
                ("ibn_hibban", 0, (("القطان", 5181), ("هشام بن عمار", 1)), ("namesake", None))):          # his teacher has no row
            self.assertEqual(self.verdict(book, i, *links)[1:], expected, links)

    def test_the_small_pairs(self):                                              # B45
        for book, i, links, expected in (
                ("ahmad", 0, (("حسن", 6935), ("حماد بن سلمة", 1376)), ("namesake", 1189)),                 # written «حسن وعفان»: the first man
                ("ahmad", 0, (("يزيد", 6395), ("عبد الله بن عمر", 2998)), ("namesake", 6423)),            # Ahmad's own teacher: b. Harun
                ("ahmad", 1, (("حسين بن محمد", 1238), ("يزيد", 6395), ("يزيد بن أبي زياد", 9664)), ("right", None)),
                ("nasai", 1, (("الليث", 4727), ("سعيد", 8818), ("شريك", 2430)), ("namesake", 2072)),
                ("ibn_hibban", 0, (("السامي", 256), ("يحيى بن أيوب", 1)), ("namesake", None)),            # his teacher has no row
                ("bukhari", 1, (("أبو نعيم", 1), ("الماجشون", 7486), ("عبد الرحمن", 2)), ("second row", 3010))):
            self.assertEqual(self.verdict(book, i, *links), ("main", *expected), links)

    def test_every_link_has_a_verdict(self):                                     # B45
        self.assertEqual(set(RESULT["verdicts"]), {"right", "wrong", "second row", "open"})

    def test_another_number_of_links_stops_the_tool(self):
        with self.assertRaises(ValueError):
            self.judge.check()


class TestMarks(unittest.TestCase):
    def test_the_fates(self):
        got = [nm.fate(1, 2, seen) for seen in (None, (None, None), (1, "namesake"), (2, "right"), (3, "namesake"), (3, "second row"), (3, nm.NOT_READ))]
        self.assertEqual(got, ["not compared", "no row", "same wrong row", "likely row", "another wrong row", "another row, right", "another row, not judged"])

    def test_places_need_a_neighbour(self):
        links = chain(("سفيان", 1), ("عمرو", 2))
        self.assertEqual(nm.places("ahmad", "١٢", links, 0), [("ahmad", "12", "سفيان", "after", "عمرو")])
        self.assertEqual(nm.places("ahmad", "12", links[:1], 0), [])


class TestFiles(unittest.TestCase):
    def test_the_counts_add_up(self):
        self.assertEqual(RESULT["commit"], mn.COMMIT)
        verdicts = RESULT["verdicts"]
        self.assertEqual(sum(verdicts.values()), RESULT["links"])
        for total in (sum(RESULT["wrong by table"].values()), sum(b["wrong"] for b in RESULT["books"].values()), sum(p["wrong"] for p in RESULT["pairs"]), sum(len(u["wrong"]) for u in LINES)):
            self.assertEqual(total, verdicts["wrong"])
        self.assertEqual(len(LINES), RESULT["hadiths with a wrong link"])
        self.assertEqual(sum(likely is not None for u in LINES for *_, likely in u["wrong"]), RESULT["likely row"])

    def test_every_mark_of_the_explorer_is_accounted_for(self):
        marks = RESULT["marks of the Explorer"]
        listed = sum(len(json.loads(line)["wrong"]) for name in nm.MARKS for line in (nm.DOCS / name).read_text(encoding="utf-8").splitlines())
        self.assertEqual((marks["marks"], sum(marks[f] for f in nm.FATES)), (listed, listed))

    def test_the_fate_of_every_mark_is_listed(self):                              # A28
        marks = [(r["book"], r["pos"], *m) for r in map(json.loads, (nm.DOCS / "namesakes_main_marks.jsonl").read_text(encoding="utf-8").splitlines()) for m in r["marks"]]
        fates = Counter(m[5] for m in marks)
        self.assertEqual({f: fates[f] for f in nm.FATES}, {f: RESULT["marks of the Explorer"][f] for f in nm.FATES})
        listed = {(u["book"], u["pos"], *w[:3]) for name in nm.MARKS for u in map(json.loads, (nm.DOCS / name).read_text(encoding="utf-8").splitlines()) for w in u["wrong"]}
        self.assertEqual({m[:5] for m in marks}, listed)
        self.assertRegex(RESULT["commit date"], r"^\d{4}-\d\d-\d\d$")

    def test_the_units_file_agrees_with_the_table(self):
        rows = Counter(row for u in LINES for _, _, _, row, _ in u["wrong"])
        self.assertEqual(rows, sum((Counter({p["row"]: p["wrong"]}) for p in RESULT["pairs"]), Counter()))
        own = sum(line[4] for lines in nm.read_table().values() for line in lines if line[5] == "namesake")
        self.assertEqual(own, RESULT["wrong by table"]["main"])

    def test_the_report_quotes_the_counts(self):
        text = (nm.DOCS / "namesake_bindings.md").read_text(encoding="utf-8")
        section = re.split(r"(?m)^## ", text.split("\n## `main` (B33", 1)[1])[0]
        marks = RESULT["marks of the Explorer"]
        for number in (RESULT["links"], *RESULT["verdicts"].values(), *RESULT["wrong by table"].values(), RESULT["hadiths with a wrong link"], RESULT["of them scored with it"],
                       RESULT["books"]["ahmad"]["wrong"], *(marks[f] for f in nm.FATES if marks[f])):
            self.assertIn(f"{number:,}", section)


if __name__ == "__main__":
    unittest.main()
