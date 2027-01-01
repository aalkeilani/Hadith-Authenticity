"""B23, B27, B32, B39, B44: one-word given names such as «الأسود» that go to a wrong man of that name (tools/audits/given_names.py)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "audits"))
import given_names as T  # noqa: E402

REPORT = json.loads((T.DOCS / "given_names.json").read_text(encoding="utf-8"))
LINES = [json.loads(line) for line in (T.DOCS / "given_names_units.jsonl").read_text(encoding="utf-8").splitlines()]
LINKS = {(r["book"], r["pos"], w[0], w[1]): w[2:] for r in LINES for w in r["wrong"]}
TABLE = T.read_table()


class TestRules(unittest.TestCase):
    def test_what_fits_a_rule(self):
        for rule, name, expected in (("", "زيد", True), ("زيد|عمر", "عمر", True), ("هشام", "هشام بن حسان", False), ("هشام*", "هشام بن حسان", True),
                                     ("^", "^", True), ("^", "زيد", False), ("زيد", "$", False)):
            self.assertEqual(T.fits(rule, name), expected, (rule, name))

    def test_the_men_beside_a_link(self):
        chain = [["إبراهيم", 1, False], ["الأسود", 2, False]]
        self.assertEqual((T.beside(chain, 0), T.beside(chain, 1)), (("^", "الاسود"), ("ابراهيم", "$")))

    def test_only_open_links_of_a_listed_pair(self):
        chain = [["ايوب", 7, False], ["ايوب", 7, False], ["ايوب", 7, True], ["ايوب", None, False], ["ايوب", 8, False], ["ابو عوانه", 9, False]]
        units = [{"book": "b", "pos": 0, "chains": [chain, [["ابو عوانه", 9, False]]]}]
        found = T.find(units, lambda w: (w,), {("ايوب", 7), ("ابو عوانه", 9)}, {("b", 0, 0, 1)})
        self.assertEqual(set(found), {("b", 0, 0, 0), ("b", 0, 1, 0)})          # B11 asks «أبو عوانة» after the first link

    def test_generations(self):
        self.assertEqual(T.generations_after(0, 1, [9, 5], [None, None]), 4)
        self.assertEqual(T.generations_after(0, 1, [9, None], [200, 100]), 4)
        self.assertIsNone(T.generations_after(0, 1, [9, None], [200, None]))


class TestJudge(unittest.TestCase):
    CHAINS = [[["شعبة", 1, False], ["الحكم", 7, False]], [["الحكم", 7, False]], [["زيد", 1, False], ["الحكم", 7, False]]]
    FOUND = {("b", p, 0, len(c) - 1): ("الحكم", c) for p, c in enumerate(CHAINS)}

    def test_the_first_line_that_fits_counts(self):
        table = {("الحكم", 7): [("^", "", "", 1, "right", None), ("شعبه", "", "", 1, "namesake", 9), ("", "", "", 1, "open", None)]}
        self.assertEqual(list(T.judge(self.FOUND, table).values()), [("namesake", 9), ("right", None), ("open", None)])

    def test_the_table_must_fit_the_data(self):
        rest = ("", "", "", 3, "open", None)
        for lines in ([("^", "", "", 1, "right", None)], [(*rest[:3], 2, *rest[4:])], [rest, ("زيد", "", "", 1, "right", None)]):
            with self.assertRaises(ValueError):
                T.judge(self.FOUND, {("الحكم", 7): lines})

    def test_bad_lines_are_refused(self):
        good = "الحكم\t7\tشعبه\t\t\t2\tnamesake\t9"
        for lines in ([good, good], [good.replace("\t9", "\t7")], [good.replace("namesake", "right")], [good.replace("namesake\t9", "?\t")]):
            with tempfile.TemporaryDirectory() as d:
                path = Path(d) / "t.tsv"
                path.write_text("\n".join(["\t".join(T.FIELDS), *lines]) + "\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    T.read_table(path)


class TestDelivered(unittest.TestCase):
    def test_counts(self):
        self.assertEqual((REPORT["listed"], REPORT["total"]), (18659, {"links": 9934, "hadiths": 8472, "scored": 6940}))
        self.assertEqual(REPORT["verdicts"], {"name": 127, "namesake": 9807, "open": 160, "right": 7819, "unread": 746})
        lines = [line for rules in TABLE.values() for line in rules]
        self.assertEqual({v: sum(line[3] for line in lines if line[4] == v) for v in REPORT["verdicts"]}, REPORT["verdicts"])
        self.assertEqual((len(LINES), len(LINKS)), (REPORT["total"]["hadiths"], REPORT["total"]["links"]))
        self.assertEqual(sum(w[1] is not None for w in LINKS.values()), REPORT["likely row"])

    def test_no_earlier_file_has_them(self):
        self.assertEqual(set(LINKS) & (T.marked(T.EARLIER) | set(T.pl.read_table()) | T.his_entry()), set())

    def test_known_cases(self):
        for key, likely in ((("ahmad", 25173, 0, 3), 504),             # Ibrahim from al-Aswad: b. Yazid
                            (("bukhari", 6278, 0, 2), 1336),           # Shu'ba from al-Hakam: b. 'Utayba
                            (("nasai", 1022, 0, 5), 9154),             # 'Alqama from Ibn Mas'ud: b. Qays
                            (("abudawud", 5047, 0, 3), 9380),          # Hisham from Muhammad: Ibn Sirin
                            (("tirmidhi", 703, 0, 3), 5038),           # Tirmidhi says himself: Ibn Abi Layla
                            (("ahmad", 8837, 0, 2), None)):            # Hammad from Muhammad: Ibn Sirin or Ibn Ziyad
            self.assertEqual(LINKS[key][1:], [likely, ["namesake"]], key)
        for key, likely in ((("ahmad", 178, 0, 0), 9637),              # Ahmad from Yahya: al-Qattan, not Ibn Ma'in
                            (("bukhari", 843, 0, 2), 9645),            # Shayban from Yahya: Ibn Abi Kathir
                            (("bukhari", 233, 0, 0), 463),             # Bukhari from Isma'il from Malik: Ibn Abi Uways
                            (("bukhari", 3077, 0, 2), 446),            # Isma'il from Qays: Ibn Abi Khalid
                            (("nasai", 2387, 0, 1), 439),              # 'Ali b. Hujr from Isma'il: Ibn Ja'far
                            (("ibn_hibban", 1378, 0, 2), 8711),        # Khalid from Khalid al-Hadhdha': al-Tahhan
                            (("ibn_hibban", 2205, 0, 4), 5837),        # Nafi' from Ibn 'Umar: his client
                            (("nasai", 2641, 0, 1), 2355)):            # 'Abda from Suwayd: b. 'Amr, not b. Nasr
            self.assertEqual(LINKS[key][1:], [likely, ["namesake"]], key)
        self.assertNotIn(("ibn_hibban", 1378, 0, 3), LINKS)            # the second Khalid is al-Hadhdha' himself
        self.assertNotIn(("tirmidhi", 622, 0, 2), LINKS)               # here al-Hasan is b. 'Umara
        self.assertNotIn(("ahmad", 8154, 0, 0), LINKS)                 # Ahmad's own teacher al-Aswad is Shadhan

    def test_the_two_sufyans_and_the_hishams(self):
        for key, likely in ((("darimi", 1012, 0, 1), 8880),            # al-Firyabi from Sufyan: al-Thawri
                            (("ahmad", 1051, 0, 0), 8880),             # the text has Waki' and 'Abd al-Rahman before him
                            (("ahmad", 1874, 0, 0), 8883),             # Ahmad himself heard Sufyan: Ibn 'Uyayna
                            (("ibn_khuzayma", 915, 0, 1), 8883),       # al-Makhzumi from Sufyan: Ibn 'Uyayna
                            (("ahmad", 7751, 0, 1), 2156),             # Yazid from Sufyan from al-Zuhri: b. Husayn
                            (("darimi", 1273, 0, 1), 6022),            # Hisham from Qatada: al-Dastuwa'i
                            (("ahmad", 1208, 0, 1), 6013),             # Hisham from Muhammad: b. Hassan, from Ibn Sirin
                            (("bukhari", 4869, 0, 3), 6017),           # Shu'ba from Hisham from Anas: his grandson
                            (("ibn_hibban", 5343, 0, 4), 2072)):       # Ibn 'Ajlan from Sa'id: al-Maqburi
            self.assertEqual(LINKS[key][1:], [likely, ["namesake"]], key)
        for key in (("nasai", 2970, 0, 2),                             # Yahya b. Adam, but the text says Ibn 'Uyayna
                    ("ahmad", 163, 0, 0),                              # Ahmad's own teacher
                    ("ahmad", 7111, 0, 2)):                            # al-Zuhri from Sa'id: b. al-Musayyab
            self.assertNotIn(key, LINKS)
        aisha = [w for w in LINKS.values() if w[1] == 8417 and w[2] == ["name"]]
        self.assertEqual((len(aisha), {w[0].split()[0] for w in aisha}), (47, {"عائشه"}))

    def test_a_father_who_is_a_stranger(self):
        fathers = {k: w for k, w in LINKS.items() if w[2] == ["name"] and w[0].split()[0] in ("ابيه", "أبيه")}
        self.assertEqual({w[0].split()[0] for w in fathers.values()}, {"ابيه"})
        self.assertEqual((len(fathers), fathers["ahmad", 16209, 0, 3][1]), (32, 8899))          # Iyas from his father: Salama b. al-Akwa'
        self.assertEqual({line[4] for line in TABLE["ابيه", 6624]}, {"right"})                    # Abu Bakr b. 'Abd al-Rahman is the father there

    def test_ali_yazid_ata_asim_and_hajjaj(self):                                  # B39
        for key, likely in ((("bukhari", 139, 0, 0), 3960),            # Bukhari's teacher 'Ali from Sufyan: Ibn al-Madini
                            (("ahmad", 8659, 0, 0), 9160),             # Ahmad's 'Ali from Warqa': b. Hafs
                            (("ahmad", 24925, 0, 0), 9164),            # 'Ali from Khalid: b. 'Asim
                            (("bukhari", 1869, 0, 2), 3983),           # 'Ali from Yahya: Ibn al-Mubarak
                            (("ibn_hibban", 5950, 0, 1), 3908),        # the corrected text says b. Hujr
                            (("bukhari", 10, 0, 2), 9661),             # al-Layth from Yazid: b. Abi Habib
                            (("ahmad", 1208, 0, 0), 6423),             # Ahmad's Yazid: b. Harun
                            (("bukhari", 1111, 0, 3), 9811),           # Ibn Jurayj from 'Ata' from 'Ubayd: b. Abi Rabah
                            (("bukhari", 6169, 0, 2), 9064),           # 'Asim from Abu 'Uthman: al-Ahwal
                            (("ahmad", 15404, 0, 2), 2646),            # 'Asim from Ibn 'Amir: b. 'Ubayd Allah
                            (("ahmad", 136, 0, 0), 10035),             # Ahmad's Hajjaj from al-Layth: al-A'war
                            (("bukhari", 713, 0, 0), 1057),            # Bukhari's Hajjaj: b. al-Minhal
                            (("nasai", 882, 0, 2), 1054)):             # Ibn 'Ulayya from Hajjaj from Abu al-Zubayr: al-Sawwaf
            self.assertEqual(LINKS[key][1:], [likely, ["namesake"]], key)
        self.assertEqual(LINKS["bukhari", 6411, 0, 0][1:], [None, ["namesake"]])  # not Ibn al-Madini either
        for key in (("abudawud", 2423, 0, 0),                          # here Yazid is b. Zuray', though the chain lacks his student
                    ("ahmad", 14062, 0, 0),                            # the text has Nasr b. Bab before Hajjaj: b. Arta'a
                    ("ahmad", 912, 0, 3), ("darimi", 2923, 0, 4), ("nasai", 1052, 0, 1)):
            self.assertNotIn(key, LINKS)

    def test_the_rest_of_sufyan_and_hisham_and_the_usual_rows(self):               # B44
        for key, likely in ((("muslim", 88, 0, 0), 8880),        # the text has Ibn Mahdi before Sufyan: al-Thawri
                            (("muslim", 47, 0, 4), 2164),              # Ibn al-Mubarak's companion Sufyan b. 'Abd al-Malik
                            (("nasai", 2279, 0, 1), 2155),             # Humayd b. Mas'ada's teacher Sufyan b. Habib
                            (("nasai", 3940, 0, 2), 2156),             # Muhammad b. Yazid from Sufyan from al-Zuhri: b. Husayn
                            (("nasai", 4636, 0, 3), 6021),             # Hisham from Ibn Abi Nu'm: b. 'A'idh
                            (("muslim", 2113, 0, 1), 6022),            # Hisham from Yahya: al-Dastuwa'i
                            (("darimi", 474, 0, 1), 6013),             # Hisham on Muhammad b. Sirin: b. Hassan
                            (("bukhari", 121, 0, 0), 1057),            # Bukhari's own teacher Hajjaj: b. al-Minhal
                            (("darimi", 863, 0, 0), 1057),             # al-Darimi's too
                            (("abudawud", 1012, 0, 0), 1059),          # Abu Dawud's: b. Yusuf
                            (("bukhari", 3961, 0, 1), 6394),           # Yazid from Salama b. al-Akwa': b. Abi 'Ubayd
                            (("bukhari", 500, 0, 2), 6379),            # al-Darawardi from Yazid: b. al-Had
                            (("bukhari", 6074, 0, 4), 3836),           # Sharik from 'Ata': b. Yasar
                            (("ahmad", 11594, 0, 4), 3835),            # al-Zuhri from 'Ata': b. Yazid al-Laythi
                            (("darimi", 2092, 0, 3), 3840)):           # the text says «not Ibn Abi Rabah»
            self.assertEqual(LINKS[key][1:], [likely, ["namesake"]], key)
        self.assertEqual(LINKS["bukhari", 2083, 0, 0][1:], [None, ["namesake"]])       # b. Yusuf or b. Sulayman: the scholars differ
        self.assertEqual(LINKS["ibn_hibban", 6376, 0, 4][1:], [8993, ["name"]])         # «Sufyan» is a misprint for Shaqiq
        self.assertEqual(LINKS["ibn_hibban", 7393, 0, 3][1:], [660, ["name"]])          # «Yazid» is a misprint for Burayd
        for key in (("muslim", 200, 0, 0), ("bukhari", 2005, 0, 0),    # Ibn Abi 'Umar and al-Humaydi heard Ibn 'Uyayna
                    ("bukhari", 228, 0, 1), ("nasai", 399, 0, 3),      # the scholars differ: open
                    ("ahmad", 377, 0, 1), ("abudawud", 4120, 0, 0)):   # Hisham from his father; al-A'war behind two dropped students
            self.assertNotIn(key, LINKS)
        self.assertNotIn("unread", {line[4] for pair in (("سفيان", 8883), ("هشام", 9596)) for line in TABLE[pair]})

    def test_ali_on_a_row_of_somebody_else(self):
        rows = {2565, 4160, 8085, 8088, 9123, 9152, 9214, 9722, 9807}
        self.assertEqual({line[5] for row in rows for line in TABLE["علي", row]}, {3954, 3983})
        self.assertEqual({line[4] for row in rows for line in TABLE["علي", row]}, {"name"})


if __name__ == "__main__":
    unittest.main()
