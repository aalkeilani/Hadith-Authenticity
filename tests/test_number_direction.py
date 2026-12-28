"""A17: on the Arabic page numbers with a sign, a unit or a range still read from left to right (both builds)."""
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILDS = ("static", "web")
LRI, PDI = "\u2066", "\u2069"

# text on the page -> the pieces that must be kept together, left to right
CASES = {
    "-0.42": ["-0.42"],
    "±0.45": ["±0.45"],
    "49.1%": ["49.1%"],
    "0.046 – 0.148": ["0.046 – 0.148"],
    "درجة السند: 49.1%": ["49.1%"],
    "(أعلى من 83.2٪ من هذا الكتاب)": ["83.2٪"],
    "نطاق 90٪ من عدم اليقين في معاملات الرواة: 8.5% – 12.6%.": ["90٪", "8.5% – 12.6%"],
    "5,834 / 7,320 لها درجة": ["5,834 / 7,320"],
    "توزيع درجات الأسانيد (0 → 1)": ["0 → 1"],
    "تقدير الضبط (−3 … +3)": ["−3 … +3"],
    "الوسيط 35.8% · p10 9.8% · p90 60.1%": ["35.8%", "p10 9.8%", "p90 60.1%"],
    # nothing to protect: plain numbers, version names, words
    "الموضع 11 من 5131": [],
    "السند المعتمد (v61)": [],
    "وسيط |S_50 − الدرجة|": [],
    "11,047": [],
    "—": [],
    # still English: the browser already keeps it in order
    "The 90% band (S_05 to S_95) shows −3…+3": [],
}


def source(build, name):
    return (ROOT / "explorer" / build / name).read_text(encoding="utf-8")


def block(build):
    """The shared code of A17."""
    return re.search(r"// A17: .*?// end A17", source(build, "app.js"), re.S).group(0)


class NumberDirection(unittest.TestCase):
    def test_both_builds_share_the_code(self):
        self.assertEqual(block("static"), block("web"))

    @unittest.skipUnless(shutil.which("node"), "needs node")
    def test_numbers_are_kept_together(self):
        code = block("web") + """
const cases = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
console.log(JSON.stringify(cases.map((s) => [ltrNumbers(s), ltrNumbers(ltrNumbers(s))])));"""
        with tempfile.TemporaryDirectory() as d:
            script, data = Path(d) / "t.js", Path(d) / "d.json"
            script.write_text(code, encoding="utf-8")
            data.write_text(json.dumps(list(CASES)), encoding="utf-8")
            out = subprocess.run(["node", str(script), str(data)], capture_output=True, check=True).stdout
        for (text, wanted), (once, twice) in zip(CASES.items(), json.loads(out.decode("utf-8"))):
            with self.subTest(text=text):
                self.assertEqual(re.findall(f"{LRI}(.*?){PDI}", once), wanted)
                self.assertEqual(once.replace(LRI, "").replace(PDI, ""), text)  # no word or digit changes
                self.assertEqual(twice, once)  # a page part can be translated twice

    def test_the_translation_uses_it(self):
        for build in BUILDS:
            with self.subTest(build=build):
                self.assertRegex(source(build, "app.js"), r"r = ltrNumbers\(.*trText\(v\).* \?\? v\);")

    def test_a_value_and_its_spread_are_one_piece(self):
        # they are two text nodes, so each alone would be set from right to left
        for build in BUILDS:
            with self.subTest(build=build):
                self.assertIn('<bdi dir="ltr">${num(mean)}<span class="muted">±${num(sd)}</span></bdi>', source(build, "app.js"))

    def test_english_paragraphs_and_the_footer_run_by_their_own_words(self):
        for build in BUILDS:
            with self.subTest(build=build):
                self.assertRegex(source(build, "style.css"),
                                 r"html\[dir=rtl\] p, html\[dir=rtl\] li, html\[dir=rtl\] footer \{ unicode-bidi: plaintext;")


if __name__ == "__main__":
    unittest.main()
