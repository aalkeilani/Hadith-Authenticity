"""B38, B43: names that fit their row only through the grandfather (tools/audits/skipped_father.py)."""
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "audits"))
try:
    import skipped_father as S
except (ImportError, FileNotFoundError) as error:          # the sparse checkout on GitHub has no collaboration/
    raise unittest.SkipTest(f"collaboration/ not checked out: {error}")

REPORT = json.loads((S.DOCS / "skipped_father.json").read_text(encoding="utf-8"))
LINES = [json.loads(line) for line in (S.DOCS / "skipped_father_units.jsonl").read_text(encoding="utf-8").splitlines()]
LINKS = {(r["book"], r["pos"], w[0], w[1]): w[2:] for r in LINES for w in r["wrong"]}


class Table:
    """What `Rows` needs of wrong_bindings.Table."""
    skip = {3}
    texts = [["احمد بن الازهر بن منيع"], ["احمد بن منيع بن عبد الرحمن"], ["احمد بن محمد بن حنبل"], ["احمد بن حنبل"]]
    heads = [{"احمد"}] * 4


class TestRules(unittest.TestCase):
    def test_fathers_and_later_ancestors(self):
        self.assertEqual(S.ancestors(["احمد بن الازهر بن منيع بن سليط"]), ({"الازهر"}, {"منيع", "سليط"}))
        self.assertEqual(S.ancestors(["علي بن محمد بن علي ، ابو الحسن، ابن شروي"])[0], {"محمد", "شروي"})       # a second way to name him

    def test_first_name_and_father(self):
        self.assertEqual(S.own_and_father("محمد بن عبد الله بن يزيد"), ("محمد", "عبد الله"))
        self.assertIsNone(S.own_and_father("الزهري"))
        self.assertIsNone(S.own_and_father("ابن عباس"))

    def test_rivals(self):
        rows = S.Rows(Table)
        self.assertEqual(rows.rivals("احمد بن منيع", 0), {1})            # another man has this father
        self.assertIsNone(rows.rivals("احمد بن منيع", 1))                # the father himself
        self.assertIsNone(rows.rivals("احمد بن صالح", 0))                # nowhere in the heading: B10's business
        self.assertEqual(rows.rivals("احمد بن حنبل", 2), set())          # row 3 is no man

    def test_only_open_links_are_taken(self):
        chain = [["احمد بن منيع", 0, False], ["هشيم", 5, False]]
        units = [{"book": "b", "pos": 0, "chains": [chain, [["احمد بن حنبل", 2, False]], [["احمد بن منيع", 0, True]]]}]
        rivals, alone = S.find(units, lambda written: (written,), S.Rows(type("T", (Table,), {"texts": Table.texts + [[""]] * 2, "heads": Table.heads + [set()] * 2})), set())
        self.assertEqual((set(rivals), set(alone)), ({("b", 0, 0, 0)}, {("b", 0, 1, 0)}))


class TestDelivered(unittest.TestCase):
    def test_counts(self):
        table = [line for rules in S.tm.read_table(S.TABLE).values() for line in rules]
        found = Counter()
        for line in table:
            found[line[5]] += line[4]
        self.assertEqual(dict(found), REPORT["verdicts"])
        self.assertEqual(REPORT["verdicts"], {"name": 41, "namesake": 2923, "open": 23, "right": 1528})
        self.assertEqual(REPORT["total"], {"links": 2964, "hadiths": 2751, "scored": 2286})
        self.assertEqual((len(LINES), len(LINKS)), (2751, 2964))
        self.assertEqual(REPORT["with a rival"] + REPORT["no rival"], REPORT["listed"])
        self.assertEqual(REPORT["wrong by rival"], {"with a rival": 2804, "without": 160})

    def test_every_pair_is_listed(self):                                           # B43
        self.assertEqual((REPORT["links not listed"], REPORT["pairs listed"]), (0, REPORT["pairs with a rival"] + REPORT["pairs without"]))
        self.assertEqual(len(S.tm.read_table(S.TABLE)), REPORT["pairs listed"])
        self.assertEqual(sum(w[1] is not None for w in LINKS.values()), REPORT["likely row"])

    def test_no_earlier_file_has_them(self):
        self.assertEqual(set(LINKS) & (S.marked(S.EARLIER) | set(S.pl.read_table()) | S.his_entry()), set())

    def test_the_likely_row_has_the_written_father(self):
        rows = S.load_table()
        spelled_otherwise = {3010, 5344}                      # «عبد العزييز» in the heading; «مجمع ابني يزيد» in the text
        # B43: a slip of the text («عمر بن مرة» for ʿAmr), a name given to the grandfather, or a word of kinship before the name
        chosen_by_hand = {201, 408, 818, 2008, 2104, 3065, 3157, 3260, 3274, 3637, 4134, 4163, 4242, 4312, 4343, 4782, 5342, 5429, 6260, 6869, 9086, 9150, 9203, 9637, 10993}
        for (name, _), rules in S.tm.read_table(S.TABLE).items():
            for *_, verdict, likely in rules:
                if likely is not None and verdict == "namesake" and likely not in spelled_otherwise | chosen_by_hand:
                    self.assertEqual(rows.check(name, likely), "fits", (name, likely))
                    self.assertIn(S.own_and_father(name)[1], S.ancestors(rows.texts[likely])[0], (name, likely))

    def test_known_cases(self):
        rules = S.tm.read_table(S.TABLE)
        for pair, expected in ((("علي بن محمد", 3909), {("namesake", 3987)}),                    # Ibn Maja's teacher al-Tanafisi, not 'Ali b. Harb
                               (("احمد بن منيع", 44), {("namesake", 143)}),                      # al-Tirmidhi's teacher al-Baghawi
                               (("عبيد الله بن عمر", 3631), {("namesake", 3623), ("namesake", 9785)}),
                               (("احمد بن حنبل", 9828), {("right", None)}),                      # known by his grandfather's name
                               (("محمد بن ابي يعقوب", 5016), {("right", None)}),
                               (("يحيي بن بكير", 6258), {("right", None)}),                      # B43: always called after his grandfather
                               (("يحيي بن بسطام", 9649), {("namesake", None)}),                  # al-Darimi's teacher is not Yahya b. Ma'in
                               (("عبد الله بن يزيد الازدي", 9110), {("namesake", 9086)}),        # Ibn Khuzayma says it himself: 'Abd Allah b. Idris b. Yazid
                               (("عمران بن يزيد", 9246), {("right", None), ("namesake", None)}),  # al-Nasa'i's teacher, but in Ahmad al-'Attar
                               (("ابيه سعد بن ابراهيم", 200), {("name", 8814)})):
            self.assertEqual({line[5:] for line in rules[pair]}, expected, pair)
        # Bukhari's «Muhammad b. 'Abd Allah» is al-Dhuhli, whom he calls after his grandfather (al-Mizzi)
        for key in (("bukhari", 2519, 0, 0), ("bukhari", 3962, 0, 0), ("bukhari", 1847, 0, 0)):
            self.assertNotIn(key, LINKS)
        self.assertEqual(LINKS["bukhari", 1376, 0, 0][1], 5006)                                  # ... but here it is al-Ansari, from his father

    def test_the_draft_of_bukhari_876_names_the_right_man(self):
        lines = (S.DOCS / "bukhari" / "bukhari_gold_dev.jsonl").read_text(encoding="utf-8").splitlines()
        gold = next(g for g in map(json.loads, lines) if g["num"] == "876")
        self.assertEqual(dict(zip(gold["names"], gold["uids"]))["عثمان بن عمر"], 3771)


if __name__ == "__main__":
    unittest.main()
