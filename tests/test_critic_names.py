"""B35: critics who stand in the fit under several names (docs/proposals/critic_names.md).  The two tables read by hand must still fit the
stored data, and the stored counts must still follow from them.  If one of these fails, report it; do not edit data/ and do not tune to it.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import critic_names as C  # noqa: E402

neg = C.neg
HAVE_ENGINE = (neg.ENGINE / "fix_round23.py").exists() and (neg.ART / "lexicon_axis.json").exists()
HAVE_DATA = HAVE_ENGINE and neg.ce.FIT_INPUT.exists() and neg.ce.PARAMS.exists()


def verdict(critic, *phrases, obs=(2, 4), weight=1.0, scope="GLOBAL", **more):
    return {"critic": critic, "phrases": list(phrases), "obs_2d": list(obs), "fit_weight": weight, "scope_kind": scope, "grm_eligible": True, "semantics": [], **more}


class TestTables(unittest.TestCase):
    def test_every_line_is_well_formed(self):
        names, places = C.read_names(), C.read_places()      # both stop on a bad line
        self.assertEqual(names["ابن عدي"], ("spelling", ["أبو أحمد بن عدي"]))
        self.assertEqual(names["أبو حاتم ، والنسائي"][1], ["أبو حاتم", "النسائي"])
        self.assertTrue(all(name in names for _, name in places))

    def test_whose_father(self):
        names, places = C.read_names(), {}
        his = lambda *vias: C.settle(0, verdict("أبيه", "ثقة", vias=list(vias)), "ثقة", names, places)[1]  # noqa: E731
        self.assertEqual(his("عبد الله بن أحمد بن حنبل"), ["أحمد بن حنبل"])
        self.assertEqual(his("صالح بن أحمد بن حنبل"), ["أحمد بن حنبل"])
        for unknown in ((), ("عبد الرحمن بن أبي حاتم",), ("عبد الله بن أحمد بن حنبل", "المفضل بن غسان")):
            with self.assertRaises(SystemExit):
                his(*unknown)

    def test_a_line_for_the_place_goes_first(self):
        names, places = C.read_names(), {(7, "يحيى"): {"ثقة": (["النسائي"], "speaker")}}
        self.assertEqual(C.settle(7, verdict("يحيى", "ثقة"), "ثقة", names, places)[1], ["النسائي"])
        self.assertEqual(C.settle(7, verdict("يحيى", "ضعيف"), "ضعيف", names, places)[1], ["يحيى بن معين"])
        self.assertEqual(C.settle(8, verdict("يحيى", "ثقة"), "ثقة", names, places)[1], ["يحيى بن معين"])
        self.assertEqual(C.settle(8, verdict("النسائي", "ثقة"), "ثقة", names, places), ("own", ["النسائي"], "name"))


class TestJoin(unittest.TestCase):
    def test_the_lower_value_counts_once(self):
        out = C.join(verdict("x", "ثقة", obs=(2, 4)), verdict("x", "صدوق", "ثقة", obs=(2, 3)))
        self.assertEqual((out["obs_2d"], out["phrases"], out["fit_weight"]), ([2, 3], ["ثقة", "صدوق"], 1.0))

    def test_two_verdicts_far_apart_weigh_less(self):
        out = C.join(verdict("x", "ثقة", obs=(2, 4)), verdict("x", "ضعيف", obs=(None, 1)))
        self.assertEqual(out["obs_2d"], [2, 1])
        self.assertAlmostEqual(out["fit_weight"], 0.25)


@unittest.skipUnless(HAVE_ENGINE, "engine/ or data/artifacts/ is not checked out")
class TestOneName(unittest.TestCase):
    def run_on(self, groups, skip=(), places=None):
        return C.one_name(0, groups, set(skip), C.read_names(), places or {}, neg.Reducer(), set(C.KINDS))[0]

    def test_two_spellings_become_one_verdict(self):
        out = self.run_on([verdict("أبو أحمد بن عدي", "لا بأس به", obs=(2, 3)), verdict("ابن عدي", "لا بأس به", obs=(2, 3))])
        self.assertEqual([(g["critic"], g["obs_2d"]) for g in out], [("أبو أحمد بن عدي", [2, 3])])

    def test_a_joint_name_gives_each_man_his_verdict(self):
        out = self.run_on([verdict("أبو حاتم ، والنسائي", "ثقة"), verdict("النسائي", "ثقة")])
        self.assertEqual(sorted(g["critic"] for g in out), ["أبو حاتم", "النسائي"])

    def test_a_word_of_another_repair_stays(self):
        out = self.run_on([verdict("ابن عدي", "ثقة")], skip=[(0, 0, "ثقة")])
        self.assertEqual([g["critic"] for g in out], ["ابن عدي"])

    def test_the_given_groups_are_not_changed(self):
        groups = [verdict("ابن عدي", "ثقة"), verdict("أبو أحمد بن عدي", "صدوق", obs=(2, 3))]
        before = json.dumps(groups, ensure_ascii=False)
        self.run_on(groups)
        self.assertEqual(json.dumps(groups, ensure_ascii=False), before)

    def test_blame_does_not_become_a_listing(self):
        word = "يروي عن الثقات الموضوعات توهما"
        out = self.run_on([verdict("أبو حاتم بن حبان", word, obs=(None, 0))])
        self.assertEqual([(g["critic"], g["obs_2d"]) for g in out], [("أبو حاتم بن حبان", [None, 0])])


@unittest.skipUnless(HAVE_DATA, "data/artifacts/ is not checked out")
class TestStored(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = neg.flag.read_jsonl(neg.ce.FIT_INPUT)
        cls.stored = json.loads(C.OUT.read_text(encoding="utf-8"))

    def test_the_counts_follow_from_the_tables(self):
        now = json.loads(json.dumps(C.summary(self.table), ensure_ascii=False))      # stops when a name or a place has no line
        self.assertEqual({k: self.stored[k] for k in now}, now)

    def test_the_rows_for_the_explorer_follow_from_the_tables(self):
        self.assertEqual(C.neg.flag.read_jsonl(C.OUT_ROWS), C.who_is_meant(self.table))

    def test_no_critic_of_the_fit_has_a_strictness(self):
        params = json.loads(neg.ce.PARAMS.read_text(encoding="utf-8"))
        self.assertEqual(max(abs(c["beta"]) for a in ("mem", "hon") for c in params[a]["critics"].values()), 0)

    def test_the_rows_the_earlier_audits_did_not_reach(self):
        left = C.uncovered(self.table)
        self.assertEqual(left, self.stored["rows_the_earlier_audits_did_not_reach"])
        self.assertEqual({m["uid"] for m in left["most_used"]}, {9827, 9830})       # 974 rows before B41; these two have no text in the book we can cut
        for path in (neg.OUT_ROWS, C.critic.OUT_ROWS, C.words.OUT_ROWS):
            uids = {r["uid"] for r in neg.flag.read_jsonl(path)}
            self.assertGreater(sum(8595 <= u < 9831 for u in uids), 50, path.name)
            self.assertFalse(uids & {9827, 9830}, path.name)

    def test_the_repairs_before_this_one_give_b34s_numbers(self):
        b34 = json.loads(C.words.OUT.read_text(encoding="utf-8"))["effect"]["with_b21_b25_and_b30"]
        mine = self.stored["effect"]["b21_b25_b30_b34"]
        for key in ("score_changes", "falls", "rises"):
            self.assertEqual(mine["hadiths"][key], b34["hadiths"][key])


if __name__ == "__main__":
    unittest.main()
