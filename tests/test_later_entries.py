"""B41: the biographies that the first cutting of the Tahdhib left out (tools/audits/later_entries.py) still follow from the stored files.
If one of these fails, report it; do not edit data/ and do not tune to it.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import later_entries as L  # noqa: E402
import negated_readings as N  # noqa: E402

HAVE_SOURCES = (N.ENGINE / "extract13.py").exists() and (N.ART / "tahdhib_pages.jsonl").exists() and N.ce.FIT_INPUT.exists()


class TestAgain(unittest.TestCase):
    """A sentence that stands in the entry of the man before as well is one sentence."""

    FIRST = [("a", [{"critic": "النسائي", "scope_kind": "GLOBAL", "clause": "ليس  بثقة"}])]

    def marks(self, parents, clause="ليس بثقة", critic="النسائي"):
        return [t["again"] for t in L.mark_again([{"critic": critic, "scope_kind": "GLOBAL", "clause": clause}], parents, self.FIRST)]

    def test_only_the_same_sentence_of_the_same_critic_in_a_parent(self):
        self.assertEqual(self.marks((0,)), [True])
        self.assertEqual(self.marks(()), [False])
        self.assertEqual(self.marks((0,), clause="ثقة"), [False])
        self.assertEqual(self.marks((0,), critic="البخاري"), [False])


@unittest.skipUnless(HAVE_SOURCES, "data/artifacts/ is not checked out")
class TestEntries(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entries = L.entries()                         # stops unless the 1,123 repaired entries come out as they were stored
        cls.of = {u: e for e in cls.entries for u in e.rows}

    def test_every_repaired_entry_is_there_in_order(self):
        members = [e.member for e in self.entries if e.member is not None]
        self.assertEqual(members, list(range(N.FIRST_CUT, N.FIRST_CUT + 1123)))

    def test_known_men(self):
        for uid, name in ((9437, "محمد بن مسلم بن عبيد الله"), (8883, "سفيان بن عيينة"), (9596, "هشام بن عروة"), (3482, "عبد الله بن عمر بن الخطاب"), (9828, "أحمد بن محمد بن حنبل")):
            self.assertIn(name, " ".join(self.of[uid].text[:160].split()))

    def test_no_row_has_its_own_text_twice(self):
        places = [(u, e.start) for e in self.entries for u in e.rows]
        self.assertEqual(len(places), len(set(places)))

    def test_the_top_of_a_page_is_no_new_biography(self):
        import merged_biographies as M
        book = M.Book(*M.cut_places())
        entry = self.of[8883]                             # the lists of Ibn ʿUyayna go on over a page that opens an entry of its own
        place = entry.start + entry.text.index("محمد بن سعد")
        self.assertIn("سفيان بن عيينة", book.heads[L.man_at(book, place, entry.start)][3])


@unittest.skipUnless(HAVE_SOURCES, "data/artifacts/ is not checked out")
class TestReports(unittest.TestCase):
    def test_ibn_abi_kathir_holds_the_verdicts_on_ibn_al_mutawakkil(self):
        import merged_biographies as M
        men = {f["man"]["name"] for r in N.flag.read_jsonl(M.OUT_ROWS) if r["uid"] == 9645 for f in r["others"]}
        self.assertEqual(men, {"يحيى بن المتوكل العمري"})


if __name__ == "__main__":
    unittest.main()
