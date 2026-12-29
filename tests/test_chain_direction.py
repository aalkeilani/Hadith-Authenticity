"""A15, A16: a chain runs from right to left in both languages, as its arrows do (both builds)."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILDS = ("static", "web")


def rules(css):
    """(selector, {property: value}) for every plain rule, in the order of the file."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        props = dict((p.strip() for p in d.split(":", 1)) for d in body.split(";") if ":" in d)
        for selector in selectors.split(","):
            yield selector.strip(), props


def flow(css, page):
    """The way the cards run on a page of direction `page` ("ltr" or "rtl")."""
    wanted = (".chain",) + (("html[dir=rtl] .chain",) if page == "rtl" else ())
    props = {}
    for selector in wanted:  # the longer selector wins, wherever it stands
        for found, declared in rules(css):
            if found == selector:
                props = {**props, **declared}
    start = props.get("direction", page)
    reverse = props.get("flex-direction", "row") == "row-reverse"
    return {"ltr": "rtl", "rtl": "ltr"}[start] if reverse else start


class ChainDirection(unittest.TestCase):
    def test_cards_run_from_right_to_left_in_both_languages(self):
        for build in BUILDS:
            css = (ROOT / "explorer" / build / "style.css").read_text(encoding="utf-8")
            for page in ("ltr", "rtl"):
                with self.subTest(build=build, page=page):
                    self.assertEqual(flow(css, page), "rtl")

    def test_arrows_between_the_cards_point_left(self):
        for build in BUILDS:
            js = (ROOT / "explorer" / build / "app.js").read_text(encoding="utf-8")
            arrows = re.findall(r'<span class="arrow">(.)</span>', js)
            with self.subTest(build=build):
                self.assertEqual(set(arrows), {"←"})


class LinksTable(unittest.TestCase):
    """A16: the heading of the «Links» table runs the way its rows do."""

    def test_heading_puts_the_student_on_the_right_as_the_rows_do(self):
        for build in BUILDS:
            js = (ROOT / "explorer" / build / "app.js").read_text(encoding="utf-8")
            css = (ROOT / "explorer" / build / "style.css").read_text(encoding="utf-8")
            with self.subTest(build=build):
                # rows: right-to-left, student (i) first, so he stands on the right
                rows = re.findall(r'<td class="ar" dir="rtl">\$\{nm\((i|i \+ 1)\)\} ← \$\{nm\((i|i \+ 1)\)\}</td>', js)
                self.assertEqual(rows, [("i", "i + 1")] * 2)
                # English heading: left-to-right, so the student comes last; Arabic: right-to-left, so first
                self.assertIn('<th class="pair">teacher ← student</th>', js)
                self.assertIn('"teacher ← student": "التلميذ ← الشيخ"', js)
                self.assertNotIn("student ← teacher", js)
                style = {}
                for selector, props in rules(css):
                    style = {**style, **(props if selector == "th.pair" else {})}
                # if the heading wrapped, the teacher would stand above the student
                self.assertEqual(style, {"text-align": "right", "white-space": "nowrap"})

    def test_the_line_above_a_chain_has_no_arrow_against_the_cards(self):
        for build in BUILDS:
            js = (ROOT / "explorer" / build / "app.js").read_text(encoding="utf-8")
            with self.subTest(build=build):
                self.assertNotIn("collector's shaykh →", js)
                self.assertIn(": ${chainStart(", js)
                self.assertRegex(js, r": \$\{chainStart\([^{}]*\)\} \(right\) to \$\{chainEnd\([^{}]*\)\} \(left\)")


if __name__ == "__main__":
    unittest.main()
