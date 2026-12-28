"""A19: the sentences and tooltips that were still English on the Arabic page (both builds)."""
import html
import re
import unittest

from test_arabic_help import JS, NODE, run_node, translate, translator

ARABIC = "[\u0621-\u064a]"
HOLE = re.compile(r"\$\{[^{}]*\}")
ISOLATES = re.compile("[\u2066\u2069]")


def function(build, name):
    return re.search(r"\n(?:async )?function " + name + r"\(.*?\n\}\n", JS[build], re.S).group(0)


def paragraphs(source):
    """The text pieces of every <p> in a view, with an example number for each ${...}."""
    out = []
    for body in re.findall(r"<p[^>]*>(.*?)</p>", source, re.S):
        body = HOLE.sub("12", HOLE.sub("12", body))
        out += [html.unescape(t) for t in re.split(r"<[^>]+>", body) if re.search("[A-Za-z]{3}", t)]
    return out


def tooltips(build):
    js = JS[build][:JS[build].index("const AR_UI = {")]
    return sorted({t.replace('\\"', "") for t in re.findall(r'(?:title|placeholder|aria-label)=(?:\\"|")([A-Za-z0-9][^"$]*?)(?:\\"|")', js)
                   if re.search("[A-Za-z]{3}", t)})


def tips(build, texts):
    a17 = re.search(r"// A17: .*?// end A17", JS[build], re.S).group(0)
    a19 = re.search(r"// A19: tooltips.*?// end A19\n", JS[build], re.S).group(0)
    code = translator(build)
    for part in (a17, a19):
        if part not in code:
            code += part
    return run_node(code + """
const d = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
console.log(JSON.stringify(d.map(trTip)));""", texts)


class ArabicSentences(unittest.TestCase):
    def test_both_builds_share_the_code(self):
        for rx in (r"// A19: several.*?// end A19 note", r"// A19: tooltips.*?// end A19\n", r"function bookNamesAr.*?\n\}", r"function translateDom.*?\n\}"):
            with self.subTest(rx=rx):
                self.assertEqual(re.search(rx, JS["static"], re.S).group(0), re.search(rx, JS["web"], re.S).group(0))
        self.assertEqual(function("static", "calibrationHtml"), function("web", "calibrationHtml"))

    @NODE
    def test_every_paragraph_of_these_views_has_an_arabic_version(self):
        for build, views in {"static": ("calibrationHtml", "viewBottlenecks", "viewNarrators", "viewText"),
                             "web": ("calibrationHtml", "viewWeak", "viewNarrators")}.items():
            for view in views:
                texts = paragraphs(function(build, view))
                self.assertTrue(texts)
                for en, ar in zip(texts, translate(build, texts)):
                    if "match(es)" in en:  # its second half is optional; tested below
                        continue
                    with self.subTest(build=build, view=view, en=en[:60]):
                        self.assertRegex(ar or "", ARABIC)

    @NODE
    def test_every_tooltip_has_an_arabic_version(self):
        for build in JS:
            texts = tooltips(build)
            self.assertGreater(len(texts), 10)
            for en, ar in zip(texts, tips(build, texts)):
                with self.subTest(build=build, en=en[:60]):
                    self.assertRegex(ar, ARABIC)

    @NODE
    def test_sentences_with_numbers_keep_every_number(self):
        cases = [
            "2 chain(s) found, 2 used in the fusion. Corroboration across routes lifted the score from the best single route (55.6%).",
            "2 chain(s) found, 2 used in the fusion — corroboration across routes lifted the score from the best single route (55.6%).",
            "Tahdhib-core score (well-evidenced narrators only): 49.1%, after trimming 3 post-horizon hop(s).",
            "over 5,057 narrators. Negative means agreement.", "25 of 6,962 grade phrases fit no rank and are left out.",
            "43 units carry the printed number 1", "Showing position 27. All of them:", "No narrator 99999.", "no narrator 99999",
            "100+ match(es).", "114 match(es), showing the 60 who appear in most chains.", "9.3 MB received",
            "Index built from data/canonical in 20.9s · read-only presentation layer",
            "11,047 narrators · 77,313 units · read-only presentation of the frozen canonical stack",
            "teachers (114, 24 most-used shown)", "students (15)", "mean -0.42 ± 0.45",
            "This is every graded narrator with a posterior, not the frozen benchmark cohort (results/frozen_cohort_keys.json) behind the project's 0.708 headline. "
            "The two numbers are not comparable. Re-measured from the stored files, the headline is 0.708 over 1,391 well-documented narrators (docs/proposals/taqrib_spearman.md)."]
        digits = lambda s: sorted(re.findall(r"\d+(?:[.,]\d+)*", s))
        for build in JS:
            for en, ar in zip(cases, translate(build, cases)):
                with self.subTest(build=build, en=en[:60]):
                    self.assertRegex(ar or "", ARABIC)
                    self.assertEqual(digits(en), digits(ar))

    @NODE
    def test_full_book_names_are_translated_whole(self):
        texts = ["Sahih al-Bukhari · printed no. 1 · position 1 of 7064", "Muwatta Malik · printed no. 1 · position 33 of 1893", "Searching Sahih Ibn Hibban…",
                 "No unit numbered 99999 in Musnad Ahmad. Numbering follows the printed edition; some numbers are absent.",
                 "Muslim ٥٠٩ · not found in the index", "Per book: Bukhari 12.0% · Ibn Majah 3.0%"]
        for build in JS:
            for en, ar in zip(texts, translate(build, texts)):
                with self.subTest(build=build, en=en):
                    self.assertNotRegex(ar or "x", "[A-Za-z]")

    @NODE
    def test_a_graph_tooltip_is_translated_piece_by_piece(self):
        got = tips("web", ["سفيان بن عيينة · memory -0.32 · list_resolved", "عبد الله بن عثمان · Companion · memory — · surgical_patch", "reciprocal"])
        self.assertEqual([ISOLATES.sub("", x) for x in got],
                         ["سفيان بن عيينة · الضبط -0.32 · list_resolved", "عبد الله بن عثمان · صحابي · الضبط — · surgical_patch", "reciprocal"])

    @NODE
    def test_the_printed_number_note_gives_a_reason_only_where_it_is_known(self):
        code = 'const esc = (s) => String(s);' + re.search(r"// A19: several.*?// end A19 note", JS["web"], re.S).group(0)
        muslim, muwatta, bukhari = run_node(code + """
console.log(JSON.stringify(["muslim", "muwatta", "bukhari"].map((b) => dupNote(b, 2, "28", 26, [["#a", 26], ["#b", 27]]))));""", [])
        self.assertIn("restart in each kitāb", muslim)
        self.assertIn("restart in each chapter", muwatta)
        self.assertNotIn("restart", bukhari)
        self.assertIn("#27", bukhari)
        self.assertIn("#28", bukhari)
        for build in JS:
            self.assertNotIn("numbering restarts per chapter", JS[build])

    def test_the_footer_and_attributes_are_translated(self):
        for js in JS.values():
            self.assertIn('["app", "foot"]', js)
            self.assertRegex(js, r"function translateDom\(root\) \{[^§]*?translateAttrs\(root\);")


if __name__ == "__main__":
    unittest.main()
