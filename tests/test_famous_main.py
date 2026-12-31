"""B29: the table of famous Companions against the stored chains of `main` (tools/chain_reader/main_names.py, famous_main.py)."""
import json
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if not (ROOT / "engine").exists() or not (ROOT / "collaboration").exists():
    raise unittest.SkipTest("collaboration/ or engine/ not checked out")
sys.path[:0] = [str(ROOT / "tools" / "chain_reader"), str(ROOT / "tools" / "audits")]
import famous  # noqa: E402
import famous_main as fm  # noqa: E402
import main_names as mn  # noqa: E402

RESULT = json.loads((famous.OUT / "famous_main.json").read_text(encoding="utf-8"))
LINES = [json.loads(line) for line in (famous.OUT / "famous_main_units.jsonl").read_text(encoding="utf-8").splitlines()]


def unit(*chains):
    return {"book": "muwatta", "pos": 0, "num": "1", "fused": .5, "chains": [list(c) for c in chains]}


class TestNames(unittest.TestCase):
    def test_equal_chains_are_kept_once_with_the_first_writing(self):
        links = mn.unit_links([["مالك", "نافع"], ["مالك", "نافع مولى ابن عمر"], ["مالك", "ابن عمر"]], [[1, 2], [1, 2], [1, None]], [False, False, True])
        self.assertEqual(links, [[["مالك", 1, False], ["نافع", 2, False]], [["مالك", 1, False], ["ابن عمر", None, True]]])

    def test_a_chain_of_another_length_is_refused(self):
        with self.assertRaises(ValueError):
            mn.unit_links([["مالك", "نافع"]], [[1]], [False])

    def test_every_input_comes_from_the_fixed_commit(self):
        self.assertRegex(mn.COMMIT, r"^[0-9a-f]{40}$")
        self.assertEqual(mn.STAGE["tahdhib_merged_v49ks.jsonl"], "data/canonical/tahdhib_merged_v49kt.jsonl")
        self.assertTrue(set(mn.STAGE) >= {f"{b}.txt" for b in mn.SIX} | {f"item6_units_{b}_prod.jsonl" for b in mn.FOUR})


class TestLastMen(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = famous.read_table()

    def kinds(self, *chain):
        return [(own, kind) for _, _, _, own, kind in fm.last_men([unit(chain)], self.table)]

    def test_the_three_kinds(self):
        start = [["مالك", 1, False], ["نافع", 2, False]]
        self.assertEqual(self.kinds(*start, ["ابن عمر", 3482, False]), [(3482, "own row")])
        self.assertEqual(self.kinds(*start, ["ابن عمر", 9186, False]), [(3482, "another row")])
        self.assertEqual(self.kinds(*start, ["ابن عمر", None, False]), [(3482, "no row")])

    def test_who_is_left_out(self):
        start = [["مالك", 1, False], ["نافع", 2, False]]
        self.assertEqual(self.kinds(*start, ["ابن عمر", 9186, True]), [])          # Ahmad's section heading chose the row
        self.assertEqual(self.kinds(*start, ["عبد الله", 9186, False]), [])        # several Companions fit

    def test_other_spellings(self):
        self.assertEqual(self.kinds(["مالك", 1, False], ["الأعرج", 2, False], ["أبي هريرةَ", 5, False]), [(7302, "another row")])


class TestFiles(unittest.TestCase):
    def test_the_replay_and_the_headings(self):
        self.assertEqual(RESULT["commit"], mn.COMMIT)
        self.assertEqual(set(RESULT["replay"]), {*mn.SIX, "ahmad", *mn.FOUR})
        rows = RESULT["rows of the table"]
        self.assertEqual((rows["same heading as here"], rows["merged into another"]), (rows["rows"], 0))

    def test_the_counts_add_up(self):
        last, father = RESULT["last man"], RESULT["last man is «his father»"]
        for kind in fm.KINDS:
            self.assertEqual(sum(m[kind] for m in RESULT["men"]), last[kind])
            self.assertEqual(sum(b[kind] for b in RESULT["books"].values()), last[kind] + father[kind])
        off = sum(last[k] + father[k] for k in fm.KINDS[1:])
        self.assertEqual((sum(p["chains"] for p in RESULT["pairs"]), sum(len(u["last"]) for u in LINES)), (off, off))
        self.assertEqual(len(LINES), RESULT["hadiths with a last man off his row"])

    def test_the_units_file_agrees_with_the_pairs(self):
        pairs = Counter((fm.plain(written), row, own) for u in LINES for _, written, row, own in u["last"])
        self.assertEqual(pairs, Counter({(p["name"], p["row"], p["own row"]): p["chains"] for p in RESULT["pairs"]}))

    def test_every_frequent_pair_was_read(self):
        verdicts = fm.read_verdicts()
        self.assertEqual({(p["name"], p["row"], p["own row"]) for p in RESULT["pairs"] if p["chains"] >= 10} - set(verdicts), set())
        counts = Counter()
        for p in RESULT["pairs"]:
            for verdict, n in p["verdicts"].items():
                counts[verdict] += n
        self.assertEqual(dict(counts), RESULT["verdicts"])

    def test_the_report_quotes_the_counts(self):
        text = (famous.OUT / "famous.md").read_text(encoding="utf-8")
        section = re.split(r"(?m)^## ", text.split("\n## main\n", 1)[1])[0]
        last, father = RESULT["last man"], RESULT["last man is «his father»"]
        numbers = [RESULT["chains read"], sum(last.values()), *last.values(), *father.values(), RESULT["hadiths with a last man off his row"], *RESULT["verdicts"].values()]
        for number in numbers:
            self.assertIn(f"{number:,}", section)


if __name__ == "__main__":
    unittest.main()
