"""B14: links behind «his grandfather» (tools/audits/grandfather_links.py)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import grandfather_links as gl  # noqa: E402

DOCS = ROOT / "docs" / "proposals"
REPORT = json.loads((DOCS / "grandfather_links.json").read_text(encoding="utf-8"))
LINES = [json.loads(line) for line in (DOCS / "grandfather_links_units.jsonl").read_text(encoding="utf-8").splitlines()]


class TestWords(unittest.TestCase):
    def test_only_the_bare_word(self):
        for written in ("جده", "جَدِّهِ", "جدي قال", "جدته:", "جدة"):
            self.assertIsNotNone(gl.pure(written, gl.GRAND), written)
        for written in ("جده رافع بن خديج", "جده ان", "جديه", "ابي هريره", "ابيه", ""):
            self.assertIsNone(gl.pure(written, gl.GRAND), written)

    def test_behind_his_father(self):
        chain = [["عمرو بن شعيب", 1, False], ["ابيه", 2, False], ["جده", 3, False]]
        found = lambda c: [(key, after) for key, _, _, _, after in gl.grandfathers([{"book": "b", "pos": 0, "chains": [c]}])]  # noqa: E731
        self.assertEqual(found(chain), [(("b", 0, 0, 2), True)])
        self.assertEqual(found([chain[0], chain[2]]), [(("b", 0, 0, 1), False)])
        self.assertEqual(found([chain[2]]), [(("b", 0, 0, 0), False)])            # nobody before him

    def test_a_named_grandfather(self):
        self.assertTrue(gl.names_abdallah("جده عبد الله بن عمرو: ان امراه"))
        self.assertFalse(gl.names_abdallah("جده عبد الله بن عمر"))
        self.assertFalse(gl.names_abdallah("جده عبد الله بن الزبير"))

    def test_the_text_goes_on(self):
        far = " قال: جاء اعرابي الي المسجد فساله عن الوضوء ثم قال رسول الله"
        self.assertIs(gl.goes_on("عن عمرو بن شعيب، عن ابيه، عن جده، قال: قال رسول الله", "عمرو بن شعيب", "ابيه"), True)
        self.assertIs(gl.goes_on("عن عمرو بن شعيب، عن ابيه\nعن جده" + far, "عمرو بن شعيب", "ابيه"), False)
        self.assertIsNone(gl.goes_on("عن هشام بن عروه، عن ابيه، عن عائشه", "هشام بن عروه", "ابيه"))
        self.assertIsNone(gl.goes_on("عن بهز، عن ابيه، عن جده", "عمرو بن شعيب", "ابيه"))        # another man's grandfather


class TestDelivered(unittest.TestCase):
    def test_counts(self):
        links, wrong, amr = REPORT["links"], REPORT["wrong"], REPORT["'Amr b. Shu'ayb"]
        self.assertEqual((links["behind anyone else, bound"], links["behind «his father», bound"]), (14, 114))
        self.assertEqual(wrong, {"links": 23, "words": 16, "hadiths": 16, "scored hadiths that use one": 15, "marked by B10 to B13 already": 1})
        self.assertEqual((amr["-> his grandfather Muhammad (5001)"], amr["the chain ends there"], amr["scored hadiths that use 5001 for him"]), (64, 53, 51))
        self.assertEqual((amr["text names the grandfather"]["links"], amr["text names the grandfather"]["to 'Abd Allah's row"]), (9, 0))
        total = REPORT["text goes on with «his grandfather», chain does not"]["total"]
        self.assertEqual(total, {"hadiths": 455, "scored": 309, "by the 30-letter rule": 206, "'Amr b. Shu'ayb": 250})

    def test_the_lines(self):
        links = {(r["book"], r["pos"], w[0], w[1]) for r in LINES for w in r["wrong"]}
        self.assertEqual((len(links), sum(len(r["wrong"]) for r in LINES)), (22, 22))
        self.assertEqual(links & gl.marked_before(), set())                      # B10 to B13 do not have them

    def test_the_lines_fit_the_stored_chains(self):
        stored = {}
        for name in ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json"):
            stored.update(json.loads((ROOT / "data" / "canonical" / name).read_text(encoding="utf-8"))["units"])
        for r in LINES:
            chains = stored[r["book"]][r["pos"]]["bound_chains"]
            for c, i, _, likely, _ in r["wrong"]:
                self.assertIsNotNone(chains[c][i])
                self.assertNotEqual(chains[c][i], likely)


if __name__ == "__main__":
    unittest.main()
