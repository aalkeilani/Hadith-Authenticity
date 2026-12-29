"""B16: chains that stop before the last name (tools/audits/short_chains.py)."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if not (ROOT / "engine").exists() or not (ROOT / "collaboration").exists():
    raise unittest.SkipTest("collaboration/ or engine/ not checked out")
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import short_chains as sc  # noqa: E402

DOCS = ROOT / "docs" / "proposals"
REPORT = json.loads((DOCS / "short_chains.json").read_text(encoding="utf-8"))
LINES = [json.loads(line) for line in (DOCS / "short_chains_units.jsonl").read_text(encoding="utf-8").splitlines()]
NAMES = {"نافع", "سعيد", "الزهري", "علقمه", "وائل", "عروه", "عمرو", "علي", "محمد", "انس", "جابر", "شعبه", "بشر", "عائشه"}


def engine_regex():
    """CHAIN_RE as the engine has it, without loading the engine (it needs numpy and its data files)."""
    source = (ROOT / "engine" / "fusion_v49e10.py").read_text(encoding="utf-8")
    space = {"re": re}
    exec(source[source.index("VERBS = "):source.index("def extract_all_chains")], space)  # noqa: S102
    return space["CHAIN_RE"], source


class TestWalk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.regex, cls.source = engine_regex()

    def test_the_engine_still_splits_and_stops_this_way(self):
        self.assertIn(f"re.split(r'{sc.HAWALA}', body)", self.source.replace('"', "'"))
        self.assertIn("seg[m.end():m.end() + 30] or 'ﷺ' in seg[m.start():m.end() + 30]", self.source)

    def test_the_two_causes(self):
        rule = "حدثنا مالك، عن نافع، عن ابن عمر، قال رسول الله صلي الله عليه وسلم"
        unseen = "حدثنا مالك، عن نافع، عن ابن عمر، قال: كان الناس يصلون في رحالهم اذا نزل المطر من الليل"
        for text, cause in ((rule, sc.RULE), (unseen, sc.UNSEEN)):
            (names, why, tail, _), = sc.ends(text, self.regex)
            self.assertEqual((names, why), (["مالك", "نافع"], cause))
            self.assertIn("ابن عمر", tail)

    def test_a_route_that_joins_another(self):
        text = "حدثنا مسدد، حدثنا شعبه ح حدثنا محمد، حدثنا شعبه، عن انس، عن النبي"
        first, last = sc.ends(text, self.regex)
        self.assertEqual(first[:2], (["مسدد", "شعبه"], sc.JOINS))
        self.assertNotEqual(last[1], sc.JOINS)


class TestFollow(unittest.TestCase):
    reader = sc.Reader(lambda w: w in NAMES, {"ابو هريره", "عائشه", "انس", "ابن عمر", "جابر"})

    def names(self, tail):
        return [" ".join(words) for words, _ in self.reader.follow(tail)]

    def test_reads_on(self):
        self.assertEqual(self.names("، عن ابن عمر، قال: كان"), ["ابن عمر"])
        self.assertEqual(self.names("، قال: سمعت ابا هريره يقول: قال رسول الله"), ["ابا هريره"])
        self.assertEqual(self.names("، عن الزهري، عن عروه، عن عائشه: ان النبي"), ["الزهري", "عروه", "عائشه"])
        self.assertEqual(self.names(" عن علي ﵁ قال: نهاني"), ["علي"])                     # «علي» is also «على»
        self.assertEqual(self.names("، ان عائشه قالت: كنت"), ["عائشه"])
        self.assertEqual(self.names("حدث، عن وائل قال: اتيت"), ["وائل"])                  # «أبا بشر ي|حدث»
        self.assertEqual(self.names(" حدثه، انه سمع انس بن مالك يقول"), ["انس بن مالك"])

    def test_stops_where_the_report_begins(self):
        for tail in ("، عن النبي صلي الله عليه وسلم قال", "، قال: سمعت رسول الله يقول", " قال رسول الله", "، قال: كنا نصلي", "",
                     "عن رجلا منكم مخافه الناس", "، ان عائشه كانت تصلي", " علي المنبر عن الشغار"):
            self.assertEqual(self.names(tail), [], tail)

    def test_who_he_is(self):
        self.assertEqual([k for _, k in self.reader.follow("، عن ابيه، عن جده، عن رجل، قال")], ["kin", "kin", "unnamed"])
        self.assertTrue(self.reader.companion(["ابي", "هريره", "روايه"]))
        self.assertTrue(self.reader.companion(["انسا"]))
        self.assertFalse(self.reader.companion(["عمر", "بن", "عبد", "العزيز"]))

    def test_two_men_read_as_one(self):
        self.assertTrue(self.reader.swallowed("نافع انه سمع ابن عمر يقول:"))
        self.assertFalse(self.reader.swallowed("ابي هريره ان رجلا اتي"))

    def test_verdicts(self):
        judge = lambda last, tail, why=sc.UNSEEN: sc.judge(self.reader, ["شعبه", last], why, tail, ["، عن بشر"])[0]  # noqa: E731
        self.assertEqual(judge("نافع", "، عن ابن عمر، قال"), "short")
        self.assertEqual(judge("ابن عمر", "، عن النبي"), "whole")
        self.assertEqual(judge("عن علي", "، عن النبي"), "whole")
        self.assertEqual(judge("الشغار", "، عن نافع"), "no name")
        self.assertEqual(judge("نافع", "", sc.JOINS), "joins")


class TestReport(unittest.TestCase):
    def test_file_and_counts_agree(self):
        total = REPORT["total"]
        self.assertEqual(len(LINES), total["hadiths with a short chain"])
        self.assertEqual(sum(len(r["short"]) for r in LINES), total["chains short"])
        self.assertEqual(sum(v for k, v in total.items() if k.startswith("cause: ")), total["chains short"])
        self.assertEqual(sum(v for k, v in total.items() if k.startswith("last name left out: ")), total["chains short"])
        kinds = ("short", "whole", "no name", "swallowed", "joins")
        self.assertEqual(sum(total["chains " + k] for k in kinds), total["chains"])

    def test_chains_that_end_with_the_section_heading(self):
        marked = [r["book"] for r in LINES for s in r["short"] if s[3:]]
        self.assertEqual(marked, ["ahmad"] * REPORT["total"]["short chains whose last man was set by Ahmad's section heading"])

    def test_every_line_names_somebody(self):
        self.assertEqual(len({(r["book"], r["pos"]) for r in LINES}), len(LINES))
        for r in LINES:
            for _, cause, lost, *more in r["short"]:
                self.assertIn(more, ([], ["heading"]))
                self.assertIn(cause, ("rule", "unseen", "limit", "joins"))
                self.assertTrue(lost and all(lost))


if __name__ == "__main__":
    unittest.main()
