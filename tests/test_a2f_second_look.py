"""D6: whose report is it?  The second look at MURSAL, MAWQUF and MAQTU (round-A2f), and the words of kinship.
The A2 golden set is Pax's gate and is never read here."""
import json
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
A2F = ROOT / "collaboration" / "claude_inbox" / "round-A2f"
MODULE = A2F / "a2_classify.py"
KIN = ROOT / "docs" / "proposals" / "kin_words.json"
SAMPLE = ROOT / "data" / "artifacts" / "a2_dev_sample.json"
TRUTH = ROOT / "data" / "artifacts" / "a2_dev_truth.json"
HAVE_B7 = (ROOT / "data" / "artifacts" / "tahdhib_pages.jsonl").exists() and (ROOT / "engine" / "extract13.py").exists()
sys.path.insert(0, str(ROOT / "tools" / "a2"))
import run_a2  # noqa: E402


@unittest.skipUnless(MODULE.exists(), "collaboration/ not checked out")
class TestSecondLook(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = run_a2.load(MODULE)

    def words(self, text):
        norm = self.mod.a2b.norm
        return [(norm(w), w) for w in text.split()]

    def test_a_companion_is_the_subject(self):
        for text, name in (("أن أبا بكر الصديق جعل الجد أبا", "ابو بكر الصديق"), ("قال كان ابن مسعود يورث أهل المرتد", "ابن مسعود"),
                           ("قال سئل ابن عباس عن الجد فقال أي أب لك أكبر", "ابن عباس"), ("أن عليّاً قضى في ميراث المرتد", "علي"),
                           ("أنه قال بلغني أن عمر بن الخطاب قال لبيت بركبة", "عمر بن الخطاب")):
            with self.subTest(text=text):
                self.assertEqual(self.mod.told_of(self.words(text)), (name, True))

    def test_only_a_doubt(self):
        for text in ("قال قال عبد الله إن لكل شيء آفة", "أنه قال شرب عمر بن الخطاب لبنا فأعجبه"):
            with self.subTest(text=text):
                self.assertFalse(self.mod.told_of(self.words(text))[1])

    def test_the_later_man_himself(self):
        for text in ("أنه قال كان عَلَيَّ مشي فأصابتني خاصرة", "قال كنت أكتب عند ابن عباس في صحيفة", "قال كتب عمر بن عبد العزيز إلى أهل المدينة",
                     "وعروة بن الزبير كانا يقولان في الرجل", "فقالا يا أبا بكر نحدثك بحديث قال لا"):
            with self.subTest(text=text):
                self.assertIsNone(self.mod.told_of(self.words(text)))

    def doubt(self, text, surface="عروة", balagha=False, **terminal):
        words = self.words(text)
        return self.mod.mursal_doubt({"balagha": balagha}, terminal or None, surface, words, " ".join(w for w, _ in words))

    def test_a_mursal_with_another_source(self):
        for text in ("قال وصفت عائشة غسل رسول الله ﷺ", "أنه قال يا رسول الله أجد بي قوة", "قال كتب إلينا رسول الله ﷺ قبل موته",
                     "أنه مر على النبي ﷺ بأرنبين", "بهذا الإسناد قال نهى رسول الله ﷺ", "يخبر عن جبير بن مطعم عن النبي ﷺ"):
            with self.subTest(text=text):
                self.assertIsNotNone(self.doubt(text))
        self.assertIsNotNone(self.doubt("أنه بلغه أن عبد الله بن مسعود كان يحدث أن رسول الله ﷺ قال", "مالك", True))

    def test_a_real_mursal_stays(self):
        for text in ("أن رسول الله ﷺ قال لا ضرر ولا ضرار", "أنه قال خرج سعد بن عبادة مع رسول الله ﷺ في بعض مغازيه",
                     "قال بلغني أن خالد بن الوليد قال لرسول الله ﷺ", "أن رسول الله ﷺ دخل بيت أم سلمة"):
            with self.subTest(text=text):
                self.assertIsNone(self.doubt(text))

    def test_a_descendant_of_the_same_name(self):
        text, old = "أن رسول الله ﷺ قال من غزا", "٣١٠٧ - ع: عبادة بن الصامت بن قيس بن أصرم"
        young = "٣١١١ - خ م د س ق: عبادة بن الوليد بن عبادة بن الصامت"
        self.assertIsNotNone(self.doubt(text, "عبادة بن الصامت", header=young, namesake=old, known_teacher=True))
        self.assertIsNone(self.doubt(text, "عبادة", header=young, namesake=old, known_teacher=True))

    def test_mentions(self):
        n = self.mod.a2b.norm
        self.assertTrue(self.mod.only_mentioned(n("قال ليتقى من تفسير حديث رسول الله ﷺ كما يتقى"), False))
        self.assertFalse(self.mod.only_mentioned(n("حديث رسول الله ﷺ أن النبي ﷺ قال"), False))
        self.assertFalse(self.mod.only_mentioned(n("وضع في قبر رسول الله ﷺ قطيفة"), True))

    def test_told_elsewhere_or_raised(self):
        for zone in ("باسناده نحوه", "نحو حديث ايوب", "بهذه القصه ولم يذكر ابا هريره", "بهذا وقال عن معيقب"):
            self.assertTrue(self.mod.ELSEWHERE.search(zone), zone)
        self.assertFalse(self.mod.ELSEWHERE.search("قال بهذا ناخذ"))
        self.assertIsNotNone(self.mod.raised_later(self.words("قال شعبة أما حفظي فهو مرفوع"), True))
        self.assertIsNone(self.mod.raised_later(self.words("ولم يرفعه يزيد قال ليس على المسلم"), True))

    @unittest.skipUnless(SAMPLE.exists() and TRUTH.exists() and HAVE_B7, "dev sample or biographies not checked out")
    def test_no_decided_label_is_wrong_on_the_dev_sample(self):
        exact, decided, right, _ = run_a2.score_dev(MODULE, SAMPLE, TRUTH, "links")
        self.assertEqual((exact, decided, right), (44, 40, 40))


@unittest.skipUnless((A2F / "a2f_changed_units.jsonl").exists() and KIN.exists(), "collaboration/ or docs/ not checked out")
class TestDelivered(unittest.TestCase):
    def test_counts_in_the_report(self):
        units = run_a2.read_jsonl(A2F / "a2f_changed_units.jsonl")
        self.assertEqual(Counter((u["before"], u["now"]) for u in units),
                         {("MAQTU", "UNRESOLVED"): 164, ("MARFU_MURSAL", "UNRESOLVED"): 86, ("MAQTU", "MAWQUF"): 45,
                          ("MAWQUF", "UNRESOLVED"): 18, ("MAWQUF", "MAQTU"): 4, ("MARFU_MUSNAD", "UNRESOLVED"): 4})

    def test_kinship_counts(self):
        kin = json.loads(KIN.read_text(encoding="utf-8"))
        total = sum((Counter(c) for c in kin["books"].values()), Counter())
        self.assertEqual((total["links"], total["bound"], total["to 8538"], total["not reproduced"]), (647, 564, 148, 0))
        self.assertEqual(sum(w["links"] for w in kin["words"].values()), 647)
        self.assertEqual(sum(kin["chains_with_8538"].values()), 157)

    def test_which_words_are_kinship(self):
        sys.path.insert(0, str(ROOT / "tools" / "audits"))
        import kin_words
        for written, word in (("عمه", "عمه"), ("أبيها", "ابيها"), ("ابيه و", "ابيه"), ("ابيه]", "ابيه"), ("- ابي", "ابي"),
                              ("ابيه قال: و", "ابيه"), ("جدته انها قالت:", "جدته"), ("عمه له", "عمه")):
            with self.subTest(written=written):
                self.assertEqual(kin_words.kin_word(written), word)
        # resolved by the engine, a kunya, a name behind the word, marked by B10, no relative
        for written in ("ابيه", "أبي", "ابيه قال", "جده", "ابي هريره", "ابيه عروه", "عمه واسع بن حبان", "امراته", "رجل", ""):
            with self.subTest(written=written):
                self.assertIsNone(kin_words.kin_word(written))


if __name__ == "__main__":
    unittest.main()
