"""B22: ordinary names linked to an entry for unnamed people (tools/audits/unnamed_rows.py, explorer/unnamed_panel.py, both builds)."""
import json
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "explorer"), str(ROOT / "tools" / "audits")]
import build_index  # noqa: E402
import unnamed_panel as P  # noqa: E402
import unnamed_rows as T  # noqa: E402


def lines(name, field):
    return {(r["book"], r["pos"], w[0], w[1]): w[2:] for r in map(json.loads, (T.DOCS / name).read_text(encoding="utf-8").splitlines()) for w in r[field]}


REPORT = json.loads((T.DOCS / "unnamed_rows.json").read_text(encoding="utf-8"))
MARKS, NOTES, TABLE = lines("unnamed_rows_units.jsonl", "wrong"), lines("unnamed_rows_notes.jsonl", "notes"), T.read_table()
JS = {b: (ROOT / "explorer" / b / "app.js").read_text(encoding="utf-8") for b in ("static", "web")}


def shared(build):
    js = JS[build]
    return js[js.index("// B22: rows that are no person's own entry."):js.index("// end B22\n")]


def node(code, data=0):
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "t.js").write_text(code, encoding="utf-8")
        (Path(d) / "d.json").write_text(json.dumps(data), encoding="utf-8")
        return json.loads(subprocess.run(["node", str(Path(d) / "t.js"), str(Path(d) / "d.json")], capture_output=True, text=True,
                                         encoding="utf-8", check=True).stdout)


class TestRules(unittest.TestCase):
    def test_the_link_word_is_no_part_of_the_name(self):
        forms = lambda w: (w.split(" ﵁")[0],)  # noqa: E731
        self.assertEqual([T.label(w, forms) for w in ("عن ابي هريره", "ابي هريره", "عنبسه", "قال زيد")], ["ابي هريره", "ابي هريره", "عنبسه", "زيد"])
        self.assertEqual(T.label("عن  رجل", lambda w: ("",)), "عن رجل")

    def test_what_is_read(self):
        chain = [["a", 11018, False], ["b", 11018, True], ["c", 11021, False], ["d", None, False], ["e", 11018, False], ["f", 8211, False]]
        got = T.find([{"book": "b", "pos": 0, "chains": [chain]}], lambda w: (w,), {("b", 0, 0, 4)})
        self.assertEqual(set(got), {("b", 0, 0, 0), ("b", 0, 0, 5)})      # not from the heading, not an ordinary entry, not marked before

    def test_bad_lines_are_refused(self):
        good = "عطاء\t11018\t\t2\tself\t3836"
        for bad in ([good, good], [good.replace("3836", "8231")], [good.replace("self", "open")], [good.replace("self", "right")]):
            with tempfile.TemporaryDirectory() as d:
                path = Path(d) / "t.tsv"
                path.write_text("\n".join(["\t".join(T.FIELDS), *bad]) + "\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    T.read_table(path)


class TestDelivered(unittest.TestCase):
    def test_counts(self):
        self.assertEqual((REPORT["read"], REPORT["total"]), (1193, {"links": 1149, "hadiths": 1068, "scored": 930}))
        self.assertEqual(REPORT["verdicts"], {"entry": 16, "kin": 2, "name": 503, "namesake": 31, "nobody": 11, "only": 25, "open": 3, "self": 602})
        self.assertEqual({v: sum(n for n, verdict, _ in TABLE.values() if verdict == v) for v in REPORT["verdicts"]}, REPORT["verdicts"])
        self.assertEqual(Counter(w[2][0] for w in MARKS.values()), Counter({v: n for v, n in REPORT["verdicts"].items() if v in T.MARKS}))
        self.assertEqual((len(MARKS), sum(w[1] is not None for w in MARKS.values()), len(NOTES)), (1149, REPORT["likely row"], REPORT["notes"]))

    def test_no_earlier_file_has_them(self):
        self.assertEqual((set(MARKS) | set(NOTES)) & T.marked(), set())
        self.assertEqual(set(MARKS) & set(NOTES), set())
        self.assertLessEqual({k for k, r in T.entries_of_b17().items() if r["verdict"] == "right"}, set(NOTES))

    def test_no_likely_row_is_such_an_entry(self):
        self.assertEqual([w for w in [*(m[1] for m in MARKS.values()), *(n[2] for n in NOTES.values())] if w in T.SHARED], [])

    def test_known_cases(self):
        for key, likely, kind in ((("muwatta", 1537, 0, 2), 3836, "self"),        # 'Ata' b. Yasar
                                  (("bukhari", 110, 0, 4), 7302, "name"),         # Abu Hurayra
                                  (("nasai", 3, 0, 1), 9637, "namesake"),         # Yahya b. Sa'id from Qurra: al-Qattan
                                  (("nasai", 3927, 0, 2), 6241, "self"),          # Yahya b. Sa'id al-Ansari
                                  (("nasai", 3664, 1, 3), 9645, "self"),          # Yahya b. Abi Kathir
                                  (("bukhari", 1430, 0, 4), 5837, "self"),        # the father of 'Umar b. Nafi'
                                  (("muslim", 1122, 0, 1), 10544, "namesake"),    # 'Ata' b. Abi Rabah
                                  (("ibn_hibban", 553, 1, 3), None, "name")):     # not Abu Ayyub's nephew
            self.assertEqual(MARKS[key][1:], [likely, [kind]], key)
        self.assertEqual(NOTES["muwatta", 384, 0, 2], ["صفية بنت أبي عبيد", "entry", 8407])
        self.assertEqual(NOTES["muslim", 1026, 0, 1][1:], ["entry", 7302])        # Abu Hurayra behind 'Ata' b. Yasar
        self.assertEqual(NOTES["nasai", 2048, 0, 4][1:], ["only", None])          # Humayd b. 'Abd al-Rahman b. 'Awf


class TestPanel(unittest.TestCase):
    def index(self):
        con = sqlite3.connect(":memory:")
        con.executescript(build_index.SCHEMA)
        con.executemany("INSERT INTO units (book, pos, chains) VALUES (?,?,?)", [("b", 0, "[[1, null, 2]]")])
        con.executemany("INSERT INTO narrators (uid, header) VALUES (?,?)", [(n, "٣ - ع: زيد بن ثابت") for n in range(4)])
        con.row_factory = sqlite3.Row
        return con

    def test_a_note_that_does_not_fit_is_refused(self):
        import serve
        con = self.index()
        notes = [[0, 0, "زيد", "entry", 3], [0, 1, "زيد", "only", None], [0, 2, "زيد", "right", None], [0, 2, "زيد", "entry", 2], [1, 0, "زيد", "open", None], [0, 2, "زيد", "entry", 9]]
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "n.jsonl"
            f.write_text(json.dumps({"book": "b", "pos": 0, "notes": notes}), encoding="utf-8")
            self.assertEqual(P.add(con, f), {"row_notes": 1, "row_notes_left_out": 5})
            self.assertEqual(P.add(con, Path(d) / "missing"), {"row_notes": 0})
        with unittest.mock.patch.object(serve, "db", lambda: con):
            self.assertEqual(serve.row_notes_for("b", 0), [{"chain": 0, "link": 0, "uid": 1, "written": "زيد", "kind": "entry", "own_uid": 3, "own_name": "زيد بن ثابت"}])
            self.assertEqual(serve.row_notes_for("b", 1), [])
        con.close()

    def test_the_browser_build_gets_the_same_notes(self):
        rows = [(b, p, c, i, *w) for (b, p, c, i), w in sorted(NOTES.items())]
        self.assertEqual([(b, p, *n) for b, d in P.pack(rows).items() for p, ns in d.items() for n in ns], rows)


class TestPage(unittest.TestCase):
    def test_same_in_both_builds(self):
        import serve
        self.assertEqual(shared("static"), shared("web"))
        self.assertIn(f'const ROW_STATUS = "{serve.ROW_STATUS}";', JS["web"])

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_the_page_knows_the_same_rows(self):
        code = shared("static") + "console.log(JSON.stringify([...Array(11047).keys()].filter(sharedRow)));"
        self.assertEqual(set(node(code)), T.SHARED)

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_what_the_card_says(self):
        code = "const esc = String;\n" + shared("static") + """
const r = { written: "X", kind: "entry", own_uid: 7, own_name: "N" }, href = (u) => "#" + u;
console.log(JSON.stringify([rowCard("CARD", r, href), rowCard("CARD", { ...r, kind: "only", own_uid: null }, href), sharedLine(11018), sharedLine(3836)]));"""
        entry, only, line, own = node(code)
        self.assertIn("the person meant is one of them", entry)
        self.assertIn('href="#7"', entry)
        self.assertNotIn("wrong person", entry + only)
        self.assertIn("no entry of this narrator's own", only)
        self.assertNotIn("Own entry:", only)
        self.assertIn("no person's own entry", line)
        self.assertEqual(own, "")

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_a_note_is_not_counted_as_a_mark(self):
        for build in JS:                                       # the callbacks give the mark first, then the note
            self.assertEqual(len(re.findall(r"wrongAt\((?:u\.wrong_links|ws), i, j\) \|\| wrongAt\((?:u\.row_notes|rs), i, j\)", JS[build])), 2, build)
            self.assertIn("(w && ROW_WHY[w.kind] ? rowCard : wrongCard)(card, w,", JS[build])

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_every_sentence_has_an_arabic_form(self):
        js = JS["static"]
        code = js[js.index("const AR_UI = {"):js.index("let UI_LANG")] + js[js.index("function trText("):js.index("function translateDom(")] + """
const texts = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
console.log(JSON.stringify(texts.filter((t) => trText(t) == null)));"""
        body = shared("static").replace("\\'", "'")
        texts = re.findall(r"<span(?: class=\"[^\"]*\")?>([^<$]*[A-Za-z][^<$]*)</span>", body) + re.findall(r': "([A-Z][^"]*\.)"', body)
        self.assertEqual(len(texts), 8)
        self.assertEqual(node(code, texts), [])


if __name__ == "__main__":
    unittest.main()
