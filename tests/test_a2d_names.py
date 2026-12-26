"""D4: is the written name of a chain's last man the name of the row he is bound to?  (round-A2d)
The A2 golden set is Pax's gate and is never read here."""
import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INBOX = ROOT / "collaboration" / "claude_inbox"
A2D = INBOX / "round-A2d"
MODULE = A2D / "a2_classify.py"
SAMPLE = ROOT / "data" / "artifacts" / "a2_dev_sample.json"
TRUTH = ROOT / "data" / "artifacts" / "a2_dev_truth.json"
HAVE_B7 = (ROOT / "data" / "artifacts" / "tahdhib_pages.jsonl").exists() and (ROOT / "engine" / "extract13.py").exists()
sys.path.insert(0, str(ROOT / "tools" / "a2"))
import run_a2  # noqa: E402

KINANA = "٥٠٠٠ - بخ ت: كنانة مولى صفية بنت حيي، زوج النبي ﷺ يقال: إنه كنانة بن نبيه."
ALQAMA = "٤٠٢٠ - ي م ٤: علقمة بن وائل بن حجر الحضرمي الكندي الكوفي ، أخو عبد الجبار بن وائل."
ZUHRI = "٥٦٠٦ - ع: محمد بن مسلم بن عبيد الله بن عبد الله بن شهاب بن عبد الله بن الحارث بن زهرة"
BUHAYNA = "عبد الله ابن مالك ابن القشب الأزدي أبو محمد حليف بني المطلب يعرف بابن بحينة"
UBAYY = "٢٧٩- ع: أبي بن كعب بن قيس بن عبيد بن زيد"


@unittest.skipUnless(MODULE.exists(), "collaboration/ not checked out")
class TestNameCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = run_a2.load(MODULE)

    def check(self, expected, pairs):
        for written, row in pairs:
            with self.subTest(written=written, row=row):
                self.assertEqual(self.mod.name_check(written, row), expected)

    def test_another_mans_name(self):
        self.check("other", [
            ("صفية بنت حيي", KINANA), ("وائل بن حجر", ALQAMA), ("عبد الجبار بن وائل", ALQAMA), ("عبد الله", ZUHRI),
            ("أبو أيوب الأنصاري", "أفلح مولى أبي أيوب الأنصاري المدني، كنيته أبو عبد الرحمن"),
            ("أم سلمة", "٧٤٠٩ - ع: أبو سلمة بن عبد الرحمن بن عوف القرشي"),
            ("علي بن حسين بن علي بن أبي طالب", "٤٠٨٩ - ع: علي بن أبي طالب ، واسمه عبد مناف بن عبد المطلب بن هاشم"),
            ("أبو هريرة", "٧٤٧٦ - س: أبو عبد الله المدني مولى الجندعيين. عن: أبي هريرة (س)")])

    def test_his_own_name(self):
        self.check("fits", [
            ("كنانة", KINANA), ("علقمة بن وائل", ALQAMA), ("ابن شهاب", ZUHRI), ("محمد بن مسلم", ZUHRI),
            ("ابن بحينة", BUHAYNA), ("أبي بن كعب", UBAYY),
            ("مالك بن أوس بن الحدثان النصري", "٥٧٢٩ - ع: مالك بن أوس بن الحدثان بن سعد بن يربوع"),
            ("زينب بنت أم سلمة", "٧٨٤٧ - ع: زينب بنت أبي سلمة، واسمه عبد الله بن عبد الأسد"),
            ("أبو سعيد الخدري", "٢٢٢٤ - ع: سعد بن مالك بن سنان الأنصاري، أبو سعيد الخدري")])

    def test_nothing_to_compare(self):
        self.check(None, [("أبيه", ZUHRI), ("جده", ZUHRI), ("عمه", ZUHRI), ("أبيها", ZUHRI), ("رجل من الأنصار", ZUHRI),
                          ("عبد لعبد الله بن عمر", ZUHRI), ("", ZUHRI), ("محمد", None)])

    def test_the_row_is_not_used_for_another_man(self):
        def status(written, header, **facts):
            return self.mod.terminal_status({"uid": 1, "header": header, **facts}, written, "darimi", 4, "")[0]
        self.assertEqual(status("وائل بن حجر", ALQAMA, tabaqa=3), "unknown")
        self.assertEqual(status("علقمة بن وائل", ALQAMA, tabaqa=3), "later")
        self.assertEqual(status("أبيه", ALQAMA, tabaqa=3), "later")
        # the name alone shows a Companion: the wrong row does not matter
        self.assertEqual(status("أسماء بنت أبي بكر", "عبد الله بن الزبير بن العوام", companion=True), "companion")

    @unittest.skipUnless(SAMPLE.exists() and TRUTH.exists() and HAVE_B7, "dev sample or biographies not checked out")
    def test_no_decided_label_is_wrong_on_the_dev_sample(self):
        exact, decided, right, _ = run_a2.score_dev(MODULE, SAMPLE, TRUTH, "verdicts")
        self.assertEqual((exact, decided, right), (44, 40, 40))


@unittest.skipUnless((A2D / "a2d_changed_units.jsonl").exists(), "collaboration/ not checked out")
class TestDelivered(unittest.TestCase):
    def test_counts_in_the_report(self):
        units = run_a2.read_jsonl(A2D / "a2d_changed_units.jsonl")
        self.assertEqual(len(units), 739)
        self.assertEqual(sum(u["now"] == "UNRESOLVED" for u in units), 737)
        with open(A2D / "a2d_wrong_bindings.tsv", encoding="utf-8", newline="") as handle:
            pairs = list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))
        self.assertEqual((len(pairs), sum(int(p["chains"]) for p in pairs)), (691, 2857))


if __name__ == "__main__":
    unittest.main()
