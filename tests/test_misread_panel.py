"""A23, A24, A27: the critics' words that the source does not say of the narrator (explorer/misread_panel.py and both builds)."""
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


def mark(verdict=0, word="ثقة", kind="denied", source="ليس بثقة", meant=None, effect=2, book=None, made=0):
    return dict(verdict=verdict, word=word, kind=kind, source=source, meant=meant, effect=effect, book=book, made=made)


class TestRealFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.table = [r.get("groups") or [] for r in build_index.read_jsonl(build_index.CANON / "tahdhib_merged_v49ks.jsonl")]
        con = index((u, json.dumps(g)) for u, g in enumerate(cls.table))
        cls.stats = M.add(con)
        cls.rows = con.execute("SELECT uid, verdict, word, kind, source, meant, effect FROM misread ORDER BY uid, verdict, rowid").fetchall()
        cls.stats |= M.add_books(con) | M.add_critics(con)
        cls.all = con.execute("SELECT uid, verdict, word, kind, source, meant, effect, book, made FROM misread ORDER BY uid, verdict, rowid").fetchall()
        con.close()
        cls.hand = M.by_hand()

    def test_every_verdict_of_the_audit_is_on_the_same_row(self):
        self.assertEqual(self.stats["misread_left_out"], 0)
        right = [k for k, h in self.hand.items() if h["kind"] == "right"]
        self.assertEqual(self.stats["misread_verdicts"], REPORT["groups_with_a_false_reading"] - len(right))
        self.assertFalse({r[:2] for r in self.rows} & set(right))

    def test_each_marked_word_is_a_stored_word_of_that_verdict(self):
        for uid, verdict, word, *_ in self.all:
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

    def test_the_other_books(self):
        audit = list(build_index.read_jsonl(M.BOOKS_FILE))
        gone = [r for r in audit if not self.table[r["uid"]]]               # the canonical table has emptied these rows
        self.assertEqual((self.stats["misread_books_left_out"], len(gone)), (6, 6))
        self.assertTrue(all(r["sources"] == M.CROSS for r in gone))
        books, first = [r for r in self.all if r[7]], {r[:3] for r in self.rows}
        self.assertEqual(self.stats["misread_books_words"], len(books))
        self.assertFalse(first & {r[:3] for r in books})
        want = {(r["uid"], r["group"], f["phrase"]) for r in audit if r not in gone for f in r["false"]}
        self.assertEqual({r[:3] for r in books}, want - first)
        for uid, _, word, kind, source, _, _, _, made in books:
            self.assertIn(kind, ("denied", "inside", "piece"))
            self.assertTrue(word in M.VOWELS.sub("", source) or M.CALLED_WEAK in source, source)
            self.assertEqual(made, int(uid > 9874))                         # the rows made from several books stand last
        at = {(r[0], r[2]): r for r in books}
        self.assertIn("إلينا", at[(1375, "لين")][4])                         # Hammad b. Zayd: «dearer to us», not «soft»
        self.assertIn("وقواه", at[(1333, "واه")][4])

    def test_words_under_the_wrong_critic(self):
        critics, audit = [r for r in self.all if r[3] in ("critic", "asker", "joined")], list(build_index.read_jsonl(M.CRITIC_FILE))
        self.assertEqual(self.stats["other_critic_left_out"], 0)
        want = {(r["uid"], r["group"], r["phrase"]): r for r in audit if not r["about_another_man"] and not r["he_says_it_too"]}
        another = {r[:3] for r in self.rows if r[3] in ("man", "named")}
        self.assertEqual({r[:3] for r in critics}, set(want) - another)
        self.assertEqual((len(critics), self.stats["other_critic_words"]), (len(set(want) - another),) * 2)     # one such mark per word
        self.assertEqual(sum(self.stats["other_critic_" + k] for k in ("words", "another_man", "he_says_it_too")), len(audit))
        for uid, verdict, word, kind, source, meant, effect, book, made in critics:
            r = want[uid, verdict, word]
            self.assertEqual(kind, {"asked": "asker", "name": "joined"}.get(r["kind"], "critic"))
            self.assertEqual(meant.split("، "), r["to"])
            self.assertNotIn(r["critic"], r["to"])
            self.assertTrue(source)
            self.assertEqual((effect, book, made), (2 if r["in_fit"] else 0, None, 0))

    def test_known_words_under_the_wrong_critic(self):
        at = {(r[0], r[2]): r[3:6] for r in self.all if r[3] in ("critic", "asker", "joined")}
        self.assertEqual(at[4330, "ضعيف"][::2], ("critic", "أبو داود"))                  # ʿAwn b. ʿUmara: not al-Bukhari
        self.assertEqual(at[168, "صدوق"][::2], ("critic", "أحمد بن حنبل"))                # «from his father» is not Abu Hatim here
        self.assertEqual(at[42, "صدوق"][::2], ("asker", "أبو حاتم"))
        self.assertEqual(at[213, "صدوق"][::2], ("joined", "أبو حاتم"))

    @NODE
    def test_the_browser_build_gets_every_mark(self):
        js = JS["web"]
        code = js[js.index("async function misreadOf("):js.index("// end A23 data")]
        got = run_node("const D = {}, file = JSON.parse(require('fs').readFileSync(process.argv[2], 'utf8'));\nconst getJSON = async () => file;\n" + code + """
(async () => { const out = []; for (const u of Object.keys(file)) for (const m of await misreadOf(+u)) out.push([+u, m.verdict, m.word, m.kind, m.source, m.meant, m.effect, m.book, m.made]);
out.push(await misreadOf(-1)); console.log(JSON.stringify(out)); })();""", M.pack(self.all))
        self.assertEqual(got.pop(), [])
        self.assertEqual(got, [list(r) for r in self.all])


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
            self.assertEqual(con.execute("SELECT * FROM misread").fetchall(), [(0, 0, "ثقة", "denied", "ليس بثقة", None, 2, None, 0)])
            self.assertEqual(M.add(con, Path(d) / "missing"), {"misread_words": 0})
            con.close()

    def test_the_words_round_the_false_word(self):
        self.assertEqual(M.excerpt("ليس بثقة.", "ثقة"), "ليس بثقة")
        self.assertEqual(M.excerpt("a b c d e f g رَواهُ h i j k l", "واه"), "… b c d e f g رَواهُ h i j k …")
        self.assertEqual(M.excerpt("فقال بيده، لم ي", "ضعيف"), "فقال بيده، لم يضعفه")
        self.assertEqual(M.excerpt("عن المصلوب. ما", "ضعيف"), "عن المصلوب. ما ضعفه")

    def test_other_books_and_critics_in_a_small_index(self):
        group = {"critic": "c", "phrases": ["ثقة", "واه"], "scope_kind": "GLOBAL", "obs_2d": [2, 3]}
        row = {"uid": 0, "group": 0, "critic": "c", "phrases": ["ثقة", "واه"], "stored": [2, 3], "right": [0, None], "right_weight": 1.0, "in_fit": True,
               "sources": M.CROSS, "false": [{"book": "mizan", "phrase": "ثقة", "how": "denied", "window": "ليس بثقة"}, {"book": "lisan", "phrase": "ثقة", "how": "denied", "window": "x"},
                                             {"book": "lisan", "phrase": "واه", "how": "piece", "window": "رواه"}]}
        said = {"uid": 0, "group": 0, "critic": "c", "scope": "GLOBAL", "phrase": "واه", "to": ["k", "l"], "kind": "asked", "in_fit": True, "he_says_it_too": False,
                "about_another_man": False, "passage": "قال c:  سألت k: واه."}
        lines = [said, said | {"he_says_it_too": True}, said | {"about_another_man": True}, said | {"critic": "x"}, said | {"group": 7}, said | {"scope": "PAIR"}]
        with tempfile.TemporaryDirectory() as d:
            books, critics = Path(d) / "b", Path(d) / "c"
            books.write_text("\n".join(map(json.dumps, [row, row | {"group": 3}, row | {"stored": [2, 4]}])), encoding="utf-8")
            critics.write_text("\n".join(map(json.dumps, lines)), encoding="utf-8")
            con = index([(0, json.dumps([group]))])
            con.execute("INSERT INTO misread VALUES (0, 0, 'ثقة', 'denied', 's', NULL, 2, NULL, 0)")      # A23 has it already
            self.assertEqual(M.add_books(con, books), {"misread_books_words": 1, "misread_books_verdicts": 1, "misread_books_narrators": 1, "misread_books_left_out": 2})
            self.assertEqual(M.add_critics(con, critics), {"other_critic_words": 1, "other_critic_verdicts": 1, "other_critic_narrators": 1,
                                                           "other_critic_he_says_it_too": 1, "other_critic_another_man": 1, "other_critic_no_verdict": 0, "other_critic_left_out": 3})
            rows = con.execute("SELECT * FROM misread").fetchall()
            self.assertEqual(rows[1:], [(0, 0, "واه", "piece", "رواه", None, 2, "lisan", 1), (0, 0, "واه", "asker", "قال c: سألت k: واه", "k، l", 2, None, 0)])
            self.assertEqual(M.pack(rows)[0][1:], [[0, "واه", "piece", "رواه", None, 2, "lisan", 1], [0, "واه", "asker", "قال c: سألت k: واه", "k، l", 2]])
            self.assertEqual((M.add_books(con, Path(d) / "no"), M.add_critics(con, Path(d) / "no")), ({}, {}))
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
            con.execute("INSERT INTO misread VALUES (0, 1, 'ثقة', 'man', 'ليس بثقة', 'زيد', 2, NULL, 0)")
            self.assertEqual(serve.misread_of(5), [])
            self.assertEqual(serve.misread_of(0), [mark(1, kind="man", meant="زيد")])
            first, second = serve.card_verdicts(0, [self.GROUP, self.GROUP])
            self.assertNotIn("misread", first)
            self.assertEqual(second["misread"], [{"word": "ثقة", "kind": "man", "source": "ليس بثقة", "meant": "زيد", "book": None, "made": 0}])
        con.close()

    def test_both_builds_say_the_same(self):
        import serve
        self.assertEqual(shared("static"), shared("web"))
        self.assertIn(f'const MISREAD_STATUS = "{serve.MISREAD_STATUS}";', JS["web"])
        for js in JS.values():
            self.assertEqual(re.findall(r"^  (\w+): ", re.search(r"const MISREAD = \{.*?\n\};", js, re.S).group(0), re.M), ["denied", "inside", "doubted", "others", "asked", "named", "man", "piece", "critic", "asker", "joined",
                "month", "pilgrimage", "namesake", "story", "name", "argument", "hadith", "sense", "open"])
            for call in ("${misreadLine(", "${misreadRow(misreadAt(", "${misreadWords(", "misreadText(m)"):
                self.assertIn(call, js)

    def test_the_launchers_rebuild_when_the_marks_change(self):
        for name in ("run_demo.ps1", "run_demo.sh"):
            text = (ROOT / name).read_text(encoding="utf-8")
            for f in ("explorer/misread_panel.py", "docs/proposals/negated_readings_rows.jsonl", "docs/proposals/negated_readings_about.tsv", "docs/proposals/negated_books_rows.jsonl",
                      "docs/proposals/wrong_critic_rows.jsonl"):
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
    def test_what_the_page_says_of_the_other_books_and_critics(self):
        book, critic = mark(word="واه", kind="piece", source="وقواه", book="mizan", made=1), mark(2, word="ضعيف", kind="critic", source="وقال النسائي: ضعيف", meant="النسائي")
        words, row, both, alone, unused, text = page(
            "[misreadWords(['ضعيف'], [d[1]]), misreadRow(d), misreadLine(d, 9), misreadLine([d[1]], 9), misreadLine([{...d[1], effect: 0}], 9), misreadText(d[0])]", [book, critic])
        self.assertEqual(words, "ضعيف")                                      # the word is not in doubt, only its critic
        for part in ("from inside another word:", "Mizan al-Iʿtidal", "the words of another critic:", "That critic is:"):
            self.assertIn(part, row)
        self.assertNotIn("That man is:", row)
        self.assertIn("<b>1 of 9 verdicts here hold a word that the source does not say of him.", both)
        self.assertIn("likeness of names", both)
        self.assertIn("<b>1 of 9 verdicts here hold words of another critic than the one named.", both)
        self.assertNotIn("struck out", alone)
        self.assertIn("change only very little", alone)
        self.assertIn("right every time", alone)
        self.assertIn("did not use these verdicts", unused)
        self.assertEqual(text, "The engine took this word from inside another word: «وقواه» (Mizan al-Iʿtidal)")

    @NODE
    def test_words_of_one_passage_stand_together(self):
        ms = [mark(word="ثقة", kind="asker", source="سألت أبي: ثقة", meant="k"), mark(word="صدوق", kind="asker", source="سألت أبي: ثقة، صدوق", meant="k"),
              mark(word="ضعيف", kind="critic", source="وقال l: ضعيف", meant="l، n"), mark(word="شيخ", source="سألت أبي: ثقة", kind="denied")]
        folded, row, words = page("[foldCritics(d), misreadRow(d), misreadWords(['ثقة', 'شيخ'], d)]", ms)
        self.assertEqual([(m["word"], m["source"]) for m in folded], [("ثقة، صدوق", ms[1]["source"]), ("ضعيف", ms[2]["source"]), ("شيخ", ms[3]["source"])])
        self.assertEqual(row.count("<div>"), 3)
        for part in ("asked or reported", "That critic is:", "Those critics are:"):
            self.assertIn(part, row)
        self.assertEqual(words, "ثقة، <del>شيخ</del>")

    @NODE
    def test_every_sentence_has_an_arabic_form(self):
        texts = page("[...Object.values(MISREAD), ...Object.values(MISREAD_BOOK)]")
        self.assertLessEqual({f["book"] for r in build_index.read_jsonl(M.BOOKS_FILE) for f in r["false"]}, set(page("Object.keys(MISREAD_BOOK)")))
        for effect in (0, 1, 2):
            html = page("misreadLine(d, 9) + misreadRow(d)", [mark(kind="man", meant="زيد", effect=effect, book="tt", made=1), mark(kind="critic", meant="زيد", effect=effect), mark(kind="joined", meant="زيد، عمرو", effect=effect)])
            texts += [t.strip() for t in re.split(r"<[^>]+>", html) if re.search("[A-Za-z]{2}", t)]
        self.assertGreater(len(set(texts)), 13)
        for build in JS:
            for en, ar in zip(texts, translate(build, texts)):
                with self.subTest(build=build, en=en[:50]):
                    self.assertRegex(ar or "", ARABIC)
                    self.assertNotRegex(ar or "", "[A-Za-z]")


if __name__ == "__main__":
    unittest.main()
