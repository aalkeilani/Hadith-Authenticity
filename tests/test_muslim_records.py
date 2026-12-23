"""R1: the Muslim record classifier and record order (small made-up text)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "recut"))
import muslim_records as mr  # noqa: E402


def page(p, text):
    return f"\n--- [صفحة {p}] ---\n{text}\n"


TEXT = "########## الجزء 1 ##########\n" + "".join([
    page(5, "١ - (١٠) حدثنا زيد عن عمرو"),
    page(5, "(١٠) - وحدثنا بكر عن عمرو"),
    page(6, "٣ - (١٢) حدثنا سعد عن عمرو"),
    page(5, "٢ - (١١) حدثنا خالد عن عمرو"),          # emitted late
    page(5, "١ - م - (١٠) حدثنا هشام عن عمرو"),      # repeat of hadith 1
    page(5, "٢ م - (١٠) وحدثنا علي عن عمرو"),        # 2nd unnumbered variant of serial 10
    page(6, "(١) - باب الصلاة\n٤ - (١٣) حدثنا نصر عن عمرو"),
])


class MuslimRecords(unittest.TestCase):
    def test_kinds(self):
        self.assertEqual([r["kind"] for r in mr.records(TEXT)],
                         ["numbered", "serial_only", "numbered", "numbered", "repeat_n", "variant_k", "numbered"])

    def test_order_keeps_every_record(self):
        order = [r["i"] for r in mr.ordered(mr.records(TEXT))]
        self.assertEqual(sorted(order), list(range(7)))
        self.assertLess(order.index(4), order.index(3))      # repeat of 1 before 2
        self.assertLess(order.index(5), order.index(3))      # variant of serial 10 before 2
        self.assertLess(order.index(3), order.index(2))      # page 5 before page 6


if __name__ == "__main__":
    unittest.main()
