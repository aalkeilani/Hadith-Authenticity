"""C2: the headline counts quoted in README.md and docs/BENCHMARKS.md, re-measured
from data/canonical. If one of these fails, the data or the documents changed:
report the mismatch (docs/proposals/canonical_invariants.md), do not edit data/.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import canonical_invariants as C  # noqa: E402


class TestCanonicalInvariants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m = C.measure()

    def test_quoted_numbers_match_the_data(self):
        bad = [r for r in C.compare(self.m) if not r["match"]]
        self.assertEqual(bad, [], f"quoted numbers that the data no longer supports: {bad}")

    def test_quoted_numbers_still_appear_in_the_documents(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        bench = ROOT / "docs" / "BENCHMARKS.md"
        if bench.exists():  # absent in a sparse checkout without docs/
            text += bench.read_text(encoding="utf-8")
            for s in ("88,697", "25,477", "21,999/27,028", "3,666 clusters"):
                self.assertIn(s, text)
        for s in ("11,047", "88,405", "60,842"):
            self.assertIn(s, text)

    def test_stored_summaries_agree_with_the_unit_lists(self):
        for k, v in self.m.items():
            if k.startswith("summary_agrees_"):
                self.assertTrue(v, k)

    def test_graph_edges_are_distinct_and_in_range(self):
        self.assertEqual(self.m["graph_edges"], self.m["graph_edges_distinct_pairs"])
        self.assertEqual(self.m["scored_units_all"], 60842)
        self.assertEqual(self.m["units_all"], 75807)


if __name__ == "__main__":
    unittest.main()
