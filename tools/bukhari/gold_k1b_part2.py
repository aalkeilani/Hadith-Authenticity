"""K1b part 2: the hand-read gold chains for draws #31-60 of seed 2027.

Same format as gold_k1b_part1.py; uids by exact header-core prefix lookup.
    BUKHARI_TEXT=/tmp/bukhari.txt python3 tools/bukhari/gold_k1b_part2.py
rewrites bukhari_gold_dev2.jsonl / bukhari_gold_heldout2.jsonl with both parts.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sample_gold import GOLD, draw  # noqa: E402
import gold_k1b_part1  # noqa: E402

ISM_JAFAR = "Ismail b. Jafar has no clean row: merged header 439 ends with his name; fragment 440 lists him with his brothers. 439 chosen, low confidence."
G = {
    "1608": ([("عمرو بن علي", 4218), ("يحيى بن سعيد", 9637), ("عبيد الله بن الأخنس", 3590), ("ابن أبي مليكة", 2970), ("ابن عباس", 9106)], "high", ""),
    "1412": ([("ابن نمير", 5014), ("أبي", 3144), ("إسماعيل", 446), ("قيس", 9309), ("جرير بن عبد الله", 879)], "high", "Ismail = Ibn Abi Khalid (row 446 has no siglum)."),
    "6600": ([("علي بن عبد الله", 3960), ("حرمي بن عمارة", 1099), ("شعبة", 2432), ("معبد بن خالد", 5582), ("حارثة بن وهب", 1003)], "high", "Rows 1099 and 1003 carry no siglum."),
    "569": ([("عبدان", 9713), ("عبد الله", 9723), ("يونس", 6533), ("الزهري", 9437), ("سالم", 8803), ("عبد الله", 3482)], "high", "Abd Allah = Ibn al-Mubarak, then Ibn Umar."),
    "6917": ([("أحمد بن صالح", 9830), ("ابن وهب", 3164), ("يونس", 6533), ("ابن شهاب", 9437), ("ابن المسيب", 8870), ("أبو هريرة", 7302)], "high", "Co-narrator Abu Salama omitted. Ahmad b. Salih al-Misri's row 9830 has no siglum."),
    "5643": ([("إبراهيم بن المنذر", 271), ("محمد بن فليح", 5146), ("أبي", 4517), ("هلال بن علي", 6059), ("عطاء بن يسار", 3836), ("أبو هريرة", 7302)], "high", ""),
    "2500": ([("محمد بن عبد الله بن المثنى", 5006), ("أبي", 3065), ("ثمامة بن عبد الله بن أنس", 822), ("أنس", 574)], "high", "Abu Bakr is the subject of the report, not a narrator."),
    "1128": ([("عبد الله بن محمد", 3076), ("هشام", 6030), ("معمر", 5613), ("الزهري", 9437), ("سالم", 8803), ("أبيه", 3482)], "high", "Second route via Mahmud omitted."),
    "614": ([("محمد", 4936), ("عبد الوهاب", 3577), ("خالد الحذاء", 1548), ("أبو قلابة", 2871), ("أنس بن مالك", 574)], "medium", "Muhmal «محمد» read as Ibn Salam."),
    "1723": ([("سهل بن بكار", 8945), ("وهيب", 6192), ("أيوب", 9823), ("أبو قلابة", 2871), ("أنس", 574)], "high", ""),
    "1969": ([("عبد الله بن أبي شيبة", 3537), ("أبو أسامة", 1364), ("هشام بن عروة", 9596), ("فاطمة", 8439), ("أسماء بنت أبي بكر", 11021)], "medium", "Asma's backbone row 8585 header is merged with Umm Sulaym; synthesis row 11021 is the clean one."),
    "3590": ([("عبد الله", None), ("أبو عاصم", 9046), ("سعدان بن بشر", 2033), ("أبو مجاهد", 2029), ("محل بن خليفة", 5363), ("عدي", 9806)], "medium", "Muhmal «عبد الله» left unidentified."),
    "6187": ([("عياش بن الوليد", 4368), ("عبد الأعلى", 9733), ("معمر", 5613), ("الزهري", 9437), ("أبو سلمة", 6869), ("أبو هريرة", 7302)], "high", ""),
    "7120": ([("عبد الله بن سعيد الكندي", 2889), ("عقبة بن خالد", 3858), ("عبيد الله", 3623), ("خبيب بن عبد الرحمن", 1564), ("حفص بن عاصم", 1294), ("أبو هريرة", 7302)], "high", ""),
    "3598": ([("محمد بن كثير", 9430), ("سفيان", 8880), ("الأعمش", 2282), ("زيد بن وهب", 1956), ("ابن مسعود", 9114)], "high", ""),
    "4088": ([("قتيبة", 4584), ("عبد العزيز", 2810), ("أبو حازم", 8893), ("سهل بن سعد", 2322)], "high", "Abd al-Aziz = Ibn Abi Hazim, from his father."),
    "4581": ([("عمر بن حفص", 9185), ("أبي", 1312), ("الأعمش", 2282), ("إبراهيم", 8601), ("الأسود", 504)], "high", "Report of al-Aswad's circle; Hudhayfa speaks in the matn."),
    "5374": ([("مسلم", 5447), ("وهيب", 6192), ("منصور", 5689), ("أمه", 8406), ("عائشة", 8417)], "high", "Mansur b. Safiyya, from his mother Safiyya bt. Shayba."),
    "6973": ([("محمد بن كثير", 9430), ("سفيان", 8880), ("هشام", 9596), ("عروة", 9148), ("زينب ابنة أم سلمة", 8380), ("أم سلمة", 8477)], "high", ""),
    "728": ([("أحمد بن أبي رجاء", None), ("معاوية بن عمرو", 5576), ("زائدة بن قدامة", 1824), ("حميد الطويل", 1419), ("أنس", 574)], "high", "Ahmad b. Abi Raja al-Harawi has no own row (73 is a cross-reference)."),
    "4234": ([("عبد الله بن يوسف", 3188), ("الليث", 4727), ("سعيد", 2072), ("أبو هريرة", 7302)], "high", ""),
    "7431": ([("عمرو بن عون", 4222), ("خالد", 8711), ("إسماعيل", 446), ("قيس", 9309), ("جرير", 879)], "high", "Co-narrator Hushaym omitted."),
    "1617": ([("محمد", None), ("سريج بن النعمان", 1998), ("فليح", 4517), ("نافع", 5837), ("ابن عمر", 3482)], "medium", "Muhmal «محمد» left unidentified."),
    "7239": ([("مسدد", 9492), ("أبو الأحوص", 8958), ("أشعث", 529), ("الأسود بن يزيد", 504), ("عائشة", 8417)], "high", "Ashath b. Abi al-Shatha row 529 has no siglum."),
    "891": ([("عبد الله بن يوسف", 3188), ("مالك", 9459), ("سمي", 8942), ("أبو صالح السمان", 1702), ("أبو هريرة", 7302)], "high", ""),
    "4188": ([("آدم", 312), ("شعبة", 2432), ("عبد العزيز بن صهيب", 3491), ("أنس بن مالك", 574)], "high", ""),
    "2961": ([("قتيبة", 4584), ("إسماعيل بن جعفر", 439), ("حميد", 1419), ("أنس", 574)], "low", ISM_JAFAR),
    "3106": ([("عبد الله بن يوسف", 3188), ("مالك", 9459), ("أبو الزناد", 2847), ("الأعرج", 9128), ("أبو هريرة", 7302)], "high", ""),
    "5955": ([("الحميدي", 2863), ("سفيان", 8883), ("الأعمش", 2282), ("مسلم", 5458), ("مسروق", 9493), ("عبد الله", 9114)], "high", "Muslim = Abu al-Duha; the isnad continues through Masruq after a narrative clause."),
    "2296": ([("مسلم بن إبراهيم", 5447), ("شعبة", 2432), ("محمد بن جحادة", 4802), ("أبو حازم", 8891), ("أبو هريرة", 7302)], "high", "Abu Hazim here is Salman al-Ashjai, not Salama b. Dinar."),
}


def main():
    rows, _ = draw()
    split = {k: sp for k, sp, _ in rows}
    second = [k for k, _, _ in rows[30:60]]
    assert set(second) == set(G), set(second) ^ set(G)
    out = {"dev": [], "heldout": []}
    for part, table, keys in (("K1b-1", gold_k1b_part1.G, [k for k, _, _ in rows[:30]]), ("K1b-2", G, second)):
        for k in keys:
            chain, conf, note = table[k]
            out[split[k]].append({"status": "DRAFT - needs human verification", "book": "bukhari", "num": k,
                                  "part": part, "seed": 2027, "names": [n for n, _ in chain],
                                  "uids": [u for _, u in chain], "confidence": conf, "note": note})
    for sp, recs in out.items():
        path = GOLD / f"bukhari_gold_{sp}2.jsonl"
        with open(path, "w", encoding="utf-8") as fh:
            for r in recs:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(sp, len(recs), path.name)


if __name__ == "__main__":
    main()
