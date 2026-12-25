"""R11: the page re-cut of Ibn Hibban. The two tests that read data/texts are
skipped where the sparse checkout leaves it out."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "recut"))
import ibn_hibban_recut as R  # noqa: E402

RAW = R.TEXTS / "ibn_hibban_raw.txt"
ROWS = R.OUT / "ibn_hibban_recut_units.jsonl"
HEAD = "ذِكْرُ خبر\n%s - أَخْبَرَنَا زيد"


class TestOrder(unittest.TestCase):
    def order(self, *pieces):
        return R.recut_order(list(pieces))

    def test_volume_page_then_carried_text(self):
        pieces = [("2", 5, HEAD % "٣"), ("1", 9, HEAD % "٢"), ("1", 8, HEAD % "١" + " عن"), ("1", 9, "عمرو قال نعم"),
                  ("1", 10, ". . . .")]
        self.assertEqual(self.order(*pieces), [2, 3, 1, 0])

    def test_twin_stands_beside_its_twin(self):
        pieces = [("1", 1, HEAD % "١"), ("1", 1, HEAD % "٢"), ("1", 1, "ذكر آخر\n…\n" + HEAD % "١")]
        self.assertEqual(self.order(*pieces), [0, 2, 1])

    def test_hadith_that_ends_on_its_own_page(self):
        pieces = [("1", 1, HEAD % "١" + " نعم."), ("1", 2, "عن عمرو قال نعم."), ("1", 2, HEAD % "٢" + " عن أوس،"),
                  ("1", 3, HEAD % "٣")]
        self.assertEqual(self.order(*pieces), [0, 2, 1, 3])

    def test_headings(self):
        self.assertTrue(R.opens_new("ذكرالإباحة للمرء"))
        for text in ("ذَكَرْنَاهُمَا، لأن", "بَابِ الْحُجْرَةِ فرأيتها", "قال أبو حاتم"):
            self.assertFalse(R.opens_new(text), text)


@unittest.skipUnless(RAW.exists(), "data/texts is not in this checkout")
class TestSource(unittest.TestCase):
    def test_order_is_sound(self):
        _, pieces = R.load_pieces(R.BOOK)
        order = R.recut_order(pieces)
        with_letters = [i for i, p in enumerate(pieces) if R.LETTER.search(p[2])]
        self.assertEqual(sorted(order), with_letters)          # nothing lost, nothing twice
        self.assertLess(len(R.broken_joins(pieces, order)), 12)
        self.assertGreater(len(R.broken_joins(pieces, range(len(pieces)))), 500)   # the check can fail

    def test_parse_gives_the_stored_units(self):
        source, _ = R.load_pieces(R.BOOK)
        R.check_stored(R.units(R.emitted_text(source)))


@unittest.skipUnless(ROWS.exists(), "docs/proposals is not in this checkout")
class TestOutput(unittest.TestCase):
    def test_rows(self):
        with ROWS.open(encoding="utf-8") as fh:
            rows = {r["canonical_pos"]: r for r in map(json.loads, fh)}
        stats = json.loads((R.OUT / "ibn_hibban_recut_stats.json").read_text(encoding="utf-8"))
        self.assertEqual(len(rows), stats["changed_units"])
        self.assertEqual(stats["units_old"], stats["units_new"])
        self.assertEqual(stats["scores"]["old_chains_not_giving_the_stored_score"], 0)
        for r in rows.values():
            self.assertTrue(r["change"])
            self.assertTrue(r["body_old"] != r["body_new"] or r["chains_changed"])
            if not r["chains_changed"]:
                self.assertEqual(r["score_old"], r["score_new"])
        faatiha = next(r for r in rows.values() if r["num"] == 1793)
        self.assertIn("لا صلاه لمن لم يقرا بام القران", faatiha["body_new"])
        self.assertNotIn("لا صلاه لمن لم يقرا بام القران", faatiha["body_old"])


if __name__ == "__main__":
    unittest.main()
