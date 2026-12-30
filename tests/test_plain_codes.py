"""A20: plain words for the engine's codes (readings, scope, graph provenance) in both builds."""
import json
import re
import unittest

from test_arabic_help import JS, NODE, ROOT, run_node, translate
from test_arabic_sentences import tips
from test_short_panel import build_index  # noqa: F401  (puts explorer/ on the path)
from table_pack import unpack_verdicts

DATA = ROOT / "explorer" / "web" / "data"
UNRECORDED = {"POS_MID", "NEG_SEVERE"}  # no document or script says what they mean
ESC = "const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/\"/g, '&quot;');\n"


def block(build):
    return re.search(r"// A20: plain words.*?// end A20\n", JS[build], re.S).group(0)


def run(expr, data=()):
    return run_node(ESC + block("web") + f"""
const d = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
console.log(JSON.stringify({expr}));""", list(data))


def used_codes():
    readings, scopes = set(), set()
    for groups in unpack_verdicts(json.loads((DATA / "verdicts.json").read_text(encoding="utf-8"))):
        for g in groups or []:
            readings.update(g[2])
            scopes.add(g[3])
    return readings, scopes, set(json.loads((DATA / "edges.json").read_text(encoding="utf-8"))["provs"])


class PlainCodes(unittest.TestCase):
    def test_both_builds_share_the_code(self):
        self.assertEqual(block("static"), block("web"))

    @NODE
    @unittest.skipUnless((DATA / "verdicts.json").exists(), "needs explorer/export_static.py")
    def test_every_code_in_the_data_has_plain_words_or_is_known_to_have_none(self):
        tables = run("[READING, SCOPE, PROV].map(Object.keys)")
        for used, table in zip(used_codes(), tables):
            self.assertEqual(used - set(table) - UNRECORDED, set())
        self.assertFalse(UNRECORDED & set(tables[0]))

    @NODE
    def test_labels_and_meanings_are_arabic_on_the_arabic_page(self):
        rows = run("[READING, SCOPE, PROV].flatMap((t) => Object.entries(t).map(([k, v]) => [k, ...v]))")
        self.assertEqual(len({r[1] for r in rows}), len(rows))  # no two codes share a label
        for build in JS:
            labels = translate(build, [r[1] for r in rows])
            titles = tips(build, [f"{r[2]} · {r[0]}" for r in rows])
            self.assertEqual(len(set(labels)), len(rows))
            for (code, *_), label, title in zip(rows, labels, titles):
                with self.subTest(build=build, code=code):
                    self.assertRegex(label or "", "[\u0621-\u064a]")
                    self.assertNotRegex(label, "[A-Za-z]")
                    self.assertTrue(title.endswith(" · " + code))
                    self.assertNotRegex(title[:-len(code)], "[A-Za-z]")

    @NODE
    def test_the_code_is_in_the_tooltip_and_an_unknown_code_stays(self):
        known, unknown, odd, none, several = run(
            '[codeTag(READING, "JARH"), codeTag(READING, "POS_MID"), codeTag(READING, "toString"), codeTags(READING, []), codeTags(READING, ["JARH", "JARH"])]')
        self.assertRegex(known, r'title="[^"]+ · JARH">clear criticism<')
        self.assertEqual(unknown, '<bdi dir="ltr">POS_MID</bdi>')
        self.assertIn("toString", odd)
        self.assertIn("—", none)
        self.assertEqual(several, known + " · " + known)

    @NODE
    def test_scope_names_the_teacher(self):
        with_name, without = run('[scopeHtml("PAIR", d[0]), scopeHtml("PAIR", null)]', ["الزهري <x>"])
        self.assertIn('<span class="ar" dir="rtl">الزهري &lt;x></span>', with_name)
        self.assertTrue(without.endswith("with one teacher</span>"))

    @NODE
    def test_graph_tooltips(self):
        self.assertEqual(run('[provTip("list_resolved"), provTip("new_code"), provTip(null)]'), ["found on a second search · list_resolved", "new_code", ""])

    def test_no_view_prints_a_raw_code(self):
        for build, js in JS.items():
            with self.subTest(build=build):
                for old in ('esc(h.graph_prov.join', 'esc(g.scope_kind)', 'esc(g[3])', '"></i> ${k}</span>', "esc(d.prov"):
                    self.assertNotIn(old, js)
        self.assertNotIn("<td>${esc(u.book)}</td>", JS["static"])


if __name__ == "__main__":
    unittest.main()
