"""D5: does the chain really end with the man the label rests on?  (round-A2e)
The A2 golden set is Pax's gate and is never read here."""
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
A2E = ROOT / "collaboration" / "claude_inbox" / "round-A2e"
MODULE = A2E / "a2_classify.py"
SAMPLE = ROOT / "data" / "artifacts" / "a2_dev_sample.json"
TRUTH = ROOT / "data" / "artifacts" / "a2_dev_truth.json"
HAVE_B7 = (ROOT / "data" / "artifacts" / "tahdhib_pages.jsonl").exists() and (ROOT / "engine" / "extract13.py").exists()
sys.path.insert(0, str(ROOT / "tools" / "a2"))
import run_a2  # noqa: E402

URWA = "٣٩٠٥ - ع: عروة بن الزبير بن العوام بن خويلد بن أسد"
LAYTHI = "٣١٧ - خت م ٤: أسامة بن زيد الليثي، مولاهم، أبو زيد المدني."
KALBI = "٣١٦ - ع: أسامة بن زيد بن حارثة بن شراحيل الكلبي. أبو محمد ."
HASAN = "١٢١٦ - ع: الحسن بن أبي الحسن ، واسمه يسار، البصري، أبو سعيد"
HASAN_ALI = "١٢٤٨ - ع: الحسن بن علي بن أبي طالب القرشي الهاشمي ، أبو محمد"


def link(surface, header, tabaqa=None, med_death=None):
    return {"surface": surface, "header": header, "tabaqa": tabaqa, "med_death": med_death}


@unittest.skipUnless(MODULE.exists(), "collaboration/ not checked out")
class TestLastMan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = run_a2.load(MODULE)

    def test_the_chain_goes_on(self):
        for zone in ("انه سال عائشه كيف كانت صلاه رسول الله ﷺ في رمضان", "انه سمع ابن عباس يقول قال رسول الله ﷺ",
                     "قال سالوا سهل بن سعد باي شيء دووي جرح النبي ﷺ", "يحدث عن بن عباس ان رسول الله ﷺ قال",
                     "اخبره ان حمران اخبره ان عثمان دعا بوضوء فذكر وضوء النبي ﷺ", "قال كنت جالسا مع عبد الله فقال قال رسول الله ﷺ",
                     "قال قالت فاطمه بنت قيس طلقني زوجي علي عهد رسول الله ﷺ فقال رسول الله ﷺ لا سكني لك",
                     "قال جاء سهل بن ابي حثمه الي مجلسنا فحدث ان النبي ﷺ قال", "عمن صلي مع رسول الله ﷺ يوم ذات الرقاع"):
            with self.subTest(zone=zone):
                self.assertIsNotNone(self.mod.further_source(zone))

    def test_a_real_mursal_is_left_alone(self):
        for zone in ("ان رسول الله ﷺ قال لا ضرر ولا ضرار", "انها اخبرته ان رسول الله ﷺ قال لا يمنع نقع بئر",
                     "قال بلغني ان رسول الله ﷺ قال لرجل من اسلم", "قال لما كان يوم احد قال رسول الله ﷺ من ياتيني بخبر سعد",
                     "ان امراه اعتقت عبدا لها ثم توفيت فاتي النبي ﷺ ابن المراه", "انه حدث يوما بحديث عن النبي ﷺ",
                     "ان عمر سال رسول الله ﷺ عن الكلاله"):
            with self.subTest(zone=zone):
                self.assertIsNone(self.mod.further_source(zone))

    def test_a_man_too_young(self):
        late = lambda student: self.mod.too_late({"tabaqa": 7, "med_death": 153, "before": [student]})  # noqa: E731
        self.assertIsNotNone(late(link("عروة", URWA, 3, 94)))
        self.assertIsNotNone(late(link("عائشة", None)))
        self.assertIsNone(late(link("عروة", URWA, 6, 150)))
        self.assertIsNone(late(link("علقمة", URWA, 3, 94)))            # his own link is wrong: it proves nothing

    def test_a_namesake(self):
        def found(written, header, companion, student, prophetic=True, **facts):
            return self.mod.namesake({"header": header, "namesake": companion, "before": [student], **facts}, written, prophetic)
        old, young = link("عروة", URWA, 3, 94), link("عروة", URWA, 5, 146)
        self.assertIsNotNone(found("أسامة بن زيد", LAYTHI, KALBI, young, tabaqa=7))
        self.assertIsNotNone(found("الحسن", HASAN, HASAN_ALI, old, known_teacher=False))
        self.assertIsNone(found("الحسن", HASAN, HASAN_ALI, old, known_teacher=True))
        self.assertIsNone(found("الحسن", HASAN, HASAN_ALI, young, known_teacher=False))   # he met no Companion: al-Basri
        self.assertIsNone(found("الحسن", HASAN, None, old, known_teacher=False))

    def test_father_and_grandfather(self):
        def kin(written, header, *before, **facts):
            return self.mod.kin_check({"header": header, "before": list(before), **facts}, written)
        hisham = link("هشام بن عروة", "٦٥٨٥ - ع: هشام بن عروة بن الزبير بن العوام القرشي")
        self.assertEqual(kin("أبيه", URWA, hisham), "fits")
        self.assertEqual(kin("أبيه", LAYTHI, hisham), "other")
        self.assertEqual(kin("أبيه", "حجاج بن مالك الأسلمي ، والد حجاج بن حجاج", link("حجاج بن الحجاج الأسلمي", None)), "fits")
        self.assertEqual(kin("جده", "عبد الله بن الزبير بن العوام", hisham), "other")
        amr = link("عمرو بن شعيب", "٤٣٨٥ - ر ٤: عمرو بن شعيب بن محمد بن عبد الله بن عمرو بن العاص")
        self.assertEqual(kin("جده", "٥٣٦٣ - د ت س: محمد بن عبد الله بن عمرو بن العاص", link("أبيه", None), amr), "other")
        self.assertEqual(kin("جده", "٣٤٥٠ - ع: عبد الله بن عمرو بن العاص بن وائل", link("أبيه", None), amr), "fits")
        self.assertEqual(kin("عمه", LAYTHI, hisham, known_teacher=False), "other")
        self.assertIsNone(kin("عروة", URWA, hisham))

    @unittest.skipUnless(SAMPLE.exists() and TRUTH.exists() and HAVE_B7, "dev sample or biographies not checked out")
    def test_no_decided_label_is_wrong_on_the_dev_sample(self):
        exact, decided, right, _ = run_a2.score_dev(MODULE, SAMPLE, TRUTH, "links")
        self.assertEqual((exact, decided, right), (44, 40, 40))


@unittest.skipUnless((A2E / "a2e_changed_units.jsonl").exists(), "collaboration/ not checked out")
class TestDelivered(unittest.TestCase):
    def test_counts_in_the_report(self):
        units = run_a2.read_jsonl(A2E / "a2e_changed_units.jsonl")
        self.assertEqual({u["now"] for u in units}, {"UNRESOLVED"})          # labels are only taken away
        self.assertEqual(Counter(u["before"] for u in units),
                         {"MARFU_MURSAL": 741, "MAQTU": 27, "MARFU_MUSNAD": 19, "MARFU_HUKMAN": 7, "MAWQUF": 3})


if __name__ == "__main__":
    unittest.main()
