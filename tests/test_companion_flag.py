"""B7: the Companion-flag audit (docs/proposals/companion_flag.md) still follows from the
stored files. If one of these fails, report it; do not edit data/ and do not tune to it.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import companion_effect as E  # noqa: E402
import companion_flag as C  # noqa: E402

HAVE_SOURCES = (C.ART / "tahdhib_pages.jsonl").exists() and (ROOT / "engine" / "extract13.py").exists()


class TestReading(unittest.TestCase):
    def test_statement_about_the_man_himself(self):
        self.assertEqual(C.says("سنان بن سنة الأسلمي المدني . له صحبة"), "companion")
        self.assertEqual(C.says("جدامة بنت وهب الأسدية، لها صحبة"), "companion")
        self.assertEqual(C.says("مختلف في صحبته"), "disputed")
        self.assertEqual(C.says("مقبول من الثالثة ووهم من زعم أن له صحبة"), "not")
        self.assertIsNone(C.says("ثقة من الثالثة"))

    def test_statement_about_a_relative_or_patron_does_not_count(self):
        self.assertIsNone(C.says("محمد بن بشر الأسلمي الكوفي ، وجده بشير له صحبة"))
        self.assertIsNone(C.says("أبو مدلة المدني ، مولى عائشة أم المؤمنين"))
        self.assertEqual(C.says("عائشة بنت أبي بكر الصديق أم المؤمنين"), "companion")

    def test_an_error_about_something_else_is_not_a_denial(self):   # B9
        self.assertEqual(C.says("صحابي نزل الطائف ووهم من ذكره في الكوفيين"), "companion")
        self.assertEqual(C.says("صحابي ابن صحابي ووهم من زعم أنه استشهد بأجنادين"), "companion")
        self.assertEqual(C.says("ثقة من الثانية ووهم من ذكر أن له صحبة"), "not")
        self.assertEqual(C.says("ثقة من الثانية ووهم من عده في الصحابة"), "not")

    def test_a_reported_claim_needs_the_biography(self):   # B9
        entry = "كبشة بنت كعب ابن مالك الأنصارية قال ابن حبان لها صحبة"
        row, taqrib = {"header": "كبشة بنت كعب بن مالك", "taqrib": {"no": "1"}}, {"1": entry}
        self.assertEqual(C.judge(row, "كبشة بنت كعب بن مالك .", taqrib, {})[0], "disputed")
        self.assertEqual(C.judge(row, "كبشة بنت كعب بن مالك ، لها صحبة .", taqrib, {})[0], "companion")

    def test_a_wrong_death_year_does_not_overrule_the_biography(self):   # B9
        row = {"header": "معقل بن سنان", "med_death": 166}
        self.assertEqual(C.judge(row, "معقل بن سنان الأشجعي . له صحبة", {}, {})[0], "companion")
        self.assertEqual(C.judge(row, "معقل بن سنان الأشجعي .", {}, {})[0], "not")

    def test_only_his_own_entry_is_read(self):   # B9
        row = {"header": "عبد الله بن عبيد بن عمير", "member_rows": [0, 1]}
        self.assertNotIn("صحبة", C.own_opening(row, ["عبد الله بن عبيد بن عمير الليثي", "عبد الله بن سرجس له صحبة"]))

    def test_names(self):
        self.assertTrue(C.same_name("٣٥٦٤ - ع: عبد الله بن مسعود بن غافل", "عبد الله ابن مسعود ابن غافل بمعجمة"))
        self.assertEqual(C.name_parts("عبيد بن عمير")[:2], ["عبيد", "عمير"])
        self.assertEqual(C.name_parts("عبيد الله بن عمر")[:2], ["عبيد الله", "عمر"])
        self.assertFalse(C.same_name("٤٠٨٩ - ع: علي بن أبي طالب ، واسمه", "عمر ابن علي ابن أبي طالب"))

    def test_only_the_scored_part_of_a_chain_is_used(self):
        self.assertEqual(E.used_part([None, 1, 2, 2, 3]), [1, 2, 3])
        self.assertEqual(E.used_part([1, None, 3]), [])


class TestStoredResult(unittest.TestCase):
    def test_counts_add_up(self):
        s = json.loads(C.OUT.read_text(encoding="utf-8"))
        listed = [json.loads(line) for line in C.ROWS_OUT.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(s["flagged"], sum(r["flag"] for r in listed))
        for part in ("flagged_by_verdict", "flagged_what_set_it"):
            self.assertEqual(sum(s[part].values()), s["flagged"] - sum(r["flag"] and r["merged_away"] for r in listed))

    def test_rows_corrected_in_b9(self):
        verdict = {r["uid"]: r["verdict"] for r in map(json.loads, C.ROWS_OUT.read_text(encoding="utf-8").splitlines())}
        for uid in (6014, 9087, 6334, 10903, 586, 9566, 9748, 9028, 5334, 5602):
            self.assertEqual(verdict[uid], "companion", uid)
        for uid in (9606, 10067, 8450, 1570):
            self.assertEqual(verdict[uid], "disputed", uid)
        self.assertEqual(verdict[2881], "not")
        self.assertNotIn(4710, verdict)          # judged «not» and not flagged: not listed

    def test_flag_count_matches_the_table(self):
        s = json.loads(C.OUT.read_text(encoding="utf-8"))
        self.assertEqual(s["flagged"], sum(bool(r["is_sahabi"]) for r in C.read_jsonl(C.TABLE)))

    @unittest.skipUnless(HAVE_SOURCES, "data/artifacts or engine/ not in this checkout")
    def test_summary_matches_the_data(self):
        self.assertEqual(C.summary(C.rows_judged()), json.loads(C.OUT.read_text(encoding="utf-8")))


if __name__ == "__main__":
    unittest.main()
