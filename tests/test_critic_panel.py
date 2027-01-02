"""A30: who is meant by a critic's name, and who counts twice (explorer/critic_panel.py and both builds)."""
import json
import re
import sqlite3
import tempfile
import unittest
import unittest.mock
from pathlib import Path

from test_arabic_help import translate
from test_misread_panel import ARABIC, index
from test_short_panel import JS, NODE, ROOT, build_index, run_node

import critic_panel as C
import merged_panel as P
import misread_panel as M
import no_verdict_panel as V

B35 = json.loads((ROOT / "docs/proposals/critic_names.json").read_text(encoding="utf-8"))
NO_NAME = ("unnamed", "unclear", "unknown", "none")


def shared(build):
    js = JS[build]
    return js[js.index("// A30: who is meant by a critic's name (B35"):js.index("// end A30\n")]


def page(expr, data=0):
    return run_node("const esc = (s) => String(s).replace(/</g, '&lt;');\n" + shared("static") + f"""
const d = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
console.log(JSON.stringify({expr}));""", data)


def line(verdict=0, words=None, kind="spelling", men="k"):
    return dict(verdict=verdict, words=words, kind=kind, men=men)


class TestRealFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rows = list(build_index.read_jsonl(build_index.CANON / "tahdhib_merged_v49ks.jsonl"))
        cls.table = [r.get("groups") or [] for r in rows]
        con = index((u, json.dumps(g)) for u, g in enumerate(cls.table))
        con.executemany("UPDATE narrators SET header=? WHERE uid=?", [(r.get("header") or "", u) for u, r in enumerate(rows)])
        for add in (M.add, M.add_books, P.add, V.add):
            add(con)
        M.add_critics(con, skip=V.words())
        cls.marked = {tuple(k) for k in con.execute("SELECT uid, verdict, word FROM misread")}
        cls.stats = C.add(con)
        cls.names = con.execute("SELECT uid, verdict, words, kind, men FROM critic_names ORDER BY uid, verdict, rowid").fetchall()
        cls.twice = con.execute("SELECT uid, man, names FROM critic_twice ORDER BY uid, rowid").fetchall()
        con.close()
        cls.audit = C.read()

    def words(self, mark):
        return json.loads(mark[2]) if mark[2] else self.table[mark[0]][mark[1]]["phrases"]

    def test_every_line_of_the_audit_is_shown_known_or_gone(self):
        self.assertEqual(sum(self.stats["critic_names_" + k] for k in ("lines", "known", "left_out")), len(self.audit))
        gone = [r for r in self.audit if len(self.table[r["uid"]]) <= r["group"] or self.table[r["uid"]][r["group"]]["critic"] != r["critic"]]
        self.assertEqual(self.stats["critic_names_left_out"], len(gone))      # the canonical table no longer holds these verdicts there

    def test_one_mark_per_word(self):
        seen = [(m[0], m[1], w) for m in self.names for w in set(self.words(m))]      # a verdict can hold the same word twice
        self.assertEqual(len(seen), len(set(seen)))
        self.assertFalse(set(seen) & self.marked)

    def test_every_kind_is_known_and_names_somebody_or_nobody(self):
        self.assertEqual({m[3] for m in self.names}, set(C.KINDS))
        for uid, verdict, _, kind, men in self.names:
            self.assertEqual(men is None, kind in NO_NAME)
            self.assertNotEqual(men, self.table[uid][verdict]["critic"])
            self.assertEqual(kind == "father", self.table[uid][verdict]["critic"] == C.FATHER)

    def test_the_critics_who_count_twice_are_those_of_b35(self):
        self.assertEqual((self.stats["critic_twice_narrators"], self.stats["critic_twice"]), (B35["counted_twice"]["narrators"], B35["counted_twice"]["critic_and_narrator"]))
        for uid, man, names in self.twice:
            names = json.loads(names)
            self.assertGreater(len(set(names)), 1)
            self.assertLessEqual(set(names), {g["critic"] for g in self.table[uid]})

    def test_known_cases(self):
        twice = {(u, m): json.loads(n) for u, m, n in self.twice}
        self.assertEqual(twice[3463, "أبو أحمد بن عدي"], ["أبو أحمد بن عدي", "ابن عدي"])           # ʿAbd al-Razzaq
        at = {(m[0], self.table[m[0]][m[1]]["critic"]): m[3:] for m in self.names}
        self.assertEqual(at[6190, "العجلي"], ("spelling", "أحمد بن عبد الله العجلي"))                  # Wahb b. Munabbih
        self.assertEqual(at[6869, "قال"], ("passage", "محمد بن سعد"))                               # Abu Salama: a critic called «he said»

    @NODE
    def test_the_browser_build_gets_every_line(self):
        js = JS["web"]
        code = js[js.index("async function criticNamesOf("):js.index("// end A30 data")]
        names, twice = run_node("const D = {}, file = JSON.parse(require('fs').readFileSync(process.argv[2], 'utf8'));\nconst getJSON = async () => file;\n" + code + """
(async () => { const a = [], b = []; for (const u of [...new Set([...Object.keys(file.names), ...Object.keys(file.twice)])].map(Number).sort((x, y) => x - y)) { const c = await criticNamesOf(u);
for (const m of c.names) a.push([u, m.verdict, m.words, m.kind, m.men]); for (const t of c.twice) b.push([u, t.man, t.names]); }
const none = await criticNamesOf(-1); if (none.names.length || none.twice.length) throw 1; console.log(JSON.stringify([a, b])); })();""", C.pack(self.names, self.twice))
        self.assertEqual(names, [[u, v, json.loads(w) if w else None, k, m] for u, v, w, k, m in self.names])
        self.assertEqual(twice, [[u, m, json.loads(n)] for u, m, n in self.twice])


class TestPanel(unittest.TestCase):
    GROUPS = [{"critic": "ابن عدي", "phrases": ["ثقة", "شيخ"], "scope_kind": "GLOBAL"}, {"critic": "أبو أحمد بن عدي", "phrases": ["ثقة"], "scope_kind": "GLOBAL"}]
    ROW = {"uid": 0, "group": 0, "critic": "ابن عدي", "scope": "GLOBAL", "phrases": ["ثقة", "شيخ"], "kind": "spelling", "why": "name", "men": ["أبو أحمد بن عدي"], "in_fit": True,
           "also": {"أبو أحمد بن عدي": ["أبو أحمد بن عدي", "ابن عدي"]}}

    def built(self, rows, marks=()):
        con = index([(0, json.dumps(self.GROUPS))])
        con.executemany("INSERT INTO misread VALUES (0, 0, ?, 'denied', 's', NULL, 2, NULL, 0)", [(w,) for w in marks])
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "r"
            f.write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
            stats = C.add(con, f)
        return con, stats

    def test_a_small_index(self):
        bad = [self.ROW | {"critic": "x"}, self.ROW | {"group": 5}, self.ROW | {"uid": 9}, self.ROW | {"scope": "PAIR"}, self.ROW | {"phrases": ["صدوق"]}]
        con, stats = self.built([self.ROW, *bad])
        self.assertEqual((stats["critic_names_lines"], stats["critic_names_left_out"], stats["critic_twice"]), (1, 5, 1))
        self.assertEqual(con.execute("SELECT * FROM critic_names").fetchall(), [(0, 0, None, "spelling", "أبو أحمد بن عدي")])
        con.close()

    def test_a_word_with_another_mark_gets_none_but_still_counts_twice(self):
        for marks, left in ((["ثقة"], [(0, 0, '["شيخ"]', "spelling", "أبو أحمد بن عدي")]), (["ثقة", "شيخ"], [])):
            con, stats = self.built([self.ROW], marks)
            self.assertEqual(con.execute("SELECT * FROM critic_names").fetchall(), left)
            self.assertEqual((stats["critic_names_known"], stats["critic_twice"]), (int(not left), 1))
            con.close()

    def test_a_name_that_is_gone_does_not_count(self):
        con, stats = self.built([self.ROW | {"also": {"k": ["k", "ابن عدي"]}}])
        self.assertEqual(stats["critic_twice"], 0)
        con.close()

    def test_the_kinds(self):
        of = lambda **more: C.kind(self.ROW | more)  # noqa: E731
        self.assertEqual([of(), of(kind="place"), of(kind="place", critic="أبيه"), of(kind="place", why="speaker"), of(men=[], why="open"), of(men=[], why="no verdict")],
                         ["spelling", "passage", "father", "speaker", "unclear", "none"])

    def test_without_the_audit(self):
        con = index([])
        self.assertEqual(C.add(con, Path("no such file")), {})
        con.close()

    def test_the_page_and_the_card_of_the_local_build(self):
        import serve
        con, _ = self.built([self.ROW | {"group": 0}])
        con.row_factory = sqlite3.Row
        with unittest.mock.patch.object(serve, "db", lambda: con):
            self.assertEqual(serve.critic_names_of(0), [line(men="أبو أحمد بن عدي")])
            self.assertEqual((serve.critic_names_of(5), serve.counted_twice_of(5), serve.counted_twice(5)), ([], [], {}))
            self.assertEqual(serve.counted_twice(0), {"counted_twice": [{"man": "أبو أحمد بن عدي", "names": ["أبو أحمد بن عدي", "ابن عدي"]}]})
            first, second = serve.card_verdicts(0, self.GROUPS)
            self.assertEqual(first["critic_is"], [{"words": None, "kind": "spelling", "men": "أبو أحمد بن عدي"}])
            self.assertNotIn("critic_is", second)
            con.execute("DELETE FROM critic_names")
            self.assertIsNone(serve.critic_names_of(0))                # nothing was checked
            con.execute("DROP TABLE critic_twice")
            self.assertEqual(serve.counted_twice_of(0), [])            # an older index
        con.close()

    def test_both_builds_and_the_launchers_know_it(self):
        import serve
        self.assertEqual(shared("static"), shared("web"))
        self.assertIn(f'const NAMES_STATUS = "{serve.NAMES_STATUS}";', JS["web"])
        for kind in C.KINDS:
            self.assertIn(f"«{kind}»", serve.NAMES_STATUS)
        for js in JS.values():
            for call in ("${twiceLine(", "${criticIsRow(criticIsAt(", "criticIsText(x)", "n.counted_twice.map("):
                self.assertIn(call, js)
        for name in ("run_demo.ps1", "run_demo.sh"):
            text = (ROOT / name).read_text(encoding="utf-8")
            for f in ("explorer/critic_panel.py", "docs/proposals/critic_names_rows.jsonl"):
                self.assertIn(f, text)

    @NODE
    def test_what_the_page_says(self):
        xs = [line(men="زيد <x>"), line(words=["ثقة", "شيخ"], kind="unclear", men=None), line(3)]
        row, none, text, no_name, twice, silent = page(
            "[criticIsRow(criticIsAt(d, 0)), criticIsRow(criticIsAt(d, 7)) + criticIsRow(criticIsAt(null, 0)), criticIsText(d[0]), criticIsText(d[1]), "
            "twiceLine([{man: 'زيد', names: ['زيد', 'ابن <x>']}]), twiceLine([]) + twiceLine(null)]", xs)
        self.assertEqual(row.count("<div>"), 2)
        for part in ("This is another name of:", "زيد &lt;x>", "ثقة، شيخ", "not clear which critic"):
            self.assertIn(part, row)
        self.assertEqual((none, silent), ("", ""))
        self.assertEqual(text, "This is another name of: زيد <x>")
        self.assertEqual(no_name, "It is not clear which critic is meant. («ثقة، شيخ»)")
        for part in ("counted twice", "more than once", "(«زيد»، «ابن &lt;x>»)"):
            self.assertIn(part, twice)

    @NODE
    def test_every_sentence_has_an_arabic_form(self):
        self.assertEqual(page("Object.keys(CRITIC_IS)"), list(C.KINDS))
        texts = page("Object.values(CRITIC_IS)")
        self.assertEqual(len(set(texts)), len(C.KINDS))
        html = page("twiceLine([{man: 'زيد', names: ['زيد', 'عمرو']}])")
        texts += [t.strip() for t in re.split(r"<[^>]+>", html) if re.search("[A-Za-z]{2}", t)]
        self.assertEqual(len(texts), len(C.KINDS) + 4)
        for build in JS:
            for en, ar in zip(texts, translate(build, texts)):
                with self.subTest(build=build, en=en[:50]):
                    self.assertRegex(ar or "", ARABIC)
                    self.assertNotRegex(ar or "", "[A-Za-z]")


if __name__ == "__main__":
    unittest.main()
