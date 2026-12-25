"""Smoke + integrity tests for the read-only Hadith Explorer.

Run:  python -m unittest discover -s tests -v
Stdlib only. Builds a fresh index into a temp dir from data/canonical.
"""
import gc
import json
import sqlite3
import sys
import tempfile
import threading
import unittest
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "explorer"))
import build_index  # noqa: E402


class ExplorerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.db = Path(cls.tmp.name) / "t.db"
        cls.stats = build_index.build(cls.db)
        cls.con = sqlite3.connect(cls.db)

    @classmethod
    def tearDownClass(cls):
        cls.con.close()
        cls.tmp.cleanup()

    def test_counts_match_canonical(self):
        # 11,047 narrator rows; 60,842 scored units (README / Item D).
        self.assertEqual(self.stats["narrators"], 11047)
        scored = self.con.execute("SELECT COUNT(*) FROM units WHERE fused IS NOT NULL").fetchone()[0]
        self.assertEqual(scored, 60842)

    def test_sidecar_joins_are_clean(self):
        self.assertEqual(self.stats["core_mismatch"], 0)
        self.assertEqual(self.stats["core_joined"], 60842)
        self.assertEqual(self.stats["interval_ambiguous"], 0)

    def test_intervals_bracket_point_score_mostly(self):
        # Joined MC intervals must sit around the point score they were
        # drawn for; a wrong join (e.g. keyed on Muslim's repeating
        # numbers) shows up as point scores far outside the band.
        rows = self.con.execute(
            "SELECT fused, s05, s95 FROM units WHERE s05 IS NOT NULL").fetchall()
        far = [r for r in rows if r[0] < r[1] - 0.1 or r[0] > r[2] + 0.1]
        self.assertLess(len(far) / len(rows), 0.01)

    def test_posteriors_keyed_not_positional(self):
        # Spot check: uid 3188 (al-Tinnisi) must carry its own posterior.
        p = json.loads((ROOT / "data/canonical/fit_pass1_ent19_posteriors.json").read_text(encoding="utf-8"))
        row = self.con.execute("SELECT entry, header, mem_mean FROM narrators WHERE uid=3188").fetchone()
        match = [x for x in p if x["entry"] == row[0] and x["header"][:20] == row[1][:20]]
        self.assertTrue(match)
        self.assertAlmostEqual(match[0]["mem_mean"], row[2])

    def test_chain_uids_resolve(self):
        n = self.con.execute("SELECT COUNT(*) FROM narrators").fetchone()[0]
        bad = self.con.execute("SELECT COUNT(*) FROM unit_narrators WHERE uid >= ? OR uid < 0", (n,)).fetchone()[0]
        self.assertEqual(bad, 0)

    def test_server_endpoints(self):
        import serve
        serve.DB_PATH = self.db
        srv = serve.ThreadingHTTPServer(("127.0.0.1", 0), serve.Handler)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        base = f"http://127.0.0.1:{srv.server_address[1]}"
        try:
            def get(p):
                with urllib.request.urlopen(base + p) as r:
                    return json.loads(r.read())
            self.assertEqual(len(get("/api/overview")["books"]), 11)
            u = get("/api/unit?book=muslim&num=2")
            self.assertGreater(len(u["matches"]), 1)  # per-kitab numbering
            self.assertEqual(get("/api/unit?book=bukhari&pos=0")["num_ascii"], "1")
            self.assertIn("teachers", get("/api/narrator?uid=3188"))
            self.assertTrue(get("/api/search?q=" + urllib.parse.quote("الزهري"))["results"])
            with urllib.request.urlopen(base + "/") as r:
                self.assertIn(b"Hadith Explorer", r.read())
            # A6: evidence card is self-contained (score, chains with critics' words, text)
            card = get("/api/card?book=bukhari&num=2")
            self.assertEqual(card["schema"], "hadith-explorer-card/2")
            self.assertEqual(card["permalink"], "#/hadith/bukhari/@1")
            self.assertTrue(card["chains"][0][0]["verdicts"])
            self.assertIn("not a sahih", card["note"])
            # B8: the badge follows the biographies, and the engine's mark is kept beside it
            n = get("/api/narrator?uid=5837")   # Nafi', marked by the engine
            self.assertEqual((n["is_sahabi"], n["companion_status"]), (1, "not_companion"))
            n = get("/api/narrator?uid=9186")   # Umar b. al-Khattab, not marked
            self.assertEqual((n["is_sahabi"], n["companion_status"]), (0, "companion_unmarked"))
            c = serve.card_narrator(5837)
            self.assertEqual((c["companion"], c["companion_engine_mark"]), (False, True))
            c = serve.card_narrator(9186)
            self.assertEqual((c["companion"], c["companion_engine_mark"]), (True, False))
            serve.db().close()
            serve._local.con = None
            # A5: calibration summary present; Taqrib shown as a held-out check only
            cal = json.loads(get("/api/overview")["meta"]["calibration"])
            self.assertTrue(cal["intervals"])
            self.assertLess(cal["taqrib"]["spearman_rank_vs_memory"], 0)
            # A3: search ignores harakat, hamza seats and ta marbuta on both sides
            hits = get("/api/text_search?q=" + urllib.parse.quote("إنما الأعمال بالنيات") + "&book=bukhari")["results"]
            self.assertTrue(any(r["num"] == "١" for r in hits))
            self.assertTrue(get("/api/search?q=" + urllib.parse.quote("إِبْرَاهِيم بن سعد"))["results"])
            # A2 corroboration: Bukhari 2 and Nasa'i 934 share matn cluster 21979
            c = get("/api/unit?book=bukhari&num=2")["cluster"]
            self.assertEqual(c["cluster"], 21979)
            self.assertEqual({(m["book"], m["num"]) for m in c["members"]}, {("bukhari", "٢"), ("nasai", "٩٣٤")})
            # R10: the rebuilt cluster (proposal), beside the stored one
            if (ROOT / "docs/proposals/clusters/clusters_candidate.jsonl").exists():
                p = get("/api/unit?book=bukhari&num=2")["proposed_cluster"]
                self.assertEqual({(m["book"], m["num"]) for m in p["members"]}, {("bukhari", "٢"), ("nasai", "٩٣٤")})
                self.assertEqual([m["book"] for m in p["members"] if m["is_self"]], ["bukhari"])
                self.assertIn("not canonical", get("/api/card?book=bukhari&num=2")["corroboration_proposal"]["status"])
            # A1 hop panel: one hop per adjacent pair of every chain
            m2 = get("/api/unit?book=muslim&num=2")
            for ch, hops in zip(m2["chains"], m2["hops"]):
                self.assertEqual(len(hops), max(len(ch) - 1, 0))
            # Track K candidate chain: Bukhari only, beside the canonical one
            if (ROOT / "docs/proposals/bukhari/bukhari_v2_chains.json").exists():
                b2 = get("/api/unit?book=bukhari&num=2")
                self.assertIsNotNone(b2["candidate"])
                self.assertEqual(len(b2["candidate"]["chains"][0]), len(b2["candidate"]["names"][0]))
                self.assertIn("missing_canon", b2["candidate"]["chain_check"])
                self.assertIsNone(get("/api/unit?book=muslim&num=2")["candidate"])
            # R8: Muslim positions 58 and 367 share the number 64; each has its own text
            a, b = (get(f"/api/unit?book=muslim&pos={p}") for p in (58, 367))
            self.assertEqual(a["num"], b["num"])
            self.assertNotEqual(a["body"], b["body"])
            self.assertEqual(b["text_note"], "other_hadith")
            self.assertIsNone(get("/api/unit?book=bukhari&pos=0")["text_note"])
            # R7 corrected text: matched by position, absent where nothing changed
            if (ROOT / "docs/proposals/ibnmajah/ibnmajah_recut_units.jsonl").exists():
                r = get("/api/unit?book=ibnmajah&pos=3054")["recut"]
                self.assertEqual(r["kinds"], ["pages_restored"])
                self.assertTrue(any(s[0] == "+" and "لنزعت معكم" in s[1] for s in r["segs"]))
                self.assertIsNone(get("/api/unit?book=ibnmajah&pos=0")["recut"])
                self.assertIsNone(get("/api/unit?book=bukhari&pos=0")["recut"])
                self.assertIsNone(r["scores"])
            # R12: Ibn Hibban's panel also carries both scores
            if (ROOT / "docs/proposals/ibn_hibban/ibn_hibban_recut_units.jsonl").exists():
                u = get("/api/unit?book=ibn_hibban&pos=1793")
                self.assertEqual(u["recut"]["scores"][0], u["fused"])
                self.assertLess(u["recut"]["scores"][1], 0.01)
                self.assertEqual([len(c[0]) for c in u["recut"]["names"]], [2, 7])
            # R15: Musnad Ahmad; hadith 8443 changes only through its section, 13349#2 has its text
            if (ROOT / "docs/proposals/ahmad/ahmad_recut_units.jsonl").exists():
                u = get("/api/unit?book=ahmad&num=8443")
                self.assertEqual((u["fused"], u["recut"]["kinds"], u["recut"]["segs"]), (None, ["section_only"], []))
                self.assertGreater(u["recut"]["scores"][1], 0.1)
                self.assertEqual([bool(x) for x in u["recut"]["sections"]], [False, True])
                self.assertTrue(get("/api/unit?book=ahmad&pos=13094")["body"])
            # R16: Muwatta @982 (the wounded) is stored under the times of prayer
            if (ROOT / "docs/proposals/muwatta/muwatta_recut_units.jsonl").exists():
                c = get("/api/unit?book=muwatta&pos=982")["chapter"]
                self.assertEqual(c["state"], "page_order")
                self.assertIn("الشهداء", build_index.ar_norm(c["chapter"]))
                card = get("/api/card?book=muwatta&pos=982")
                self.assertEqual(card["chapter_proposal"]["chapter"], c["chapter"])
                self.assertIsNone(get("/api/unit?book=ahmad&pos=0")["chapter"])
        finally:
            srv.shutdown()
            srv.server_close()
            # Each request thread holds its own database connection. Windows cannot
            # delete the temporary database until those connections are gone.
            t.join(10)
            for worker in threading.enumerate():
                if "process_request_thread" in worker.name:
                    worker.join(10)
            gc.collect()


class TestArabicUi(unittest.TestCase):
    def test_toggle_shipped_in_both_builds(self):
        # A8: the language toggle and the same translation table ship in both builds
        tables = []
        for build in ("static", "web"):
            html = (ROOT / "explorer" / build / "index.html").read_text(encoding="utf-8")
            js = (ROOT / "explorer" / build / "app.js").read_text(encoding="utf-8")
            self.assertIn('id="lang"', html)
            self.assertIn("function translateDom", js)
            a, b = js.index("const AR_UI = {"), js.index("let UI_LANG")
            tables.append(js[a:b])
        self.assertEqual(tables[0], tables[1])


class TestRecutPanel(unittest.TestCase):
    def test_segments(self):
        import recut_panel as R
        old = "ا ب ج د ه و " + "ز " * 30 + "ح ط ي ك ل م"
        new = "ا ب ج د ه و ح ط ي ك ل م ن س"
        segs = R.segments(old, new)
        self.assertEqual([s[0] for s in segs], ["=", "-", "=", "+"])
        self.assertEqual(segs[1][2], 30)
        self.assertEqual(len(segs[1][1].split()), R.OPENING)
        self.assertEqual(R.corrected(segs), new)

    def test_corrected_text_is_whole(self):
        # every shown text, put together again, is exactly the proposal's text
        import recut_panel as R
        for book in R.BOOKS:
            f = ROOT / "docs/proposals" / book / f"{book}_recut_units.jsonl"
            if not f.exists():
                continue
            want = {}
            with f.open(encoding="utf-8") as fh:
                for r in map(json.loads, fh):
                    if r["canonical_pos"] is not None and r["change"] != ["section_only"] and "body_new" in r and r["change"]:
                        want[r["canonical_pos"]] = " ".join(r["body_new"].split())
            got = {pos: R.corrected(segs) for pos, kinds, segs, *_ in R.rows(book) if kinds != ["section_only"]}
            self.assertEqual(got, want)

    def test_a_unit_that_does_not_come_back_is_not_packed(self):
        import recut_panel as R
        words = {0: list("ابتثجحخدذر"), 1: list("سشصضطظعغفق")}
        index = R.word_index(words)
        segs = [["=", "ا ب ت ث"], ["-", "ج ح خ د ذ ر", 6], ["+", "ك س ش ص ض ط ظ ع غ ف ل"]]
        packed = R.pack(0, segs, words, index)
        self.assertEqual(packed, [["=", 4], ["-", 6], ["+", "ك", [1, 0, 9], "ل"]])
        self.assertEqual(R.unpack(0, packed, words), segs)
        self.assertIs(R.pack(1, segs, words, index), segs)      # another unit's text

    @staticmethod
    def six_books_texts(book):
        """The texts by position as build_index stores them: the unit's own text (R8) where there is one."""
        own = build_index.own_texts()
        units = {u["idx"]: u.get("matn") or "" for u in build_index.read_jsonl(ROOT / "data/units/matn_units.jsonl")
                 if u["book"] == book}
        return [own.get((book, i), (units.get(i, ""), None))[0] for i in range(max(units) + 1)]

    def test_words_by_number(self):
        # R17: places where a stored text has five words or more, otherwise numbers, the most frequent word first
        import recut_panel as R
        words = {0: list("ابتثجح"), 1: list("سشص")}
        segs = [["=", "ن ن ا ب ت ث ج ح"], ["-", "س ش ص", 40], ["+", "ن"]]
        rows, table = R.number_words({7: [["k"], segs, None]}, words)
        self.assertEqual(rows, {7: [["k"], [["=", 0, 0, [0, 0, 6]], ["-", 40, 1, 2, 3], ["+", 0]], None]})
        self.assertEqual(table, list("نسشص"))

    def test_browser_gives_every_packed_unit_back(self):
        # the web build's own code, run by node on every packed unit (R12, R15, R17)
        import shutil
        import subprocess
        import recut_panel as R
        node = shutil.which("node")
        if not node:
            self.skipTest("needs node")
        js = (ROOT / "explorer/web/app.js").read_text(encoding="utf-8")
        code = js[js.index("function unpackRecut("):js.index("// end R12")] + """
const { book, texts, file, want } = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
const got = (p) => { const r = unpackRecut(book, +p, file, texts); return [r.kinds, r.segs, r.names, r.scores, r.sections]; };
const bad = Object.keys(want).filter((p) => JSON.stringify(got(p)) !== JSON.stringify(want[p]));
console.log(JSON.stringify([Object.keys(want).length, bad]));"""
        sources = {"ibn_hibban": "item6_units_ibn_hibban_prod.jsonl", "ahmad": "musnad_units.jsonl",
                   **{b: f"item6_units_{b}_prod.jsonl" for b in ("darimi", "ibn_khuzayma", "muwatta")}}
        self.assertEqual(set(sources), set(R.PACKED))
        self.assertEqual(set(R.PACKED) | set(R.NUMBERED), set(R.BOOKS))
        bodies = {book: [u.get("body") or "" for u in build_index.read_jsonl(ROOT / "data/units" / name)]
                  for book, name in sources.items()}
        bodies.update({book: self.six_books_texts(book) for book in R.NUMBERED})
        for book, stored in bodies.items():
            rows = {pos: r for pos, *r in R.rows(book)}
            if not rows:
                continue
            texts = [["", b] for b in stored]
            file = R.pack_book(book, rows, enumerate(stored))
            if book in R.PACKED:
                self.assertTrue(all(isinstance(s[1], int) for p in rows for s in file[p][1] if s[0] != "+"))
            else:       # R17: nothing is written out
                self.assertTrue(all(isinstance(x, (int, list)) for p in rows for s in file[p][1] for x in s[1:]))
            with tempfile.TemporaryDirectory() as d:
                (Path(d) / "t.js").write_text(code, encoding="utf-8")
                data = {"book": book, "texts": texts, "file": file, "want": rows}
                (Path(d) / "d.json").write_text(json.dumps(data), encoding="utf-8")
                out = subprocess.run([node, str(Path(d) / "t.js"), str(Path(d) / "d.json")], capture_output=True, text=True, check=True).stdout
            self.assertEqual(json.loads(out), [len(rows), []])

    def test_scores_are_shown_with_the_right_unit(self):
        # the score before is the stored score of that very unit
        import recut_panel as R
        for book, name in (("ibn_hibban", "item6_books_fused.json"), ("ahmad", "musnad_ahmad_scored_v4.json")):
            rows = list(R.rows(book))
            stored = json.loads((build_index.CANON / name).read_text(encoding="utf-8"))["units"][book]
            self.assertEqual([p for p, *_, sc, _ in rows if sc[0] != stored[p].get("fused")], [])
            # the panel says why a score moves: other names, or another Companion from the section
            self.assertEqual([p for p, _, _, names, sc, sec in rows if names is None and sec is None and sc[0] != sc[1]], [])
            self.assertEqual([p for p, kinds, segs, _, _, sec in rows if (kinds == ["section_only"]) != (not segs) or (not segs and not sec)], [])

    def test_scores_of_the_three_chapter_books(self):
        # R16: as above, but a unit without any score carries none
        import recut_panel as R
        stored = json.loads((build_index.CANON / "item6_books_fused.json").read_text(encoding="utf-8"))["units"]
        for book in ("darimi", "ibn_khuzayma", "muwatta"):
            rows = list(R.rows(book))
            self.assertEqual([p for p, *_, sc, _ in rows if (sc[0] if sc else None) != stored[book][p].get("fused")], [])
            self.assertEqual([p for p, _, _, names, sc, _ in rows if sc and names is None and sc[0] != sc[1]], [])
            self.assertEqual([p for p, kinds, *_ in rows if not kinds], [])

    def test_every_kind_has_a_label(self):
        import recut_panel as R
        js = (ROOT / "explorer/static/app.js").read_text(encoding="utf-8")
        a = js.index("const RECUT_KIND = {")
        labels = js[a:js.index("};", a)]
        for k in {k for b in R.BOOKS for _, kinds, *_ in R.rows(b) for k in kinds}:
            self.assertIn(f" {k}: ", labels)

    def test_same_panel_in_both_builds(self):
        parts = []
        for build in ("static", "web"):
            js = (ROOT / "explorer" / build / "app.js").read_text(encoding="utf-8")
            a = js.index("function recutScoreNote(")
            parts.append(js[a:js.index("// Track K: canonical chain", a)])
        self.assertEqual(parts[0], parts[1])


class TestChapterPanel(unittest.TestCase):
    """R16: the right chapter in al-Darimi, Ibn Khuzayma and the Muwatta."""

    @staticmethod
    def units(book):
        return [(u.get("section") or "", u.get("body") or "")
                for u in build_index.read_jsonl(ROOT / "data/units" / f"item6_units_{book}_prod.jsonl")]

    def test_counts_are_those_of_the_report(self):
        import chapter_panel as P
        from collections import Counter
        for book in P.BOOKS:
            stats = json.loads((ROOT / f"docs/proposals/{book}/{book}_recut_stats.json").read_text(encoding="utf-8"))
            got = list(P.rows(book, self.units(book)))
            self.assertEqual([r[0] for r in got], list(range(stats["units"])))
            state = Counter(r[1] for r in got)
            self.assertEqual({k: state[P.WRONG.get(k, k)] for k in stats["section"]}, stats["section"])
            self.assertEqual(state["note"], stats["editor_notes_stored_as_units"])
            self.assertEqual(state["title"], stats["units"] - stats["section_checked"] - state["note"])
            self.assertEqual([r[0] for r in got if (r[2] is not None) != (r[1] in P.WRONG.values())], [])

    def test_same_rules_as_the_recut(self):
        sys.path.insert(0, str(ROOT / "tools" / "recut"))
        import chapter_panel as P
        import chapter_recut as C
        for book in P.BOOKS:
            for _, body in self.units(book):
                want = "note" if C.NOTE.match(C.bare(body.split("\n")[0])) else "title" if C.kind(body) == "kitab" else None
                self.assertEqual(P.what(body), want, body[:60])

    def test_browser_gives_every_chapter_back(self):
        import shutil
        import subprocess
        import chapter_panel as P
        node = shutil.which("node")
        if not node:
            self.skipTest("needs node")
        js = (ROOT / "explorer/web/app.js").read_text(encoding="utf-8")
        code = js[js.index("const CHAPTER_STATES"):js.index("async function chapterOf(")] + """
const { file, texts, want } = JSON.parse(require("fs").readFileSync(process.argv[2], "utf8"));
const bad = want.filter(([p, state, chapter, sure]) => { const c = unpackChapter(file, p, texts); return c.state !== state || c.chapter !== chapter || c.sure !== !!sure; });
console.log(JSON.stringify([want.length, bad.map((r) => r[0])]));"""
        for book in P.BOOKS:
            units = self.units(book)
            got = list(P.rows(book, units))
            with tempfile.TemporaryDirectory() as d:
                (Path(d) / "t.js").write_text(code, encoding="utf-8")
                (Path(d) / "d.json").write_text(json.dumps({"file": P.pack(got, units), "texts": units, "want": got}), encoding="utf-8")
                out = subprocess.run([node, str(Path(d) / "t.js"), str(Path(d) / "d.json")], capture_output=True, text=True, check=True).stdout
            self.assertEqual(json.loads(out), [len(units), []])

    def test_same_panel_in_both_builds_with_every_state(self):
        import chapter_panel as P
        parts = []
        for build in ("static", "web"):
            js = (ROOT / "explorer" / build / "app.js").read_text(encoding="utf-8")
            parts.append(js[js.index("const CHAPTER_WHY = {"):js.index("// end R16\n")])
        self.assertEqual(parts[0], parts[1])
        for state in P.STATES[1:]:
            self.assertIn(f" {state}: ", parts[0])
        self.assertIn(json.dumps(list(P.STATES)), js)


class TestUnitTexts(unittest.TestCase):
    """R8: the Text box shows the unit's own hadith."""

    @staticmethod
    def letters(s):
        import re
        for a, b in (("[إأآٱ]", "ا"), ("ى", "ي"), ("ة", "ه"), ("ؤ", "و"), ("ئ", "ي"), ("[^\u0621-\u063A\u0641-\u064A]", "")):
            s = re.sub(a, b, s)
        return s

    def test_every_muslim_text_is_in_its_own_record(self):
        f = ROOT / "docs/proposals/muslim/muslim_recut_units.jsonl"
        texts = {r["idx"]: r["matn"] for r in build_index.read_jsonl(ROOT / "data/units/matn_units.jsonl") if r["book"] == "muslim"}
        stored = dict(texts)
        texts.update({pos: t for (book, pos), (t, _) in build_index.own_texts().items() if book == "muslim"})
        own = {r["canonical_pos"]: self.letters(r["body_new"]) for r in build_index.read_jsonl(f) if r["canonical_pos"] is not None}
        self.assertEqual(sorted(own), sorted(texts))
        self.assertEqual([k for k in own if self.letters(texts[k]) not in own[k]], [])
        self.assertGreater(sum(self.letters(stored[k]) not in own[k] for k in own), 4000)   # the check can fail

    def test_end_at(self):
        sys.path.insert(0, str(ROOT / "tools" / "recut"))
        from unit_texts import end_at
        self.assertEqual(end_at('قال "انما الاعمال". (٢) وحدثنا', "قال انما الأعمال"), 'قال "انما الاعمال". ')
        with self.assertRaises(ValueError):
            end_at("حدثنا زيد", "حدثنا عمرو")

    def test_same_note_in_both_builds(self):
        parts = []
        for build in ("static", "web"):
            js = (ROOT / "explorer" / build / "app.js").read_text(encoding="utf-8")
            a = js.index("const TEXT_NOTE = {")
            parts.append(js[a:js.index("\n}\n", a)])
            self.assertNotIn("Text box above often shows", js)
        self.assertEqual(parts[0], parts[1])


class TestProposedClusters(unittest.TestCase):
    """R10: the rebuilt clusters beside the stored ones."""

    def test_every_member_is_matched_by_position_and_number(self):
        import cluster_panel
        import re
        rows = list(build_index.read_jsonl(cluster_panel.FILE))
        con = sqlite3.connect(":memory:")
        con.executescript(re.sub(r"CREATE INDEX.*", "", build_index.SCHEMA))
        # units exactly as the files list them; Ahmad's continuation rows keep their own positions
        for name in ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json"):
            for book, us in json.loads((build_index.CANON / name).read_text(encoding="utf-8"))["units"].items():
                con.executemany("INSERT INTO units (book, pos, num, seq) VALUES (?,?,?,?)",
                                [(book, i, str(u.get("num")), u.get("seq")) for i, u in enumerate(us)])
        got = cluster_panel.add(con)
        self.assertEqual(got["prop_clusters_left_out"], 0)
        self.assertEqual(got["prop_clusters"], len(rows))
        self.assertEqual(got["prop_members"], sum(len(c["members"]) for c in rows))
        self.assertGreater(got["prop_members_suspect"], 0)
        # a wrong position must be refused, not shown
        bad = json.loads(json.dumps(rows[0]))
        bad["members"][0]["pos"] += 1
        con.executescript("DELETE FROM prop_clusters; DELETE FROM prop_members;")
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "c.jsonl"
            f.write_text(json.dumps(bad), encoding="utf-8")
            self.assertEqual(cluster_panel.add(con, f), {"prop_clusters": 0, "prop_members": 0,
                                                         "prop_members_suspect": 0, "prop_clusters_left_out": 1})
        con.close()

    def test_same_panel_in_both_builds(self):
        parts = []
        for build in ("static", "web"):
            js = (ROOT / "explorer" / build / "app.js").read_text(encoding="utf-8")
            parts.append(js[js.index("function sameGroup("):js.index("// end R10")])
        self.assertEqual(parts[0], parts[1])


class TestCompanionBadge(unittest.TestCase):
    """B8: the badge comes from the B7 audit, not from the engine's mark."""

    def index(self, rows):
        con = sqlite3.connect(":memory:")
        con.execute("CREATE TABLE narrators (uid INTEGER, is_sahabi INTEGER, header TEXT, companion_status TEXT)")
        con.executemany("INSERT INTO narrators VALUES (?,?,?,NULL)", rows)
        return con

    def test_every_listed_row_fits_the_narrator_table(self):
        import companion_panel as P
        table = list(build_index.read_jsonl(build_index.CANON / "tahdhib_merged_v49ks.jsonl"))
        con = self.index([(i, int(bool(r.get("is_sahabi"))), r["header"]) for i, r in enumerate(table)])
        got = P.add(con)
        self.assertEqual(got["companion_rows_left_out"], 0)
        self.assertEqual(got["companion_rows"], sum(1 for _ in build_index.read_jsonl(P.FILE)))
        # no narrator keeps the engine's mark without a verdict beside it
        self.assertEqual(con.execute("SELECT COUNT(*) FROM narrators WHERE is_sahabi=1 AND companion_status IS NULL").fetchone()[0], 0)
        audit = json.loads((ROOT / "docs/proposals/companion_flag.json").read_text(encoding="utf-8"))["flagged_by_verdict"]
        self.assertEqual(got["companion_status_not_companion"], audit["not"])
        self.assertEqual(got["companion_status_not_a_person"], audit["no narrator"])
        con.close()

    def test_a_line_that_does_not_fit_is_refused(self):
        import companion_panel as P
        con = self.index([(0, 1, "زيد بن ثابت"), (1, 0, "نافع"), (2, 1, "أنس")])
        lines = [{"uid": 0, "flag": True, "verdict": "companion", "header": "زيد"},
                 {"uid": 1, "flag": True, "verdict": "not", "header": "نافع"},        # the mark differs
                 {"uid": 2, "flag": True, "verdict": "not", "header": "سالم"},        # another man
                 {"uid": 9, "flag": True, "verdict": "not", "header": "سالم"}]        # no such row
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "r.jsonl"
            f.write_text("\n".join(map(json.dumps, lines)), encoding="utf-8")
            got = P.add(con, f)
        self.assertEqual((got["companion_rows"], got["companion_rows_left_out"]), (1, 3))
        self.assertEqual([r[0] for r in con.execute("SELECT companion_status FROM narrators ORDER BY uid")], ["companion", None, None])
        con.close()

    def test_same_badge_in_both_builds(self):
        import companion_panel as P
        parts = []
        for build in ("static", "web"):
            js = (ROOT / "explorer" / build / "app.js").read_text(encoding="utf-8")
            parts.append(js[js.index("const COMPANION = {"):js.index("// end B8")])
            self.assertNotIn("n.is_sahabi)", js[: js.index("async function cardNarrator") if build == "web" else None])
        self.assertEqual(parts[0], parts[1])
        for code in P.STATUS.values():
            self.assertIn(f"\n  {code}: [", parts[0])


class TestBottleneckLabel(unittest.TestCase):
    def test_relabelled_in_both_builds(self):
        # A9: no visible "weakest link" label; the costliest hop is marked
        for build in ("static", "web"):
            html = (ROOT / "explorer" / build / "index.html").read_text(encoding="utf-8")
            js = (ROOT / "explorer" / build / "app.js").read_text(encoding="utf-8")
            self.assertIn("Chain low points", html)
            self.assertNotIn("Weakest link", html)
            self.assertIn("costliest hop", js)
            visible = js[: js.index("const AR_UI = {")].replace("weakest_link", "")
            self.assertNotIn("eakest link", visible)


class TestUnscoredCensus(unittest.TestCase):
    def test_chain_reasons(self):
        # B5: the restated fuse_unit chain-use rule
        sys.path.insert(0, str(ROOT / "tools" / "audits"))
        import unscored_census as U
        self.assertEqual(U.chain_reason([1]), "one_name")
        self.assertEqual(U.chain_reason([1, 2, None]), "companion_end_unbound")
        self.assertEqual(U.chain_reason([1, None, 3]), "gap_inside")
        self.assertEqual(U.chain_reason([None, None, None, 4, 5]), "suffix_under_half")
        self.assertEqual(U.chain_reason([None, 5, 5]), "degenerate")
        self.assertEqual(U.chain_reason([None, 4, 5]), "rule_passes")
        self.assertEqual(U.unit_reason({"balagha": True, "bound_chains": []}), "balagha")
        self.assertEqual(U.unit_reason({"bound_chains": [[1, None], [1, None, 3]]}), "mixed")


class TestLauncher(unittest.TestCase):
    def test_launchers_present(self):
        # A7: both launchers ship; the shell one parses and prints its help
        import shutil
        import subprocess
        sh, ps = ROOT / "run_demo.sh", ROOT / "run_demo.ps1"
        self.assertTrue(sh.exists() and ps.exists())
        self.assertIn("-Rebuild", ps.read_text(encoding="utf-8"))
        # On Windows "bash" may be WSL without access to this drive; only then is
        # the shell launcher skipped. Anywhere bash can read it, it must work.
        if shutil.which("bash") and subprocess.run(
                ["bash", "-c", 'test -r "$1"', "_", str(sh)], capture_output=True).returncode == 0:
            r = subprocess.run(["bash", str(sh), "--help"], capture_output=True, text=True)
            self.assertEqual(r.returncode, 0)
            self.assertIn("--rebuild", r.stdout)


if __name__ == "__main__":
    unittest.main()
