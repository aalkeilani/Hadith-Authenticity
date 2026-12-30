"""B25: critics' words misread in the other books (docs/proposals/negated_books.md) still follow from the stored files.
If one of these fails, report it; do not edit data/ and do not tune to it.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import negated_books as B  # noqa: E402

HAVE_SOURCES = (B.ENGINE / "mizan_extract.py").exists() and (B.ART / "mizan_entries.jsonl").exists() and B.neg.ce.FIT_INPUT.exists()


class TestFault(unittest.TestCase):
    def test_letters_inside_another_word(self):
        for phrase, window in (("واه", "رواه عنه الفضل بن موسى"), ("واه", "ليس بشئ، وقواه غيره"), ("لين", "حماد بن زيد أحب إلينا"),
                               ("لين", "قدم علينا سنة أربعين"), ("لين", "يحدث عن المجهولين")):
            self.assertEqual(B.fault(phrase, window), "piece", window)

    def test_the_word_itself(self):
        for phrase, window in (("واه", "واه"), ("واه", "إسناده واهٍ"), ("واه", "رواه فلان وهو واه"), ("واه", "واهي الحديث"),
                               ("لين", "فيه لِيْن"), ("لين", "لين الحديث قدم علينا"), ("لين", "لينه أبو حاتم"), ("ثقه", "كوفي ثقه")):
            self.assertIsNone(B.fault(phrase, window), window)

    def test_denied(self):
        for phrase, window in (("ثقة", "كان غير ثقة"), ("ثقه", "ابو قحذم ليس بثقه"), ("متروك", "هو ضعيف، ليس بالمتروك")):
            self.assertEqual(B.fault(phrase, window), "denied", window)

    def test_verbs(self):
        self.assertTrue(B.VERB_DENIED.search("قال ابن حبان: ما "))
        self.assertTrue(B.VERB_DENIED.search("ولم ي"))
        self.assertFalse(B.VERB_DENIED.search("وقد "))


@unittest.skipUnless(HAVE_SOURCES, "engine/ or data/artifacts/ is not checked out")
class TestReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = B.neg.flag.read_jsonl(B.neg.ce.FIT_INPUT)
        cls.verdicts = [v for name in B.BOOKS for v in B.judged(name)] + B.judged_tt()      # stops if a book's stored file is not reproduced
        cls.rows = B.neg.flag.read_jsonl(B.OUT_ROWS)
        cls.summary = json.loads(B.OUT.read_text(encoding="utf-8"))

    def test_counts_per_book(self):
        self.assertEqual(self.summary["books"], json.loads(json.dumps(B.per_book(self.verdicts))))
        self.assertEqual(self.summary["groups_with_a_fault"]["groups"], len(self.rows))

    def test_the_written_cases_stand_in_the_table(self):
        for r in self.rows:
            g = self.table[r["uid"]]["groups"][r["group"]]
            self.assertEqual((r["critic"], r["phrases"], r["stored"]), (g["critic"], g["phrases"], g.get("obs_2d")))
            for f in r["false"]:
                self.assertIn(f["phrase"], g["phrases"])
                self.assertNotIn(f["phrase"], r["right_phrases"])

    def test_clauses_under_another_critic(self):
        counts, rows = B.other_critic(B.neg.replay(), self.table)
        self.assertEqual(json.loads(json.dumps(counts)), self.summary["tahdhib_under_another_critic"])
        self.assertEqual(rows, B.neg.flag.read_jsonl(B.OUT_MOVED))
        self.assertTrue(all(not B.last_name(r["said_by"]) & B.last_name(r["stored_under"]) for r in rows))

    def test_words_that_are_not_said_of_him_are_not_put_in(self):
        for r in self.rows:
            for f in r["false"]:
                if (f["book"], f["entry"]) in B.NOT_OF_HIM and f["how"] in ("piece", "denied"):
                    self.assertIn(f["right"], (None, B.neg.NOT_TRUST))

    def test_the_hadiths_were_scored_as_stored_first(self):
        for run in ("books_alone", "denied_alone", "piece_alone", "cross_book_rows_alone", "with_b21_after_a23"):
            h = self.summary[run]["hadiths"]
            self.assertEqual(h["with_such_a_narrator"], h["stored_score_reproduced"])
            self.assertEqual(h["layer3_check"]["hops"], h["layer3_check"]["within_0.02"])


if __name__ == "__main__":
    unittest.main()
