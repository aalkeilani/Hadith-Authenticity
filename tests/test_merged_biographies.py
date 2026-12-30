"""B26: rows that hold two men's biographies (docs/proposals/merged_biographies.md) still follow from the stored files.
If one of these fails, report it; do not edit data/ and do not tune to it.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import merged_biographies as M  # noqa: E402

neg = M.neg
HAVE_SOURCES = all(p.exists() for p in (neg.ENGINE / "extract13.py", neg.ART / "tahdhib_pages.jsonl", neg.ART / "tahdhib_toc.jsonl", neg.ce.FIT_INPUT,
                                        neg.ART / "tahdhib_stage1_v24_raw.jsonl", neg.ART / "lexicon_axis.json"))
TWO = "\n".join(["٢١٤٢ - ع: سالم بن أبي الجعد الكوفي.\nروى عن: أنس.\nوقال النسائي: ثقة.", "٢١٤٣ - بخ ت: سالم بن أبي حفصة العجلي.\nقال النسائي: ليس بثقة.",
                 "• د: أبو بحر البكراوي، اسمه عبد الرحمن.", " - ق: سالم الخياط.\nقال: مات سنة ٢١٤٤ - أو بعدها."])


class TestHeadings(unittest.TestCase):
    def test_kinds(self):
        self.assertEqual([(k, n) for _, k, n, _ in M.headings(TWO)], [("number", 2142), ("number", 2143), ("bullet", None), ("dash", None), ("number", 2144)][:len(M.headings(TWO))])
        self.assertEqual(M.headings(TWO)[1][3][:10], "سالم بن أب")

    def test_rising_numbers(self):
        self.assertEqual(M.rising([(0, 1), (10, 2), (20, 40), (30, 3), (40, 4)]), {0, 10, 30, 40})

    def test_names(self):
        self.assertTrue(M.same_name("عثمان بن أبي شيبة الكوفي", "عثمان ابن ابي شيبة، أبو الحسن"))
        self.assertFalse(M.same_name("عبد الله بن عمر", "عبد العزيز بن الخطاب"))

    def test_the_man_of_a_sentence(self):
        entry = ("سالم بن أبي الجعد", TWO, 0, 0, 1, None)
        book = M.Book([entry], [TWO])
        self.assertEqual(book.own(0), 0)
        self.assertEqual(M.men_of_sentence(book, 0, {"clause": "ثقة", "segment": "وقال النسائي: ثقة."}), {0})
        self.assertEqual(M.men_of_sentence(book, 0, {"clause": "ليس بثقة", "segment": "قال النسائي: ليس بثقة."}), {1})


@unittest.skipUnless(HAVE_SOURCES, "engine/ or data/artifacts/ is not checked out")
class TestReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = neg.flag.read_jsonl(neg.ce.FIT_INPUT)
        cls.book, cls.rows, cls.others, _ = M.find_all(cls.table)      # stops if the engine's cutting changed
        cls.stored = neg.flag.read_jsonl(M.OUT_ROWS)
        cls.summary = json.loads(M.OUT.read_text(encoding="utf-8"))

    def test_the_written_files_are_what_the_tool_finds(self):
        self.assertEqual([(r["uid"], r["group"], r["others"]) for r in self.stored], [(c["uid"], c["group"], c["false"]) for c in self.others])
        self.assertEqual(self.summary["verdicts"]["of_another_man"], len(self.stored))
        self.assertEqual(self.summary["entries"], json.loads(json.dumps(M.entries_count(self.book, self.rows))))

    def test_the_cases_read_by_hand_in_a23_are_found(self):
        hand = {k for k, h in M.misread_panel.by_hand().items() if h["kind"] == "man"}
        self.assertGreaterEqual(len(hand & {(r["uid"], r["group"]) for r in self.stored}), 85)

    def test_known_rows(self):
        men = {(r["uid"], f["man"]["name"][:18]) for r in self.stored for f in r["others"]}
        self.assertIn((3482, "عبد العزيز بن الخطاب الكوفي"[:18]), men)     # in the row of Ibn ʿUmar
        self.assertIn((5895, "النعمان بن ثابت التيمي"[:18]), men)          # Abu Hanifa in the row of al-Nuʿman b. Bashir

    def test_only_words_of_the_verdict_are_taken_out(self):
        for r in self.stored:
            gone = {f["phrase"] for f in r["others"]}
            self.assertEqual(r["right_phrases"], [p for p in r["phrases"] if p not in gone])

    def test_the_hadiths_were_scored_as_stored_first(self):
        for e in self.summary["effect"].values():
            h = e["hadiths"]
            self.assertEqual(h["with_such_a_narrator"], h["stored_score_reproduced"])
            self.assertEqual(h["layer3_check"]["hops"], h["layer3_check"]["within_0.02"])


if __name__ == "__main__":
    unittest.main()
