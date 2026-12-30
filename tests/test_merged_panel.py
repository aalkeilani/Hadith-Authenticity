"""A26: verdicts about another man whose biography was joined to a row (explorer/merged_panel.py and both builds)."""
import json
import re
import sqlite3
import tempfile
import unittest
import unittest.mock
from pathlib import Path

from test_arabic_help import translate
from test_misread_panel import ARABIC, index, mark, shared
from test_short_panel import JS, NODE, ROOT, build_index, run_node

import merged_panel as P
import misread_panel as M

FILES = ("explorer/merged_panel.py", "docs/proposals/merged_biographies_rows.jsonl", "docs/proposals/merged_biographies_companions.jsonl",
         "docs/proposals/merged_biographies_no_verdict.tsv")


def page(expr, data=0):
    return run_node("const esc = (s) => String(s).replace(/</g, '&lt;');\n" + shared("static") + f"""
const d = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8")), href = (u) => "#n" + u;
console.log(JSON.stringify({expr}));""", data)


class TestRealFiles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rows = list(build_index.read_jsonl(build_index.CANON / "tahdhib_merged_v49ks.jsonl"))
        cls.table, cls.headers = [r.get("groups") or [] for r in rows], [r.get("header") or "" for r in rows]
        con = index((u, json.dumps(g)) for u, g in enumerate(cls.table))
        con.executemany("UPDATE narrators SET header=? WHERE uid=?", [(h, u) for u, h in enumerate(cls.headers)])
        M.add(con)
        M.add_books(con)
        cls.before = {tuple(k) for k in con.execute("SELECT uid, verdict, word FROM misread")}
        cls.stats = P.add(con)
        cls.marks = [m for m in con.execute("SELECT * FROM misread ORDER BY rowid").fetchall() if m[:3] not in cls.before]
        M.add_critics(con)
        cls.all = con.execute("SELECT * FROM misread").fetchall()
        cls.men = con.execute("SELECT uid, name, row, companion FROM other_men ORDER BY uid, rowid").fetchall()
        con.close()
        cls.audit = list(build_index.read_jsonl(P.FILE))

    def test_every_word_of_the_audit_is_marked_known_or_no_verdict(self):
        self.assertEqual(self.stats["other_man_left_out"], 0)
        words = {(r["uid"], r["group"], f["phrase"]) for r in self.audit for f in r["others"]}
        unclear = {w for w in words if w[0] in P.UNCLEAR}
        self.assertEqual(len(unclear), self.stats["other_man_unclear"])
        self.assertFalse(P.UNCLEAR & ({m[0] for m in self.marks} | {m[0] for m in self.men}))
        self.assertLessEqual(P.no_verdict(), words)                          # the list read by hand still fits the audit
        self.assertEqual({m[:3] for m in self.marks}, words - P.no_verdict() - self.before - unclear)
        self.assertEqual(len(self.marks), self.stats["other_man_words"])
        self.assertEqual(sum(self.stats[k] for k in ("other_man_words", "other_man_known", "other_man_no_verdict", "other_man_unclear")), len(words))

    def test_no_word_is_marked_twice_as_another_mans(self):
        man = [m[:3] for m in self.all if m[3] == "man"]
        self.assertEqual(len(man), len(set(man)))
        self.assertFalse(set(man) & {m[:3] for m in self.all if m[3] == "critic"})

    def test_each_mark_has_its_word_sentence_and_man(self):
        for uid, verdict, word, kind, source, meant, effect, book, made in self.marks:
            self.assertIn(word, self.table[uid][verdict]["phrases"])
            self.assertEqual((kind, book, made), ("man", None, 0))
            self.assertTrue(source and meant, (uid, verdict))
            self.assertLessEqual(len(source), 200)
            self.assertIn(effect, (0, 1, 2))

    def test_the_other_man_is_not_the_rows_own_man(self):
        """The fault found in A26: a row headed by the first of two men on a page was judged as the second one's."""
        def key(text):
            m = re.match(r"\s*([٠-٩]{1,4})\D", text)
            return m and int(m[1].translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")))
        for r in self.audit:
            for f in r["others"]:
                if f["man"]["number"] and key(self.headers[r["uid"]]) == f["man"]["number"]:
                    self.assertNotIn(f["man"]["name"][:25], self.headers[r["uid"]], r["uid"])

    def test_the_men(self):
        for uid, name, row, companion in self.men:
            self.assertRegex(name, ARABIC)
            self.assertNotIn("يقال له", name)
            self.assertNotEqual(row, uid)
            self.assertIn(companion, (0, 1))
        at = {(u, n): r for u, n, r, _ in self.men}
        self.assertIn((3482, "عبد العزيز بن الخطاب الكوفي"), at)             # in the row of Ibn ʿUmar
        self.assertTrue(any(u == 4727 and "ليث بن أبي سليم" in n.replace("الليث", "ليث") for u, n in at))
        self.assertEqual(len({m[0] for m in self.men}), self.stats["other_men_rows"])
        self.assertEqual([m[1:3] for m in self.men if m[0] == 4174 and "عمرو بن خالد" in m[1]], [("عمرو بن خالد", 9213), ("عمرو بن خالد (٤٣٥٨)", 4175)])

    @NODE
    def test_the_browser_build_gets_every_man(self):
        js = JS["web"]
        code = js[js.index("async function otherMenOf("):js.index("// end A23 data")]
        got = run_node("const D = {}, file = JSON.parse(require('fs').readFileSync(process.argv[2], 'utf8'));\nconst getJSON = async () => file;\n" + code + """
(async () => { const out = []; for (const u of Object.keys(file)) for (const m of await otherMenOf(+u)) out.push([+u, m.name, m.row, m.companion]);
out.push(await otherMenOf(-1)); console.log(JSON.stringify(out)); })();""", P.pack(self.men))
        self.assertEqual(got.pop(), [])
        self.assertEqual(got, [list(m) for m in self.men])


class TestPanel(unittest.TestCase):
    def test_names(self):
        self.assertEqual(P.man_name("تمييز - حماد بن نجيح الرازي"), "حماد بن نجيح الرازي")
        self.assertEqual(P.man_name("(تمييز) محمد بن المغيرة القرشي"), "محمد بن المغيرة القرشي")
        self.assertEqual(P.man_name("[وهم] عبد الله بن حاتم"), "عبد الله بن حاتم")
        self.assertEqual(P.man_name("بخ م ٤ - خالد بن سلمة"), "خالد بن سلمة")
        self.assertEqual(P.man_name("سالم"), "سالم")
        self.assertEqual(P.man_name("ولهم شيخ آخر يقال له", "ولهم شيخ آخر يقال له: أحمد بن الخليل، أبو علي"), "أحمد بن الخليل")
        self.assertEqual(P.man_name("ولهم شيخ آخر يقال له"), "")
        self.assertEqual(P.man_name("ا" * 50 + " بن عبد الل"), "ا" * 50 + " …")

    def test_sentences(self):
        self.assertEqual(P.sentence(" ليس  بثقة .", "ثقة"), "ليس بثقة")
        long = " ".join(["كلمة"] * 30) + " ثقة " + " ".join(["كلمة"] * 30)
        self.assertLess(len(P.sentence(long, "ثقة")), 100)
        self.assertIn("ثقة", P.sentence(long, "ثقة"))

    def test_a_small_index(self):
        group = {"critic": "c", "phrases": ["ثقة", "شيخ", "حجة"], "scope_kind": "GLOBAL", "obs_2d": [2, 4]}
        man = {"man": {"number": 5, "name": "زيد بن علي"}, "rows": [2]}
        row = {"uid": 0, "group": 0, "critic": "c", "scope": "GLOBAL", "in_fit": True, "phrases": group["phrases"], "stored": [2, 4], "stored_weight": 1.0,
               "right": [None, None], "right_weight": 1.0, "others": [{"phrase": p, "clause": p + " .", **man} for p in group["phrases"]]}
        flags = [{"uid": 0, "man": {"name": "زيد بن علي"}, "rows": [2]}, {"uid": 1, "man": {"name": "عمر"}, "rows": []}, {"uid": 2, "man": None, "rows": []}]
        with tempfile.TemporaryDirectory() as d:
            audit, comp, words = (Path(d) / n for n in "acw")
            audit.write_text("\n".join(map(json.dumps, [row, row | {"group": 1}, row | {"uid": 9}])), encoding="utf-8")
            comp.write_text("\n".join(map(json.dumps, flags)), encoding="utf-8")
            words.write_text("uid\tgroup\tword\tsentence\n0\t0\tشيخ\tx\n", encoding="utf-8")
            con = index([(0, json.dumps([group])), (1, "[]"), (2, "[]")])
            con.execute("UPDATE narrators SET header='زيد بن علي، المدني', companion_status='not_a_person' WHERE uid=1")
            con.execute("UPDATE narrators SET header='زيد بن علي، المدني' WHERE uid=2")
            con.execute("INSERT INTO misread VALUES (0, 0, 'حجة', 'man', 's', 'زيد', 2, NULL, 0)")
            stats = P.add(con, audit, comp, words)
            self.assertEqual([stats["other_man_" + k] for k in ("words", "no_verdict", "known", "left_out")], [1, 1, 1, 2])
            self.assertEqual(con.execute("SELECT * FROM misread").fetchall(),
                             [(0, 0, "حجة", "man", "s", "زيد بن علي", 2, None, 0), (0, 0, "ثقة", "man", "ثقة", "زيد بن علي", 2, None, 0)])
            men = con.execute("SELECT * FROM other_men").fetchall()
            self.assertEqual(men, [(0, "زيد بن علي", 2, 1)])                 # row 1 is no person's entry
            self.assertEqual(P.pack(men + [(3, "a", None, 0), (3, "b", 4, 0)]), {0: [["زيد بن علي", 2, 1]], 3: [["a"], ["b", 4]]})
            self.assertEqual(P.add(con, Path(d) / "missing"), {})
            con.close()

    def test_the_page_and_the_card_of_the_local_build(self):
        import serve
        con = index([(0, "[]")])
        con.row_factory = sqlite3.Row
        con.execute("INSERT INTO other_men VALUES (0, 'زيد', 7, 1)")
        with unittest.mock.patch.object(serve, "db", lambda: con):
            self.assertEqual(serve.other_men_of(0), [{"name": "زيد", "row": 7, "companion": 1}])
            self.assertEqual(serve.also_holds(0), {"also_holds": [{"name": "زيد", "uid": 7, "companion_mark": True}]})
            self.assertEqual(serve.also_holds(5), {})
        con.close()

    def test_both_builds_use_it(self):
        for js in JS.values():
            for call in ("${otherMenLine(", "n.also_holds.map("):
                self.assertIn(call, js)
        for name in ("run_demo.ps1", "run_demo.sh"):
            text = (ROOT / name).read_text(encoding="utf-8")
            for f in FILES:
                self.assertIn(f, text)

    @NODE
    def test_what_the_page_says(self):
        men = [{"name": "زيد <x>", "row": 7, "companion": 1}, {"name": "عمر", "row": None, "companion": 0}]
        both, one, right, none, linked, plain = page(
            "[otherMenLine(d, 'undecided', href), otherMenLine([d[1]], 'undecided', href), otherMenLine(d, 'companion', href), otherMenLine([], '', href) + otherMenLine(null, '', href), "
            "misreadRow([{word: 'ثقة', kind: 'man', source: 's', meant: d[0].name}], d, href), misreadRow([{word: 'ثقة', kind: 'man', source: 's', meant: 'عمر'}], d, href)]", men)
        self.assertIn('href="#n7">زيد &lt;x></a>', both)
        self.assertIn("several men", both)
        self.assertIn("Companion mark", both)
        self.assertIn("two men", one)
        self.assertNotIn("Companion mark", one + right)
        self.assertIn("own row", both)
        self.assertNotIn("own row", one)                                     # nobody there has a link
        self.assertEqual(none, "")
        self.assertIn('href="#n7"', linked)
        self.assertNotIn("href", plain)

    @NODE
    def test_every_sentence_has_an_arabic_form(self):
        html = page("otherMenLine(d, 'disputed', href) + otherMenLine([d[0]], '', href)", [{"name": "زيد", "row": 7, "companion": 1}, {"name": "عمر", "row": None, "companion": 0}])
        texts = [t.strip() for t in re.split(r"<[^>]+>", html) if re.search("[A-Za-z]{2}", t)]
        self.assertEqual(len(set(texts)), 6)
        for build in JS:
            for en, ar in zip(texts, translate(build, texts)):
                with self.subTest(build=build, en=en[:50]):
                    self.assertRegex(ar or "", ARABIC)
                    self.assertNotRegex(ar or "", "[A-Za-z]")


if __name__ == "__main__":
    unittest.main()
