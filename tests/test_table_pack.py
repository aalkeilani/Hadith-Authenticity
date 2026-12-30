"""A25: strings stored once in the browser build's files (explorer/table_pack.py and explorer/web/app.js)."""
import sqlite3
import unittest

from test_short_panel import JS, NODE, ROOT, build_index, run_node
import export_static as E
import table_pack as T

DB = ROOT / "explorer" / "explorer.db"
KINDS = {"unpackSections": (T.pack_sections, T.unpack_sections), "unpackVerdicts": (T.pack_verdicts, T.unpack_verdicts),
         "unpackCandidates": (T.pack_candidates, T.unpack_candidates)}
SECTIONS = [["", "a"], ["", "b", "ran_on"], ["باب", "c"], ["باب", "d"], ["", "e"], ["باب", "f"]]
VERDICTS = [[], [["أحمد", ["ثقة"], ["POS_STRONG"], "GLOBAL", None], ["أحمد", ["ثقة"], ["POS_STRONG"], "PAIR", "الزهري"]],
            [["أحمد", ["ثقة"], ["POS_STRONG"], "GLOBAL", None], [None, [], [], "TIME", None], [None, [], [], None, None], ["x", [], [], "GLOBAL", "y"]]]
CANDIDATES = {"1": [[[5, None], [7]], [["ا", "ب"], ["ا"]], 0.1958, 5, {"text_names": 2, "missing_canon": ["ب"], "unbound_cand": ["ج"]}],
              "2": [[], [], None, None, {"text_names": 0, "missing_canon": [], "unbound_cand": []}]}


def in_browser(name, file, want):
    """Does the browser's function give exactly these values? Objects are compared with their key order (the evidence card shows them)."""
    js = JS["web"]
    return run_node(js[js.index("// A25: strings"):js.index("// end A25")] + f"""
const {{ file, want }} = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
console.log(JSON.stringify(JSON.stringify({name}(file)) === JSON.stringify(want)));""", {"file": file, "want": want})


class SmallCases(unittest.TestCase):
    cases = {"unpackSections": SECTIONS, "unpackVerdicts": VERDICTS, "unpackCandidates": CANDIDATES}

    def test_python_gives_every_value_back(self):
        for name, rows in self.cases.items():
            pack, unpack = KINDS[name]
            with self.subTest(name):
                self.assertEqual(unpack(pack(rows)), rows)

    @NODE
    def test_browser_gives_every_value_back_from_new_and_old_files(self):
        for name, rows in self.cases.items():
            with self.subTest(name):
                self.assertTrue(in_browser(name, KINDS[name][0](rows), rows))
                self.assertTrue(in_browser(name, rows, rows))

    def test_a_repeated_string_is_stored_once(self):
        self.assertEqual([r[0] for r in T.pack_sections(SECTIONS)], ["", 0, "باب", 0, "", "باب"])
        packed = T.pack_verdicts(VERDICTS)
        self.assertEqual(packed["r"], [[], [0, 1], [0, 2, 3, 4]])
        self.assertEqual(packed["t"].count("أحمد"), 1)
        self.assertEqual(len(packed["v"][0]), 3)

    def test_the_export_stops_if_a_value_is_lost(self):
        with self.assertRaises(ValueError):
            T.same({}, [1], [2])

    def test_the_page_unpacks_all_three(self):
        for call in ("unpackSections(await getJSON(`texts_${book}.json`))", 'unpackVerdicts(await getJSON("verdicts.json"))',
                     'unpackCandidates(await getJSON("cand_bukhari.json"))'):
            self.assertEqual(JS["web"].count(call), 1)
        self.assertEqual(JS["web"].count("getJSON(`texts_") + JS["web"].count('getJSON("verdicts') + JS["web"].count('getJSON("cand_'), 3)


@unittest.skipUnless(DB.exists(), "needs explorer/build_index.py")
class RealData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.con = sqlite3.connect(DB)
        cls.addClassCleanup(cls.con.close)

    def check(self, name, rows):
        self.assertTrue(rows)
        packed = KINDS[name][0](rows)
        self.assertTrue(in_browser(name, packed, rows))
        return packed

    @NODE
    def test_every_text_of_every_book(self):
        books = [b for (b,) in self.con.execute("SELECT book FROM books")]
        self.assertEqual(len(books), 11)
        for book in books:
            with self.subTest(book):
                self.check("unpackSections", E.text_rows(self.con, book))

    @NODE
    def test_every_verdict(self):
        rows = E.verdict_rows(self.con)
        self.assertEqual(len(rows), 11047)
        self.check("unpackVerdicts", rows)

    @NODE
    def test_every_candidate_chain(self):
        try:
            rows = E.candidate_rows(self.con)
        except sqlite3.OperationalError:
            self.skipTest("no candidate chains in the index")
        self.check("unpackCandidates", rows)


if __name__ == "__main__":
    unittest.main()
