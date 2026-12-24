"""C4: the quoted Spearman against the held-out Taqrib grades still follows from the
stored files. If one of these fails, the data or the documents changed: report it
(docs/proposals/taqrib_spearman.md), do not edit data/ and do not tune to it.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import taqrib_spearman as T  # noqa: E402

STORED = json.loads(T.OUT.read_text(encoding="utf-8"))
HAVE_ENGINE = T.GRADE_SOURCE.exists()  # absent in the sparse checkout of the CI job


class TestSpearman(unittest.TestCase):
    def test_known_values(self):
        self.assertAlmostEqual(T.spearman([1, 2, 3, 4], [10, 20, 30, 40]), 1.0)
        self.assertAlmostEqual(T.spearman([1, 2, 3, 4], [4, 3, 2, 1]), -1.0)
        self.assertAlmostEqual(T.spearman([1, 2, 3], [1, 1, 2]), 0.8660254, places=6)  # with a tie

    def test_concordance_counts_only_pairs_with_different_grades(self):
        post = {k: {"mem_mean": m} for k, m in {"a": 0, "b": 1, "c": 2}.items()}
        self.assertEqual(T.concordance(post, {"a": 1, "b": 1, "c": 2}), 1.0)
        self.assertEqual(T.concordance(post, {"a": 2, "b": 1, "c": 1}), 0.0)

    def test_stored_result_reproduces_the_quoted_numbers(self):
        for part in ("headline", "harness_check_ent15"):
            self.assertAlmostEqual(STORED[part]["rho"], STORED[part]["quoted"], delta=0.0005)
        self.assertIn("0.708", (ROOT / "README.md").read_text(encoding="utf-8"))

    @unittest.skipUnless(HAVE_ENGINE, "engine/ not in this checkout")
    def test_whole_population_values_match_the_data(self):
        for k, v in T.measure_canonical().items():
            self.assertEqual(v, STORED["wider_populations"][k], k)

    @unittest.skipUnless(HAVE_ENGINE and T.COHORT.exists(), "engine/ or results/ not in this checkout")
    def test_headline_matches_the_data(self):
        post, cohort = T.load(T.CANONICAL), json.loads(T.COHORT.read_text(encoding="utf-8"))
        answer = T.grades(post, cohort, T.engine_grade_rank())
        got = T.score(post, answer)
        self.assertEqual((got["n"], got["rho"]), (STORED["headline"]["n"], STORED["headline"]["rho"]))


if __name__ == "__main__":
    unittest.main()
