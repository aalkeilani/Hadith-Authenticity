"""K1b part 1: the hand-read gold chains for draws #1-30 of seed 2027.

Each entry: (num, [(name as written, uid or None), ...], confidence, note).
Uids were looked up by exact header-core prefix (see README), not by bind.py.
    BUKHARI_TEXT=/tmp/bukhari.txt python3 tools/bukhari/gold_k1b_part1.py
appends to bukhari_gold_dev2.jsonl / bukhari_gold_heldout2.jsonl.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sample_gold import GOLD, draw  # noqa: E402

NO_HUMAYD = "Humayd b. Abd al-Rahman b. Awf al-Zuhri has no own row (8163 is a mubham fragment)."
NO_HUDHAYFA = "Hudhayfa b. al-Yaman has no clean row: 1076 is his entry's tail merged with al-Bariqi's header."
NO_RAFI = "Rafi b. Khadij exists only as cross-reference fragments (8096, 8167)."
G = {
    "3658": ([("أبو اليمان", 1342), ("شعيب", 2438), ("الزهري", 9437), ("حميد بن عبد الرحمن بن عوف", None), ("أبو هريرة", 7302)], "high", NO_HUMAYD),
    "3831": ([("إسماعيل", 463), ("أخي", 3220), ("سليمان", 8908), ("يحيى بن سعيد", 6241), ("عبد الرحمن بن القاسم", 9762), ("القاسم بن محمد", 4558), ("عائشة", 8417)], "high", "Ismail = Ibn Abi Uways (row 463 has no siglum); his brother = Abu Bakr Abd al-Hamid."),
    "6624": ([("مسدد", 9492), ("سفيان", 8883), ("سمي", 8942), ("أبو صالح", 1702), ("أبو هريرة", 7302)], "high", "Sufyan read as Ibn Uyayna (Musaddad from Sufyan, Sumayy's student)."),
    "2937": ([("أبو الوليد", 6024), ("همام", 6041), ("قتادة", 2398), ("أنس", 574)], "high", "Second route via Muhammad b. Sinan omitted."),
    "7076": ([("عمر بن حفص", 9185), ("أبي", 1312), ("الأعمش", 2282), ("شقيق", 8993), ("عبد الله", 9114)], "high", ""),
    "3070": ([("محمد بن يوسف", 9456), ("سفيان", 8880), ("الأعمش", 2282), ("أبو وائل", 8993), ("حذيفة", None)], "high", "Sufyan of al-Firyabi read as al-Thawri. " + NO_HUDHAYFA),
    "5908": ([("مسلم", 5447), ("جرير", 8651), ("قتادة", 2398), ("أنس", 574)], "high", "Jarir = Ibn Hazim (Muslim b. Ibrahim from Jarir from Qatada)."),
    "2329": ([("يحيى بن يحيى", 9656), ("مالك", 9459), ("إسحاق بن عبد الله", 374), ("أنس بن مالك", 574)], "high", ""),
    "3146": ([("محمد بن العلاء", 5133), ("أبو أسامة", 1364), ("بريد بن عبد الله", 660), ("أبو بردة", 6593), ("أبو موسى", 9722)], "high", ""),
    "2752": ([("علي بن عبد الله", 3960), ("سفيان", 8883), ("يحيى", 6241), ("عمرة", 8426), ("عائشة", 8417)], "high", ""),
    "4310": ([("محمد بن العلاء", 5133), ("أبو أسامة", 1364), ("بريد بن عبد الله", 660), ("أبو بردة", 6593), ("أبو موسى", 9722)], "high", ""),
    "5770": ([("عبد الله بن محمد", 3076), ("هشام بن يوسف", 6030), ("معمر", 5613), ("الزهري", 9437), ("أبو سلمة", 6869), ("أبو هريرة", 7302)], "high", ""),
    "981": ([("محمد", None), ("عمر بن حفص", 9185), ("أبي", 1312), ("عاصم", 9064), ("حفصة", 8349), ("أم عطية", 8475)], "medium", "Muhmal «محمد» (al-Bukhari's shaykh) left unidentified."),
    "5896": ([("معلى بن أسد", 5606), ("وهيب", 6192), ("أيوب", 9823), ("محمد بن سيرين", 9380), ("أنس", 574)], "high", ""),
    "701": ([("محمد بن بشار", 4780), ("يحيى", 9637), ("شعبة", 2432), ("أبو التياح", 6351), ("أنس", 574)], "high", ""),
    "3384": ([("عبد الله", 3076), ("وهب", 6179), ("أبي", 8651), ("يونس", 6533), ("الزهري", 9437), ("سالم", 8803), ("ابن عمر", 3482)], "medium", "Muhmal «عبد الله» read as al-Musnadi; Ibn Umar row 3482 carries a known data defect."),
    "2047": ([("سعيد بن عفير", 8865), ("الليث", 4727), ("عبد الرحمن بن خالد", 3291), ("ابن شهاب", 9437), ("علي بن الحسين", 9159), ("صفية", 8405)], "high", "Second route omitted."),
    "1651": ([("يعقوب بن إبراهيم", 6442), ("ابن علية", 423), ("أيوب", 9823), ("نافع", 5837), ("ابن عمر", 3482)], "high", "Mawquf report about Ibn Umar."),
    "2871": ([("محمد بن أبي بكر", 9348), ("فضيل بن سليمان", 4505), ("أبو حازم", 8893), ("عبد الله بن أبي قتادة", 3034), ("أبيه", 7146)], "high", ""),
    "1475": ([("مسدد", 9492), ("يحيى بن سعيد", 9637), ("خثيم بن عراك", 1565), ("أبي", 3798), ("أبو هريرة", 7302)], "high", ""),
    "2293": ([("أبو نعيم", 4483), ("مسعر", 9494), ("عمرو بن عامر", 4203), ("أنس", 574)], "high", ""),
    "6748": ([("قتيبة", 4584), ("الليث", 4727), ("ابن شهاب", 9437), ("ابن المسيب", 8870), ("أبو هريرة", 7302)], "high", ""),
    "7110": ([("علي بن عبد الله", 3960), ("سفيان", 8883), ("إسرائيل أبو موسى", 406), ("الحسن", 8664), ("أبو بكرة", 5914)], "high", ""),
    "3447": ([("محمد بن يوسف", 9456), ("سفيان", 8880), ("المغيرة بن النعمان", 9533), ("سعيد بن جبير", 8832), ("ابن عباس", 9106)], "high", ""),
    "2618": ([("يحيى بن قزعة", 6293), ("مالك", 9459), ("أبو حازم", 8893), ("سهل بن سعد", 2322)], "high", ""),
    "5537": ([("عبيد الله بن موسى", 3639), ("حنظلة", 8704), ("سالم", 8803), ("ابن عمر", 3482)], "high", ""),
    "3159": ([("يحيى بن بكير", 6258), ("مالك", 9459), ("إسحاق بن عبد الله", 374), ("أنس بن مالك", 574)], "high", ""),
    "5502": ([("قبيصة", 4578), ("سفيان", 8880), ("أبيه", 8867), ("عباية بن رفاعة", 2762), ("رافع بن خديج", None)], "high", NO_RAFI),
    "139": ([("إسحاق بن إبراهيم الحنظلي", 344), ("عبد الرزاق", 3463), ("معمر", 5613), ("همام بن منبه", 6039), ("أبو هريرة", 7302)], "high", ""),
    "4745": ([("آدم", 312), ("شعبة", 2432), ("منصور", 9541), ("سعيد بن جبير", 8832), ("ابن عباس", 9106)], "high", "Mawquf: Ibn Abbas's own tafsir."),
}


def main():
    rows, _ = draw()
    split = {k: sp for k, sp, _ in rows}
    first30 = [k for k, _, _ in rows[:30]]
    assert set(first30) == set(G), set(first30) ^ set(G)
    out = {"dev": [], "heldout": []}
    for k in first30:
        chain, conf, note = G[k]
        out[split[k]].append({"status": "DRAFT - needs human verification", "book": "bukhari", "num": k,
                              "part": "K1b-1", "seed": 2027, "names": [n for n, _ in chain],
                              "uids": [u for _, u in chain], "confidence": conf, "note": note})
    for sp, recs in out.items():
        path = GOLD / f"bukhari_gold_{sp}2.jsonl"
        with open(path, "w", encoding="utf-8") as fh:
            for r in recs:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(sp, len(recs), path.name)


if __name__ == "__main__":
    main()
