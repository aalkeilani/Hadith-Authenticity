"""B7: the Companion-flag audit (docs/proposals/companion_flag.md) still follows from the
stored files. If one of these fails, report it; do not edit data/ and do not tune to it.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import companion_effect as E  # noqa: E402
import companion_flag as C  # noqa: E402

HAVE_SOURCES = (C.ART / "tahdhib_pages.jsonl").exists() and (ROOT / "engine" / "extract13.py").exists()


class TestReading(unittest.TestCase):
    def test_statement_about_the_man_himself(self):
        self.assertEqual(C.says("سنان بن سنة الأسلمي المدني . له صحبة"), "companion")
        self.assertEqual(C.says("جدامة بنت وهب الأسدية، لها صحبة"), "companion")
        self.assertEqual(C.says("مختلف في صحبته"), "disputed")
        self.assertEqual(C.says("مقبول من الثالثة ووهم من زعم أن له صحبة"), "not")
        self.assertIsNone(C.says("ثقة من الثالثة"))

    def test_statement_about_a_relative_or_patron_does_not_count(self):
        self.assertIsNone(C.says("محمد بن بشر الأسلمي الكوفي ، وجده بشير له صحبة"))
        self.assertIsNone(C.says("أبو مدلة المدني ، مولى عائشة أم المؤمنين"))
        self.assertEqual(C.says("عائشة بنت أبي بكر الصديق أم المؤمنين"), "companion")

    def test_names(self):
        self.assertTrue(C.same_name("٣٥٦٤ - ع: عبد الله بن مسعود بن غافل", "عبد الله ابن مسعود ابن غافل بمعجمة"))
        self.assertFalse(C.same_name("٤٠٨٩ - ع: علي بن أبي طالب ، واسمه", "عمر ابن علي ابن أبي طالب"))

    def test_only_the_scored_part_of_a_chain_is_used(self):
        self.assertEqual(E.used_part([None, 1, 2, 2, 3]), [1, 2, 3])
        self.assertEqual(E.used_part([1, None, 3]), [])


class TestStoredResult(unittest.TestCase):
    def test_counts_add_up(self):
        s = json.loads(C.OUT.read_text(encoding="utf-8"))
        listed = [json.loads(line) for line in C.ROWS_OUT.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(s["flagged"], sum(r["flag"] for r in listed))
        for part in ("flagged_by_verdict", "flagged_what_set_it"):
            self.assertEqual(sum(s[part].values()), s["flagged"] - sum(r["flag"] and r["merged_away"] for r in listed))

    def test_flag_count_matches_the_table(self):
        s = json.loads(C.OUT.read_text(encoding="utf-8"))
        self.assertEqual(s["flagged"], sum(bool(r["is_sahabi"]) for r in C.read_jsonl(C.TABLE)))

    @unittest.skipUnless(HAVE_SOURCES, "data/artifacts or engine/ not in this checkout")
    def test_summary_matches_the_data(self):
        self.assertEqual(C.summary(C.rows_judged()), json.loads(C.OUT.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
