"""B10: links bound to a man the written name cannot be (tools/audits/wrong_bindings.py)."""
import csv
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "proposals"
sys.path.insert(0, str(ROOT / "tools" / "audits"))
HAVE_TOOL = (ROOT / "collaboration" / "claude_inbox" / "round-A2d" / "a2_classify.py").exists() \
    and (ROOT / "engine" / "extract13.py").exists()
if HAVE_TOOL:
    import wrong_bindings as wb

HEADERS = [
    "١٨٦- ع: إبراهيم بن طهمان بن شعبة الخراساني، أبو سعيد الهروي",                                    # 0
    "٢٧٣٩ - ع: شعبة بن الحجاج بن الورد العتكي الأزدي ، أبو بسطام",                                      # 1
    "٢٧٥٥ - م د س: شعيب بن الليث بن سعد بن عبد الرحمن الفهمي ، مولاهم، أبو عبد الملك",                  # 2
    "٥٠١٦ - ع: ليث بن سعد بن عبد الرحمن الفهمي ، أبو الحارث المصري",                                   # 3
    "٦٧٧٤ - س: ياسين بن عبد الاحد بن أبي زرارة ، واسمه الليث بن عاصم بن كليب القتباني",                 # 4
    "إسماعيل ابن جرير عن قزعة، عن ابن عمر. روى له أبو داود. - ع: إسماعيل بن جعفر بن أبي كثير الأنصاري",   # 5
    "٥٠٨٦ - ع: محمد بن بشار بن عثمان بن داود بن كيسان العبدي ، أبو بكر البصري",                        # 6
    "٢٧٤١ - د: شعبة بن دينار القرشي الهاشمي",                                                       # 7
]


@unittest.skipUnless(HAVE_TOOL, "collaboration/ or engine/ not checked out")
class TestNames(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = wb.Table(HEADERS)

    def test_a_descendant_is_another_man(self):
        self.assertEqual(self.table.check("شعبه", 0), "other")
        self.assertEqual(self.table.kind("شعبه", 0), "ancestor")
        self.assertEqual(self.table.check("شعبه", 1), "fits")

    def test_the_article_does_not_make_another_man(self):
        self.assertEqual(self.table.check("الليث", 2), "other")
        self.assertEqual(self.table.check("الليث بن سعد", 3), "fits")
        self.assertEqual(self.table.fitting("الليث بن سعد"), {3})
        self.assertEqual(self.table.fitting("الليث"), {3})         # not row 4, where the name comes up in a remark

    def test_a_row_with_two_headings(self):
        self.assertEqual(self.table.check("اسماعيل بن جعفر", 5), "fits")

    def test_the_written_name_is_cleaned(self):
        for written in ("محمد بن بشار قالا", "محمد بن المثني ومحمد بن بشار", "شعبه ومحمد بن بشار", "محمد بن بشار: ان رجلا"):
            with self.subTest(written=written):
                self.assertEqual(self.table.check(written, 6), "fits")

    def test_the_right_row_needs_one_answer(self):
        chain = [["محمد بن بشار", 6, False], ["شعبه", 0, False]]
        self.assertEqual(wb.right_row(self.table, chain, 1, ({6: {1}}, {})), (1, "name and neighbour"))
        self.assertEqual(wb.right_row(self.table, chain, 1, ({6: {1, 7}}, {})), (None, "several"))

    def test_only_the_scored_part_counts(self):
        links = lambda *uids: [["x", u, False] for u in uids]  # noqa: E731
        self.assertEqual(list(wb.scored_part(links(1, 2, 3))), [0, 1, 2])
        self.assertEqual(list(wb.scored_part(links(None, 2, 3))), [1, 2])
        self.assertEqual(list(wb.scored_part(links(1, None, 3))), [])


@unittest.skipUnless((OUT / "wrong_bindings.json").exists(), "docs/ not checked out")
class TestDelivered(unittest.TestCase):
    def test_the_three_files_agree(self):
        report = json.loads((OUT / "wrong_bindings.json").read_text(encoding="utf-8"))
        total = report["total"]
        wrong = sum(total[f"{p} other"] for p in ("first", "middle", "last"))
        self.assertEqual((total["links"], wrong, total["scored units with a wrong link"]), (325394, 65228, 36069))
        with open(OUT / "wrong_bindings.tsv", encoding="utf-8", newline="") as handle:
            pairs = list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))
        self.assertEqual((len(pairs), sum(int(p["links"]) for p in pairs)), (report["pairs"], wrong))
        count = Counter()
        with open(OUT / "wrong_bindings_units.jsonl", encoding="utf-8") as handle:
            for unit in map(json.loads, handle):
                count.update(units=1, links=len(unit["wrong"]))
        self.assertEqual((count["units"], count["links"]), (total["units with a wrong link"], wrong))


if __name__ == "__main__":
    unittest.main()
