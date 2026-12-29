"""A21: the marks at places where a stored chain leaves the text (explorer/middle_panel.py and both builds)."""
import json
import re
import sqlite3
import tempfile
import unittest
import unittest.mock
from pathlib import Path

from test_short_panel import JS, NODE, P as SHORT, ROOT, build_index, in_score, index, run_node, shared as short_block

import middle_panel as M

REPORT = json.loads((ROOT / "docs/proposals/middle_names.json").read_text(encoding="utf-8"))["total"]


def shared(build):
    js = JS[build]
    return js[js.index("// A21: faults of reading at the start"):js.index("// end A21\n")]


def page_code():
    return in_score() + short_block("static") + shared("static")


class TestRealFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.units = {}
        for name in ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json"):
            for book, us in json.loads((build_index.CANON / name).read_text(encoding="utf-8"))["units"].items():
                cls.units |= {(book, i): (u.get("bound_chains") or [], u.get("fused")) for i, u in enumerate(us)}
        con = index((b, p, json.dumps(c), f) for (b, p), (c, f) in cls.units.items())
        cls.stats = M.add(con)
        SHORT.add(con)
        cls.rows = con.execute("SELECT book, pos, chain, link, kind, names FROM middle_names ORDER BY book, pos, chain, link").fetchall()
        cls.short = con.execute("SELECT book, pos, chain, names, heading FROM short_chains").fetchall()
        con.close()

    def test_every_chain_of_the_report_is_there(self):
        self.assertEqual(self.stats["middle_names_left_out"], 0)
        self.assertEqual(self.stats["middle_names_units"], REPORT["hadiths with any fault here"])
        self.assertEqual(len({r[:3] for r in self.rows}), REPORT["chains with any fault here"])
        for kind in M.KINDS:
            self.assertEqual(len({r[:3] for r in self.rows if r[4] == kind}), REPORT[f"chains with: {kind}"], kind)

    @NODE
    def test_browser_gives_every_place_back(self):
        js = JS["web"]
        code = js[js.index("const MIDDLE_KINDS"):js.index("async function middleOf(")] + """
const file = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8")), got = [];
for (const b of Object.keys(file.b)) for (const [p, ms] of unpackMiddle(file, b)) for (const m of ms) got.push([b, p, m.chain, m.link, m.kind, m.names]);
console.log(JSON.stringify(got));"""
        self.assertEqual(run_node(code, M.pack(self.rows)), [[*r[:5], json.loads(r[5])] for r in self.rows])

    @NODE
    def test_the_page_counts_the_scores_of_the_report(self):
        units = {}
        for b, p, c, i, k, n in self.rows:
            units.setdefault((b, p), []).append({"chain": c, "link": i, "kind": k, "names": json.loads(n)})
        code = page_code() + """
const units = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
const used = (k) => units.filter((u) => middleInScore(...u).some((m) => !k || m.kind === k)).length;
console.log(JSON.stringify([used(), ...Object.keys(MIDDLE).map(used)]));"""
        got = run_node(code, [[ms, *self.units[k]] for k, ms in units.items()])
        self.assertEqual(got, [REPORT["scored hadiths that use any fault here"], *(REPORT[f"scored hadiths that use: {k}"] for k in M.KINDS)])

    def test_the_shares_on_the_help_page(self):
        self.assertEqual(round(100 * REPORT["chains with any fault here"] / REPORT["chains"]), 26)
        self.assertEqual(round(100 * REPORT["scored hadiths that use any fault here"] / REPORT["scored hadiths"]), 23)
        self.assertIn("in 26% of these chains, and 23% of the scored hadiths", JS["web"])


class TestPanel(unittest.TestCase):
    def test_a_line_that_does_not_fit_is_refused(self):
        con = index([("b", 0, "[[1, 2], [3]]", 0.5)])
        places = [[0, -1, "start", ["x"]], [0, 0, "run-on", []], [0, 1, "gap", ["x"]], [0, 0, "start", ["x"]], [1, 0, "gap", ["x"]], [2, -1, "start", ["x"]], [0, 0, "same", ["x"]]]
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "m.jsonl"
            f.write_text(json.dumps({"book": "b", "pos": 0, "middle": places}), encoding="utf-8")
            self.assertEqual(M.add(con, f), {"middle_names": 2, "middle_names_units": 1, "middle_names_left_out": 5})
            self.assertEqual(M.add(con, Path(d) / "missing"), {"middle_names": 0})
        con.close()

    def test_a_place_beyond_the_code_is_refused(self):
        for chain, link in ((32, 0), (0, 31)):
            with self.assertRaises(ValueError):
                M.pack([("b", 0, chain, link, "gap", '["x"]')])

    def test_nothing_is_said_without_the_audit(self):
        import serve
        con = index([("b", 0, "[[1, 2]]", 0.5)])
        con.row_factory = sqlite3.Row
        with unittest.mock.patch.object(serve, "db", lambda: con):
            self.assertIsNone(serve.chain_faults_for("b", 0))
            con.execute("INSERT INTO middle_names VALUES ('b', 3, 1, 0, 'gap', '[\"x\"]')")
            self.assertEqual(serve.chain_faults_for("b", 0), [])
            self.assertEqual(serve.chain_faults_for("b", 3), [{"chain": 1, "link": 0, "kind": "gap", "names": ["x"]}])
        con.close()

    def test_both_builds_say_the_same(self):
        import serve
        self.assertEqual(shared("static"), shared("web"))
        self.assertIn(f'const MIDDLE_STATUS = "{serve.MIDDLE_STATUS}";', JS["web"])
        for js in JS.values():
            self.assertNotIn("Names left out in the middle of a chain are not", js)

    def test_the_launchers_rebuild_when_the_marks_change(self):
        for name in ("run_demo.ps1", "run_demo.sh"):
            text = (ROOT / name).read_text(encoding="utf-8")
            self.assertIn("explorer/middle_panel.py", text)
            self.assertIn("docs/proposals/middle_names_units.jsonl", text)

    @NODE
    def test_where_the_notes_stand(self):
        code = page_code() + """
const at = (kind, link, names) => (l) => (l === link ? { chain: 0, link, kind, names } : undefined);
const plain = (h) => h.replace(/<div class="shortend[^]*?<\\/div>/g, "N").replace(/<[^>]*>/g, "");
console.log(JSON.stringify([joinCards(["A", "B"], undefined), joinCards(["A", "B"], at("start", -1, ["X"])), joinCards(["A", "B"], at("gap", 0, ["X"])),
  joinCards(["A", "B"], at("joined", 0, [])), joinCards(["A", "B"], at("run-on", 0, [])), joinCards([], undefined)].map(plain)));"""
        self.assertEqual(run_node(code, 0), ["A←B", "N←A←B", "A←N←B", "ANB", "ANB", ""])

    @NODE
    def test_what_the_page_says(self):
        code = page_code() + """
const ms = [{ chain: 0, link: -1, kind: "start", names: ["X"] }, { chain: 0, link: 0, kind: "run-on", names: [] }, { chain: 1, link: 0, kind: "gap", names: ["Y", "Z"] }];
const chains = [[1, 2], [3, 4], [5, 6]], ss = [{ chain: 0, names: ["P"], from_heading: false }, { chain: 1, names: ["Q"], from_heading: false }];
console.log(JSON.stringify([middleLine(ms, chains, "ahmad"), middleLine([], chains, "ahmad"), middleLine(null, chains, "ahmad") + middleLine([], chains, "darimi") + middleLine([], [], "ahmad"),
  middleNote(ms[0]), middleNote(ms[1]), middleNote(ms[2]), middleScoreNote(ms, chains, 0.5), middleScoreNote(ms, chains, null),
  shortNames(ss, chains, 0.5, ms), shortLine(ss, chains, "ahmad", ms), shortEnd(ss[0], true), chainStart(ms, 0), chainStart(ms, 1), chainEnd(undefined, true), middleText(ms[2])]));"""
        line, none, silent, start, over, gap, note, unscored, names, short, end, first, usual, last, text = run_node(code, 0)
        self.assertIn("2 of 3 stored chains do not follow", line)
        self.assertIn("can have such a fault as well", none)
        self.assertEqual((silent, unscored), ("", ""))
        self.assertIn("The route begins with:", start)
        self.assertIn("«X»", start)
        self.assertIn("what follows is no part of it", over)
        self.assertNotIn("Left out here", over)                    # no name was left out there
        self.assertIn("«Y»</b>، <b", gap)
        self.assertIn("<b>3</b>", note)
        for html in (start, over, gap):
            self.assertNotIn('class="node', html)                  # no card of the engine
        # the isnad of chain 0 was over before its end, so it does not end too early
        self.assertEqual(names, ["Q"])
        self.assertIn("1 of 3 stored chains stop before", short)
        self.assertIn("After the end of the isnad", end)
        self.assertNotIn("too early", end)
        self.assertEqual((first, usual, last), ("first name the engine read", "collector's shaykh", "last name the engine read"))
        self.assertEqual(text, "**Name left out:** The text has here: «Y»، «Z». The engine passed over that.")

    @NODE
    def test_every_sentence_has_an_arabic_form(self):
        js, body = JS["static"], shared("static")
        table = re.search(r"const MIDDLE = \{.*?\n\};", body, re.S).group(0)
        texts = [t for t in re.findall(r'"([^"]*)"', table) if t not in ("", "run-on")]
        texts += re.findall(r"<span(?: class=\"[^\"]*\")?>([^<$]*[A-Za-z][^<$]*)</span>", body)
        texts += ["1 of 2 stored chains do not follow the text at the start or inside.", "After the end of the isnad the text goes on with:"]
        self.assertGreater(len(texts), 18)
        ends = [f"Chain 1: {a} (right) to {b} (left)" for a in ("collector's shaykh", "first name the engine read") for b in ("Companion", "last name the engine read")]
        code = js[js.index("const AR_UI = {"):js.index("let UI_LANG")] + js[js.index("function trText("):js.index("function translateDom(")] + """
console.log(JSON.stringify(JSON.parse(require("fs").readFileSync(process.argv[2], "utf8")).map(trText)));"""
        got = run_node(code, texts + ends)
        for en, ar in zip(texts + ends, got):
            with self.subTest(en=en):
                self.assertRegex(ar or "", "[\u0621-\u064a]")
        self.assertEqual(len(set(got[-4:])), 4)


if __name__ == "__main__":
    unittest.main()
