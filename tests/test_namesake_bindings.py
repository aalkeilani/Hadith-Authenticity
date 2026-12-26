"""B11: links to another man of the same name (tools/audits/namesake_bindings.py)."""
import csv
import json
import sys
import unittest
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "proposals"
sys.path.insert(0, str(ROOT / "tools" / "audits"))
HAVE_TOOL = (ROOT / "collaboration" / "claude_inbox" / "round-A2e" / "a2_classify.py").exists() \
    and (ROOT / "engine" / "extract13.py").exists()
if HAVE_TOOL:
    import namesake_bindings as nb

ROWS = [                                                                                   # generation, death
    ("٧٤٠٩ - ع: أبو سلمة بن عبد الرحمن بن عوف القرشي الزهري المدني", 3, 94),                          # 0
    ("٥٦٠٦ - ع: محمد بن مسلم بن عبيد الله بن عبد الله بن شهاب القرشي الزهري", 4, 124),                 # 1
    ("٤٢٣٠ - خ د ت س: عمر بن ذر بن عبد الله الهمداني المرهبي ، أبو ذر الكوفي", 6, 153),                # 2
    ("٧٣٥١ - ع: أبو ذر الغفاري: صاحب رسول الله ﷺ", 1, 32),                                          # 3
    ("٣٣٣٩ - خت م ٤: عبد الله بن الصامت الغفاري البصري", 3, None),                                  # 4
    ("١٦٥٥ - ع: خالد بن مهران الحذاء ، أبو المنازل البصري", 5, 141),                                 # 5
    ("١٦٢٥ - ع: خالد بن عبد الله بن عبد الرحمن الواسطي", 8, 182),                                    # 6
    ("٥٨٩٩ - خ د ت س: مسدد بن مسرهد بن مسربل الأسدي", 10, 228),                                    # 7
    ("٢٦٢٩ - ع: سهيل بن أبي صالح ، أبو يزيد المدني", 6, 138),                                       # 8
    ("خالد بن عبد الله الطحان الواسطي", None, 182),                                              # 9: a second row for 6
]


def judge(teachers=(), rows=ROWS):
    known, pupils = defaultdict(set), defaultdict(set)
    for student, teacher in teachers:
        known[student].add(teacher)
        pupils[teacher].add(student)
    facts = [{"header": h, "med_death": d, "taqrib": {"tabaqa": g, "codes": list("خمدتسق") if "- ع:" in h else ["خ", "د", "ت", "س"]}}
             for h, g, d in rows]
    return nb.Judge(facts, nb.wb.Table([h for h, _, _ in rows]), (known, pupils), {3}, {0, 1, 2, 4, 5, 6, 7, 8, 9}, {"الزهري": 1})


def chain(*links):
    return [[written, uid, False] for written, uid in links]


@unittest.skipUnless(HAVE_TOOL, "collaboration/ or engine/ not checked out")
class TestChecks(unittest.TestCase):
    def test_a_by_name_has_one_owner(self):
        j = judge()
        self.assertEqual(j.judge(chain(("مسدد", 7), ("الزهري", 0)), 1)[0], ["by-name"])
        self.assertEqual(j.likely(chain(("مسدد", 7), ("الزهري", 0)), 1, frozenset()), 1)
        self.assertEqual(j.judge(chain(("مسدد", 7), ("الزهري", 1)), 1)[0], [])
        self.assertEqual(j.judge(chain(("الزهري", 0), ("مسدد", 7)), 0)[0], [])        # a collector's own teacher may be called so

    def test_a_companions_name(self):
        links = chain(("عبد الله بن الصامت", 4), ("أبو ذر", 2))
        self.assertIn("companion", judge().judge(links, 1)[0])
        self.assertEqual(judge().judge(chain(("عبد الله بن الصامت", 4), ("أبو ذر", 3)), 1)[0], [])
        late = chain(("مسدد", 7), ("أبو ذر", 2))                                    # 7 lived too late to have met him
        self.assertEqual(judge().judge(late, 1)[0], [])

    def test_the_men_beside_him_know_another(self):
        links = chain(("مسدد", 7), ("خالد", 5), ("سهيل بن أبي صالح", 8))
        both = judge([(7, 6), (6, 8)])
        self.assertEqual(both.judge(links, 1), (["neighbour"], {6}))
        self.assertEqual(judge([(7, 6)]).judge(links, 1)[0], [])                     # one side is not enough for a bare «خالد»
        self.assertEqual(judge([(7, 6), (6, 8), (7, 5)]).judge(links, 1)[0], [])     # the bound man is known here too

    def test_a_second_row_is_not_another_man(self):
        j = judge([(7, 9), (9, 8)])
        self.assertTrue(j.same_man(6, 9))
        self.assertFalse(j.same_man(5, 6))
        self.assertEqual(j.judge(chain(("مسدد", 7), ("خالد", 6), ("سهيل بن أبي صالح", 8)), 1)[0], [])

    def test_too_young_needs_support_for_the_student(self):
        links = chain(("سهيل بن أبي صالح", 8), ("خالد", 5), ("خالد", 6))
        self.assertEqual(judge([(8, 5)]).judge(links, 2)[0], ["too young"])
        self.assertEqual(judge().judge(links, 2)[0], [])                             # then the student may be the wrong one
        self.assertEqual(judge([(8, 5), (5, 6)]).judge(links, 2)[0], [])             # a known teacher

    def test_another_mans_dates_are_not_used(self):
        rows = [{"header": "٢١٢٠ - د ت ق: زيد بن علي بن الحسين", "taqrib": {"tabaqa": 11, "codes": []}},
                {"header": "٢١٢٠ - د ت ق: زيد بن علي بن الحسين", "taqrib": {"tabaqa": 4, "codes": ["د", "ت", "ق"]}, "med_death": 122},
                {"header": "x", "taqrib": {"tabaqa": 3}, "med_death": 207}]
        self.assertEqual([nb.Judge._generation(r) for r in rows], [None, 4, None])


@unittest.skipUnless((OUT / "namesake_bindings.json").exists(), "docs/ not checked out")
class TestDelivered(unittest.TestCase):
    def test_the_three_files_agree(self):
        report = json.loads((OUT / "namesake_bindings.json").read_text(encoding="utf-8"))
        total = report["total"]
        self.assertEqual((total["wrong"], total["units: new"], total["units: any scored"]), (10550, 9157, 39368))
        with open(OUT / "namesake_bindings.tsv", encoding="utf-8", newline="") as handle:
            pairs = list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))
        self.assertEqual((len(pairs), sum(int(p["links"]) for p in pairs)), (report["pairs"], total["wrong"]))
        count = Counter()
        with open(OUT / "namesake_bindings_units.jsonl", encoding="utf-8") as handle:
            for unit in map(json.loads, handle):
                count.update(units=1, links=len(unit["wrong"]), likely=sum(w[3] is not None for w in unit["wrong"]))
        self.assertEqual((count["units"], count["links"], count["likely"]), (total["units: new"], total["wrong"], report["with_likely_row"]))

    def test_no_link_is_also_in_b10(self):
        def links(name):
            with open(OUT / name, encoding="utf-8") as handle:
                return {(u["book"], u["pos"], w[0], w[1]) for u in map(json.loads, handle) for w in u["wrong"]}
        self.assertFalse(links("namesake_bindings_units.jsonl") & links("wrong_bindings_units.jsonl"))


if __name__ == "__main__":
    unittest.main()
