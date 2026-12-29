"""A23: the critics' words that the source does not say of the narrator (explorer/misread_panel.py and both builds)."""
import json
import re
import sqlite3
import tempfile
import unittest
import unittest.mock
from collections import Counter
from pathlib import Path

from test_arabic_help import translate
from test_short_panel import JS, NODE, ROOT, build_index, run_node

import misread_panel as M

REPORT = json.loads((ROOT / "docs/proposals/negated_readings.json").read_text(encoding="utf-8"))
ARABIC = "[\u0621-\u064a]"


def shared(build):
    js = JS[build]
    return js[js.index("// A23: critics' words"):js.index("// end A23\n")]


def index(rows):
    con = sqlite3.connect(":memory:")
    con.executescript(build_index.SCHEMA)
    con.executemany("INSERT INTO narrators (uid, groups) VALUES (?,?)", rows)
    return con


def page(expr, data=0):
    return run_node("const esc = (s) => String(s).replace(/</g, '&lt;');\n" + shared("static") + f"""
const d = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
console.log(JSON.stringify({expr}));""", data)


def mark(verdict=0, word="ثقة", kind="denied", source="ليس بثقة", meant=None, effect=2):
    return dict(verdict=verdict, word=word, kind=kind, source=source, meant=meant, effect=effect)


class TestRealFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = [r.get("groups") or [] for r in build_index.read_jsonl(build_index.CANON / "tahdhib_merged_v49ks.jsonl")]
        con = index((u, json.dumps(g)) for u, g in enumerate(cls.table))
        cls.stats = M.add(con)
        cls.rows = con.execute("SELECT uid, verdict, word, kind, source, meant, effect FROM misread ORDER BY uid, verdict, rowid").fetchall()
        con.close()
        cls.hand = M.by_hand()

    def test_every_verdict_of_the_audit_is_on_the_same_row(self):
        self.assertEqual(self.stats["misread_left_out"], 0)
        right = [k for k, h in self.hand.items() if h["kind"] == "right"]
        self.assertEqual(self.stats["misread_verdicts"], REPORT["groups_with_a_false_reading"] - len(right))
        self.assertFalse({r[:2] for r in self.rows} & set(right))

    def test_each_marked_word_is_a_stored_word_of_that_verdict(self):
        for uid, verdict, word, *_ in self.rows:
            self.assertIn(word, self.table[uid][verdict]["phrases"])

    def test_the_hand_table_is_used_whole(self):
        audit = {(r["uid"], r["group"]) for r in build_index.read_jsonl(M.FILE)}
        self.assertLessEqual(set(self.hand), audit)
        self.assertLessEqual({h["kind"] for h in self.hand.values()}, {*M.KINDS, "right"})
        for uid, _, _, kind, source, meant, effect in self.rows:
            self.assertIn(kind, M.KINDS)
            self.assertTrue(source)
            self.assertEqual(bool(meant), kind in ("man", "named"))
            self.assertIn(effect, (0, 1, 2))
        kinds = Counter(h["kind"] for h in self.hand.values())
        self.assertEqual((kinds["man"], kinds["named"], kinds["right"]), (91, 3, 1))

    def test_the_known_cases(self):
        at = {(r[0], r[1]): r[2:] for r in self.rows}
        self.assertEqual(at[(3258, 2)], ("ثقة", "denied", "ليس بثقة", None, 2))
        self.assertEqual(at[(1965, 4)][1:4], ("man", "ليس بثقة", "سالم بن أبي حفصة"))   # not Salim b. Abi al-Jaʿd
        self.assertEqual(at[(4298, 2)][:2], ("لا يكتب حديثه", "asked"))                  # «is it not written?» «yes, it is»
        self.assertNotIn((1213, 0), at)                                                  # «trustworthy, as far as I knew»

    @NODE
    def test_the_browser_build_gets_every_mark(self):
        js = JS["web"]
        code = js[js.index("async function misreadOf("):js.index("// end A23 data")]
        got = run_node("const D = {}, file = JSON.parse(require('fs').readFileSync(process.argv[2], 'utf8'));\nconst getJSON = async () => file;\n" + code + """
(async () => { const out = []; for (const u of Object.keys(file)) for (const m of await misreadOf(+u)) out.push([+u, m.verdict, m.word, m.kind, m.source, m.meant, m.effect]);
out.push(await misreadOf(-1)); console.log(JSON.stringify(out)); })();""", M.pack(self.rows))
        self.assertEqual(got.pop(), [])
        self.assertEqual(got, [list(r) for r in self.rows])


class TestPanel(unittest.TestCase):
    GROUP = {"critic": "c", "phrases": ["ثقة", "صالح"], "scope_kind": "GLOBAL", "obs_2d": [2, 4]}
    ROW = {"uid": 0, "group": 0, "critic": "c", "scope": "GLOBAL", "phrases": ["ثقة", "صالح"], "stored": [2, 4], "stored_weight": 1.0,
           "right": [0, None], "right_weight": 1.0, "in_fit": True, "false": [{"phrase": "ثقة", "how": "denied", "clause": " ليس  بثقة ."}] * 2}

    def test_a_verdict_that_does_not_fit_is_refused(self):
        rows = [self.ROW, self.ROW | {"group": 1}, self.ROW | {"critic": "x"}, self.ROW | {"stored": [2, 3]}, self.ROW | {"uid": 9}]
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "r.jsonl"
            f.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
            con = index([(0, json.dumps([self.GROUP]))])
            self.assertEqual(M.add(con, f, Path(d) / "none"), {"misread_words": 1, "misread_verdicts": 1, "misread_narrators": 1, "misread_left_out": 4})
            self.assertEqual(con.execute("SELECT * FROM misread").fetchall(), [(0, 0, "ثقة", "denied", "ليس بثقة", None, 2)])
            self.assertEqual(M.add(con, Path(d) / "missing"), {"misread_words": 0})
            con.close()

    def test_what_the_stored_values_owe_to_the_word(self):
        same = self.ROW | {"right": [2, 4]}
        self.assertEqual([M.effect(self.ROW, "denied"), M.effect(same, "inside"), M.effect(same, "man"), M.effect(self.ROW | {"in_fit": False}, "man")], [2, 1, 2, 0])

    def test_the_card_and_the_page_of_the_local_build(self):
        import serve
        con = index([(0, json.dumps([self.GROUP, self.GROUP]))])
        con.row_factory = sqlite3.Row
        with unittest.mock.patch.object(serve, "db", lambda: con):
            self.assertIsNone(serve.misread_of(0))                     # nothing was checked
            con.execute("INSERT INTO misread VALUES (0, 1, 'ثقة', 'man', 'ليس بثقة', 'زيد', 2)")
            self.assertEqual(serve.misread_of(5), [])
            self.assertEqual(serve.misread_of(0), [mark(1, kind="man", meant="زيد")])
            first, second = serve.card_verdicts(0, [self.GROUP, self.GROUP])
            self.assertNotIn("misread", first)
            self.assertEqual(second["misread"], [{"word": "ثقة", "kind": "man", "source": "ليس بثقة", "meant": "زيد"}])
        con.close()

    def test_both_builds_say_the_same(self):
        import serve
        self.assertEqual(shared("static"), shared("web"))
        self.assertIn(f'const MISREAD_STATUS = "{serve.MISREAD_STATUS}";', JS["web"])
        for js in JS.values():
            self.assertEqual(re.findall(r"^  (\w+): ", re.search(r"const MISREAD = \{.*?\n\};", js, re.S).group(0), re.M), ["denied", "inside", "doubted", "others", "asked", "named", "man"])
            for call in ("${misreadLine(", "${misreadRow(misreadAt(", "${misreadWords(", "misreadText(m)"):
                self.assertIn(call, js)

    def test_the_launchers_rebuild_when_the_marks_change(self):
        for name in ("run_demo.ps1", "run_demo.sh"):
            text = (ROOT / name).read_text(encoding="utf-8")
            for f in ("explorer/misread_panel.py", "docs/proposals/negated_readings_rows.jsonl", "docs/proposals/negated_readings_about.tsv"):
                self.assertIn(f, text)

    @NODE
    def test_what_the_page_says(self):
        ms = [mark(), mark(3, kind="man", meant="زيد <x>", effect=0)]
        words, plain, row, none, line, other, silent, text = page(
            "[misreadWords(['ثقة', 'صالح'], misreadAt(d, 0)), misreadWords(['ثقة'], []), misreadRow(misreadAt(d, 3)), misreadRow([]), misreadLine(d, 9), "
            "misreadLine([d[0]], 9), misreadLine([], 9) + misreadLine(null, 9), misreadText(d[1])]", ms)
        self.assertEqual((words, plain), ("<del>ثقة</del>، صالح", "ثقة"))
        self.assertIn("biography of another man:", row)
        self.assertIn("زيد &lt;x>", row)
        self.assertEqual((none, silent), ("", ""))
        self.assertIn("2 of 9 verdicts", line)
        self.assertIn("still use the wrong words", line)
        self.assertIn("joined another man's biography", line)
        self.assertNotIn("joined another man's biography", other)
        self.assertEqual(text, "This sentence stands in the biography of another man: «ليس بثقة» (زيد <x>)")
        for effect, says in ((0, "did not use these verdicts"), (1, "would be the same")):
            self.assertIn(says, page("misreadLine(d, 9)", [mark(effect=effect)]))

    @NODE
    def test_every_sentence_has_an_arabic_form(self):
        texts = page("Object.values(MISREAD)")
        for effect in (0, 1, 2):
            html = page("misreadLine(d, 9) + misreadRow(d)", [mark(kind="man", meant="زيد", effect=effect)])
            texts += [t.strip() for t in re.split(r"<[^>]+>", html) if re.search("[A-Za-z]{2}", t)]
        self.assertGreater(len(set(texts)), 13)
        for build in JS:
            for en, ar in zip(texts, translate(build, texts)):
                with self.subTest(build=build, en=en[:50]):
                    self.assertRegex(ar or "", ARABIC)
                    self.assertNotRegex(ar or "", "[A-Za-z]")


if __name__ == "__main__":
    unittest.main()
