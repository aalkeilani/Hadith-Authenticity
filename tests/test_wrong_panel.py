"""A10, A11, A12, B13, A13, B15, B18, B22, B23, B28, B31, B38, A28: the marks on links that go to the wrong man (explorer/wrong_panel.py and both builds)."""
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
sys.path[:0] = [str(ROOT / "explorer"), str(ROOT / "tools" / "audits")]
import build_index  # noqa: E402
import wrong_panel as P  # noqa: E402

JS = {b: (ROOT / "explorer" / b / "app.js").read_text(encoding="utf-8") for b in ("static", "web")}
REPORT = json.loads((ROOT / "docs/proposals/namesake_bindings.json").read_text(encoding="utf-8"))["total"]
KIN = json.loads((ROOT / "docs/proposals/kin_words.json").read_text(encoding="utf-8"))["books"]
NOBODY = json.loads((ROOT / "docs/proposals/no_name.json").read_text(encoding="utf-8"))["total"]
GRAND = {(r["book"], r["pos"], *w[:2]): w for r in map(json.loads, (ROOT / "docs/proposals/grandfather_links_units.jsonl").read_text(encoding="utf-8").splitlines())
         for w in r["wrong"]}
PHRASES = json.loads((ROOT / "docs/proposals/phrase_links.json").read_text(encoding="utf-8"))
PHRASE = {(r["book"], r["pos"], *w[:2]): w for r in map(json.loads, (ROOT / "docs/proposals/phrase_links_units.jsonl").read_text(encoding="utf-8").splitlines())
          for w in r["wrong"]}
BY_NAMES = json.loads((ROOT / "docs/proposals/by_name_links.json").read_text(encoding="utf-8"))
BY_NAME = {(r["book"], r["pos"], *w[:2]): w for r in map(json.loads, (ROOT / "docs/proposals/by_name_links_units.jsonl").read_text(encoding="utf-8").splitlines())
           for w in r["wrong"]}

UNNAMED = json.loads((ROOT / "docs/proposals/unnamed_rows.json").read_text(encoding="utf-8"))
UNNAMED_ROW = {(r["book"], r["pos"], *w[:2]): w for r in map(json.loads, (ROOT / "docs/proposals/unnamed_rows_units.jsonl").read_text(encoding="utf-8").splitlines())
               for w in r["wrong"]}
GIVEN = json.loads((ROOT / "docs/proposals/given_names.json").read_text(encoding="utf-8"))
GIVEN_NAME = {(r["book"], r["pos"], *w[:2]): w for r in map(json.loads, (ROOT / "docs/proposals/given_names_units.jsonl").read_text(encoding="utf-8").splitlines())
              for w in r["wrong"]}
FAMOUS = json.loads((ROOT / "docs/proposals/famous_links.json").read_text(encoding="utf-8"))
FAMOUS_LINK = {(r["book"], r["pos"], *w[:2]): w for r in map(json.loads, (ROOT / "docs/proposals/famous_links_units.jsonl").read_text(encoding="utf-8").splitlines())
               for w in r["wrong"]}

TWO_MEN = json.loads((ROOT / "docs/proposals/two_man_links.json").read_text(encoding="utf-8"))
TWO_MAN_LINK = {(r["book"], r["pos"], *w[:2]): w for r in map(json.loads, (ROOT / "docs/proposals/two_man_links_units.jsonl").read_text(encoding="utf-8").splitlines())
                for w in r["wrong"]}
SKIPPED = json.loads((ROOT / "docs/proposals/skipped_father.json").read_text(encoding="utf-8"))
SKIPPED_FATHER = {(r["book"], r["pos"], *w[:2]): w for r in map(json.loads, (ROOT / "docs/proposals/skipped_father_units.jsonl").read_text(encoding="utf-8").splitlines())
                  for w in r["wrong"]}
ON_MAIN = json.loads((ROOT / "docs/proposals/namesakes_main.json").read_text(encoding="utf-8"))


def index(units, narrators):
    con = sqlite3.connect(":memory:")
    con.executescript(build_index.SCHEMA)
    con.executemany("INSERT INTO units (book, pos, chains, fused) VALUES (?,?,?,?)", units)
    con.executemany("INSERT INTO narrators (uid, header) VALUES (?,?)", narrators)
    return con


def shared(build):
    js = JS[build]
    return js[js.index("// A10: links that go to the wrong man"):js.index("// end A10\n")]


def run_node(code, data):
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "t.js").write_text(code, encoding="utf-8")
        (Path(d) / "d.json").write_text(json.dumps(data), encoding="utf-8")
        return json.loads(subprocess.run(["node", str(Path(d) / "t.js"), str(Path(d) / "d.json")],
                                         capture_output=True, text=True, encoding="utf-8", check=True).stdout)


class TestRealFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        units = []
        for name in ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json"):
            for book, us in json.loads((build_index.CANON / name).read_text(encoding="utf-8"))["units"].items():
                units += [(book, i, json.dumps(u.get("bound_chains") or []), u.get("fused")) for i, u in enumerate(us)]
        with (build_index.CANON / "tahdhib_merged_v49ks.jsonl").open(encoding="utf-8") as fh:
            headers = [json.loads(line)["header"] for line in fh if line.strip()]
        cls.con = index(units, enumerate(headers))
        cls.stats = P.add(cls.con)
        cls.rows = cls.con.execute("SELECT book, pos, chain, link, written, likely, kind, newer FROM wrong_links "
                                   "ORDER BY book, pos, chain, link").fetchall()
        cls.newer = [r[7] for r in cls.rows]
        cls.rows = [r[:7] for r in cls.rows]
        cls.chains = {(b, p): json.loads(c) for b, p, c, _ in units}
        cls.fused = {(b, p): f for b, p, _, f in units}

    @classmethod
    def tearDownClass(cls):
        cls.con.close()

    def test_every_link_fits_the_stored_chains(self):
        lines = [json.loads(line) for f in P.FILES for line in f.read_text(encoding="utf-8").splitlines()]
        units = {(r["book"], r["pos"]) for r in lines}
        self.assertEqual({k: self.stats[k] for k in ("wrong_links", "wrong_links_units", "wrong_links_left_out")},
                         {"wrong_links": sum(len(r["wrong"]) for r in lines), "wrong_links_units": len(units), "wrong_links_left_out": 0})
        self.assertEqual(self.stats["wrong_links_likely"] + self.stats["wrong_links_likely_hidden"],
                         sum(w[3] is not None for r in lines for w in r["wrong"]))
        self.assertEqual((self.stats["wrong_links"], self.stats["wrong_links_units"]), (65207 + 10550 + 564 + 744 + 22 + 459 + 866 + 1149 + 9934 + 2996 + 5178 + 2612, REPORT["units: any"] + 147 + 283 + 5 + 179 + 367 + 316 + 2970 + 417 + 997 + 689 + 166 + 56))
        self.assertEqual(self.stats["wrong_links_kin"], sum(b["bound"] for b in KIN.values()) + 2)            # D6 and B22
        self.assertEqual(self.stats["wrong_links_nobody"], NOBODY["bound"] + 124 + 112 + 3 + 11)   # B13, B15, B18 and B22
        self.assertEqual(self.stats["wrong_links_namesake"] + self.stats["wrong_links_probable"], REPORT["wrong"] + 7 + 3 + 863 + 31 + 9807 + FAMOUS["verdicts"]["namesake"] + TWO_MEN["verdicts"]["namesake"] + SKIPPED["verdicts"]["namesake"])  # 7 men before a grandfather (B14), 3 of B15, B18, B22, B23, B27, B32, B39 and B44, B28, B31, B38
        self.assertEqual(self.stats["wrong_links_self"], 602)
        self.assertEqual(self.stats["wrong_links_grandfather"], 15)
        self.assertEqual(self.stats["wrong_links_probable"], 778 + 670)
        self.assertEqual(len({r[:4] for r in self.rows}), len(self.rows))        # no link is marked twice

    def test_a_by_name_keeps_its_owner(self):
        # Bukhari position 5: «الزهري» does not open Ibn Shihab's entry, and he is shown all the same
        self.assertIn(("bukhari", 5, 0, 2, "الزهري", 9437, "namesake"), self.rows)

    def test_a_word_of_kinship_has_no_likely_man(self):
        import kin_words
        rows = [r for r in self.rows if r[6] == "kin" and r[:4] not in UNNAMED_ROW]
        self.assertEqual([r for r in rows if r[5] is not None or not kin_words.kin_word(r[4])], [])
        self.assertIn(("bukhari", 176, 0, 4, "عمه", None, "kin"), rows)
        self.assertEqual(self.chains["bukhari", 176][0][4], 8538)               # the aunt of al-Qasim b. Ghannam

    def test_words_that_name_nobody_have_no_likely_man(self):
        import no_name
        rows = [r for r in self.rows if r[6] == "nobody" and r[:4] not in PHRASE and r[:4] not in BY_NAME and r[:4] not in UNNAMED_ROW]
        self.assertEqual([r for r in rows if r[5] is not None or not no_name.no_name(r[4])], [])
        self.assertIn(("ahmad", 1859, 0, 5, "رجال من الانصار من اصحاب", None, "nobody"), rows)
        self.assertEqual(self.chains["ahmad", 1859][0][5], 9580)                # Abu Hanifa

    def test_the_phrases_keep_their_likely_rows(self):
        rows = {r[:4]: r for r in self.rows if r[:4] in PHRASE}
        self.assertEqual(len(rows), 459)
        for key, (_, _, written, likely, checks) in PHRASE.items():              # chosen by hand: none is held back
            self.assertEqual(rows[key][4:], (written, likely, *checks))
        self.assertIn(("abudawud", 1563, 0, 3, "رجل يقال له: ديسم - وقال ابن عبيد: من بني سدوس -", 1694, "name"), rows.values())

    def test_the_by_names_keep_their_likely_rows(self):
        rows = {r[:4]: r for r in self.rows if r[:4] in BY_NAME}
        self.assertEqual(len(rows), 866)
        for key, (_, _, written, likely, checks) in BY_NAME.items():             # chosen by hand: none is held back
            self.assertEqual(rows[key][4:], (written, likely, *checks))

    def test_the_unnamed_rows_keep_their_likely_rows(self):
        rows = {r[:4]: r for r in self.rows if r[:4] in UNNAMED_ROW}
        self.assertEqual(len(rows), 1149)
        for key, (_, _, written, likely, checks) in UNNAMED_ROW.items():         # chosen by hand: none is held back
            self.assertEqual(rows[key][4:], (written, likely, *checks))

    def test_the_given_names_keep_their_likely_rows(self):
        rows = {r[:4]: r for r in self.rows if r[:4] in GIVEN_NAME}
        self.assertEqual(len(rows), 9934)
        for key, (_, _, written, likely, checks) in GIVEN_NAME.items():          # chosen by hand: none is held back
            self.assertEqual(rows[key][4:], (written, likely, *checks))

    def test_the_famous_companions_keep_their_likely_rows(self):
        rows = {r[:4]: r for r in self.rows if r[:4] in FAMOUS_LINK}
        self.assertEqual(len(rows), 2996)
        for key, (_, _, written, likely, checks) in FAMOUS_LINK.items():         # from the table of Companions: none is held back
            self.assertEqual(rows[key][4:], (written, likely, *checks))

    def test_the_men_of_rows_with_two_keep_their_likely_rows(self):
        rows = {r[:4]: r for r in self.rows if r[:4] in TWO_MAN_LINK}
        self.assertEqual(len(rows), 5178)
        for key, (_, _, written, likely, checks) in TWO_MAN_LINK.items():        # chosen by hand: none is held back
            self.assertEqual(rows[key][4:], (written, likely, *checks))

    def test_the_names_that_skip_a_father_keep_their_likely_rows(self):
        rows = {r[:4]: r for r in self.rows if r[:4] in SKIPPED_FATHER}
        self.assertEqual(len(rows), 2612)
        for key, (_, _, written, likely, checks) in SKIPPED_FATHER.items():      # chosen by hand: none is held back
            self.assertEqual(rows[key][4:], (written, likely, *checks))

    def test_the_grandfathers_keep_their_likely_rows(self):
        rows = {r[:4]: r for r in self.rows if r[:4] in GRAND}
        self.assertEqual(len(rows), 22)
        for key, (_, _, written, likely, checks) in GRAND.items():               # chosen by hand: none is held back
            self.assertEqual(rows[key][4:], (written, likely, "grandfather" if checks == ["grandfather"] else "namesake"))
        self.assertEqual({r[:4] for r in self.rows if r[6] == "grandfather"}, {k for k, w in GRAND.items() if w[4] == ["grandfather"]})
        self.assertEqual(self.chains["ahmad", 15375][0][4], 2365)               # Sallam, the father of Zayd b. Sallam
        # 'Amr b. Shu'ayb's grandfather (row 5001) is a question for Pax, not a mark
        self.assertEqual([r for r in self.rows if r[6] == "grandfather" and self.chains[r[0], r[1]][r[2]][r[3]] == 5001], [])

    def test_what_the_newer_data_makes_of_the_marks(self):                       # A28
        day, found = P.newer_marks()
        self.assertEqual(day, ON_MAIN["commit date"])
        marks = ON_MAIN["marks of the Explorer"]
        self.assertEqual(len(found), marks["marks"])
        self.assertEqual({k: self.stats[f"wrong_links_newer_{k}"] for k in P.NEWER[1:]},
                         {"likely": marks["likely row"], "right": marks["another row, right"], "same": marks["same wrong row"] - 15, "wrong": marks["another wrong row"]})   # 15: not called wrong on main (B44: 7 more, judged by one link only)
        said = {r[:4]: n for r, n in zip(self.rows, self.newer) if n}
        self.assertLessEqual(set(said), set(GIVEN_NAME) | set(BY_NAME))          # B33 followed only these two files
        self.assertEqual([k for k, n in said.items() if n == "likely" and {**GIVEN_NAME, **BY_NAME}[k][3] is None], [])

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_browser_gives_every_link_back(self):
        js = JS["web"]
        code = js[js.index("function unpackWrong("):js.index("async function wrongLinks(")] + """
const { file, chains, want } = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
const got = [];
for (const b of Object.keys(file.b)) for (const [p, ws] of unpackWrong(file, b, (x) => chains[b + ":" + x]))
  for (const w of ws) got.push([b, p, w.chain, w.link, w.written, w.likely_uid, w.kind, w.uid, w.newer, w.newer_date]);
console.log(JSON.stringify([got.length, got.filter((g, i) => JSON.stringify(g) !== JSON.stringify(want[i])).length]));"""
        file = P.pack([(*r, n) for r, n in zip(self.rows, self.newer)], self.chains, "2026-12-28")
        want = [[*r, self.chains[r[0], r[1]][r[2]][r[3]], n, n and "2026-12-28"] for r, n in zip(self.rows, self.newer)]
        chains = {f"{b}:{p}": self.chains[b, p] for b, p, *_ in self.rows}
        self.assertEqual(run_node(code, {"file": file, "chains": chains, "want": want}), [len(want), 0])

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_which_links_enter_the_score(self):
        # the page's own rule gives the numbers of scores in the two reports
        units: dict = {}
        for b, p, c, i, *_, kind in self.rows:
            group = "grand" if (b, p, c, i) in GRAND else "phrase" if (b, p, c, i) in PHRASE else "by-name" if (b, p, c, i) in BY_NAME else "unnamed" if (b, p, c, i) in UNNAMED_ROW else "given" if (b, p, c, i) in GIVEN_NAME else "famous" if (b, p, c, i) in FAMOUS_LINK else "two men" if (b, p, c, i) in TWO_MAN_LINK else "skipped" if (b, p, c, i) in SKIPPED_FATHER else kind if kind in ("kin", "nobody") else ""
            units.setdefault((group, b, p), []).append({"chain": c, "link": i})
        code = shared("web") + """
const units = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
const scored = units.filter(([ws, chains, fused]) => wrongInScore(ws, chains, fused));
console.log(JSON.stringify(["", "kin", "nobody", "grand", "phrase", "by-name", "unnamed", "given", "famous", "two men", "skipped"].map((kind) => scored.filter((u) => u[3] === kind).length)));"""
        got = run_node(code, [[ws, self.chains[b, p], self.fused[b, p], kind] for (kind, b, p), ws in units.items()])
        self.assertEqual(got, [REPORT["units: any scored"], sum(b["units scored"] for b in KIN.values()), NOBODY["units scored"], 14,      # B14 counts 15: one is B10's
                               PHRASES["total"]["scored"], BY_NAMES["total"]["scored"], UNNAMED["total"]["scored"], GIVEN["total"]["scored"], FAMOUS["total"]["scored"], TWO_MEN["total"]["scored"], SKIPPED["total"]["scored"]])


class TestPanel(unittest.TestCase):
    def test_a_link_that_does_not_fit_is_refused(self):
        con = index([("b", 0, "[[1, null, 2], [3]]", 0.5)], [(n, "٣ - ع: زيد بن ثابت") for n in range(5)])
        wrong = [[0, 0, "زيد", 4], [0, 1, "زيد", None], [0, 3, "زيد", None], [2, 0, "زيد", None],
                 [1, 0, "زيد", 3], [1, 0, "زيد", 9]]
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "w.jsonl"
            f.write_text("\n".join(map(json.dumps, [{"book": "b", "pos": 0, "wrong": wrong},
                                                    {"book": "b", "pos": 7, "wrong": [[0, 0, "زيد", None]]}])), encoding="utf-8")
            self.assertEqual(P.add(con, [f, Path(d) / "missing.jsonl"]),
                             {"wrong_links": 1, "wrong_links_units": 1, "wrong_links_left_out": 6, "wrong_links_likely": 1,
                              "wrong_links_likely_hidden": 0, "wrong_links_namesake": 0, "wrong_links_probable": 0, "wrong_links_kin": 0,
                              "wrong_links_nobody": 0, "wrong_links_grandfather": 0, "wrong_links_self": 0,
                              "wrong_links_newer_likely": 0, "wrong_links_newer_right": 0, "wrong_links_newer_same": 0, "wrong_links_newer_wrong": 0})
        self.assertEqual(con.execute("SELECT * FROM wrong_links").fetchall(), [("b", 0, 0, 0, 1, "زيد", 4, "name", None, None)])
        con.close()

    def test_the_newer_data_speaks_only_of_the_link_it_was_asked_about(self):    # A28
        con = index([("b", 0, "[[1, 2]]", 0.5)], [(n, "x") for n in range(5)])
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "w.jsonl"
            f.write_text(json.dumps({"book": "b", "pos": 0, "wrong": [[0, 0, "زيد", 4, ["namesake"]], [0, 1, "عمر", 4, ["namesake"]]]}), encoding="utf-8")
            P.add(con, [f], ("2026-01-02", {("b", 0, 0, 0, "زيد"): "same", ("b", 0, 0, 1, "بكر"): "likely"}))
        self.assertEqual(con.execute("SELECT link, newer, newer_date FROM wrong_links").fetchall(), [(0, "same", "2026-01-02"), (1, None, None)])
        con.close()
        self.assertEqual([P.newer_of(*x) for x in (("likely row", "not read"), ("another row, right", "second row"), ("same wrong row", "namesake"), ("same wrong row", "right"),
                                                   ("another wrong row", "namesake"), ("another row, not judged", "open"), ("not compared", None), ("no row", None))],
                         ["likely", "right", "same", "", "wrong", "", "", ""])

    def test_the_packed_table_leaves_empty_places_out(self):
        self.assertEqual([P.entry("x", *rest) for rest in ((None, "name", None), (7, "name", None), (0, "name", None), (None, "kin", None), (7, "namesake", "same"), (None, "name", "wrong"))],
                         ["x", ["x", 7], ["x", 0], ["x", None, 3], ["x", 7, 1, 3], ["x", None, 0, 4]])

    def test_the_kind_comes_from_the_checks(self):
        self.assertEqual([P.kind_of(), P.kind_of(["by-name"]), P.kind_of(["neighbour"]), P.kind_of(["neighbour", "too young"]),
                          P.kind_of(["kin"]), P.kind_of(["nobody"]), P.kind_of(["grandfather"]), P.kind_of(["chain"]), P.kind_of(["name"]), P.kind_of(["self"])],
                         ["name", "namesake", "probable", "namesake", "kin", "nobody", "grandfather", "namesake", "name", "self"])

    def test_the_narrator_page_counts_the_probable_ones(self):
        import serve
        con = index([], [(1, "x")])
        con.row_factory = sqlite3.Row
        con.executemany("INSERT INTO wrong_links VALUES ('b', ?, 0, ?, 1, ?, NULL, ?, NULL, NULL)",
                        [(0, 0, "زيد", "probable"), (1, 0, "زيد", "probable"), (1, 1, "عمر", "name"), (2, 0, "زَيد", "namesake")])
        with unittest.mock.patch.object(serve, "db", lambda: con):
            self.assertEqual(serve.wrong_links_to(1), {"links": 4, "units": 3, "probable": 1, "names": [["زيد", 3], ["عمر", 1]]})
        con.close()

    def test_both_builds_describe_the_marks_alike(self):
        import serve
        self.assertIn(f'const WRONG_STATUS = "{serve.WRONG_STATUS}";', JS["web"])

    def test_a_likely_man_must_carry_the_name_himself(self):
        for header, written in ((" ٥٧٢٨ - ع: مالك بن أنس بن مالك", "مالك"), ("٥٠١٦ - ع: ليث بن سعد بن عبد الرحمن", "الليث بن سعد"),
                                ("ع: عبد الله بن عمر بن الخطاب", "عبد الله بن عمر قال: نهى"), ("أبو الدرداء الأنصاري", "ابي الدرداء"),
                                ("الحسين بن علي بن الوليد", "حسين بن علي"), ("ع: علي بن أبي طالب", "علي بن ابي طالب")):
            self.assertTrue(P.opens_with(header, written), written)
        for header, written in (("نفيع ، مكاتب أم سلمة زوج النبي", "أم سلمة"), ("ع: عمر بن عبد العزيز، وأمه بنت عاصم بن عمر بن الخطاب", "عمر بن الخطاب ﵁ علي المنبر"),
                                ("الحسين بن عبد الله بن عبيد الله القرشي", "الحسين بن عبد الله القطان"), ("ع: زيد", ""), ("", "زيد")):
            self.assertFalse(P.opens_with(header, written), written)

    def test_nothing_is_said_without_the_audit(self):
        import serve
        con = index([("b", 0, "[[1, 2]]", 0.5)], [(1, "x"), (2, "y")])
        con.row_factory = sqlite3.Row
        with unittest.mock.patch.object(serve, "db", lambda: con):
            self.assertIsNone(serve.wrong_links_for("b", 0))           # an empty table: not checked
            con.execute("INSERT INTO wrong_links VALUES ('b', 3, 0, 0, 1, 'z', NULL, 'name', NULL, NULL)")
            self.assertEqual(serve.wrong_links_for("b", 0), [])        # checked, nothing marked
        con.close()

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_one_name_on_a_marked_card(self):
        # Bukhari 54: the row of Yahya b. Sa'id is linked twice, first for Malik and then rightly
        js = JS["static"]
        code = shared("static").replace("function wrongCard", "function _unused") + js[js.index("const KIN_LABEL"):js.index("// A1: per-hop")] + """
const esc = String, pct = String, shortAt = () => undefined, middleAt = () => undefined, runsOn = () => false, hopTable = () => "", chainHtml = (ch, b, raw) => "<" + raw.join("|") + ">";
const y = { uid: 7 }, u = { fused: 1, chains_resolved: [[y, y]], wrong_links: [{ chain: 0, link: 0, written: "Malik", kind: "name" }],
  candidate: { chains: [[5, 7]], names: [["Malik", "Yahya"]], chains_resolved: [], chain_check: {} } };
console.log(JSON.stringify(compareHtml(u).includes("<Malik|Yahya>")));"""
        self.assertTrue(run_node(code, 0))

    def test_same_panel_in_both_builds(self):
        self.assertEqual(shared("static"), shared("web"))

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_what_the_page_says(self):
        code = "const esc = (s) => String(s);\n" + shared("static") + """
const ws = [{ chain: 0, link: 1, written: "X", likely_uid: 7, likely_name: "N", kind: "name" }, { chain: 1, link: 0, written: "Y", likely_uid: null, kind: "probable" }];
const chains = [[1, 2, 3], [4, null, 5]], href = (u) => "#" + u;
console.log(JSON.stringify([wrongLine(ws, chains, 0.5, null), wrongLine(ws.slice(1), chains, 0.5, null), wrongLine(ws, chains, null, null),
  wrongLine([], chains, 0.5, {}), wrongLine(null, chains, 0.5, null), wrongScoreNote(ws, chains, 0.5),
  wrongCard("CARD", ws[0], href), wrongCard("CARD", ws[1], href), wrongCard("CARD", undefined, href),
  wrongCard("CARD", { ...ws[0], kind: "namesake" }, href), wrongSummary({ units: 3, probable: 1, names: [["Z", 2]] }, 9),
  wrongSummary({ units: 1, probable: 1, names: [["Z", 1]] }, 9), wrongCard("CARD", { ...ws[1], kind: "kin" }, href),
  wrongCard("CARD", { ...ws[1], kind: "nobody" }, href), wrongCard("CARD", { ...ws[0], kind: "grandfather" }, href), wrongCard("CARD", { ...ws[0], kind: "self" }, href),
  ...["likely", "right", "same", "wrong", null].map((newer) => wrongCard("CARD", { ...ws[0], newer, newer_date: "2026-12-28" }, href))]));"""
        line, unused, unscored, clean, old, note, card, no_likely, right, namesake, summary, doubtful, kin, nobody, grand, own, *newer = run_node(code, 0)
        self.assertIn("1 of 5 links in the stored chains go to the wrong person", line)
        self.assertIn("1 of 5 links in the stored chains probably go", line)
        self.assertIn("still uses marked links", line)
        self.assertNotIn(">wrong person<", unused)                 # only a probable mark there
        self.assertIn("does not use the marked links", unused)     # its chain has a gap, so it is not scored
        self.assertIn("no stored score", unscored)
        self.assertIn("A link can still be wrong", clean)
        self.assertIn("candidate chain was not checked", clean)
        self.assertEqual(old, "")                                  # an index without the table says nothing
        self.assertIn("<b>1</b>", note)
        self.assertIn('href="#7"', card)
        self.assertIn("Likely:", card)
        self.assertNotIn("Likely:", no_likely)
        self.assertEqual(right, "CARD")
        self.assertIn("this row is someone else", card)
        self.assertIn("another person is meant", namesake)
        self.assertNotIn("probably", namesake)
        self.assertIn("that is a relative, not a name", kin)
        self.assertNotIn("Likely:", kin)
        self.assertNotIn("probably", kin)
        self.assertIn("that names nobody", nobody)
        self.assertNotIn("Likely:", nobody)
        self.assertNotIn("probably", nobody)
        self.assertIn("not the grandfather or grandmother meant there", grand)
        self.assertIn("Likely:", grand)
        self.assertNotIn("probably", grand)
        self.assertIn("about people whom that person does not name", own)
        self.assertNotIn("another person is meant", own)
        for said, text in zip(newer, ("goes to the likely person", "goes to another row that fits", "still goes to this row", "goes to another wrong person")):      # A28
            self.assertIn(text, said)
            self.assertIn('(<bdi dir="ltr">2026-12-28</bdi>)', said)
        self.assertNotIn("newer data", newer[4])
        self.assertNotIn("newer data", card)                       # a mark that was not followed says nothing
        self.assertIn("probably wrong person", no_likely)
        self.assertIn("another person is probably meant", no_likely)
        self.assertIn("In 3 of the 9 hadiths", summary)
        self.assertIn("In 1 of them this is only probable", summary)
        self.assertNotIn(">wrong person<", doubtful)
        self.assertIn("probably not meant for this person", doubtful)
        self.assertNotIn("only probable", doubtful)

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_every_sentence_has_an_arabic_form(self):
        js = JS["static"]
        code = js[js.index("const AR_UI = {"):js.index("let UI_LANG")] + js[js.index("function trText("):js.index("function translateDom(")] + """
const texts = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
console.log(JSON.stringify(texts.filter((t) => trText(t) == null)));"""
        body = shared("static")
        texts = re.findall(r"<span(?: class=\"[^\"]*\")?>([^<$]*[A-Za-z][^<$]*)</span>", re.sub(r' title="[^"]*"', "", body))
        texts += re.findall(r'[^=]"([A-Z][^"]*\.)"', body)
        texts += re.findall(r'"(; [^"]*\.)"', body)
        texts += ["2 of 5 links in the stored chains go to the wrong person.", "In 1,230 of them this is only probable.",
                  "1 of 5 links in the stored chains probably go to the wrong person.",
                  "In 4,230 of the 5,012 hadiths linked to this row, at least one link to it is not meant for this person.",
                  "In 26 of the 1,072 hadiths linked to this row, at least one link to it is probably not meant for this person."]
        self.assertGreater(len(texts), 12)
        self.assertEqual(run_node(code, texts), [])


if __name__ == "__main__":
    unittest.main()
