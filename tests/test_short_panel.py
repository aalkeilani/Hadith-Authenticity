"""A14: the mark on chains that end before the isnad does (explorer/short_panel.py and both builds)."""
import json
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "explorer"))
import build_index  # noqa: E402
import short_panel as P  # noqa: E402

JS = {b: (ROOT / "explorer" / b / "app.js").read_text(encoding="utf-8") for b in ("static", "web")}
REPORT = json.loads((ROOT / "docs/proposals/short_chains.json").read_text(encoding="utf-8"))["total"]
NODE = unittest.skipUnless(shutil.which("node"), "needs node")


def index(units):
    con = sqlite3.connect(":memory:")
    con.executescript(build_index.SCHEMA)
    con.executemany("INSERT INTO units (book, pos, chains, fused) VALUES (?,?,?,?)", units)
    return con


def shared(build):
    js = JS[build]
    return js[js.index("// A14: stored chains that end"):js.index("// end A14\n")]


def in_score():
    js = JS["static"]
    return "const esc = String;\n" + js[js.index("function inScore("):js.index("const wrongAt")]


def run_node(code, data):
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "t.js").write_text(code, encoding="utf-8")
        (Path(d) / "d.json").write_text(json.dumps(data), encoding="utf-8")
        return json.loads(subprocess.run(["node", str(Path(d) / "t.js"), str(Path(d) / "d.json")],
                                         capture_output=True, text=True, encoding="utf-8", check=True).stdout)


class TestRealFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.units = {}
        for name in ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json"):
            for book, us in json.loads((build_index.CANON / name).read_text(encoding="utf-8"))["units"].items():
                cls.units |= {(book, i): (u.get("bound_chains") or [], u.get("fused")) for i, u in enumerate(us)}
        con = index((b, p, json.dumps(c), f) for (b, p), (c, f) in cls.units.items())
        cls.stats = P.add(con)
        cls.rows = con.execute("SELECT book, pos, chain, names, heading FROM short_chains ORDER BY book, pos, chain").fetchall()
        con.close()

    def test_every_chain_of_the_report_is_there(self):
        self.assertEqual(self.stats, {"short_chains": REPORT["chains short"], "short_chains_units": REPORT["hadiths with a short chain"],
                                      "short_chains_left_out": 0,
                                      "short_chains_heading": REPORT["short chains whose last man was set by Ahmad's section heading"]})
        self.assertIn(("bukhari", 2, 0, '["عائشه ام المؤمنين"]', 0), self.rows)

    @NODE
    def test_browser_gives_every_chain_back(self):
        js = JS["web"]
        code = js[js.index("function unpackShort("):js.index("async function shortOf(")] + """
const file = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8")), got = [];
for (const b of Object.keys(file.b)) for (const [p, ss] of unpackShort(file, b)) for (const s of ss) got.push([b, p, s.chain, s.names, s.from_heading]);
console.log(JSON.stringify(got));"""
        self.assertEqual(run_node(code, P.pack(self.rows)), [[b, p, c, json.loads(n), bool(h)] for b, p, c, n, h in self.rows])

    @NODE
    def test_the_page_counts_the_scores_of_the_report(self):
        units = {}
        for b, p, c, n, h in self.rows:
            units.setdefault((b, p), []).append({"chain": c, "names": json.loads(n), "from_heading": bool(h)})
        code = in_score() + shared("web") + """
const units = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
console.log(JSON.stringify(units.filter((u) => shortInScore(...u).length).length));"""
        self.assertEqual(run_node(code, [[ss, *self.units[k]] for k, ss in units.items()]), REPORT["scored hadiths that use a short chain"])


class TestPanel(unittest.TestCase):
    def test_a_line_that_does_not_fit_is_refused(self):
        con = index([("b", 0, "[[1, 2], [3]]", 0.5)])
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "s.jsonl"
            f.write_text("\n".join(map(json.dumps, [{"book": "b", "pos": 0, "short": [[0, "rule", ["x"]], [1, "unseen", ["y", "z"], "heading"], [2, "rule", ["x"]], [0, "rule", []]]},
                                                    {"book": "b", "pos": 9, "short": [[0, "rule", ["x"]]]}])), encoding="utf-8")
            self.assertEqual(P.add(con, f), {"short_chains": 2, "short_chains_units": 1, "short_chains_left_out": 3, "short_chains_heading": 1})
            self.assertEqual(P.add(con, Path(d) / "missing"), {"short_chains": 0})
        self.assertEqual(con.execute("SELECT * FROM short_chains").fetchall(), [("b", 0, 0, '["x"]', 0), ("b", 0, 1, '["y", "z"]', 1)])
        con.close()

    def test_a_chain_number_beyond_the_code_is_refused(self):
        with self.assertRaises(ValueError):
            P.pack([("b", 0, 32, '["x"]', 0)])

    def test_nothing_is_said_without_the_audit(self):
        import serve
        con = index([("b", 0, "[[1, 2]]", 0.5)])
        con.row_factory = sqlite3.Row
        with unittest.mock.patch.object(serve, "db", lambda: con):
            self.assertIsNone(serve.short_chains_for("b", 0))
            con.execute("INSERT INTO short_chains VALUES ('b', 3, 1, '[\"x\"]', 1)")
            self.assertEqual(serve.short_chains_for("b", 0), [])
            self.assertEqual(serve.short_chains_for("b", 3), [{"chain": 1, "names": ["x"], "from_heading": True}])
        con.close()

    def test_both_builds_say_the_same(self):
        import serve
        self.assertEqual(shared("static"), shared("web"))
        self.assertIn(f'const SHORT_STATUS = "{serve.SHORT_STATUS}";', JS["web"])

    @NODE
    def test_what_the_page_says(self):
        code = in_score() + shared("static") + """
const ss = [{ chain: 0, names: ["X", "Y"], from_heading: false }, { chain: 1, names: ["Y", "Z"], from_heading: true }], chains = [[1, 2], [3, 4], [5, 6]];
console.log(JSON.stringify([shortLine(ss, chains, "ahmad"), shortLine([], chains, "ahmad"), shortLine([], chains, "darimi"), shortLine(null, chains, "ahmad"),
  shortLine([], [], "ahmad"), shortNames(ss, chains, 0.5), shortNames(ss, [[1, null], [3, 4], []], 0.5), shortScoreNote(ss, chains, null), shortScoreNote(ss, chains, 0.5),
  shortEnd(ss[0]), shortEnd(ss[1]), shortEnd(undefined), shortNames([{ chain: 0, names: ["Y"], from_heading: true }], chains, 0.5)]));"""
        line, none, other, old, empty, names, gap, unscored, note, end, heading, whole, supplied = run_node(code, 0)
        self.assertIn("2 of 3 stored chains stop before", line)
        self.assertIn("in the middle of a chain are not shown", line)
        self.assertIn("No chain here is marked", none)
        self.assertIn("can be too short as well", none)
        self.assertIn("not checked for this book", other)
        self.assertEqual((old, empty, unscored, whole), ("", "", "", ""))
        self.assertEqual(names, ["X", "Y"])                        # each once; Z may come from the heading
        self.assertEqual(gap, ["Y"])                               # a chain that is not in the score does not count
        self.assertEqual(supplied, [])
        self.assertIn("<b>2</b>", note)
        self.assertIn("«X»", end)
        self.assertNotIn("section heading", end)
        self.assertNotIn('class="node', end)                       # no card of the engine
        self.assertIn("section heading", heading)

    @NODE
    def test_every_sentence_has_an_arabic_form(self):
        js, body = JS["static"], shared("static")
        code = js[js.index("const AR_UI = {"):js.index("let UI_LANG")] + js[js.index("function trText("):js.index("function translateDom(")] + """
console.log(JSON.stringify(JSON.parse(require("fs").readFileSync(process.argv[2], "utf8")).map(trText)));"""
        texts = re.findall(r"<span(?: class=\"[^\"]*\")?>([^<$]*[A-Za-z][^<$]*)</span>", body)
        texts += [re.search(r'SHORT_HEADING = "(.*)";', body).group(1), "1 of 2 stored chains stop before the isnad in the text does."]
        self.assertGreater(len(texts), 8)
        got = run_node(code, texts + ["Chain 1 (collector's shaykh → last name the engine read)", "Chain 1 (collector's shaykh → Companion)"])
        self.assertNotIn(None, got)
        self.assertIn("آخر اسم", got[-2])
        self.assertIn("الصحابي", got[-1])


if __name__ == "__main__":
    unittest.main()
