"""B17: marks of B10 taken back, because the row is the entry for the person written (tools/audits/unnamed_entries.py)."""
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import unnamed_entries as T  # noqa: E402

HAVE_TOOL = (ROOT / "collaboration" / "claude_inbox" / "round-A2d" / "a2_classify.py").exists() and (ROOT / "engine" / "extract13.py").exists()
HEADING = "موسى ابن عبد الله عن امرأة صحابية لم تسم د ق [] نافع مولى ابن عمر عن امرأة ابن عمر هي صفية بنت أبي عبيد"


def marked(name):
    lines = (T.DOCS / f"{name}_units.jsonl").read_text(encoding="utf-8").splitlines()
    return {(r["book"], r["pos"], w[0], w[1]) for r in map(json.loads, lines) for w in r["wrong"]}


class TestHeadings(unittest.TestCase):
    def test_every_part_gives_its_opener(self):
        self.assertEqual(T.openers(HEADING), ["موسى ابن عبد الله", "نافع مولى ابن عمر"])
        self.assertEqual(T.openers("أبو قلابة أيضا. عن: بعض أزواج النبي • د: أبو المثنى الأملوكي. عن: ابن أخت عبادة")[0], "أبو قلابة أيضا")

    @unittest.skipUnless(HAVE_TOOL, "collaboration/ or engine/ not checked out")
    def test_a_candidate_needs_the_man_before(self):
        import wrong_bindings as wb
        headers = [""] * (max(T.ROWS) + 1)
        headers[11042] = HEADING
        table = wb.Table(headers)
        unit = lambda before: {"book": "x", "pos": 0, "chains": [[[before, 1, False], ["صفية بنت أبي عبيد", 11042, False]]]}  # noqa: E731
        self.assertEqual(list(T.find([unit("نافع")], table, wb.A2D.units)), [("x", 0, 0, 1)])
        self.assertEqual(T.find([unit("سالم")], table, wb.A2D.units), {})


class TestDelivered(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = T.read_table()

    def test_the_verdicts(self):
        self.assertEqual(Counter(r["verdict"] for r in self.table.values()), {"right": 21, "kept": 22})
        safiyya = [r for r in self.table.values() if r["row"] == 11042]
        self.assertEqual({(r["verdict"], r["own_row"]) for r in safiyya}, {("right", 8407)})
        self.assertEqual(len(safiyya), 12)
        self.assertTrue(all(r["row"] in T.ROWS and r["why"] for r in self.table.values()))

    def test_the_marks_follow_the_verdicts(self):
        own, files = T.his_entry(), ("namesake_bindings", "kin_words", "no_name", "grandfather_links", "phrase_links", "by_name_links")
        self.assertEqual(own & set().union(*map(marked, ("wrong_bindings", *files))), set())     # no other audit marks them now
        self.assertEqual(set(self.table) - own - marked("wrong_bindings"), set())
        report = json.loads((T.DOCS / "wrong_bindings.json").read_text(encoding="utf-8"))
        self.assertEqual(report["total"]["the entry for this person"], len(own))


if __name__ == "__main__":
    unittest.main()
