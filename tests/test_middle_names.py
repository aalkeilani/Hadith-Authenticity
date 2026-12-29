"""B19: names left out inside a chain (tools/audits/middle_names.py)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if not (ROOT / "engine").exists() or not (ROOT / "collaboration").exists():
    raise unittest.SkipTest("collaboration/ or engine/ not checked out")
sys.path[:0] = [str(ROOT / "tools" / "audits"), str(ROOT / "tests")]
import middle_names as mn  # noqa: E402
import short_chains as sc  # noqa: E402
from test_short_chains import engine_regex  # noqa: E402

DOCS = ROOT / "docs" / "proposals"
REPORT = json.loads((DOCS / "middle_names.json").read_text(encoding="utf-8"))
LINES = [json.loads(line) for line in (DOCS / "middle_names_units.jsonl").read_text(encoding="utf-8").splitlines()]
NAMES = {"نافع", "سعيد", "الزهري", "شعبه", "سفيان", "حجاج", "محمد", "يحيي", "حسن", "عطاء", "مجاهد", "ثابت", "انس", "قتاده", "وكيع", "ابراهيم", "يعقوب", "مسلم"}


class TestKinds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.regex, _ = engine_regex()
        cls.judge = mn.Judge(sc.Reader(lambda w: w in NAMES, {"انس", "ابن عمر", "عائشه"}), {"غندر"})

    def kinds(self, text):
        (names, _, _, between, links, head), = mn.places(text, self.regex)
        return [(kind, lost) for _, kind, lost in self.judge.chain(names, between, links, head)]

    def test_a_gap(self):
        self.assertEqual(self.kinds("حدثنا يحيي، حدثنا سفيان، يعني ابن حسين، عن الزهري، عن النبي"), [("gap", ["سفيان"])])

    def test_two_routes_in_one(self):
        self.assertEqual(self.kinds("حدثنا حسن، حدثنا ابن لهيعه، قال: وحدثنا يحيي، حدثنا قتاده، عن النبي"), [("joined", ["ابن لهيعه"])])

    def test_the_report_has_begun(self):
        text = "حدثنا يحيي، عن ثابت، عن انس، قال: نهي النبي عن ذلك. وقال شعبه: عن قتاده، عن النبي"
        self.assertEqual(self.kinds(text), [("run-on", ["انس"])])

    def test_nothing_is_missing(self):
        self.assertEqual(self.kinds("حدثنا محمد، حدثنا شعبه. وحجاج، حدثنا شعبه، عن قتاده، عن النبي"), [("same", ["شعبه"])])
        self.assertEqual(self.kinds("حدثنا سفيان، عن عطاء، وعن مجاهد، عن النبي")[-1][0], "beside")
        self.assertEqual(self.kinds("حدثنا غندر، حدثنا شعبه، عن قتاده، عن النبي"), [])

    def test_the_first_man(self):
        self.assertEqual(self.kinds("حدثنا ابراهيم. حدثنا وكيع، عن سفيان، عن النبي"), [("start", ["ابراهيم"])])

    def test_places_agree_with_the_reader_of_b16(self):
        text = "حدثنا محمد، حدثنا شعبه ح حدثنا يحيي، حدثنا شعبه، عن قتاده، عن النبي"
        self.assertEqual([p[:4] for p in mn.places(text, self.regex)], sc.ends(text, self.regex))

    def test_same_man(self):
        self.assertTrue(mn.same_man(["الليث"], ["ليث", "بن", "سعد"]))
        self.assertTrue(mn.same_man(["ابن", "المبارك"], ["عبد", "الله"]))
        self.assertFalse(mn.same_man(["ابيه"], ["ابيه"]))
        self.assertFalse(mn.same_man(["سفيان"], ["شعبه"]))


class TestReport(unittest.TestCase):
    def test_the_estimate_of_b16_is_split_completely(self):
        total = REPORT["total"]
        self.assertEqual(sum(n for k, n in total.items() if k.startswith("B16's estimate: ")), total["chains of B16's estimate"])
        old = json.loads((DOCS / "short_chains.json").read_text(encoding="utf-8"))["total"]
        self.assertEqual(total["chains of B16's estimate"], old["chains with a name left out in the middle"])
        self.assertEqual(total["chains"], old["chains"])

    def test_every_chain_is_counted_once(self):
        t = REPORT["total"]
        rest = sum(n for k, n in t.items() if k.startswith("no fault here, but"))
        others = t["chains"] - t["chains short (B16) or with any fault here"] - t["chains neither short nor faulty here"] - rest
        old = json.loads((DOCS / "short_chains.json").read_text(encoding="utf-8"))["total"]
        self.assertGreaterEqual(others, 0)                       # chains that end in no name, or with two men read as one
        self.assertLessEqual(others, old["chains no name"] + old["chains swallowed"])

    def test_file_and_counts_agree(self):
        total = REPORT["total"]
        self.assertEqual(len(LINES), total["hadiths with any fault here"])
        self.assertEqual(len({(r["book"], r["pos"]) for r in LINES}), len(LINES))
        for kind in mn.FAULTS:
            chains = {(r["book"], r["pos"], c) for r in LINES for c, _, k, _ in r["middle"] if k == kind}
            self.assertEqual(len(chains), total["chains with: " + kind], kind)

    def test_only_a_joined_route_or_a_run_on_may_lack_a_name(self):
        for r in LINES:
            for _, place, kind, lost in r["middle"]:
                self.assertTrue(lost or kind in ("joined", "run-on"))
                self.assertEqual(place == -1, kind == "start")


if __name__ == "__main__":
    unittest.main()
