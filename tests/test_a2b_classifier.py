"""D2: the round-A2b terminal classifier, on short reports and on the 60 dev units.  Skipped where
the sparse checkout has no collaboration/ or data/artifacts.  The A2 golden set is Pax's gate and is
never read here."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE = ROOT / "collaboration" / "claude_inbox" / "round-A2b" / "a2_classify.py"
SAMPLE = ROOT / "data" / "artifacts" / "a2_dev_sample.json"
TRUTH = ROOT / "data" / "artifacts" / "a2_dev_truth.json"
sys.path.insert(0, str(ROOT / "tools" / "a2"))


@unittest.skipUnless(MODULE.exists(), "collaboration/ not checked out")
class TestA2bRules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import run_a2
        cls.mod = run_a2.load(MODULE)

    def label(self, text, chain=("نافع", "أبو هريرة"), companion=True, book="darimi"):
        return self.mod.classify({
            "book": book, "balagha": False, "text": text, "surface_chains": [list(chain)],
            "bound_chains": [list(range(1, len(chain) + 1))],
            "terminals": [{"uid": 2, "tabaqa": 1 if companion else 3, "med_death": None}]})

    def test_raised_report_is_an_explicit_attribution(self):
        for formula in ("يرفعه قال", "يبلغ به", "رواية قال"):
            res = self.label(f"١ - حدثنا نافع، عن أبي هريرة {formula}: «الولد للفراش»")
            self.assertEqual(res["label"], "MARFU_MUSNAD", formula)
            self.assertIsNone(res["evidence"]["hukman_formula"])
        self.assertEqual(self.label("حدثنا نافع، عن سالم يرفعه: «إن الله رفيق»", ("نافع", "سالم"), False)["label"],
                         "MARFU_MURSAL")

    def test_the_same_word_inside_the_matn_is_not_a_formula(self):
        self.assertEqual(self.label("عن نافع، عن أبي هريرة قال: «يتكلم بالكلمة يرفعه الله بها في الجنة»")["label"], "MAWQUF")
        self.assertEqual(self.label("عن نافع، عن أبي هريرة ولم يرفعه يزيد قال: «ليس على المسلم صدقة»")["label"], "MAWQUF")

    def test_era_phrase_beside_an_act_of_the_prophet(self):
        self.assertEqual(self.label("عن نافع، عن أبي هريرة قال: كنا نأكل على عهد رسول الله ﷺ ونحن نمشي")["label"],
                         "MARFU_HUKMAN")
        self.assertEqual(self.label("عن نافع، عن أبي هريرة: أن رجلا اعترف على عهد رسول الله ﷺ فأمر به رسول الله ﷺ فرجم")
                         ["label"], "MARFU_MUSNAD")

    def test_passive_is_read_from_the_vowels(self):
        self.assertEqual(self.label("عن نافع، عن أبي هريرة قال: أُمِرَ بلال أن يشفع الأذان")["label"], "MARFU_HUKMAN")
        self.assertEqual(self.label("عن نافع، عن أبي هريرة قال: أَمَرَ عمر بلالا أن يؤذن")["label"], "MAWQUF")
        self.assertEqual(self.label("عن نافع، عن أبي هريرة قال: وإنا قد أَمَرْنَا لهم برضخ")["label"], "MAWQUF")

    def test_a_name_in_the_note_does_not_move_the_reading(self):
        """The shape of Ibn Hibban seq 2925, and of «ثم يقول أبو هريرة» after the hadith."""
        text = ("٢٩٠٧ - أخبرنا مالك عن١ بن أبي صعصعة عن سعيد بن يسار عن أبي هريرة قال: قال رسول الله ﷺ: "
                "«من يرد الله به خيرا يصب منه».\nقال أبو حاتم: ابن أبي صعصعة هذا هو محمد، وكان أبو هريرة يحدث به")
        chain = ("مالك", "ابن أبي صعصعة", "سعيد بن يسار", "أبو هريرة")
        self.assertEqual(self.label(text, chain, book="ibn_hibban")["label"], "MARFU_MUSNAD")

    def test_a_broken_report_is_not_called_mawquf(self):
        text = "١ - أخبرنا نافع عن أبي هريرة قال: كان معاذ يصلي مع\n\n\n\nعن أنس، أن رسول الله ﷺ قال: «لا جلب»"
        self.assertEqual(self.label(text, book="ibn_hibban")["label"], "UNRESOLVED")


@unittest.skipUnless(MODULE.exists() and SAMPLE.exists() and TRUTH.exists(), "dev sample not checked out")
class TestA2bDevSample(unittest.TestCase):
    def test_no_decided_label_is_wrong(self):
        import run_a2
        exact, decided, right, _ = run_a2.score_dev(MODULE, SAMPLE, TRUTH)
        self.assertEqual((exact, decided, right), (46, 42, 42))


if __name__ == "__main__":
    unittest.main()
