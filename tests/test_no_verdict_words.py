"""B34: words that the table holds as a verdict and that are none (docs/proposals/negated_books.md, «B34») still follow from the stored
files and from the table read by hand.  If one of these fails, report it; do not edit data/ and do not tune to it.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import no_verdict_words as V  # noqa: E402

neg = V.neg
HAVE_ENGINE = (neg.ENGINE / "extract13.py").exists() and (neg.ART / "lexicon_axis.json").exists()
HAVE_SOURCES = HAVE_ENGINE and all(p.exists() for p in (neg.ART / "tahdhib_pages.jsonl", neg.ART / "tahdhib_toc.jsonl", neg.ce.FIT_INPUT))


def clause(text, *phrases, critic="النسائي"):
    return {"segment": text, "clause": text, "phrases": list(phrases), "critic": critic}


class TestOnePlace(unittest.TestCase):
    LINE = [("ثقة", "إذا روى عنه ثقة", 12, "others")]

    def test_month_and_namesake_need_no_line(self):
        self.assertEqual(V.judge(clause("مات في ذي الحجة سنة ستين", "حجة"), []), {"حجة": "month"})
        self.assertEqual(V.judge(clause("ولهم شيخ آخر يقال له", "شيخ"), []), {"شيخ": "namesake"})

    def test_a_line_speaks_of_its_own_place_only(self):
        self.assertEqual(V.judge(clause("لا بأس به إذا روى عنه ثقة", "ثقة"), self.LINE), {"ثقة": "others"})
        self.assertEqual(V.judge(clause("هو ثقة إذا روى عنه ثقة", "ثقة"), self.LINE), {"ثقة": "said"})

    def test_denied_words_stay_with_b21(self):
        self.assertEqual(V.judge(clause("ليس بثقة", "ثقة"), []), {"ثقة": "denied in B21"})
        self.assertEqual(V.judge({"clause": "وثقه النسائي", "phrases": ["ثقة"]}, []), {"ثقة": "said"})


    def test_the_passage_always_shows_the_word(self):
        self.assertEqual(V.shown("مات في ذي الحجة", "حجة", "قال: مات في ذي الحجة"), "مات في ذي الحجة")
        text = "كلمة " * 60 + "وهو شيخ كبير من أهل البصرة قدم علينا ثم خرج"
        late = V.shown(text[:130], "شيخ", text)
        self.assertTrue(late.startswith("… كلمة") and "وهو شيخ كبير" in late and late.endswith(" …") and len(late) < 100, late)
        for r in neg.flag.read_jsonl(V.OUT_ROWS):
            self.assertIn(r["phrase"], r["clause"])


class TestLines(unittest.TestCase):
    def test_every_line_has_a_kind_and_marks_its_word(self):
        lines = V.hand()                                  # stops on an unknown kind or a mark in the wrong place
        self.assertGreater(sum(map(len, lines.values())), 600)
        for mine in lines.values():
            self.assertEqual(len(mine), len(set(mine)))
            for word, passage, at, _kind in mine:
                self.assertTrue(passage.startswith(word, at), passage)


@unittest.skipUnless(HAVE_ENGINE, "engine/ or data/artifacts/ is not checked out")
class TestCorrection(unittest.TestCase):
    G = {"critic": "النسائي", "scope_kind": "GLOBAL", "phrases": ["ثقة", "شيخ"], "obs_2d": [2, 2], "fit_weight": 1.0, "grm_eligible": True}

    def right(self, *rows, earlier=()):
        table = [{"groups": [dict(self.G)]}]
        out = V.corrections([{"uid": 0, "group": 0, "instead": None, **r} for r in rows], table, list(earlier), neg.Reducer())
        self.assertEqual(table, [{"groups": [self.G]}])                       # the stored table is never touched
        return [(c["right_phrases"], c["right"]) for c in out]

    def test_the_word_goes_and_the_rest_stays(self):
        self.assertEqual(self.right({"phrase": "شيخ"}), [(["ثقة"], [2, 4])])
        self.assertEqual(self.right({"phrase": "شيخ"}, {"phrase": "ثقة"}), [([], [None, None])])

    def test_a_denial_becomes_what_the_text_says(self):
        self.assertEqual(self.right({"phrase": "ثقة", "instead": "ليس بثقة"}, {"phrase": "شيخ"}), [(["ليس بثقة"], [0, None])])

    def test_whether_the_fit_would_read_another_value(self):
        row = {"uid": 0, "group": 0, "phrase": "شيخ", "instead": None, "in_fit": True}
        changes = lambda r, words: V.with_change([r], [{"groups": [self.G | {"phrases": words}]}], neg.Reducer())[0]["changes"]  # noqa: E731
        self.assertEqual([changes(row, ["ثقة", "شيخ"]), changes(row | {"in_fit": False}, ["ثقة", "شيخ"])], [True, False])
        self.assertFalse(changes(row | {"phrase": "ثقة"}, ["ثقة", "حجة", "شيخ"]))            # the lowest word decides

    def test_on_top_of_an_earlier_correction(self):
        b21 = {"uid": 0, "group": 0, "right_phrases": ["ليس بثقة", "شيخ"], "right": [0, 2], "right_weight": 1.0}
        self.assertEqual(self.right({"phrase": "شيخ"}, earlier=[b21]), [(["ليس بثقة"], [0, None])])


@unittest.skipUnless(HAVE_SOURCES, "data/artifacts/ is not checked out")
class TestReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = neg.flag.read_jsonl(neg.ce.FIT_INPUT)
        cls.rows, cls.count = V.find(V.critic.passages(), cls.table)          # stops if a line no longer fits the book
        cls.stored = neg.flag.read_jsonl(V.OUT_ROWS)
        cls.result = json.loads(V.OUT.read_text(encoding="utf-8"))

    def test_the_written_files_are_what_the_tool_finds(self):
        self.assertEqual([{k: v for k, v in r.items() if k != "header"} for r in self.stored], V.with_change(self.rows, self.table, neg.Reducer()))
        now = json.loads(json.dumps(V.summary(self.rows, self.count, self.table, neg.flag.read_jsonl(V.critic.OUT_ROWS))))
        self.assertEqual({k: self.result[k] for k in now}, now)

    def test_each_word_stands_in_the_table(self):
        for r in self.stored:
            g = self.table[r["uid"]]["groups"][r["group"]]
            self.assertEqual((g["critic"], g["scope_kind"]), (r["critic"], r["scope"]))
            self.assertIn(r["phrase"], g["phrases"])

    def test_known_cases(self):
        kinds = {(r["uid"], r["phrase"]): r["kind"] for r in self.stored}
        self.assertEqual(kinds[(3426, "ذاهب الحديث")], "letters")             # Ibn Mahdi: «مذاهب الحديث», schools of hadith
        self.assertEqual(kinds[(4426, "كذاب")], "others")                     # ʿIsa b. Yunus: the liar is somebody else

    def test_the_hadiths_were_scored_as_stored_first(self):
        for run in self.result["effect"].values():
            h = run["hadiths"]
            self.assertEqual(h["with_such_a_narrator"], h["stored_score_reproduced"])
            self.assertEqual(h["layer3_check"]["hops"], h["layer3_check"]["within_0.02"])


if __name__ == "__main__":
    unittest.main()
