"""R6: the Muslim record re-cut (tools/recut/muslim_recut.py) on a small made-up book."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "recut"))
import muslim_recut as mc  # noqa: E402


def page(p, text):
    return f"\n--- [صفحة {p}] ---\n{text}\n"


TEXT = "########## الجزء 1 ##########\n" + "".join([
    page(20, "كلام مسلم في المقدمة"),
    page(40, "(١) باب الايمان\n١ - (١٠) حدثنا زيد عن عمرو"),
    page(41, "(١٠) - وحدثنا بكر عن عمرو\nم (١٠) وحدثنا سعد عن عمرو"),      # sister route after a page turn
    page(41, "٢ - (١٢) حدثنا خالد عن عمرو"),
    page(41, "(١٣) - قال عمرو: فلقيت زيدا"),                                 # continues hadith 2
    page(42, "(٢) باب الصلاة\n٣ - (١٤) حدثنا نصر عن عمرو"),
    page(40, "١ - م-٢ - (١٠) حدثنا هشام عن عمرو"),                          # emitted late
])


def words(body):
    """Stands in for the engine's chain extractor (engine/ is not in the CI checkout)."""
    return [["عن"]] * body.count("عن")


class MuslimRecut(unittest.TestCase):
    def setUp(self):
        self.b = mc.build(TEXT, mc.NO_HAND, words, lambda units, chains: {})
        self.rows = {r["num"]: r for r in self.b["rows"]}

    def test_units_hold_their_own_text_only(self):
        self.assertEqual(sorted(self.rows), [1, 2, 3])
        self.assertEqual(self.rows[1]["body_new"], "حدثنا زيد عن عمرو")
        self.assertEqual(self.rows[1]["change"], ["other_hadiths_removed"])
        self.assertEqual(self.rows[3]["change"], ["other_hadiths_removed"])
        self.assertEqual(self.rows[2]["change"], ["headings_removed"])

    def test_continuation_joins_its_hadith(self):
        self.assertEqual(self.rows[2]["body_new"], "حدثنا خالد عن عمرو قال عمرو فلقيت زيدا")

    def test_new_records_and_order(self):
        self.assertEqual([(r["num"], r["serial"], r["marker"]) for r in self.b["new"]],
                         [(None, 10, "serial_only"), (None, 10, "inside_a_record"), (1, 10, "repeat_n")])
        self.assertEqual([p["num"] for p in self.b["places"]], [1, None, None, 1, 2, 3])

    def test_headings_and_introduction_are_kept_apart(self):
        self.assertEqual([(o["role"], o["text"]) for o in self.b["other"]],
                         [("introduction", "كلام مسلم في المقدمه"), ("heading", "باب الايمان"), ("heading", "باب الصلاه")])

    def test_unplaced_continuation_stops_the_run(self):
        far = TEXT + page(90, "(٢٠) - قال بكر: ثم رجعت")
        with self.assertRaises(ValueError):
            mc.build(far, mc.NO_HAND, words, lambda units, chains: {})


if __name__ == "__main__":
    unittest.main()
