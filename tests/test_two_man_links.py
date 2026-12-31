"""B31: which man the chains mean where a narrator row holds two (tools/audits/two_man_links.py)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import two_man_links as T  # noqa: E402

REPORT = json.loads((T.DOCS / "two_man_links.json").read_text(encoding="utf-8"))
LINES = [json.loads(line) for line in (T.DOCS / "two_man_links_units.jsonl").read_text(encoding="utf-8").splitlines()]
LINKS = {(r["book"], r["pos"], w[0], w[1]): w[2:] for r in LINES for w in r["wrong"]}
CHAIN = [["يزيد", 1, False], ["ليث", 9, False], ["طاوس", 2, False]]


class TestRules(unittest.TestCase):
    def test_only_open_links_to_the_rows_are_taken(self):
        units = [{"book": "b", "pos": 0, "chains": [CHAIN, [["ليث", 9, True], ["نافع", None, False]]]}]
        forms = lambda written: (written,)  # noqa: E731
        self.assertEqual(T.find(units, forms, {9}, set()), {("b", 0, 0, 1): ("ليث", CHAIN)})
        self.assertEqual(T.find(units, forms, {9}, {("b", 0, 0, 1)}), {})
        self.assertEqual(T.find(units, forms, {8}, set()), {})

    def test_the_first_line_that_fits_counts(self):
        right = ("", "", "", "", 1, "right", None)
        for line in (("", "", "طاوس|مجاهد", "", 1, "namesake", 7), ("b", "يزيد*", "", "", 1, "namesake", 7), ("", "", "", "b@0:0:1", 1, "namesake", 7)):
            self.assertEqual(T.first_line([line, right], ("b", 0, 0, 1), CHAIN), 0)
        for line in (("c", "", "", "", 0, "namesake", 7), ("", "", "نافع", "", 0, "namesake", 7), ("", "", "", "b@1:0:1", 0, "namesake", 7)):
            self.assertEqual(T.first_line([line, right], ("b", 0, 0, 1), CHAIN), 1)

    def test_the_table_must_fit_the_data(self):
        found = {("b", 0, 0, 1): ("ليث", CHAIN), ("b", 1, 0, 1): ("ليث بن سعد", CHAIN)}         # the second pair is not listed
        good = ("", "", "طاوس", "", 1, "namesake", 7)
        self.assertEqual(T.judge(found, {("ليث", 9): [good]}), {("b", 0, 0, 1): ("namesake", 7)})
        for bad in ([(*good[:4], 2, *good[5:])], [("", "", "نافع", "", 0, "right", None)], [good, ("", "", "", "", 1, "right", None)]):
            with self.assertRaises(ValueError):
                T.judge(found, {("ليث", 9): bad})

    def test_bad_lines_are_refused(self):
        good = "ليث\t9\t\t\tطاوس\t\t1\tnamesake\t7"
        for line in (good.replace("\t7", "\t9"), good.replace("namesake", "right"), good.replace("namesake\t7", "?\t")):
            with tempfile.TemporaryDirectory() as d:
                path = Path(d) / "t.tsv"
                path.write_text("\t".join(T.FIELDS) + "\n" + line + "\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    T.read_table(path)


class TestDelivered(unittest.TestCase):
    def test_counts(self):
        self.assertEqual(REPORT["total"], {"links": 4416, "hadiths": 4183, "scored": 3318})
        self.assertEqual(REPORT["verdicts"], {"name": 203, "namesake": 4213, "open": 151, "right": 16487, "second": 127, "unread": 147})
        self.assertEqual(REPORT["listed"] + REPORT["links not listed"], REPORT["unmarked links"])
        lines = [line for rules in T.read_table().values() for line in rules]
        self.assertEqual({v: sum(line[4] for line in lines if line[5] == v) for v in REPORT["verdicts"]}, REPORT["verdicts"])
        self.assertEqual((len(LINES), len(LINKS)), (REPORT["total"]["hadiths"], REPORT["total"]["links"]))
        self.assertEqual(sum(w[1] is not None for w in LINKS.values()), REPORT["likely row"])

    def test_no_earlier_file_has_them(self):
        self.assertEqual(set(LINKS) & (T.marked(T.EARLIER) | set(T.pl.read_table()) | T.his_entry()), set())

    def test_known_cases(self):
        for key, expected in ((("ahmad", 20934, 0, 0), [4807, ["namesake"]]),          # Ahmad's Muhammad b. Ja'far, from Shu'ba: Ghundar
                              (("bukhari", 5799, 0, 1), [4804, ["namesake"]]),         # Ibn Abi Maryam's: b. Abi Kathir
                              (("darimi", 1275, 0, 0), [3771, ["namesake"]]),          # 'Uthman b. 'Umar b. Faris, not al-Waqqasi
                              (("ahmad", 11614, 0, 0), [3771, ["namesake"]]),          # ... also where the reader dropped the man after him
                              (("tirmidhi", 1990, 0, 3), [9328, ["namesake"]]),        # Sharik from Layth: b. Abi Sulaym
                              (("ahmad", 19542, 0, 1), [8627, ["namesake"]]),          # Bahz from his father: b. Hakim
                              (("ahmad", 6124, 0, 0), [None, ["namesake"]]),           # Ahmad's Hajjaj: al-A'war, who has no row
                              (("ibn_hibban", 5698, 0, 0), [None, ["name"]]),          # Ibn Hibban's teacher Ibn Qutayba, not al-Asma'i
                              (("bukhari", 2178, 0, 0), [463, ["namesake"]])):         # Bukhari's Isma'il from Malik: Ibn Abi Uways
            self.assertEqual(LINKS[key][1:], expected, key)
        for key in (("ahmad", 26793, 0, 0),                    # al-Layth b. Sa'd himself
                    ("ahmad", 1668, 0, 2),                     # Nuh b. Qays from Nasr b. 'Ali: the grandfather himself
                    ("bukhari", 2133, 0, 1),                   # 'Amr b. Yahya b. Sa'id from his grandfather
                    ("tirmidhi", 625, 0, 1)):                  # Ibrahim b. Musa al-Razi: only this row holds his biography
            self.assertNotIn(key, LINKS)


if __name__ == "__main__":
    unittest.main()
