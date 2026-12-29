"""B18: links behind by-names such as «الشيباني» that B11 does not know (tools/audits/by_name_links.py)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import by_name_links as T  # noqa: E402

REPORT = json.loads((T.DOCS / "by_name_links.json").read_text(encoding="utf-8"))
LINES = [json.loads(line) for line in (T.DOCS / "by_name_links_units.jsonl").read_text(encoding="utf-8").splitlines()]
LINKS = {(r["book"], r["pos"], w[0], w[1]): w[2:] for r in LINES for w in r["wrong"]}
TABLE = T.read_table()


class TestRules(unittest.TestCase):
    def test_what_a_by_name_is(self):
        known = {"وليد", "اعرج", "حسن"}
        for name, expected in (("الشيباني", True), ("المقبري", True), ("الاعرج", True), ("مكي", True), ("الوليد بن مسلم", False), ("حسن", False),
                               ("سفيان", False), ("", False)):
            self.assertEqual(T.is_by_name(name, known), expected, name)

    def test_a_link_already_marked_or_from_the_section_is_left_out(self):
        units = [{"book": "b", "pos": 0, "chains": [[["الشيباني", 1, False], ["الشيباني", 1, False], ["الشيباني", 1, True], ["الشيباني", None, False], ["زيد", 2, False]]]}]
        self.assertEqual(set(T.find(units, lambda w: (w,), set(), {("b", 0, 0, 1)})), {("b", 0, 0, 0)})


class TestJudge(unittest.TestCase):
    FOUND = {("b", p, 0, 0): ("الشيباني", [["الشيباني", 7, False]]) for p in range(3)}
    GOOD = {("الشيباني", 7, ""): (2, "namesake", 9), ("الشيباني", 7, "b@1:0:0"): (1, "open", None)}

    def test_a_line_for_one_link_overrules_the_pair(self):
        self.assertEqual(T.judge(self.FOUND, self.GOOD), {("b", 0, 0, 0): ("namesake", 9), ("b", 1, 0, 0): ("open", None), ("b", 2, 0, 0): ("namesake", 9)})

    def test_the_table_must_fit_the_data(self):
        pair, one = self.GOOD
        for table in ({}, {pair: self.GOOD[pair]}, {**self.GOOD, pair: (3, "namesake", 9)}, {**self.GOOD, ("الشيباني", 8, ""): (1, "right", None)}):
            with self.assertRaises(ValueError):
                T.judge(self.FOUND, table)

    def test_bad_lines_are_refused(self):
        good = "الشيباني\t7\t\t2\tnamesake\t9"
        for lines in ([good, good], ["الشيباني\t7\t\t2\tnamesake\t7"], ["الشيباني\t7\t\t2\tright\t9"], ["الشيباني\t7\t\t2\t?\t"]):
            with tempfile.TemporaryDirectory() as d:
                path = Path(d) / "t.tsv"
                path.write_text("\n".join(["\t".join(T.FIELDS), *lines]) + "\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    T.read_table(path)


class TestDelivered(unittest.TestCase):
    def test_counts(self):
        self.assertEqual((REPORT["read"], REPORT["total"]), (5286, {"links": 866, "hadiths": 816, "scored": 689}))
        self.assertEqual(REPORT["verdicts"], {"namesake": 863, "nobody": 3, "open": 56, "right": 4364})
        self.assertEqual({v: sum(n for n, verdict, _ in TABLE.values() if verdict == v) for v in REPORT["verdicts"]}, REPORT["verdicts"])
        self.assertEqual((len(LINES), len(LINKS)), (REPORT["total"]["hadiths"], REPORT["total"]["links"]))
        self.assertEqual(sum(w[1] is not None for w in LINKS.values()), REPORT["likely row"])

    def test_no_earlier_file_has_them(self):
        self.assertEqual(set(LINKS) & (T.pl.marked_before() | set(T.pl.read_table()) | T.his_entry()), set())

    def test_known_cases(self):
        for key, likely in ((("bukhari", 491, 0, 2), 2250),            # al-Shaybani: Abu Ishaq
                            (("bukhari", 5049, 0, 3), 2072),           # al-Maqburi: Sa'id
                            (("tirmidhi", 255, 0, 0), 390),            # al-Ansari, Tirmidhi's teacher: Ishaq b. Musa
                            (("ibnmajah", 20, 0, 2), 2891),            # al-Maqburi from his grandfather: 'Abd Allah b. Sa'id
                            (("abudawud", 2340, 0, 4), None)):         # al-Agharr: not Fudayl, but which al-Agharr is open
            self.assertEqual(LINKS[key][1:], [likely, ["namesake"]], key)
        self.assertNotIn(("tirmidhi", 845, 0, 2), LINKS)               # al-'Umari: 'Ubayd Allah or his brother
        self.assertNotIn(("tirmidhi", 2390, 0, 1), LINKS)              # al-Ansari, a teacher of Ibn Bashshar: Muhammad b. 'Abd Allah


if __name__ == "__main__":
    unittest.main()
