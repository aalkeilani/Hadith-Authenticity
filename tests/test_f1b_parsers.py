"""D1: the round-F1b parsers for al-Tayalisi and al-Humaydi, on the DEV goldens and on short
isnads.  Skipped where the sparse checkout has no collaboration/, golden/ or data/texts."""
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PARSERS = ROOT / "collaboration" / "claude_inbox" / "round-F1b"
sys.path.insert(0, str(ROOT / "tools" / "f1"))


def load(book):
    spec = importlib.util.spec_from_file_location("f1b_" + book, PARSERS / f"parse_{book}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@unittest.skipUnless(PARSERS.exists(), "collaboration/ not checked out")
class TestF1bRules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tay, cls.hum = load("tayalisi"), load("humaydi")

    def one(self, mod, text):
        return mod.parse("١ - " + text + "\n")[0]

    def test_unnamed_link_and_the_authors_second_route(self):
        u = self.one(self.tay, "حدثنا أبو داود، قال: حدثنا قرة بن خالد، عن بكر بن عبد الله المزني، عمن سمع جابرا. "
                               "قال أبو داود: وحدثنا هشام، عن أبي الزبير، عن جابر، قال: «بعثنا رسول الله ﷺ»")
        self.assertEqual(u["chains"], [["قرة بن خالد", "بكر بن عبد الله المزني", "من سمع", "جابر"],
                                       ["هشام", "أبو الزبير", "جابر"]])

    def test_yunus_the_narrator_is_not_cut_as_the_recension_frame(self):
        u = self.one(self.tay, "حدثنا أبو داود، قال: حدثنا عبد الله بن المبارك، عن يونس، عن الزهري، عن أبي سلمة، "
                               "عن عائشة، عن النبي ﷺ قال: «لا نذر في معصية»")
        self.assertEqual(u["chains"][0][:3], ["عبد الله بن المبارك", "يونس", "الزهري"])

    def test_actor_in_a_witnessed_event_is_a_participant(self):
        u = self.one(self.tay, "حدثنا أبو داود، قال: حدثنا صخر بن جويرية، حدثنا نافع، عن ابن عمر، أن عمر رأى حلة تباع، "
                               "فقال عمر: يا رسول الله اشتر هذه الحلة")
        self.assertEqual(u["chains"], [["صخر بن جويرية", "نافع", "ابن عمر"]])
        self.assertEqual(u["an_subject"], {"name": "عمر", "kind": "participant", "appended": False})

    def test_gloss_emits_no_chain(self):
        u = self.one(self.hum, "حدثنا الحميدي قال: ثنا وقال سفيان: وسمعت ابن جريج يحدث به، عن الزهري فقال فيه: «ألم ترى»")
        self.assertEqual(u["chains"], [])


@unittest.skipUnless(PARSERS.exists() and (ROOT / "golden").exists() and (ROOT / "data" / "texts").exists(),
                     "goldens or raw texts not checked out")
class TestF1bDevGoldens(unittest.TestCase):
    def test_every_dev_row_is_exact(self):
        import score_dev
        with tempfile.TemporaryDirectory() as tmp:
            for book, rows in (("tayalisi", 25), ("humaydi", 28)):
                text = (ROOT / "data" / "texts" / f"{book}_raw.txt").read_text(encoding="utf-8")
                units = load(book).parse(text)
                Path(tmp, book + ".jsonl").write_text(
                    "".join(json.dumps(u, ensure_ascii=False) + "\n" for u in units), encoding="utf-8")
                self.assertEqual(score_dev.score(book, tmp), (rows, []))


if __name__ == "__main__":
    unittest.main()
