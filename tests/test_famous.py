"""B24: the table of famous Companions (docs/proposals/chain_reader/famous_companions.tsv) and tools/chain_reader/famous.py."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if not (ROOT / "engine").exists() or not (ROOT / "collaboration").exists():
    raise unittest.SkipTest("collaboration/ or engine/ not checked out")
sys.path[:0] = [str(ROOT / "tools" / "chain_reader"), str(ROOT / "tools" / "audits")]
import famous as fm  # noqa: E402

RESULT = json.loads((fm.OUT / "famous.json").read_text(encoding="utf-8"))


def chain(*names, rows=None):
    return [[name, row] for name, row in zip(names, rows or range(1, len(names) + 1))]


class TestTable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.heads = fm.headings()
        cls.table = fm.read_table(heads=cls.heads)                  # stops if a heading does not fit

    def own(self, *names):
        return fm.own_row(names, self.table)

    def test_a_row_with_another_heading_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "table.tsv"
            path.write_text("\t".join(fm.FIELDS) + "\nعائشه\t9256\t\t\tعايشه بنت ابي بكر\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                fm.read_table(path, self.heads)

    def test_the_last_man(self):
        self.assertEqual(self.own("مالك", "نافع", "ابن عمر"), 3482)
        self.assertEqual(self.own("هشام", "ابيه", "عائشه"), 8417)
        self.assertEqual(self.own("الاعمش", "ابي صالح", "ابي سعيد"), 8826)      # «ابي» and «ابا» for «ابو»
        self.assertIsNone(self.own("مالك", "نافع", "عبد الله"))                  # several Companions fit

    def test_where_the_table_is_silent(self):
        self.assertIsNone(self.own("هاشم بن القاسم", "شعبه", "جابر"))              # al-Juʿfi
        self.assertIsNone(self.own("نافع", "عبد الله بن عمر"))                   # two names only
        self.assertIsNone(self.own("حماد", "ايوب", "حفصه"))                       # Bint Sirin
        self.assertEqual(self.own("مالك", "ابن عمر", "حفصه"), 8351)

    def test_his_father(self):
        self.assertEqual(self.own("الزهري", "سالم", "ابيه"), 3482)
        self.assertEqual(self.own("ثابت", "عبد الله بن ابي قتاده", "ابي"), 7146)
        self.assertIsNone(self.own("مالك", "هشام بن عروه", "ابيه"))

    def test_put_right(self):
        self.assertEqual(fm.put_right(chain("مالك", "نافع", "ابن عمر", rows=[1, 2, 9186]), self.table), ([1, 2, 3482], 3482))
        self.assertEqual(fm.put_right(chain("مالك", "نافع", "ابن عمر", rows=[1, 2, 3482]), self.table), ([1, 2, 3482], None))
        clamped = [["مالك", 1], ["نافع", 2], ["ابن عمر", 9186, True]]              # Ahmad's section heading chose this row
        self.assertEqual(fm.put_right(clamped, self.table), ([1, 2, 9186], None))


class TestFiles(unittest.TestCase):
    def test_the_scores_file(self):
        lines = [json.loads(line) for line in (fm.OUT / "famous_scores.jsonl").read_text(encoding="utf-8").splitlines()]
        table = fm.read_table()
        trial = {(u["book"], u["pos"]): u for u in fm.load_trial()}
        self.assertEqual(len(lines), RESULT["hadiths whose last man changes"])
        for line in lines:
            chains = trial[line["book"], line["pos"]]["chains"]
            self.assertEqual(line["last"], [[c, own] for c, x in enumerate(chains) if (own := fm.put_right(x, table)[1]) is not None])
        gained = sum(line["score"] is not None and trial[line["book"], line["pos"]]["score"] is None for line in lines)
        self.assertEqual(gained, RESULT["all seven"]["gain a score"])

    def test_the_counts_add_up(self):
        last, stored = RESULT["last man"], RESULT["stored chains"]
        men = [m for m in RESULT["men"] if "as" not in m]
        self.assertEqual(len(men), RESULT["men in the table"])
        self.assertEqual((sum(m["chains"] for m in men), sum(m["own row"] for m in men)), (last["chains"], last["on his own row"]))
        self.assertEqual(sum(RESULT["why the binder misses them, chains"].values()), last["chains"] - last["on his own row"])
        self.assertEqual(stored["chains that end with a man of the table"], sum(stored[k] for k in (
            "on his own row", "wrong, marked by B10 to B23", "wrong, not marked", "no row", "left out: the text goes on after him")))
        self.assertEqual(sum(b["hadiths"] for b in RESULT["books"].values()), RESULT["all seven"]["hadiths"])

    def test_the_report_quotes_the_counts(self):
        text = (fm.OUT / "famous.md").read_text(encoding="utf-8")
        last, all_, umar, stored, comma = (RESULT[k] for k in ("last man", "all seven", "hadiths that end with Ibn Umar", "stored chains", "the Arabic comma"))
        numbers = [last["chains"], last["on his own row"], last["chains"] - last["on his own row"], *RESULT["why the binder misses them, chains"].values(), all_["scored: B20"],
                   all_["gain a score"], all_["up by more than 0.01"], all_["down by more than 0.01"], umar["scored: B20"], umar["down by more than 0.01"],
                   RESULT["hadiths whose last man changes"], comma["rows with a word hidden by the comma"], *(v for v in stored.values() if isinstance(v, int) and v != stored["not marked: pairs"]),
                   sum(m["own row"] == 0 for m in RESULT["men"] if "as" not in m)]
        for number in numbers:
            self.assertIn(f"{number:,}", text)
        for medians in (all_, umar):
            self.assertIn(" | ".join(f"{x:.3f}" for x in medians["median: B20, table, table and his own death year"]), text)
        for split in ("dev, dev2", "held out"):
            found = RESULT[f"Bukhari, hand-read chains ({split})"]["last man on the hand-read row"]
            self.assertIn(f"{found['B20']} of {found['of']} | {found['table']} of {found['of']}", text)

    def test_most_women_have_an_empty_entry(self):
        rows = [json.loads(line) for line in (fm.CANON / "tahdhib_merged_v49ks.jsonl").read_text(encoding="utf-8").splitlines()][8310:8560]
        alone = [r for r in rows if not (r.get("teachers_n") or 0) + (r.get("students_n") or 0)]
        self.assertEqual((len(alone), sum(not r.get("groups") for r in alone)), (249, 218))


if __name__ == "__main__":
    unittest.main()
