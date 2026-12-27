"""B13: links bound by words that name nobody (tools/audits/no_name.py)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import no_name  # noqa: E402

DOCS = ROOT / "docs" / "proposals"
REPORT = json.loads((DOCS / "no_name.json").read_text(encoding="utf-8"))
LINES = [json.loads(line) for line in (DOCS / "no_name_units.jsonl").read_text(encoding="utf-8").splitlines()]


class TestWords(unittest.TestCase):
    def test_somebody_who_is_not_named(self):
        for written in ("رجل", "رجلاً", "رجل من الأنصار", "رجل من بني سليم", "شيخ من أهل المدينة", "غير واحد من أصحاب", "امرأة", "من", "صاحب له",
                        "بعض أهل العلم", "أهل العلم", "رجل من أهل مصر ي", "رجل قد سماه", "- غيره"):
            self.assertEqual(no_name.no_name(written), "person", written)

    def test_no_person_at_all(self):
        for written in ("ذلك", "هذا من", "بشيء", "حديثا", "في الصلاة شيء؟", "- او"):
            self.assertEqual(no_name.no_name(written), "thing", written)

    def test_a_name_is_never_taken(self):
        # a name behind the word, a true name that looks like a word, a word of kinship
        for written in ("رجل يقال له ديسم", "رجل احسبه الحسن", "من سمع ابا هريرة", "من ابي الزبير", "بذلك محمد بن بشار", "رجل من ال ابي رافع", "شيخ يكنى ابا موسى",
                        "امراة ابن عمر", "صاحب هذه الدار", "حكم", "سواء", "عسل", "مسكين", "سفيان", "عمه", "جده", ""):
            self.assertIsNone(no_name.no_name(written), written)
        self.assertTrue(no_name.holds_a_name("رجل يقال له ديسم"))
        self.assertFalse(no_name.holds_a_name("رجل"))


class TestDelivered(unittest.TestCase):
    def test_counts(self):
        total = REPORT["total"]
        self.assertEqual({k: total[k] for k in ("bound", "bound, person", "bound, thing", "units", "units scored", "could be him", "names someone")},
                         {"bound": 744, "bound, person": 530, "bound, thing": 214, "units": 706, "units scored": 578, "could be him": 8, "names someone": 287})
        self.assertEqual((sum(len(r["wrong"]) for r in LINES), len(LINES)), (total["bound"], total["units"]))
        self.assertEqual(sum(n for words in REPORT["words"].values() for n, _ in words.values()), total["bound"])

    def test_the_lines(self):
        links = {(r["book"], r["pos"], w[0], w[1]) for r in LINES for w in r["wrong"]}
        self.assertEqual(len(links), REPORT["total"]["bound"])
        self.assertEqual(links & no_name.marked_before(), set())             # B10, B11 and B12 do not have them
        for r in LINES:
            for _, _, written, likely, checks in r["wrong"]:
                self.assertIsNotNone(no_name.no_name(written))
                self.assertEqual((likely, checks), (None, ["nobody"]))


if __name__ == "__main__":
    unittest.main()
