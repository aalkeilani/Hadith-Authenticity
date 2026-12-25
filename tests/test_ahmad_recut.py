"""R13: the page re-cut of the Musnad of Ahmad. The tests that read data/texts
are skipped where the sparse checkout leaves it out."""
import json
import sys
import tempfile
import unittest
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "recut"))
import ahmad_recut as A  # noqa: E402

RAW = A.ih.TEXTS / f"{A.BOOK}_raw.txt"
ROWS = A.OUT / "ahmad_recut_units.jsonl"


class TestOrder(unittest.TestCase):
    def test_volume_then_page_without_dots_and_title_pages(self):
        pieces = [("2", 1, "مُسْنَدُ الإمام أحمد بن حنبل\nحققه"), ("2", 5, "٣ - حَدَّثَنَا زيد"), ("1", 9, "عن عمرو"),
                  ("1", 8, "٢ - حَدَّثَنَا بكر"), ("2", 4, "مُسْنَدُ أَبِي هُرَيْرَةَ"), ("1", 10, ". . . .")]
        self.assertEqual(A.recut_order(pieces), [3, 2, 4, 1])

    def test_repeated_page_stops_the_run(self):
        with self.assertRaises(ValueError):
            A.recut_order([("1", 1, "٢ - حَدَّثَنَا بكر"), ("1", 1, "عن عمرو")])

    def test_tags_round_trip(self):
        for index in (0, 199, 200, 23338):
            self.assertEqual(A.untag(A.TAG.fullmatch(A.tag(index))), index)

    def test_kinds(self):
        old = {"parts": [(1, "حدثنا زيد"), (2, "عن عمرو، قال: نعم"), (3, "الجزء الاول")]}
        new = {"parts": [(1, "حدثنا زيد"), (4, "عن بكر، قال: لا"), (5, "\nحديث ابي بصره الغفاري\n")]}
        self.assertEqual(A.kinds_of(old, new, {3}), ["pages_restored", "foreign_pages_removed", "front_matter_removed",
                                                     "next_heading_changed"])


@unittest.skipUnless(RAW.exists(), "data/texts is not in this checkout")
class TestSource(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source, cls.pieces = A.ih.load_pieces(A.BOOK)

    def test_order_is_sound(self):
        order, front = A.recut_order(self.pieces), A.front_matter(self.pieces)
        with_letters = [i for i, p in enumerate(self.pieces) if A.ih.LETTER.search(p[2])]
        self.assertEqual(sorted([*order, *front]), with_letters)     # nothing lost, nothing twice
        self.assertLess(len(A.ih.broken_joins(self.pieces, order)), 8)
        self.assertGreater(len(A.ih.broken_joins(self.pieces, range(len(self.pieces)))), 400)   # the check can fail

    def test_cut_gives_the_stored_units_and_the_recut_keeps_them_all(self):
        with tempfile.TemporaryDirectory() as folder:
            texts = [A.emitted_text(self.source), A.recut_text(self.pieces, A.recut_order(self.pieces))]
            with ProcessPoolExecutor(2) as pool:
                old, new = pool.map(A.cut, texts, [Path(folder, "old"), Path(folder, "new")])
        A.in_stored_order(old, A.load_stored()[0])
        self.assertEqual({u["key"]: u["num"] for u in old}, {u["key"]: u["num"] for u in new})


@unittest.skipUnless(ROWS.exists(), "docs/proposals is not in this checkout")
class TestOutput(unittest.TestCase):
    def test_rows(self):
        with ROWS.open(encoding="utf-8") as fh:
            rows = {r["canonical_pos"]: r for r in map(json.loads, fh)}
        stats = json.loads((A.OUT / "ahmad_recut_stats.json").read_text(encoding="utf-8"))
        self.assertEqual(len(rows), stats["changed_units"])
        self.assertEqual(stats["units_old"], stats["units_new"])
        self.assertEqual(stats["scores"]["old_chains_not_giving_the_stored_score"], 0)
        for r in rows.values():
            self.assertTrue(r["change"])
            if not r["bound_changed"]:
                self.assertEqual(r["score_old"], r["score_new"])
            if r["clamped_new"]:                  # the Companion comes from the heading right above the unit
                self.assertIn(" ".join(r["section_new"].split()), r["heading_new"])
        tawaf = next(r for r in rows.values() if r["num"] == 4844)
        self.assertIn("الطواف الاول خب ثلاثه", tawaf["body_new"])


if __name__ == "__main__":
    unittest.main()
