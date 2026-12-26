"""B7: is the Companion flag (`is_sahabi`) right, and what set it?  Read-only.

Each row is judged from two texts, never from a grade the engine is tuned on:
  * Ibn Hajar's Taqrib entry, when the linked entry really is the same man;
  * the opening of the row's own Tahdhib biography (before its teacher list).
The verdicts are 'companion', 'disputed' (saw the Prophet, lived in his time, or
his Companionship is contested), 'not' and 'unknown'.

  python tools/audits/companion_flag.py [--write]

Stdlib only. Needs data/canonical, data/artifacts and engine/ (the engine's own
reader and phrase list are loaded read-only, so the trace uses what set the flag).
The effect on chains is in companion_effect.py.
"""
from __future__ import annotations

import argparse
import collections
import importlib.util
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "data" / "artifacts"
TABLE = ROOT / "data" / "canonical" / "tahdhib_merged_v49ks.jsonl"
OUT = ROOT / "docs" / "proposals" / "companion_flag.json"
ROWS_OUT = ROOT / "docs" / "proposals" / "companion_flag_rows.jsonl"
SEARCHED = 2000        # the engine looks for its phrases in this many letters
LAST_COMPANION = 120   # AH; the last Companion died about 110
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
PROPHET = r"(?:النبي|رسول الله|النبى)"

# Statements about the man himself. Checked in this order: denied, disputed, companion.
DENIED = re.compile(
    r"(?:ليس(?:ت)?|لا (?:تصح|يصح|تثبت|يثبت|تعرف|يعرف)|لم (?:تصح|يصح|تثبت|يثبت)) (?:له |لها )?صحب"
    # «he erred who claimed ...» denies only what follows: it must be the Companionship itself (B9)
    r"|(?:وهم|أخطأ|غلط|يصب) من (?:(?:زعم|قال|ذكر)(?: [أإ]نه?)?(?: له| لها)? (?:صحبة|صحابي|رؤية|أدرك النبي|ولد في)"
    r"|(?:ذكره|ذكرها|عده|عدها|جعله|جعلها|عد) (?:(?:في|من) الصحابة|صحابي))")
# Someone else's claim, reported without agreeing to it. It counts only if the Tahdhib says the same.
REPORTED = re.compile(
    r"(?<!و)قال (?:ابن|أبو) \w+ (?:له|لها) صحبة|معدود في الصحابة|صحابي وقيل بل ثقة|له صحبة إلا أن الإسناد|فعلى هذا فله صحبة")
DISPUTED = re.compile(
    r"مختلف في (?:صحبت|وجوده)|اختلف في صحبت|في صحبته|في صحبتها|(?:يقال|قيل)(?: إن| أن|:)? (?:له|لها) (?:صحبة|رؤية)"
    r"|له رؤية|لها رؤية|مخضرم|أدرك الجاهلية|أدرك زمان|أدرك " + PROPHET +
    r"|ولد(?:ت)? (?:في|على) (?:حياة|عهد|زمن|زمان)|(?:ذكره|ذكرها|عده|عدّه|فعدّ) .{0,40}في الصحابة|لم يره|(?:يقال|قيل)(?: إنه| انه)? صحابي")
COMPANION = re.compile(
    r"(?<!ابن )(?<!والد )(?<!أبوه )(?:ال)?صحابي(?:ة|ان)?(?![\w])|(?:له|لها)(?: ولأ\w+| ولابن\w*| ولجده)* صحب[ةه](?!\w)"
    r"|(?:من|عداده في|معدود في) (?:كبار |صغار |فضلاء |مشاهير )?(?:الصحابة|مسلمة الفتح|السابقين)|أم المؤمنين|سبط رسول الله|أحد العشرة"
    r"|(?:أسلم|أسلمت) (?:يوم|عام|قبل|قديما|عند)|المشهود لهم بالجنة|(?:شهد|شهدت) (?:بدرا|أحدا|الحديبية|بيعة الرضوان|الخندق)"
    r"|(?:صاحب|خادم|مولى|مولاة|عم|عمة|زوج|بنت|حب|مؤذن|شاعر) " + PROPHET +
    r"|من (?:صغار |كبار |فضلاء )?أصحاب " + PROPHET + r"|(?:وفد|قدم) على " + PROPHET + r"|هاجر إلى " + PROPHET)
# A statement in a clause that opens like this is about a relative, patron or teacher.
OTHER = re.compile(r"(?:^|\s)و?(?:ل?جد[هى]?|جده|جدته|جدها|أبوه|أبوها|أبيه|أبيها|والده|والد|والدة|أمه|أمها|عمه|أخوه|أخته|أخو|أخي|أخت|ابن|بن|مولى|مولاة|رضيع|مكاتب"
                   r"|كاتب|غلام|سمع|سماع|يسمع|إلا|جماعة|لقي|أدرك|رجل|زوج|امرأة|عن)\s")
STRICT = re.compile(r"أم المؤمنين|" + PROPHET + r"$|من .*الصحابة")   # names that often stand after such words
# Generations after the Successors' elders: such a man met no-one but Companions at most.
LATER = re.compile(r"من (?:كبار |صغار |أواسط |رؤوس )?(?:الطبقة )?(?:الثالثة|الرابعة|الخامسة|السادسة|السابعة|الثامنة|التاسعة|العاشرة|الحادية|الثانية عشر)")
# Read by hand: Companions beyond dispute whose entries never use one of the words above.
HAND = {2015: "Sa'd b. 'Ubada", 8809: "Sabra b. Ma'bad", 9099: "Ibn al-Zubayr", 9186: "'Umar", 9530: "al-Mughira b. Shu'ba",
        9798: "'Uthman", 9829: "Abu Bakr",
        # B9: judged before from a namesake, or not matched to their own entry because of a spelling
        586: "Aws b. Abi Aws (Hudhayfa)", 1467: "Huwaytib b. 'Abd al-'Uzza", 4649: "Qays b. al-Nu'man al-Sakuni",
        5422: "Mazida b. Jabir al-'Abdi", 9028: "Abu Umama al-Bahili", 9748: "'Abd al-Rahman b. Abi Bakr"}
HAND_NOT = {4710: "Kinana, client of Safiyya: Taqrib «مقبول ... من الثالثة»"}
HAND_DISPUTED = {1570: "Kharasha b. al-Hurr: only Abu Dawud's word; al-'Ijli has him among the Successors (Taqrib 1707)"}
RELATIVE = re.compile(r"^\s*و?(?:جده|جدته|جدها|أبوه|أبوها|والده|أمه|أمها|عمه|أخوه|أخته|ابنه)\s|(?:^|\s)عن (?:رجل|امرأة|أبيه|جده)\s")
GRADE = re.compile(r"ثقة|صدوق|مقبول|مستور|مجهول|ضعيف|متروك|لين الحديث|لا يعرف|لا بأس به|كذاب|متهم|مقبولة")


def read_jsonl(path: Path) -> list:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


@lru_cache(1)
def engine_reader():
    """engine/extract13.py: its book reader and SAHABI_RE, the phrases that set the flag."""
    spec = importlib.util.spec_from_file_location("extract13", ROOT / "engine" / "extract13.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def non_narrator_rows() -> dict:
    """uid -> class, for the rows B3 found to be lists or prefaces, not people."""
    audit = json.loads((ROOT / "docs" / "proposals" / "front_matter_rows_audit.json").read_text(encoding="utf-8"))
    return {r["uid"]: r["class"] for r in audit["rows"] if r["class"] != "fragment_data"}


def tahdhib_texts() -> list:
    """Entry texts in the order of the stage-1 rows (`member_rows` point here).
    Rows from len(...) on were recovered later and never searched for the phrases."""
    chunks = engine_reader().load_book_hybrid(str(ART / "tahdhib_pages.jsonl"), str(ART / "tahdhib_toc.jsonl"))
    return [re.sub(r"\s+", " ", text) for _no, _title, text, _notes, is_xref in chunks if not is_xref]


def taqrib_entries() -> dict:
    """Entry number -> full text, without the cross-references printed after it."""
    pages = sorted(read_jsonl(ART / "taqrib_pages.jsonl"), key=lambda p: int(p["shamela_page_id"]))
    text = "\r".join(p["body"] or "" for p in pages)
    marks = list(re.finditer(r"(?:^|[\r\n])\s*([٠-٩]+)\s*-\s*", text))
    out = {}
    for m, following in zip(marks, marks[1:] + [None]):
        body = text[m.end():following.start() if following else None]
        out.setdefault(m.group(1).translate(DIGITS), re.sub(r"\s+", " ", body.split("[]")[0]).strip())
    return out


def name_parts(name: str) -> list:
    """[ism, father, grandfather ...] with compound names kept together."""
    name = re.sub(r"^[^:]{0,40}?[٠-٩]+\s*-[^:]{0,24}:|^\s*[٠-٩]+\s*-", "", name or "")
    name = re.sub(r"[^\w ]", " ", name).replace("أبي ", "أبو ").replace("ى ", "ي ")
    words, parts, joined = name.split(), [], False
    for w in words:
        if w in ("بن", "ابن", "بنت", "ابنة"):
            joined = bool(parts)
        elif parts and not joined and (parts[-1] in ("عبد", "أبو", "أم") or parts[-1] == "عبيد" and w in ("الله", "الرحمن")):
            parts[-1] += " " + w
        elif not parts or joined:
            parts.append(w)
            joined = False
        else:
            break
    return parts


def same_name(a: str, b: str) -> bool:
    pa, pb = name_parts(a), name_parts(b)
    n = min(len(pa), len(pb), 3)
    return n > 0 and pa[:n] == pb[:n] and (n > 1 or len(pa) == len(pb))


def about_himself(text: str, m: re.Match) -> bool:
    clause = re.split(r"[،.؛:(]", text[:m.start()])[-1]
    if m.group(0).startswith(("زوج", "أم المؤمنين")) and (re.search(r"مولا?[ىة]", text[:m.start()]) or not (" بنت " in text[:60] or name_parts(text)[:1] and name_parts(text)[0].startswith("أم "))):
        return False                                    # a man named after his patroness
    if m.group(0).startswith("الصحابي") and re.search(r"\s(?:أخو|أخي|أخت|شقيق|والد|مولى)\s", clause):
        return False                                    # "brother of Suraqa the Companion"
    if STRICT.search(m.group(0)) and len(name_parts(clause)) < 2 and OTHER.search(clause + " "):
        return False
    return not RELATIVE.search(clause + " ")


def says(text: str) -> str | None:
    if DENIED.search(text):
        return "not"
    if DISPUTED.search(text):
        return "disputed"
    return "companion" if any(about_himself(text, m) for m in COMPANION.finditer(text)) else None


def opening(text: str) -> str:
    """The part about the man himself: up to the first teacher or student list."""
    own = re.split(r"روى عن|روت عن|روى عنه|يروي عن|سمع | عن: |روى له", text)[0][:700]
    first, *rest = re.split(r"•|(?<=.{12})(?=[٠-٩]{2,4}\s*-)", own)
    return first if len(first) > 12 or not rest else rest[0]


def death(row: dict):
    d = row.get("med_death") or row.get("death")
    d = d[0] if isinstance(d, list) else d
    return d if isinstance(d, (int, float)) else None


def headers(row: dict) -> list:
    """The header, cut where a second entry starts inside it."""
    return [h for h in re.split(r"(?=[٠-٩]{2,4}\s*-)|•", row["header"]) if h.strip()] or [row["header"]]


def other_names(row: dict) -> list:
    """The forms of his own name that the header gives after «or he is called»."""
    ism = (name_parts(headers(row)[-1]) or [""])[0]
    return [n for n in re.split(r"ويقال\s*:?|وقيل\s*:?", row["header"])[1:] if name_parts(n)[:1] == [ism] and len(name_parts(n)) > 1]


def same_man(row: dict, text: str, tabaqa) -> bool:
    """Same name, and not a namesake from a much later generation."""
    if tabaqa and tabaqa >= 6 and (death(row) or 999) < 100:
        return False
    return any(same_name(h, text) for h in headers(row) + other_names(row))


def shared_parts(row: dict, text: str) -> int:
    b = name_parts(text)
    return max(sum(x == y for x, y in zip(name_parts(h)[:3], b)) if same_name(h, text) else 0
               for h in headers(row) + other_names(row))


def taqrib_text(row: dict, taqrib: dict, index: dict) -> tuple:
    """(entry text, how found): the linked entry if it is the same man, else the only
    entry with his name, else (None, why)."""
    link = row.get("taqrib") or {}
    text = taqrib.get(str(link.get("no")))
    parts = name_parts(headers(row)[-1])
    named = [t for t in index.get(tuple(parts[:2]), []) if shared_parts(row, t) >= 3]
    if text and same_man(row, text, link.get("tabaqa")) and (len(named) != 1 or shared_parts(row, text) >= 3):
        return text, "Taqrib"
    if not named:
        named = [t for t in index.get(tuple(parts[:2]), []) if len(parts) > 2 and same_name(row["header"], t)]
    return (named[0], "Taqrib, found by name") if len(named) == 1 else (None, "other man" if text else "no link")


def name_only(own: str) -> str:
    """The first words of an opening, without the entry number. A row built from the Taqrib opens like it."""
    return re.sub(r"^\s*[٠-٩]+\s*-[^:]{0,24}:\s*", "", own)[:30].strip()


def plain_statement(own: str) -> bool:
    """The biography itself says «he was a Companion» (صحبة), about him."""
    return says(own) == "companion" and any(
        about_himself(own, m) for m in COMPANION.finditer(own) if m.group(0).endswith(("صحبة", "صحبه")))


def judge(row: dict, own: str, taqrib: dict, index: dict) -> tuple:
    """(verdict, reason). `own` is the opening of the row's biography."""
    text, how = taqrib_text(row, taqrib, index)
    if text:
        named_after = re.search(r"(?<!روى)(?<!يروي)(?<!حدث) عن (?!النبي|رسول)", text)
        said = says(text[:named_after.start()] if named_after else text)   # "X from a woman, a Companion"
        if said == "companion" and REPORTED.search(text):
            confirmed = says(own) == "companion" and name_only(own) not in text   # not the same words again
            said = "companion" if confirmed else "disputed"
        if said and not (said == "companion" and LATER.search(text)):
            return said, how
        if GRADE.search(text) or LATER.search(text):
            return ("unknown", "Taqrib and Tahdhib disagree") if plain_statement(own) else ("not", how)
    if (death(row) or 0) > LAST_COMPANION and not plain_statement(own):   # the stored year is sometimes wrong
        return "not", "died after 120 AH"
    said = says(own)
    return (said, "Tahdhib opening") if said else ("unknown", "no statement found")


def own_opening(row: dict, texts: list) -> str:
    """The opening of his biography. A row can hold entries of other men; theirs are left out (B9)."""
    openings = [opening(texts[m]) for m in row.get("member_rows") or [] if m < len(texts)]
    his = [o for o in openings if any(same_name(h, o) for h in headers(row))]
    return " ".join(his or openings[:1]) or opening(row["header"])


def trace(row: dict, texts: list, members: list) -> dict:
    """Which phrase set the flag, and in which part of the biography it stands."""
    rx = engine_reader().SAHABI_RE
    for m in members:
        hit = rx.search(texts[m][:SEARCHED]) if m < len(texts) else None
        if hit:
            before = texts[m][:hit.start()]
            return {"set_by": "phrase", "phrase": hit.group(1), "member": m,
                    "place": "opening" if len(opening(texts[m])) > hit.start() else
                             "teacher list" if not re.search(r"روى عنه|روت عنه|روى عنها", before) else "student list or later",
                    "context": texts[m][max(0, hit.start() - 60):hit.end() + 25]}
    return {"set_by": "Taqrib link"}


def first_generation_links() -> dict:
    """stage-1 row -> Taqrib numbers it was linked to, in any version, with generation 1.
    Such a link also sets the flag (engine/taqrib_join3.py to 5, pipeline_finalize.py)."""
    out = collections.defaultdict(set)
    for version in ("v11", "v12", "v13", "v14", "v15", "v16", "v17", "v18", "v19", "v24"):
        for m, r in enumerate(read_jsonl(ART / f"tahdhib_stage1_{version}.jsonl")):
            for link in (r.get("taqrib"), r.get("taqrib_purged")):   # a purged link had already set it
                if isinstance(link, dict) and link.get("tabaqa") == 1:
                    out[m].add(str(link["no"]))
    return out


def rows_judged(rows=None) -> list:
    rows = rows or read_jsonl(TABLE)
    texts, taqrib = tahdhib_texts(), taqrib_entries()
    index = collections.defaultdict(list)
    for t in taqrib.values():
        index[tuple(name_parts(t)[:2])].append(t)
    not_people = non_narrator_rows()
    linked = first_generation_links()
    out = []
    for uid, r in enumerate(rows):
        members = r.get("member_rows") or []
        own = own_opening(r, texts)
        verdict, reason = (("no narrator", not_people[uid]) if uid in not_people else ("companion", "read by hand") if uid in HAND
                           else ("not", "read by hand") if uid in HAND_NOT
                           else ("disputed", "read by hand") if uid in HAND_DISPUTED
                           else judge(r, own, taqrib, index))
        rec = {"uid": uid, "header": r["header"].strip()[:90], "flag": bool(r["is_sahabi"]), "verdict": verdict,
               "reason": reason, "death": death(r), "merged_away": bool(r.get("merged_into")),
               "searched": any(m < len(texts) for m in members)}
        if rec["flag"]:
            rec.update(trace(r, texts, members))
            if rec["set_by"] != "phrase":
                old = {no for m in members for no in linked.get(m, ())}
                now = str((r.get("taqrib") or {}).get("no"))
                rec["set_by"] = ("not traced" if not old else
                                 "Taqrib link, still in place" if now in old else "Taqrib link, since removed or replaced")
        out.append(rec)
    return out


def summary(judged: list) -> dict:
    live = [r for r in judged if not r["merged_away"]]
    count = lambda rs, *ks: {" | ".join(map(str, k)): n for k, n in sorted(  # noqa: E731
        collections.Counter(tuple(r.get(k) for k in ks) for r in rs).items(), key=lambda kv: -kv[1])}
    on, off = [r for r in live if r["flag"]], [r for r in live if not r["flag"]]
    missed = [r for r in off if r["verdict"] == "companion"]
    return {
        "rows": len(judged), "merged_away": len(judged) - len(live), "flagged": sum(r["flag"] for r in judged),
        "flagged_by_verdict": count(on, "verdict"), "unflagged_by_verdict": count(off, "verdict"),
        "flagged_verdict_and_reason": count(on, "verdict", "reason"),
        "flagged_what_set_it": count(on, "set_by", "verdict"),
        "flagged_phrase_place": count([r for r in on if r["set_by"] == "phrase"], "place", "verdict"),
        "flagged_phrase": count([r for r in on if r["set_by"] == "phrase"], "phrase", "verdict"),
        "missed_was_text_searched": count(missed, "searched"),
        "missed_reason": count(missed, "reason"),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help="write the JSON summary and the row list")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    judged = rows_judged()
    text = json.dumps(summary(judged), ensure_ascii=False, indent=1)
    print(text)
    if args.write:
        OUT.write_text(text + "\n", encoding="utf-8", newline="\n")
        keep = [r for r in judged if r["flag"] or r["verdict"] in ("companion", "disputed")]
        ROWS_OUT.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep),
                            encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
