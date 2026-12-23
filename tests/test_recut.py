"""Track R page re-cut (tools/recut/recut.py) on a small made-up book."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "recut"))
import recut  # noqa: E402

VOL, PAGE = "\n########## الجزء {} ##########\n", "\n--- [صفحة {}] ---\n"


def book(*pages):
    return "header\n" + "".join(VOL.format(v) + PAGE.format(p) + t for v, p, t in pages)


TEXT = book(
    ("1", 1, "١ - حدثنا زيد عن عمرو قال اول"),
    ("مقدمة", 2, "كلام المحقق"),
    ("1", 3, "٣ - حدثنا سعيد"),
    ("1", 2, "تمام الحديث\n٢ - حدثنا بكر"),
    ("2", 1, "٤ - حدثنا خالد"),
)


def no_positions(book_name, old):
    return {}


def words(body):
    """Stands in for the engine's chain extractor (engine/ is not in the CI checkout)."""
    return body.count("عن")


class RecutTest(unittest.TestCase):
    def test_title_pages_left_out(self):
        pages = [("1", 1, "١ - حدثنا زيد"), ("2", 1, "السنن"), ("2", 4, "جَميع الحقوق محفوظة\n٢٢١ - هاتف"),
                 ("2", 5, "٢ - حدثنا بكر")]
        self.assertEqual(recut.title_pages(pages), {1, 2})
        self.assertEqual(recut.recut_order(pages), [0, 3])
        with self.assertRaises(ValueError):
            recut.title_pages([("2", 1, "١ - حدثنا زيد"), ("2", 2, "حقوق الطبع محفوظة")])

    def test_broken_joins(self):
        pages = [("1", 1, "١ - حدثنا زيد عن"), ("1", 3, "بابُ الصلاة\n٢ - حدثنا بكر."), ("1", 2, "عمرو قال تم.")]
        self.assertEqual(recut.broken_joins(pages, [0, 1, 2]), (2, [(0, 1)]))
        self.assertEqual(recut.broken_joins(pages, [0, 2, 1]), (2, []))
        ornament = [("1", 1, "آخر كتاب الجمعة\n* * *\n"), ("1", 2, "١٤ - كتاب تقصير الصلاة")]
        self.assertEqual(recut.broken_joins(ornament, [0, 1]), (1, []))

    def setUp(self):
        self.rows, self.stats = recut.run("abudawud", TEXT, no_positions, words)
        self.by_num = {r["num"]: r for r in self.rows}

    def test_page_restored_and_introduction_removed(self):
        r = self.by_num[1]
        self.assertEqual(r["body_new"], "حدثنا زيد عن عمرو قال اول تمام الحديث")
        self.assertIn("كلام المحقق", r["body_old"])
        self.assertEqual(r["pages_new"], ["1/1", "1/2"])
        self.assertEqual(set(r["change"]), {"pages_restored", "introduction_removed", "introduction_label_removed"})

    def test_foreign_page_removed(self):
        self.assertEqual(self.by_num[3]["body_new"], "حدثنا سعيد")
        self.assertEqual(self.by_num[3]["change"], ["foreign_pages_removed"])

    def test_counts_and_order(self):
        self.assertEqual((self.stats["units_old"], self.stats["units_new"]), (4, 4))
        self.assertEqual(sorted(self.by_num), [1, 3])
        self.assertEqual(self.stats["chains_changed"], 0)
        cont = self.stats["number_continuity"]
        self.assertEqual((cont["emitted"]["backward_steps"], cont["recut"]["backward_steps"]), (1, 0))

    def test_repeated_page_stops_the_run(self):
        with self.assertRaises(ValueError):
            recut.run("abudawud", book(("1", 1, "١ - حدثنا زيد"), ("1", 2, "ا"), ("1", 1, "ب")), no_positions, words)


if __name__ == "__main__":
    unittest.main()