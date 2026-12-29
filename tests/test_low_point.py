"""A22: the page says who the chain low point is, and names the collector's shaykh only where the chain has its first man (both builds)."""
import json
import re
import sqlite3
import unittest

from test_arabic_help import translate
from test_arabic_sentences import tips
from test_middle_panel import JS, NODE, REPORT, ROOT, page_code, run_node

DB = ROOT / "explorer/explorer.db"
KINDS = ("shaykh", "first", "linked", "other")


def block(build):
    js = JS[build]
    return js[js.index("// A22: why a man"):js.index("// end A22\n")]


def code():
    return page_code() + block("static")


class LowPoint(unittest.TestCase):
    def test_both_builds_share_the_code(self):
        self.assertEqual(block("static"), block("web"))

    @NODE
    def test_who_the_low_point_is(self):
        got = run_node(code() + """
const start = [{ chain: 0, link: -1, kind: "start", names: ["X"] }], gap = [{ chain: 0, link: 0, kind: "gap", names: ["X"] }];
console.log(JSON.stringify([lowPlace([], [[1, 2, 3]], 1), lowPlace(null, [[1, 2, 3]], 1), lowPlace(gap, [[1, 2, 3]], 1), lowPlace(start, [[1, 2, 3]], 1),
  lowPlace(start, [[null, 1, 2, 3]], 1), lowPlace([], [[2, 1, 3]], 1), lowPlace([], [[2, null, 1, 3]], 1),
  lowPlace(start, [[1, 2], [1, 3]], 1), lowPlace(start, [[1, 2], [4, 1]], 1), lowPlace([], [[1, null, 3, 4], [null, 1, 2]], 1)]));""", 0)
        self.assertEqual(got, ["shaykh", "shaykh", "shaykh", "first", "linked", "other", "other", "shaykh", "first", "linked"])

    @NODE
    def test_the_shaykh_is_named_only_where_he_can_be_meant(self):
        got = run_node(code() + 'console.log(JSON.stringify(Object.keys(LOW_WHY).map((k) => [k, lowBadge(k), lowNote(k)])));', 0)
        self.assertEqual([g[0] for g in got], list(KINDS))
        for kind, badge, note in got:
            for html in (badge, note):
                self.assertEqual("the collector's shaykh by construction" in html, kind == "shaykh")
                self.assertIn("not a judgement on him", html)
        for js in JS.values():  # nowhere else, except the Arabic keys
            self.assertEqual(js[:js.index("const AR_UI = {")].count("collector's shaykh by construction"), 1)
            self.assertNotIn("extracted, collector's shaykh first", js)

    @NODE
    @unittest.skipUnless(DB.exists(), "needs explorer/build_index.py")
    def test_the_count_over_all_scored_hadiths(self):
        con = sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True)
        marks = {}
        for b, p, c, i, k in con.execute("SELECT book, pos, chain, link, kind FROM middle_names"):
            marks.setdefault((b, p), []).append({"chain": c, "link": i, "kind": k, "names": []})
        rows = [[marks.get((b, p), []), json.loads(c), uid] for b, p, c, uid in
                con.execute("SELECT book, pos, chains, bottleneck FROM units WHERE bottleneck IS NOT NULL")]
        con.close()
        got = run_node(code() + """
const n = {};
for (const u of JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"))) { const k = lowPlace(...u); n[k] = (n[k] || 0) + 1; }
console.log(JSON.stringify(n));""", rows)
        self.assertEqual(sum(got.values()), len(rows))
        self.assertEqual(got, {"shaykh": 53420, "first": 5129, "linked": 1352, "other": 941})

    def test_the_number_on_the_page_is_the_report_s(self):
        n = REPORT["scored hadiths that use: start"]
        for js in JS.values():
            self.assertEqual(js.count(f"but {n:,} scored hadiths of the Six Books and Musnad Aḥmad use a chain that starts after him (audit B19)"), 2)

    @NODE
    def test_every_wording_has_an_arabic_form(self):
        whys = re.findall(r'^  \w+: "(.*)",$', block("web"), re.M)
        self.assertEqual(len(whys), 4)
        for build in JS:
            got = translate(build, [f"(lowest cumulative reliability; {w})" for w in whys]) + tips(build, [f"Lowest cumulative reliability in the chain: {w} (audit B4)." for w in whys])
            self.assertEqual(len(set(got)), 8)
            for ar in got:
                self.assertRegex(ar or "", "[\u0621-\u064a]")
                self.assertNotRegex(ar, "[A-Za-z]{3}")


if __name__ == "__main__":
    unittest.main()
