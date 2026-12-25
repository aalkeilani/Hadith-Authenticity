"""R14: chapters of al-Darimi, Ibn Khuzayma and the Muwatta. The tests that read
data/texts are skipped where the sparse checkout leaves it out."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "recut"))
import chapter_recut as C  # noqa: E402

OUT = ROOT / "docs" / "proposals"
NOTE = "\n[تعليق المحقق] إسناده صحيح"


def raw(book):
    return ROOT / "data" / "texts" / f"{book}_raw.txt"


class TestMerge(unittest.TestCase):
    def test_kinds(self):
        for text, kind in (("بَابُ: فضل العلم", "bab"), ("بَابٌ فِي الْوُضُوءِ", "bab"), ("٢ - كِتَابُ الطَّهَارَةِ", "kitab"),
                           ("١٣ - ومن كتاب الحدود", "kitab"), ("٧ - حدثني يحيى", "hadith"), ("وحدثني عن مالك", "loose")):
            self.assertEqual(C.kind(text), kind, text)

    def test_streams_are_told_apart_and_paged(self):
        pieces = [("1", 1, "١ - حدثنا زيد" + NOTE), ("1", 7, "٢ - حدثنا عمرو" + NOTE), ("1", 1, "باب الوضوء"),
                  ("1", 7, "قال وزاد في آخره" + NOTE), ("1", 9, "٣ - حدثنا بكر" + NOTE), ("1", 9, "باب التيمم")]
        first, second = C.streams(pieces)
        self.assertEqual((first, second), ([0, 1, 4], [2, 3, 5]))
        self.assertEqual(C.recut_order("darimi", pieces), [2, 0, 1, 3, 5, 4])

    def test_loose_piece_follows_the_open_hadith(self):
        pieces = [("1", 1, "١ - حدثنا بكر" + NOTE), ("1", 2, "٢ - حدثنا زيد قال نعم"), ("1", 2, "٣ - حدثنا عمرو" + NOTE),
                  ("1", 2, "وقال لا")]
        self.assertEqual(C.recut_order("darimi", pieces), [0, 1, 3, 2])

    def test_words_place_the_heading(self):
        pieces = [("1", 1, "باب السواك"), ("1", 1, "١ - حدثنا زيد في السواك" + NOTE), ("1", 2, "٢ - حدثنا بكر في السواك" + NOTE),
                  ("1", 2, "٣ - حدثنا عمرو في التيمم بالصعيد" + NOTE), ("1", 2, "باب التيمم بالصعيد")]
        self.assertEqual(C.recut_order("darimi", pieces), [0, 1, 2, 4, 3])

    def test_muwatta_formula_opens_a_chapter(self):
        pieces = [("1", 1, "١ - وحدثني عن مالك، عن نافع"), ("1", 1, "٢ - حدثني يحيى، عن مالك، عن نافع"), ("1", 1, "باب كذا")]
        self.assertEqual(C.recut_order("muwatta", pieces), [0, 2, 1])


class TestSource(unittest.TestCase):
    def check(self, book):
        if not raw(book).exists():
            self.skipTest("data/texts is not in this checkout")
        source, pieces = C.ih.load_pieces(book)
        order = C.recut_order(book, pieces)
        self.assertEqual(sorted(order), list(range(len(pieces))))           # nothing lost, nothing twice
        places = [C.place(pieces[i]) for i in order]
        self.assertEqual(places, sorted(places))
        C.check_stored(book, C.units(book, C.ih.emitted_text(source)))      # stops unless the stored units come out

    def test_darimi(self):
        self.check("darimi")

    def test_ibn_khuzayma(self):
        self.check("ibn_khuzayma")

    def test_muwatta(self):
        self.check("muwatta")


class TestOutput(unittest.TestCase):
    def test_rows(self):
        for book in C.BOOKS:
            path = OUT / book / f"{book}_recut_units.jsonl"
            if not path.exists():
                self.skipTest("docs/proposals is not in this checkout")
            with path.open(encoding="utf-8") as fh:
                rows = [json.loads(line) for line in fh]
            stats = json.loads((OUT / book / f"{book}_recut_stats.json").read_text(encoding="utf-8"))
            self.assertEqual(len({r["canonical_pos"] for r in rows}), len(rows))
            self.assertEqual(stats["scores"]["old_chains_not_giving_the_stored_score"], 0)
            self.assertEqual(sum(stats["section"].values()), stats["section_checked"])
            listed = [r for r in rows if not r["editor_note"] and r["section_verdict"] not in (None, "right")]
            self.assertEqual(len(listed), stats["section_checked"] - stats["section"]["right"])
            for r in listed:
                self.assertNotEqual(r["section_old"], r["chapter"])


if __name__ == "__main__":
    unittest.main()
