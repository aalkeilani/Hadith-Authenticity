"""B28: famous Companions of the stored chains who stand on a wrong row (tools/audits/famous_links.py)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import famous_links as T  # noqa: E402

REPORT = json.loads((T.DOCS / "famous_links.json").read_text(encoding="utf-8"))
LINES = [json.loads(line) for line in (T.DOCS / "famous_links_units.jsonl").read_text(encoding="utf-8").splitlines()]
LINKS = {(r["book"], r["pos"], w[0], w[1]): w[2:] for r in LINES for w in r["wrong"]}


class TestRules(unittest.TestCase):
    COMPANIONS = {"ابن عمر": [(3482, frozenset(), frozenset())]}

    def test_the_three_places(self):
        ends, goes = [["مالك", 1, False], ["نافع", 2, False], ["ابن عمر", 9, False]], ["حفصة", 5, False]
        units = [{"book": "b", "pos": 0, "chains": [ends, ends, [*ends, goes]]}]
        found = T.find(units, self.COMPANIONS, set(), {("b", 0, 1)})
        self.assertEqual({k: v[1] for k, v in found.items()}, {("b", 0, 0, 2): "last", ("b", 0, 1, 2): "on", ("b", 0, 2, 2): "middle"})
        self.assertEqual(T.find(units, self.COMPANIONS, {("b", 0, c, 2) for c in range(3)}, set()), {})

    def test_links_that_are_not_asked(self):
        start = [["مالك", 1, False], ["نافع", 2, False]]
        chains = [[*start, ["ابن عمر", 3482, False]], [*start, ["ابن عمر", None, False]], [*start, ["ابن عمر", 9, True]],      # his own row, no row, clamped
                  [start[0], ["ابن عمر", 9, False]], [["مالك", 1, False], ["شعبة", 2, False], ["ابن عمر", 9, False]]]            # two names; Shu'ba met no Companion
        self.assertEqual(T.find([{"book": "b", "pos": 0, "chains": chains}], self.COMPANIONS, set(), set()), {})

    def test_every_spelling_of_a_name(self):
        self.assertEqual([T.plain(w) for w in ("أبي هريرة", "عائشة", "أَبُو أُمَامَةَ", "أبو موسى", "السائب بن يزيد")],
                         ["ابو هريره", "عائشه", "ابو امامه", "ابو موسي", "السائب بن يزيد"])
        table = T.famous.read_table()
        self.assertEqual({name for name in table if T.plain(name) != name}, set())       # the table is written so too

    def test_the_first_line_that_fits_counts_and_the_table_must_fit_the_data(self):
        chain = [["مالك", 1, False], ["نافع", 2, False], ["ابن عمر", 9, False]]
        found = {("b", 0, 0, 2): ("ابن عمر", "last", chain), ("b", 1, 0, 2): ("ابن عمر", "middle", chain)}
        lines = [("last", "نافع", "", 1, "name", 3482), ("", "", "", 1, "right", None)]
        self.assertEqual(list(T.judge(found, {("ابن عمر", 9): lines}).values()), [("name", 3482), ("right", None)])
        for bad in (lines[:1], [lines[0], (*lines[1][:3], 2, "right", None)], [*lines, ("on", "", "", 1, "open", None)]):
            with self.assertRaises(ValueError):
                T.judge(found, {("ابن عمر", 9): bad})

    def test_bad_lines_are_refused(self):
        good = "ابن عمر\t9\tlast\t\t\t2\tname\t3482"
        for line in (good.replace("3482", "9"), good.replace("name", "right"), good.replace("last", "end"), good.replace("name\t3482", "?\t")):
            with tempfile.TemporaryDirectory() as d:
                path = Path(d) / "t.tsv"
                path.write_text("\t".join(T.FIELDS) + "\n" + line + "\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    T.read_table(path)


class TestDelivered(unittest.TestCase):
    def test_counts(self):
        self.assertEqual((REPORT["listed"], REPORT["total"]), (3243, {"links": 2996, "hadiths": 2688, "scored": 2463}))
        self.assertEqual(REPORT["verdicts"], {"name": 2021, "namesake": 975, "open": 55, "right": 192})
        self.assertEqual(sum(REPORT["places"]["last"].values()), 2632)             # B39 judges one more; B24 counted 1,849: it did not see «أبو هريرة»
        lines = [line for rules in T.read_table().values() for line in rules]
        self.assertEqual({v: sum(line[3] for line in lines if line[4] == v) for v in REPORT["verdicts"]}, REPORT["verdicts"])
        self.assertEqual((len(LINES), len(LINKS)), (REPORT["total"]["hadiths"], REPORT["total"]["links"]))
        self.assertEqual(sum(w[1] is not None for w in LINKS.values()), REPORT["likely row"])

    def test_no_earlier_file_has_them(self):
        self.assertEqual(set(LINKS) & (T.marked(T.EARLIER) | set(T.pl.read_table()) | T.his_entry()), set())

    def test_known_cases(self):
        for key, expected in ((("muwatta", 714, 0, 2), [3482, ["name"]]),              # Nafi' from Ibn 'Umar, not from his father
                              (("muwatta", 1640, 0, 2), [3482, ["namesake"]]),         # ... nor from 'Abd Allah al-'Umari
                              (("bukhari", 6120, 0, 4), [331, ["namesake"]]),          # Abu 'Uthman from Usama: the Prophet's client
                              (("bukhari", 3489, 0, 2), [406, ["namesake"]]),          # Ibn 'Uyayna's Abu Musa is no Companion
                              (("ibnmajah", 742, 0, 4), [6854, ["namesake"]]),         # a third Abu Sa'id, before Makhul
                              (("ibnmajah", 3346, 0, 2), [None, ["namesake"]]),
                              (("ibn_hibban", 6797, 0, 6), [8417, ["name"]]),          # «عائشة», written with «ة»
                              (("muwatta", 515, 0, 4), [6575, ["namesake"]]),          # Abu Umama b. Tha'laba, not al-Bahili
                              (("ibn_khuzayma", 56, 0, 3), [5168, ["namesake"]])):     # Ibn Khuzayma's teacher Abu Musa
            self.assertEqual(LINKS[key][1:], expected, key)
        for key in (("ahmad", 2056, 0, 2),                     # Isra'il from Jabir: al-Ju'fi
                    ("tirmidhi", 107, 0, 2),                   # Hammad b. Khalid from 'Abd Allah b. 'Umar: al-'Umari himself
                    ("ibn_hibban", 1778, 0, 2),                # Abu Khaythama from Jarir: b. 'Abd al-Hamid
                    ("ibn_hibban", 6271, 0, 4),                # his son from Abu Umama b. Sahl
                    ("ibn_khuzayma", 3049, 0, 3),              # Anas b. Malik al-Ka'bi himself
                    ("muslim", 2608, 0, 4),                    # Abu Bakra's second row
                    ("bukhari", 6145, 0, 7)):                  # Hudhayfa: row 1075 holds his biography under another heading
            self.assertNotIn(key, LINKS)


if __name__ == "__main__":
    unittest.main()
