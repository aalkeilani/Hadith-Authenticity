"""B15: links behind phrases that hold a name, and behind pieces of sentences (tools/audits/phrase_links.py)."""
import json
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import no_name  # noqa: E402
import phrase_links as T  # noqa: E402

REPORT = json.loads((T.DOCS / "phrase_links.json").read_text(encoding="utf-8"))
LINES = [json.loads(line) for line in (T.DOCS / "phrase_links_units.jsonl").read_text(encoding="utf-8").splitlines()]
TABLE = T.read_table()


class TestGroups(unittest.TestCase):
    KNOWN = T.name_words(["١ - ع: سفيان بن سعيد", "ديسم السدوسي", "أبو الأسود"])

    def test_which_phrases_are_read(self):
        for written, group in (("رجل يقال له: ديسم", "opens"), ("من سمع ابا هريرة يقول:", "opens"), ("انه سمع جابرا", "pieces"), ("لبس الحرير والديباج و", "pieces"),
                               ("الصلاة يقطعها شيء", "pieces"), ("سفيان", None), ("سعيد", None), ("الأسود", None), ("الاعمش", None), ("بندار", None), ("رجل", None), ("ذلك", None), ("", None)):
            self.assertEqual(T.group_of(written, self.KNOWN), group, written)


class TestCheck(unittest.TestCase):
    FOUND = {("b", 0, 0, 1): ("opens", [["زيد", 3, False], ["رجل يقال له ديسم", 7, False]])}
    GOOD = {"group": "opens", "written": "رجل يقال له ديسم", "row": 7, "verdict": "name", "likely": 9}

    def test_the_table_must_fit_the_data(self):
        key = next(iter(self.FOUND))
        T.check(self.FOUND, {key: self.GOOD})
        for wrong in ({}, {("b", 1, 0, 1): self.GOOD}, {key: {**self.GOOD, "row": 8}}, {key: {**self.GOOD, "written": "x"}}, {key: {**self.GOOD, "likely": 7}},
                      {key: {**self.GOOD, "verdict": "nobody"}}, {key: {**self.GOOD, "verdict": "?", "likely": None}}):
            with self.assertRaises(ValueError):
                T.check(self.FOUND, wrong)

    def test_a_link_stands_there_once(self):
        text = T.TABLE.read_text(encoding="utf-8").splitlines()[:2]
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "t.tsv"
            f.write_text("\n".join([*text, text[1]]) + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                T.read_table(f)


class TestDelivered(unittest.TestCase):
    def test_counts(self):
        self.assertEqual((REPORT["read"], REPORT["total"]), (604, {"links": 459, "hadiths": 440, "scored": 370}))
        self.assertEqual(REPORT["verdicts"], {"likely row": 138, "opens, name": 120, "opens, nobody": 124, "opens, open": 33, "opens, right": 10,
                                              "pieces, name": 100, "pieces, namesake": 3, "pieces, nobody": 112, "pieces, open": 9, "pieces, right": 93})
        self.assertEqual(Counter(f"{t['group']}, {t['verdict']}" for t in TABLE.values()), {k: n for k, n in REPORT["verdicts"].items() if k != "likely row"})

    def test_the_lines_are_the_table(self):
        links = {(r["book"], r["pos"], w[0], w[1]): w[2:] for r in LINES for w in r["wrong"]}
        self.assertEqual(links, {k: [t["written"], t["likely"], [t["verdict"]]] for k, t in TABLE.items() if t["verdict"] in T.WRONG})
        self.assertEqual(len(LINES), REPORT["total"]["hadiths"])

    def test_no_earlier_file_has_them(self):
        self.assertEqual(set(TABLE) & T.marked_before(), set())
        self.assertEqual(no_name.HIS_ENTRY & (T.marked_before() | set(TABLE)), set())      # taken out of B13's file

    def test_known_cases(self):
        for key, verdict, likely in ((("abudawud", 1563, 0, 3), "name", 1694),             # «a man called Daysam»
                                     (("bukhari", 2472, 0, 4), "name", 3954),              # «'Ali, saying …»
                                     (("ahmad", 3075, 0, 4), "name", 9106),                # the text itself says: Ibn 'Abbas
                                     (("tirmidhi", 78, 0, 0), "namesake", 388),            # Ishaq b. Mansur, al-Kawsaj
                                     (("nasai", 2650, 0, 3), "nobody", None),              # «wearing trousers in ihram»
                                     (("ahmad", 19803, 0, 2), "right", None),              # «a man, he is al-Hasan»
                                     (("ahmad", 3221, 0, 1), "open", None)):               # «who heard Ibn 'Abbas»: 'Ikrima could be he
            self.assertEqual((TABLE[key]["verdict"], TABLE[key]["likely"]), (verdict, likely), key)


if __name__ == "__main__":
    unittest.main()
