"""B30: verdicts stored under the wrong critic (docs/proposals/negated_books.md, «B30») still follow from the stored files.
If one of these fails, report it; do not edit data/ and do not tune to it.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import wrong_critic as W  # noqa: E402

neg = W.neg
HAVE_ENGINE = (neg.ENGINE / "extract13.py").exists() and (neg.ART / "lexicon_axis.json").exists()
HAVE_SOURCES = HAVE_ENGINE and all(p.exists() for p in (neg.ART / "tahdhib_pages.jsonl", neg.ART / "tahdhib_toc.jsonl", neg.ce.FIT_INPUT, neg.ART / "critic_whitelist.json"))


def who(text, phrase, opener):
    return W.speakers(text, text.rindex(phrase), [opener])


class TestNames(unittest.TestCase):
    def test_one_spelling(self):
        for raw, name in (("أبا داود", "أبو داود"), ("أبي زرعة", "أبو زرعة"), ("العجلي", "أحمد بن عبد الله العجلي"), ("النسائي في موضع آخر", "النسائي"), ("يحيى ابن معين", "يحيى بن معين")):
            self.assertEqual(W.one_name(raw), name)

    def test_several_critics(self):
        self.assertEqual(W.names_in("أبو زرعة ، وأبو حاتم", ""), ["أبو زرعة", "أبو حاتم"])
        self.assertEqual(W.names_in("عباس الدوري ، عن يحيى بن معين", ""), ["يحيى بن معين"])
        self.assertEqual(W.names_in("إسحاق بن منصور ، وأحمد بن سعد بن أبي مريم عن يحيى بن معين", ""), ["يحيى بن معين"])

    def test_my_father(self):
        self.assertEqual(W.names_in("أبي", "عبد الرحمن بن أبي حاتم"), ["أبو حاتم"])
        self.assertEqual(W.names_in("عبد الله بن أحمد بن حنبل ، عن أبيه", ""), ["أحمد بن حنبل"])
        self.assertEqual(W.names_in("عبد الله بن علي ابن المديني عن أبيه", ""), ["علي بن المديني"])


class TestSpeaker(unittest.TestCase):
    def test_the_first_critic(self):
        self.assertEqual(who("وقال النسائي: ليس به بأس، ثقة", "ثقة", "النسائي"), (["النسائي"], "opener"))

    def test_the_next_critic(self):
        self.assertEqual(who("قال البخاري : فيه كلام. وقال النسائي: ضعيف", "ضعيف", "البخاري"), (["النسائي"], "glued"))
        self.assertEqual(who("وقال أبو زرعة الدمشقي ، عن أبي مسهر: صالح. وعن يحيى بن معين: ثقة", "ثقة", "أبو مسهر"), (["يحيى بن معين"], "glued"))

    def test_the_man_who_was_asked(self):
        for text, critic, name in (("وقال عبد الرحمن بن أبي حاتم : سألت أبي عنه، فقال: ثقة", "عبد الرحمن بن أبي حاتم", "أبو حاتم"),
                                   ("وقال عبد الرحمن بن أبي حاتم : سمعت أبي يقول: ثقة", "عبد الرحمن بن أبي حاتم", "أبو حاتم"),
                                   ("وقال أبو عبيد الآجري : سألت أبا داود عنه، فقال: ثقة", "أبو عبيد الآجري", "أبو داود"),
                                   ("وقال عثمان بن سعيد الدارمي : قلت ليحيى بن معين: كريب؟ فقال: ثقة", "عثمان بن سعيد الدارمي", "يحيى بن معين"),
                                   ("وقال أبو عبيد الآجري : سمعت أبا داود يقول: كان أبو نعيم يقول: ثقة", "أبو عبيد الآجري", "أبو نعيم")):
            self.assertEqual(who(text, "ثقة", critic), ([name], "asked"), text)

    def test_a_word_in_the_question_is_nobodys_verdict(self):
        self.assertEqual(who("وقال عبد الرحمن بن أبي حاتم : سألت أبي عنه، فقال: صالح. قلت: ثقة؟ قال: صالح", "ثقة", "عبد الرحمن بن أبي حاتم")[1], "question")

    def test_added(self):
        self.assertEqual(who("وقال أبو زرعة ، وأبو حاتم : ضعيف. زاد أبو حاتم : متروك", "متروك", "أبو زرعة"), (["أبو حاتم"], "added"))
        # Ahmad here is the pupil Ahmad b. Saʿd, so the critic is still Yahya
        self.assertEqual(who("وقال عباس الدوري وأحمد بن سعد بن أبي مريم ، عن يحيى بن معين: ليس بشيء. زاد أحمد: متروك", "متروك", "يحيى بن معين"), (["يحيى بن معين"], "opener"))

    def test_ibn_hibban(self):
        self.assertEqual(who("قال أبو حاتم : صدوق. وذكره ابن حبان في كتاب الثقات ، وقال: يخطئ", "يخطئ", "أبو حاتم"), (["ابن حبان"], "listed"))

    def test_words_that_are_no_verdict(self):
        for text, phrase in (("مات في ذي الحجة سنة ستين", "حجة"), ("ولهم شيخ آخر يقال له", "شيخ")):
            self.assertTrue(W.no_verdict(text, text.index(phrase), phrase))
        self.assertFalse(W.no_verdict("هو حجة", 3, "حجة"))


@unittest.skipUnless(HAVE_ENGINE, "engine/ or data/artifacts/ is not checked out")
class TestTable(unittest.TestCase):
    MOVE = {"uid": 0, "group": 0, "scope": "GLOBAL", "phrase": "ثقة", "how": None, "to": ["النسائي"], "he_says_it_too": False, "about_another_man": False}

    def groups(self, *moves, more=()):
        first = {"critic": "البخاري", "scope_kind": "GLOBAL", "phrases": ["ثقة"], "obs_2d": [2, 4], "fit_weight": 1.0, "grm_eligible": True}
        table = [{"groups": [first, *more]}]
        rows = W.corrected_table(table, [{**self.MOVE, **m} for m in moves], [], neg.Reducer())
        self.assertEqual(table, [{"groups": [first, *more]}])                 # the stored table is never touched
        return {g["critic"]: (g["phrases"], g["obs_2d"]) for g in rows[0]["groups"]}

    def test_a_new_verdict(self):
        self.assertEqual(self.groups({}), {"البخاري": ([], [None, None]), "النسائي": (["ثقة"], [2, 4])})

    def test_the_lowest_word_counts(self):
        his = {"critic": "النسائي", "scope_kind": "GLOBAL", "phrases": ["ضعيف"], "obs_2d": [None, 1], "fit_weight": 1.0, "grm_eligible": True}
        self.assertEqual(self.groups({}, more=(his,))["النسائي"], (["ضعيف", "ثقة"], [2, 1]))

    def test_a_denied_word_arrives_denied(self):
        self.assertEqual(self.groups({"how": "denied"})["النسائي"], (["ليس بثقة"], [0, None]))

    def test_kept_or_left_alone(self):
        self.assertEqual(self.groups({"he_says_it_too": True})["البخاري"], (["ثقة"], [2, 4]))
        self.assertEqual(self.groups({"about_another_man": True}), {"البخاري": (["ثقة"], [2, 4])})


@unittest.skipUnless(HAVE_SOURCES, "data/artifacts/ is not checked out")
class TestReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = neg.flag.read_jsonl(neg.ce.FIT_INPUT)
        cls.moves, cls.count, cls.every = W.find(W.passages(), cls.table)     # stops if the engine's extraction changed
        cls.stored = neg.flag.read_jsonl(W.OUT_ROWS)
        cls.summary = json.loads(W.OUT.read_text(encoding="utf-8"))

    def test_the_written_files_are_what_the_tool_finds(self):
        self.assertEqual([{k: v for k, v in r.items() if k != "header"} for r in self.stored], json.loads(json.dumps(self.moves)))
        now = json.loads(json.dumps(W.summary(self.moves, self.count)))
        self.assertEqual({k: self.summary[k] for k in now}, now)
        self.assertEqual(self.summary["no_verdict"], json.loads(json.dumps(W.words_that_are_no_verdict(self.every, self.table))))

    def test_each_word_stands_under_the_stored_critic_and_not_under_him_who_says_it(self):
        for m in self.stored:
            g = self.table[m["uid"]]["groups"][m["group"]]
            self.assertEqual((g["critic"], g["scope_kind"]), (m["critic"], m["scope"]))
            self.assertIn(m["phrase"], g["phrases"])
            self.assertTrue(m["to"])
            if m["kind"] != "name":
                self.assertFalse(W.persons(g["critic"]) & set(m["to"]), m)

    def test_nearly_all_of_b25_is_found_again(self):
        b25 = self.summary["against_b25"]
        self.assertGreaterEqual(b25["found_again"], b25["places_in_b25"] - 12)

    def test_known_cases(self):
        at = {(m["uid"], m["critic"], m["phrase"]): m["to"] for m in self.stored}
        self.assertEqual(at[(4330, "البخاري", "ضعيف")], ["أبو داود"])          # ʿAwn b. ʿUmara
        self.assertEqual(at[(1892, "أبو حاتم", "ليس بشيء")], ["علي بن المديني"])   # «his father» of Ibn al-Madini's son

    def test_the_hadiths_were_scored_as_stored_first(self):
        for run in self.summary["effect"].values():
            h = run["hadiths"]
            self.assertEqual(h["with_such_a_narrator"], h["stored_score_reproduced"])
            self.assertEqual(h["layer3_check"]["hops"], h["layer3_check"]["within_0.02"])

    def test_b21_and_b25_together_give_the_numbers_of_b25(self):
        b25 = json.loads(W.books.OUT.read_text(encoding="utf-8"))["with_b21_after_a23"]["hadiths"]
        self.assertEqual({k: self.summary["effect"]["b21_and_b25"]["hadiths"][k] for k in ("score_changes", "falls", "rises")}, {k: b25[k] for k in ("score_changes", "falls", "rises")})


if __name__ == "__main__":
    unittest.main()
