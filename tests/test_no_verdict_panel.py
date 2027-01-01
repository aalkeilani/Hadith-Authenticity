"""A29: words that are no verdict, struck out on the narrator page (explorer/no_verdict_panel.py and both builds)."""
import json
import re
import tempfile
import unittest
from collections import Counter
from pathlib import Path

from test_arabic_help import translate
from test_misread_panel import ARABIC, index, mark, page
from test_short_panel import JS, NODE, ROOT, build_index

import merged_panel as P
import misread_panel as M
import no_verdict_panel as V

OWN = ("month", "pilgrimage", "namesake", "story", "name", "argument", "hadith", "sense", "open")


class TestRealFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rows = list(build_index.read_jsonl(build_index.CANON / "tahdhib_merged_v49ks.jsonl"))
        cls.table = [r.get("groups") or [] for r in rows]
        con = index((u, json.dumps(g)) for u, g in enumerate(cls.table))
        con.executemany("UPDATE narrators SET header=? WHERE uid=?", [(r.get("header") or "", u) for u, r in enumerate(rows)])
        M.add(con)
        M.add_books(con)
        P.add(con)
        cls.before = {tuple(k) for k in con.execute("SELECT uid, verdict, word FROM misread")}
        cls.stats = V.add(con)
        cls.marks = [m for m in con.execute("SELECT * FROM misread ORDER BY rowid").fetchall() if m[:3] not in cls.before]
        cls.critics = M.add_critics(con, skip=V.words())
        cls.all = con.execute("SELECT * FROM misread").fetchall()
        con.close()
        cls.audit = {(r["uid"], r["group"], r["phrase"]): r for r in V.read()}

    def test_every_word_has_a_mark(self):
        self.assertEqual(self.stats["no_verdict_left_out"], 0)
        self.assertEqual({m[:3] for m in self.marks}, set(self.audit) - self.before)
        self.assertEqual(self.stats["no_verdict_words"] + self.stats["no_verdict_known"], len(self.audit))

    def test_one_mark_per_word(self):
        self.assertEqual(Counter(m[:3] for m in self.all if m[:3] in self.audit).most_common(1)[0][1], 1)
        self.assertGreater(self.critics["other_critic_no_verdict"], 0)           # B30's marks gave way

    def test_each_mark_shows_its_word_and_why(self):
        for uid, verdict, word, kind, source, meant, effect, book, made in self.marks:
            r = self.audit[uid, verdict, word]
            self.assertIn(word, self.table[uid][verdict]["phrases"])
            self.assertEqual((kind, meant, book, made), (V.KIND[r["kind"]], None, None, 0))
            self.assertIn(word, M.VOWELS.sub("", source), (uid, verdict))
            self.assertLess(len(source), 200)
            self.assertEqual(effect, 2 if r["changes"] else int(r["in_fit"]))

    def test_known_cases(self):
        at = {(m[0], m[2]): m[3] for m in self.all}
        self.assertEqual(at[1376, "حجة"], "month")                               # Hammad b. Salama died in Dhu al-Hijja
        self.assertEqual(at[6161, "كذاب"], "others")                             # the liar is Ibn Abi al-Safar, not al-Walid b. Muslim
        self.assertEqual(at[2044, "ليس بذاك"], "man")                            # A26 had it and names the man


class TestPanel(unittest.TestCase):
    GROUP = {"critic": "c", "phrases": ["ثقة", "شيخ", "حجة"], "scope_kind": "GLOBAL"}
    ROW = {"uid": 0, "group": 0, "critic": "c", "scope": "GLOBAL", "phrase": "حجة", "kind": "month", "in_fit": True, "changes": True, "clause": "مات في  ذي الحجة ."}

    def test_a_small_index(self):
        rows = [self.ROW, self.ROW | {"phrase": "شيخ", "kind": "question", "changes": False}, self.ROW | {"phrase": "ثقة"}, self.ROW | {"group": 4}, self.ROW | {"critic": "x"},
                self.ROW | {"scope": "PAIR"}, self.ROW | {"phrase": "صدوق"}, self.ROW | {"uid": 7}]
        said = {"uid": 0, "group": 0, "critic": "c", "scope": "GLOBAL", "phrase": "حجة", "to": ["k"], "kind": "x", "in_fit": True, "he_says_it_too": False, "about_another_man": False, "passage": "p"}
        with tempfile.TemporaryDirectory() as d:
            f, critics = Path(d) / "r", Path(d) / "c"
            f.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
            critics.write_text("\n".join(map(json.dumps, [said, said | {"phrase": "ثقة"}])), encoding="utf-8")
            con = index([(0, json.dumps([self.GROUP]))])
            con.execute("INSERT INTO misread VALUES (0, 0, 'ثقة', 'man', 's', 'زيد', 2, NULL, 0)")     # A26 has it already
            self.assertEqual(V.add(con, f), {"no_verdict_words": 2, "no_verdict_verdicts": 1, "no_verdict_narrators": 1, "no_verdict_known": 1, "no_verdict_left_out": 5})
            self.assertEqual(con.execute("SELECT * FROM misread").fetchall()[1:],
                             [(0, 0, "حجة", "month", "مات في ذي الحجة", None, 2, None, 0), (0, 0, "شيخ", "open", "مات في ذي الحجة", None, 1, None, 0)])
            stats = M.add_critics(con, critics, skip=V.words(f))
            self.assertEqual((stats["other_critic_words"], stats["other_critic_no_verdict"], stats["other_critic_another_man"]), (0, 1, 1))
            self.assertEqual((V.add(con, Path(d) / "no"), V.words(Path(d) / "no")), ({}, frozenset()))
            con.close()

    def test_what_the_stored_values_owe_to_the_word(self):
        self.assertEqual([V.effect(self.ROW), V.effect(self.ROW | {"changes": False}), V.effect(self.ROW | {"in_fit": False, "changes": False})], [2, 1, 0])

    def test_both_builds_and_the_launchers_know_it(self):
        import serve
        for js in JS.values():
            for kind in OWN:
                self.assertRegex(js, rf"(?m)^  {kind}: \"")
        for kind in OWN:
            self.assertIn(f"«{kind}»", serve.MISREAD_STATUS)
        for name in ("run_demo.ps1", "run_demo.sh"):
            text = (ROOT / name).read_text(encoding="utf-8")
            for f in ("explorer/no_verdict_panel.py", "docs/proposals/no_verdict_words_rows.jsonl"):
                self.assertIn(f, text)

    @NODE
    def test_every_kind_is_struck_out_explained_and_translated(self):
        self.assertLessEqual(set(V.KIND.values()), set(page("Object.keys(MISREAD)")))
        texts = page(f"{json.dumps(OWN)}.map((k) => MISREAD[k])")
        self.assertEqual(len(set(texts)), len(OWN))
        for kind, text in zip(OWN, texts):
            words, row, line = page("[misreadWords(['حجة', 'ثقة'], d), misreadRow(d), misreadLine(d, 3)]", [mark(word="حجة", kind=kind, source="في ذي الحجة")])
            self.assertEqual(words, "<del>حجة</del>، ثقة")
            self.assertIn(text, row)
            self.assertIn("«في ذي الحجة»", row)
            self.assertIn("1 of 3 verdicts", line)
        for build in JS:
            for en, ar in zip(texts, translate(build, texts)):
                with self.subTest(build=build, en=en):
                    self.assertRegex(ar or "", ARABIC)
                    self.assertFalse(re.search("[A-Za-z]", ar or ""))


if __name__ == "__main__":
    unittest.main()
