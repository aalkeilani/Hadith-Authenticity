"""B13: links bound by words that name nobody («رجل», «رجل من الأنصار», «ذلك»).  All eleven books, read-only over data/.

The binder (fusion_v49e10.py) looks every written name up by its words, also where the chain reader took «a man» or «that»
for a name.  It then finds a row whose heading happens to hold the word: «عن رجل من الصحابة», «وليس بشيء».

    python tools/audits/written_names.py --work DIR --workers 12         (about 5 minutes, needs numpy and scipy)
    python tools/audits/no_name.py DIR/written_names.jsonl [--write] [--sample N --seed S]

--write fills docs/proposals/no_name.json (counts) and no_name_units.jsonl, one line per hadith as in wrong_bindings_units.jsonl:
{"book", "pos", "wrong": [[chain, link, written words, null, ["nobody"]], ...]}.  No likely man is known.  Links that B10,
B11 or B12 mark are left out and counted.  --sample prints N random links of each of the two groups with their chain.

The word lists are closed: a phrase counts only if every word of it is known here.  A phrase that holds a name
(«رجل يقال له ديسم», «من سمع أبا هريرة») is not judged: the row could belong to that name.  They are counted as «names someone».
Eight links where the row could be the unnamed man (`COULD_BE`) or is his entry (`HIS_ENTRY`) are not marked either.
B15 (phrase_links.py) judges the phrases that hold a name."""
import argparse
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "proposals"
FOLD = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ى": "ي", "ة": "ه"})

# Somebody whom the text does not name.
PERSON = set("رجل رجلا الرجل رجال شيخ امراه امراتين اعرابي الاعرابي صاحب احد احدا احدهما بعض بعضهم عده جماعه نفر ناس اناس مخبر محدث فلان غيره "
             "غلام خادم مؤذن مكاتب عامل مصدق اثنان سبعه اصحابنا المسلمين الانصار الحي من".split())
# What may follow such a word: whose, from where, how many.  Tribes and towns are here, names of men are not.
AFTER = set("من له لي لهم لنا منهم واحد اخر سماه قد لم يسمه يسم كان مع "
            "اهل العلم البصره الكوفه المدينه الشام مصر الباديه بدر قباء الطائف واسط حمص دمشق نجران اهله "
            "اصحاب اصحابه اصحابنا قومه قومي الحي العرب الاعراب الانصار المهاجرين علمائهم عمومته بيته "
            "بني ثقيف مزينه قريش جهينه همدان عنزه بلحريش جذام مراد بجيله حضرموت حيه الطفاوه معافر فهم قشير هذيل القيس عبد "
            "بكر بن وائل ضمره عبس سليم هلال اسد سليط سدوس عامر سواءه زريق حارثه غفار تيم تميم سهم ليث حريش مازن نمير سلمه سالم الديل "
            "يربوع زهره هاشم الحارث كعب ساعده".split())
# No person at all: the chain reader took part of a sentence for a name.
THING = set("ذلك بذلك هذا بهذا هذه الذي كما فيما بها به عنه نفسه قبله انها انه ان او يعني بعد الم حديث حديثا الحديث بشيء شيء سنه ليله غسل خطبه قراءه "
            "قضاء الطريق طريق الصلاه الجمعه السمن بعير بيع امر وجه قتله وصف شهد بمني الحيره الرافقه المعني".split())
THINGS = {"هذا من", "هذا الحديث", "هذا الحديث من", "ذلك من", "حديثا من", "من ل", "في الصلاه", "في الصلاه شيء", "في الصلاه شئ", "ما نهي عنه", "كل شيء",
          "غير مره", "بهذا الاسناد", "في المسجد", "في القنوت"}
PAIRS = {"غير", "غير واحد"}                                        # «غير» was cut from «غير واحد»
# The row's own man belongs to the group and lived at the right time, so he could be the man the text does not name.  Not marked.
COULD_BE = {("رجل من سواءه بن عامر", 9618), ("رجل من بني سواءه بن عامر", 9618), ("شيخ من بني تميم", 4210),
            ("رجل من اهل المدينه", 9152), ("شيخ من اهل المدينه", 9152)}
# The row is the biographies' own entry for this unnamed person: «عطاء بن يسار … عن رجل من أهل مصر», «سويد بن غفلة عن مصدق النبي» (found in B15).  Not marked.
HIS_ENTRY = {("tirmidhi", 3298, 0, 5), ("ahmad", 26939, 0, 4), ("darimi", 1669, 0, 5)}
SOMEBODY_SAYS = {"قال", "قالت", "ي", "ف", "انه", "انها"}           # loose words the chain reader leaves at the end


def words(written):
    plain = re.sub("[\u064B-\u0670\u06D6-\u06ED\u0640]", "", written).translate(FOLD)
    return re.sub("[^ء-ي ]", " ", plain).split()


def no_name(written):
    """"person" (somebody, but not named), "thing" (no person at all) or None (a name, or not known here)."""
    ws = words(written)
    text = " ".join(ws)
    if text in THING or text in THINGS:
        return "thing"
    while len(ws) > 1 and ws[-1] in SOMEBODY_SAYS:
        ws = ws[:-1]
    if " ".join(ws) in PAIRS:
        return "person"
    if ws[:2] == ["غير", "واحد"]:
        ws = ["بعض", *ws[2:]]
    if ws[:1] == ["من"]:                                          # «عمن حدثه», cut to «من»; «من الأنصار» is something else
        return "person" if len(ws) == 1 else None
    if ws[:1] == ["اهل"]:
        return "person" if ws == ["اهل", "العلم"] or ws == ["اهل", "بيته"] else None
    return "person" if ws and ws[0] in PERSON and set(ws[1:]) <= AFTER else None


def holds_a_name(written):
    """The phrase opens like «a man», but goes on with words that this list does not know, mostly a name."""
    ws = words(written)
    return len(ws) > 1 and ws[0] in PERSON | {"غير"} and no_name(written) is None


def marked_before():
    """The links B10, B11 and B12 mark already: {(book, pos, chain, link)}."""
    return {(r["book"], r["pos"], w[0], w[1]) for name in ("wrong_bindings", "namesake_bindings", "kin_words")
            for r in map(json.loads, (DOCS / f"{name}_units.jsonl").read_text(encoding="utf-8").splitlines()) for w in r["wrong"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", type=Path)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--pairs", action="store_true", help="print every pair of phrase and row")
    ap.add_argument("--sample", type=int, default=0)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from provenance_sample import stored_json
    from wrong_bindings import scored_part
    saved = {}
    for name in ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json"):
        saved.update(stored_json(name)["units"])
    before = marked_before()
    count, rows, lines, found = defaultdict(Counter), defaultdict(Counter), [], defaultdict(list)
    for r in map(json.loads, args.names.open(encoding="utf-8")):
        book, pos, unit = r["book"], r["pos"], saved[r["book"]][r["pos"]]
        if [[uid for _, uid, _ in chain] for chain in r["chains"]] != unit["bound_chains"]:
            raise ValueError(f"{book} {pos}: the names do not fit the stored chains")
        marks, scored = [], False
        for c, chain in enumerate(r["chains"]):
            used = scored_part(chain) if unit["fused"] is not None else ()
            for i, (written, uid, clamped) in enumerate(chain):
                if clamped:
                    continue
                kind = no_name(written)
                if kind is None:
                    count[book]["names someone"] += uid is not None and (book, pos, c, i) not in before and holds_a_name(written)
                elif uid is None:
                    count[book]["unbound"] += 1
                elif (book, pos, c, i) in before:
                    count[book]["marked by B10, B11 or B12"] += 1
                elif (" ".join(words(written)), uid) in COULD_BE or (book, pos, c, i) in HIS_ENTRY:
                    count[book]["could be him"] += 1
                else:
                    count[book]["bound"] += 1
                    count[book][f"bound, {kind}"] += 1
                    rows[kind, " ".join(words(written))][uid] += 1
                    marks.append([c, i, " ".join(written.split()), None, ["nobody"]])
                    scored |= i in used
                    found[kind].append((book, pos, c, i, chain))
        if marks:
            lines.append({"book": book, "pos": pos, "wrong": marks})
            count[book]["units"] += 1
            count[book]["units scored"] += scored
    by_row = Counter()
    for c in rows.values():
        by_row.update(c)
    headers = [json.loads(line).get("header") or "" for line in
               (ROOT / "data" / "canonical" / "tahdhib_merged_v49ks.jsonl").read_text(encoding="utf-8").splitlines()]
    result = {"total": dict(sum(count.values(), Counter())), "books": {b: dict(c) for b, c in count.items()},
              "rows": [[u, n, " ".join(headers[u].split())[:70]] for u, n in by_row.most_common(12)],
              "words": {kind: {w: [sum(c.values()), c.most_common(3)] for (k, w), c in sorted(rows.items(), key=lambda kv: -sum(kv[1].values())) if k == kind}
                        for kind in ("person", "thing")}}
    print(json.dumps({k: result[k] for k in ("total", "books", "rows")}, ensure_ascii=False, indent=1))
    if args.pairs:
        for (kind, w), c in sorted(rows.items()):
            print(kind, w, dict(c))
    rng = random.Random(args.seed)
    for kind, links in sorted(found.items()):
        for book, pos, c, i, chain in rng.sample(links, min(args.sample, len(links))):
            print(f"{kind} {book}@{pos} -> {chain[i][1]} | {' '.join(headers[chain[i][1]].split())[:60]} |",
                  " < ".join(f"**{w}**" if k == i else w for k, (w, *_) in enumerate(chain)))
    if args.write:
        text = json.dumps(result, ensure_ascii=False, indent=1)
        (DOCS / "no_name.json").write_text(text + "\n", encoding="utf-8", newline="\n")
        (DOCS / "no_name_units.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in lines), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
