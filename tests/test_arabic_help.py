"""A18: the page «How to read this» in Arabic, and paragraphs that stay in one language (both builds)."""
import html
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JS = {b: (ROOT / "explorer" / b / "app.js").read_text(encoding="utf-8") for b in ("static", "web")}
NODE = unittest.skipUnless(shutil.which("node"), "needs node")
HOP = ("P_link, fidelity and honesty are the engine's Layer-3 edge parameters (ent20h). Where there is no Layer-3 edge, the engine scores "
       "the hop from an era gate and tadlis tier instead.\n    ")


def about(build):
    return re.search(r"function viewAbout\(\) \{.*?\n\}\n", JS[build], re.S).group(0)


def rule(build):
    return re.search(r"// A18: a label inside.*?// end A18", JS[build], re.S).group(0)


def about_texts():
    body = re.search(r"`(.*)`", about("web"), re.S).group(1)
    return [html.unescape(t) for t in re.split(r"<[^>]+>", body) if t.strip()]


def translator(build):
    js = JS[build]
    return js[js.index("const AR_UI = {"):js.index("let UI_LANG")] + js[js.index("function trText("):js.index("function translateDom(")]


def run_node(code, data):
    with tempfile.TemporaryDirectory() as d:
        script, payload = Path(d) / "t.js", Path(d) / "d.json"
        script.write_text(code, encoding="utf-8")
        payload.write_text(json.dumps(data), encoding="utf-8")
        out = subprocess.run(["node", str(script), str(payload)], capture_output=True, check=True).stdout
    return json.loads(out.decode("utf-8"))


def translate(build, texts):
    return run_node(translator(build) + """
const d = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
console.log(JSON.stringify(d.map(trText)));""", texts)


class ArabicHelp(unittest.TestCase):
    def test_both_builds_share_the_page_and_the_rule(self):
        self.assertEqual(about("static"), about("web"))
        self.assertEqual(rule("static"), rule("web"))
        for js in JS.values():
            self.assertIn("inEnglishParagraph(w.currentNode.parentElement) ? null : trText(v)", js)

    @NODE
    def test_every_text_on_the_page_has_an_arabic_version(self):
        texts = about_texts()
        self.assertGreater(len(texts), 20)
        for build in JS:
            for en, ar in zip(texts, translate(build, texts)):
                with self.subTest(build=build, en=en[:50]):
                    self.assertRegex(ar or "", "[\u0621-\u064a]")

    @NODE
    def test_the_numbers_are_the_same_in_both_languages(self):
        words = {"Bukhari 1": "الأول", "one link in four": "أربعة", "one mark in fifteen": "خمس عشرة"}
        texts = about_texts()
        for en, ar in zip(texts, translate("web", texts)):
            for k, v in words.items():
                if k in en:
                    self.assertIn(v, ar)
            digits = lambda s: sorted(re.findall(r"[A-Z]?\d+%?", s.replace("Bukhari 1's", "")))
            with self.subTest(en=en[:50]):
                self.assertEqual(digits(en), digits(ar))

    @NODE
    def test_the_costliest_hop_is_named_as_in_the_table(self):
        tag, name, one, some, none = translate("web", [
            "costliest hop ×0.50", "costliest hop",
            HOP + "The costliest hop is the one whose own factor (P_link × fidelity × honesty) is lowest.",
            HOP + "The costliest hop is the one whose own factor (P_link × fidelity × honesty) is lowest; 2 hop(s) without Layer-3 values are not compared.",
            HOP + "No hop here has Layer-3 values, so no costliest hop is marked."])
        self.assertEqual(tag, name + " ×0.50")
        self.assertIn(name, one)
        self.assertIn(name, some)
        self.assertTrue(some.endswith("وعددها 2."))
        self.assertRegex(none, "[\u0621-\u064a]")
        self.assertEqual(len({one, some, none}), 3)

    @NODE
    def test_a_label_in_an_english_paragraph_stays_english(self):
        # a paragraph is given by its own text nodes; the label is in an element inside it
        cases = [[": a sentence that nobody has translated yet."], [": a sentence", "that nobody has translated yet."],
                 ["The stored score still uses marked links."], [" · 49.1%"], ["جملة عربية"], [" (P_link) "]]
        got = run_node(translator("web") + """
const d = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
const label = (texts) => ({ closest: () => ({ childNodes: texts.map((t) => ({ nodeType: 3, nodeValue: t })) }) });
const alone = { closest: () => null }, self = { childNodes: [{ nodeType: 3, nodeValue: "one two three four" }] };
self.closest = () => self;
console.log(JSON.stringify([...d.map((t) => inEnglishParagraph(label(t))), inEnglishParagraph(alone), inEnglishParagraph(self)]));""", cases)
        self.assertEqual(got, [True, True, False, False, False, False, False, False])


if __name__ == "__main__":
    unittest.main()
