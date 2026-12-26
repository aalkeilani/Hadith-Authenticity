"""D3: what the A2 classifier is told about the last man of a chain (tools/a2/run_a2.py, STATUS).
The A2 golden set is Pax's gate and is never read here."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INBOX = ROOT / "collaboration" / "claude_inbox"
MODULE = INBOX / "round-A2b" / "a2_classify.py"
CHANGED = INBOX / "round-A2c" / "a2c_changed_units.jsonl"
SAMPLE = ROOT / "data" / "artifacts" / "a2_dev_sample.json"
TRUTH = ROOT / "data" / "artifacts" / "a2_dev_truth.json"
TABLE = ROOT / "data" / "canonical" / "tahdhib_merged_v49ks.jsonl"
HAVE_B7 = (ROOT / "data" / "artifacts" / "tahdhib_pages.jsonl").exists() and (ROOT / "engine" / "extract13.py").exists()
sys.path.insert(0, str(ROOT / "tools" / "a2"))
import run_a2  # noqa: E402


class TestTerminalRecord(unittest.TestCase):
    ROW = {"taqrib": {"tabaqa": 2}, "med_death": 93.5}

    def test_the_generation_comes_from_the_taqrib_entry(self):
        self.assertEqual(run_a2.terminal_record(7, self.ROW), {"uid": 7, "tabaqa": 2, "med_death": 93.5})
        self.assertIsNone(run_a2.terminal_record(7, self.ROW, "death")["tabaqa"])
        self.assertIsNone(run_a2.terminal_record(7, {"taqrib": None, "med_death": None})["tabaqa"])
        self.assertIsNone(run_a2.terminal_record(None, None))

    def test_verdicts(self):
        def rec(verdict):
            return run_a2.terminal_record(7, self.ROW, "verdicts", verdict)
        self.assertIs(rec("companion")["companion"], True)
        self.assertIs(rec("not")["companion"], False)
        self.assertEqual(rec("disputed"), {"uid": 7, "tabaqa": 2, "med_death": None})
        self.assertEqual(rec("no narrator"), {"uid": 7, "tabaqa": None, "med_death": None})
        self.assertEqual(rec("unknown"), run_a2.terminal_record(7, self.ROW))


@unittest.skipUnless(SAMPLE.exists() and TABLE.exists(), "dev sample not checked out")
class TestSample(unittest.TestCase):
    def test_the_sample_prints_the_same_generation(self):
        """The check that D2's corpus run would have failed."""
        rows = run_a2.read_jsonl(TABLE)
        printed = [t for u in json.loads(SAMPLE.read_text(encoding="utf-8")) for t in u["terminals"] if t]
        self.assertTrue(any(t["tabaqa"] is not None for t in printed))
        for t in printed:
            self.assertEqual(run_a2.terminal_record(t["uid"], rows[t["uid"]])["tabaqa"], t["tabaqa"])

    @unittest.skipUnless(MODULE.exists() and HAVE_B7, "collaboration/, engine/ or the biographies not checked out")
    def test_no_decided_label_is_wrong_with_the_verdicts(self):
        exact, decided, right, _ = run_a2.score_dev(MODULE, SAMPLE, TRUTH, "verdicts")
        self.assertEqual((exact, decided, right), (46, 42, 42))


@unittest.skipUnless(CHANGED.exists(), "collaboration/ not checked out")
class TestDelivered(unittest.TestCase):
    def test_counts_in_the_report(self):
        units = run_a2.read_jsonl(CHANGED)
        self.assertEqual(sum(u["death"] != u["generation"] for u in units), 2546)
        self.assertEqual(sum(u["generation"] != u["verdicts"] for u in units), 665)


if __name__ == "__main__":
    unittest.main()
