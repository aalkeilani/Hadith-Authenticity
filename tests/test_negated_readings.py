"""B21: critics' words read inside their own negation (docs/proposals/negated_readings.md) still follow from the stored files.
If one of these fails, report it; do not edit data/ and do not tune to it.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import negated_readings as N  # noqa: E402

HAVE_ENGINE = (N.ENGINE / "extract13.py").exists() and (N.ART / "lexicon_axis.json").exists()
HAVE_SOURCES = HAVE_ENGINE and (N.ART / "tahdhib_pages.jsonl").exists() and N.ce.FIT_INPUT.exists()


class TestReading(unittest.TestCase):
    def test_denied(self):
        for phrase, clause in (("ثقة", "ليس بثقة"), ("ثقة", "وقال النسائي: ليس بثقة ولا مأمون"), ("ثقة", "الموقري غير ثقة"),
                               ("ثقة", "لم يكن بالثقة"), ("حجة", "ليس حديثه بحجة"), ("متروك", "ليس هو بمتروك"),
                               ("ضعيف", "ليس بالثبت ولا بالضعيف")):
            self.assertEqual(N.reading(phrase, clause), "denied", clause)

    def test_really_said(self):
        for phrase, clause in (("ثقة", "ثقة"), ("صدوق", "ليس به بأس صدوق"), ("متروك", "ليس بثقة متروك"), ("ضعيف", "ليس بقوي ضعيف الحديث"),
                               ("ثقة", "ما فيهما إلا ثقة"), ("ثقة", "ليس بثقة عند قوم وهو عندي ثقة"), ("ثقة", "لو لم يكن عندي ثقة لم أكتب عنه")):
            self.assertIsNone(N.reading(phrase, clause), clause)

    def test_written_or_not(self):
        self.assertEqual(N.reading("يكتب حديثه", "ليس بثقة ولا يكتب حديثه"), "inside")
        self.assertIsNone(N.reading("يكتب حديثه", "يكتب حديثه ولا يحتج به"))     # it does say that it is written
        self.assertIsNone(N.reading("يكتب حديثه", "ضعيف يكتب حديثه"))

    def test_other_men_and_doubt(self):
        self.assertEqual(N.reading("ثقة", "فإنه لا يروي عن غير ثقة"), "others")
        self.assertEqual(N.reading("ثقة", "ما أظنه ثقة"), "doubted")

    def test_critics(self):
        self.assertEqual(N.critic_names("النسائي في موضع آخر"), {"النسائي"})
        self.assertEqual(N.critic_names("النسائي ، وأبو بشر الدولابي"), {"النسائي", "أبو بشر الدولابي"})


@unittest.skipUnless(HAVE_ENGINE, "engine/ or data/artifacts/ is not checked out")
class TestValue(unittest.TestCase):
    def test_not_trustworthy(self):
        r = N.Reducer()
        self.assertEqual(r.value("النسائي", ["ثقة"]), ([2, 4], 1.0))
        group = {"phrases": ["متروك", "ثقة", "يكتب حديثه", "لا يكتب حديثه"]}
        self.assertEqual(r.value("النسائي", group["phrases"]), ([0, 1], 0.25))
        found = [{"phrase": "ثقة", "how": "denied"}, {"phrase": "يكتب حديثه", "how": "inside"}]
        right = N.right_phrases(group, found)
        self.assertEqual(right, ["متروك", "لا يكتب حديثه", "ليس بثقة"])
        self.assertEqual(r.value("النسائي", right), ([0, 1], 1.0))


@unittest.skipUnless(HAVE_SOURCES, "data/artifacts/ is not checked out")
class TestReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = N.flag.read_jsonl(N.ce.FIT_INPUT)
        found, _clauses, _lost = N.false_groups(N.replay(), cls.table)      # replay stops if an entry differs from the stored one
        cls.cases = N.corrected(found, cls.table, N.Reducer())
        cls.summary = json.loads(N.OUT.read_text(encoding="utf-8"))

    def test_the_written_files_are_what_the_tool_finds(self):
        rows = N.flag.read_jsonl(N.OUT_ROWS)
        self.assertEqual([(r["uid"], r["group"], r["right"]) for r in rows], [(c["uid"], c["group"], c["right"]) for c in self.cases])
        self.assertEqual(self.summary["groups_with_a_false_reading"], len(rows))
        trust = [c for c in self.cases if N.denied_trust(c)]
        self.assertEqual(self.summary["not_trustworthy_read_as_trustworthy"]["groups"], len(trust))

    def test_no_corrected_verdict_calls_a_denied_man_honest(self):
        self.assertTrue(all(c["right"][0] == 0 for c in self.cases if N.denied_trust(c)))

    def test_the_hadiths_were_scored_as_stored_first(self):
        h = self.summary["hadiths"]
        self.assertEqual(h["with_such_a_narrator"], h["stored_score_reproduced"])
        self.assertEqual(h["layer3_check"]["hops"], h["layer3_check"]["within_0.02"])


if __name__ == "__main__":
    unittest.main()
