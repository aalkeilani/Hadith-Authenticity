"""B20: the trial chain reader (tools/chain_reader/) and the files it wrote."""
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if not (ROOT / "engine").exists() or not (ROOT / "collaboration").exists():
    raise unittest.SkipTest("collaboration/ or engine/ not checked out")
sys.path[:0] = [str(ROOT / "tools" / "chain_reader"), str(ROOT / "tools" / "audits")]
import middle_names as mn  # noqa: E402
import short_chains as sc  # noqa: E402
from reader import Chains  # noqa: E402

OUT = ROOT / "docs" / "proposals" / "chain_reader"
SUMMARY = json.loads((OUT / "summary.json").read_text(encoding="utf-8"))
NAMES = ("مالك نافع سعيد الزهري شعبه سفيان حجاج محمد يحيي حسن عطاء مجاهد ثابت انس قتاده وكيع ابراهيم يعقوب مسدد زهير اسحاق جرير منصور هشام الليث عروه سالم "
         "ايوب القاسم حماد يزيد وهب واصل علي عمرو جعفر معمر يونس عقيل بشير داود عائشه").split()
COMPANIONS = {"انس", "انس بن مالك", "ابن عمر", "عائشه", "ابو هريره", "جابر", "ابن عباس"}


class TestReader(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        reader = sc.Reader(lambda w: w in NAMES, COMPANIONS)
        cls.reader = Chains(reader, mn.Judge(reader), Counter({w: 5 for w in NAMES}))

    def read(self, text):
        return [" < ".join(c) for c in self.reader.read(text)["chains"]]

    def test_the_last_man_is_read(self):
        """The two causes of B16: a speech word after him, and «رسول الله» within 30 letters."""
        self.assertEqual(self.read("حدثنا مالك، عن نافع، عن ابن عمر، قال: كان الناس يصلون"), ["مالك < نافع < ابن عمر"])
        self.assertEqual(self.read("حدثنا مالك، عن نافع، عن ابن عمر، قال رسول الله صلي الله عليه وسلم"), ["مالك < نافع < ابن عمر"])
        self.assertEqual(self.read("حدثنا مالك، عن الزهري، عن عروه، قال: قالت عائشه: كان"), ["مالك < الزهري < عروه < عائشه"])

    def test_a_full_stop_ends_a_name(self):
        self.assertEqual(self.read("حدثنا زهير بن حرب. حدثنا جرير عن منصور، عن مجاهد، عن ابن عباس قال: قال رسول الله"), ["زهير بن حرب < جرير < منصور < مجاهد < ابن عباس"])

    def test_the_chain_ends_where_the_report_begins(self):
        self.assertEqual(self.read("حدثنا يحيي، عن ثابت، عن انس، قال: نهي النبي عن ذلك. وقال شعبه: عن قتاده، عن النبي"), ["يحيي < ثابت < انس"])

    def test_two_routes(self):
        self.assertEqual(self.read("حدثنا قتاده، عن مالك. ح وحدثنا مسدد، حدثنا يحيي، عن مالك، عن نافع، عن ابن عمر قال"),
                         ["قتاده < مالك < نافع < ابن عمر", "مسدد < يحيي < مالك < نافع < ابن عمر"])
        self.assertEqual(self.read("حدثنا محمد، حدثنا شعبه. وحجاج، حدثنا شعبه، عن قتاده، عن انس قال"), ["محمد < شعبه < قتاده < انس", "حجاج < شعبه < قتاده < انس"])

    def test_a_route_that_meets_no_other_is_left_out(self):
        got = self.reader.read("حدثنا قتاده، حدثنا الليث ح وحدثنا مسدد، حدثنا حماد، عن ثابت، عن انس قال")
        self.assertEqual((got["chains"], got["left_out"]), ([["مسدد", "حماد", "ثابت", "انس"]], 1))

    def test_men_side_by_side(self):
        self.assertEqual(self.read("حدثنا زهير بن حرب ومحمد بن جعفر، قالا: حدثنا وكيع، عن هشام، عن عروه، عن عائشه قالت"),
                         ["زهير بن حرب < وكيع < هشام < عروه < عائشه", "محمد بن جعفر < وكيع < هشام < عروه < عائشه"])
        self.assertEqual(self.read("حدثنا واصل، عن وهب، عن انس قال"), ["واصل < وهب < انس"])           # no «و» to cut off here

    def test_a_man_who_speaks_on(self):
        self.assertEqual(self.read("حدثنا يحيي، عن يونس، عن الزهري، قال: واخبرني سالم، عن ابن عمر قال"), ["يحيي < يونس < الزهري < سالم < ابن عمر"])
        self.assertEqual(self.read("حدثنا زهير واسحاق. جميعا عن جرير. قال زهير: حدثنا جرير. عن منصور، عن مجاهد، عن ابن عباس قال"),
                         ["زهير < جرير < منصور < مجاهد < ابن عباس", "اسحاق < جرير < منصور < مجاهد < ابن عباس"])

    def test_names(self):
        self.assertEqual(self.read("حدثنا يزيد (وهو ابن وهب) عن الحسن بن علي، سمع انسا يقول")[0].split(" < ")[0], "يزيد بن وهب")
        self.assertEqual(self.reader.men("انسا".split()), ["انس"])
        self.assertEqual(self.reader.men("ابا هريره".split()), ["ابي هريره"])


class TestFiles(unittest.TestCase):
    def test_the_files_agree_with_the_summary_and_the_stored_scores(self):
        stored = json.loads((ROOT / "data" / "canonical" / "six_books_fused_v61.json").read_text(encoding="utf-8"))["units"]
        stored["ahmad"] = json.loads((ROOT / "data" / "canonical" / "musnad_ahmad_scored_v4.json").read_text(encoding="utf-8"))["units"]["ahmad"]
        for book, count in SUMMARY["books"].items():
            lines = [json.loads(line) for line in (OUT / f"{book}.jsonl").read_text(encoding="utf-8").splitlines()]
            self.assertEqual(len(lines), count["hadiths"])
            self.assertEqual(sum(u["score"] is not None for u in lines), count["scored: trial"])
            self.assertEqual(sum(len(u["chains"]) for u in lines), count["links: trial"]["chains"])
            for u in lines:
                was = stored[book][u["pos"]].get("fused")
                self.assertEqual(u["stored"], None if was is None else round(was, 5))

    def test_the_report_quotes_the_summary(self):
        text, total = (OUT / "README.md").read_text(encoding="utf-8"), SUMMARY["all seven"]
        six = total["the last man, six Companions"]
        numbers = [total["scored in both"], total["scored: trial"], total["score down by more than 0.01"], total["score up by more than 0.01"], total["gain a score"], total["lose the score"],
                   total["lose it: only «his father» or «his grandfather» has no row"], total["routes left out"], total["links: trial"]["a man the name cannot be (B10)"], six["trial"]["on his own row"],
                   six["trial"]["each"]["عائشه"]["chains"], six["scored hadiths of the trial with one of the six on a wrong row"],
                   total["scored hadiths with a link the engine finds next to impossible"]["trial"], SUMMARY["the old reader gives the stored chains and scores"]["hadiths"]]
        for number in numbers:
            self.assertIn(f"{number:,}", text)
        self.assertEqual(six["trial"]["each"]["عائشه"]["own row"], 0)
        for split, name in (("dev, dev2", "55 of 60"), ("held out", "55 of 60")):
            self.assertEqual(SUMMARY[f"Bukhari, hand-read chains ({split})"]["names read as in the hand-read chain"]["trial"], name.replace(" of ", "/"))


if __name__ == "__main__":
    unittest.main()
