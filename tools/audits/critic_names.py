"""B35: critics who stand in the fit under more than one name, and what one name each would change.  Read-only.

engine/fit_pass1_ent19.py takes the written name of a critic for the man.  «أبو أحمد بن عدي» and «ابن عدي» are two critics there, each with a
weight of his own, and a narrator whom he judges under both counts him twice.  «أبيه» ("his father"), «يحيى» and «مرة» ("another time") are
critics as well.  Two tables, read by eye, say who is meant:
  docs/proposals/critic_names.tsv          one line per name: another spelling, a pupil's name before his teacher's, several men in one name,
                                           a second man glued on («النسائي. وقال أبو حاتم»), or a name only its place can settle (`place`);
  docs/proposals/critic_names_places.tsv   one line per place of such a name: the man, or «-» with the reason.
«أبيه» follows from whose son speaks, and «يحيى» is Yahya b. Maʿin where the second table does not say otherwise.
The tool stops when a name or a place is missing from the tables, or a line no longer fits the data.
critic_names_rows.jsonl says for each verdict under such a name who is meant; the Explorer shows it (A30).

Words that B30 gives to another critic, or that B34 calls no verdict, are left alone when the names are counted by themselves; the last
measurement makes those repairs first.  The weight of each critic is the stored one of his usual name: this is not a new fit.

  python tools/audits/critic_names.py [--write] [--no-scores] [--other-table FILE]      (about 2 minutes; scores need numpy, scipy)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import no_verdict_words as words  # noqa: E402

critic, neg = words.critic, words.neg
PROPOSALS = neg.ROOT / "docs" / "proposals"
NAMES, PLACES = PROPOSALS / "critic_names.tsv", PROPOSALS / "critic_names_places.tsv"
OUT, OUT_ROWS = PROPOSALS / "critic_names.json", PROPOSALS / "critic_names_rows.jsonl"
KINDS = ("spelling", "pupil", "several", "second", "place")
WHY = ("name", "speaker", "unnamed", "another", "no verdict", "open")
SONS_OF_AHMAD = re.compile(r"^(?:عبد الله|صالح) (?:بن )?أحمد")
AHMAD, YAHYA = "أحمد بن حنبل", "يحيى بن معين"


# ---------------------------------------------------------------- the two tables

def read_names() -> dict:
    """{name: (kind, [men])}"""
    out = {}
    for line in NAMES.read_text(encoding="utf-8").splitlines()[1:]:
        name, kind, men = (line.split("\t") + [""])[:3]
        if kind not in KINDS or name in out or bool(men) != (kind != "place"):
            raise SystemExit(f"bad line: {line}")
        out[name] = (kind, men.split("+") if men else [])
    for name, (_, men) in out.items():
        if set(men) & out.keys():
            raise SystemExit(f"{name} leads to a name that is itself in the table")
    return out


def read_places() -> dict:
    """{(row, name): {word or «*»: ([men], why)}}"""
    out = defaultdict(dict)
    for line in PLACES.read_text(encoding="utf-8").splitlines()[1:]:
        uid, name, word, men, why = line.split("\t")
        if why not in WHY or (men == "-") == (why in ("name", "speaker")) or word in out[int(uid), name]:
            raise SystemExit(f"bad line: {line}")
        out[int(uid), name][word] = ([] if men == "-" else men.split("+"), why)
    return dict(out)


def settle(uid: int, g: dict, word: str, names: dict, places: dict) -> tuple:
    """-> (kind, the men who say this word, why).  No men: the word stays where it is."""
    name = g["critic"]
    if name not in names:
        return "own", [name], "name"
    kind, men = names[name]
    here = places.get((uid, name), {})                       # a line for the place goes before the table of names («ابن عمار», row 8952)
    if word in here or "*" in here:
        return (kind, *here.get(word, here.get("*")))
    if kind != "place":
        return kind, men, "name"
    if name == "أبيه" and g.get("vias") and all(SONS_OF_AHMAD.match(v) for v in g["vias"]):
        return kind, [AHMAD], "name"
    if name == "يحيى":
        return kind, [YAHYA], "name"
    raise SystemExit(f"row {uid}: nobody says who «{name}» is ({word})")


def not_his(table: list) -> set:
    """Words that B30 gives to another critic alone, or that B34 calls no verdict: {(row, verdict, word)}.  Those about another man (B26) stay
    where they are even after B30, so they are left out there too."""
    return {(r["uid"], r["group"], r["phrase"]) for path in (critic.OUT_ROWS, words.OUT_ROWS) for r in neg.flag.read_jsonl(path) if not r.get("he_says_it_too")}


def check(table: list, names: dict, places: dict) -> None:
    """Every line must still be used: the name stands in the fit, the place holds it."""
    used = Counter(g["critic"] for r in table for g in r.get("groups") or [] if neg.in_fit(g))
    if gone := [n for n in names if n not in used]:
        raise SystemExit(f"names no longer in the fit: {gone}")
    for (uid, name), lines in places.items():
        held = {p for g in table[uid].get("groups") or [] if g["critic"] == name and neg.in_fit(g) for p in g["phrases"]}
        if not held or set(lines) - held - {"*"}:
            raise SystemExit(f"row {uid} no longer holds «{name}»: {set(lines)}")


# ---------------------------------------------------------------- the table with one name per critic

def value_as(g: dict, name: str, phrases: list, reducer) -> tuple:
    """The value of these words of a verdict under another name.  A verdict whose stored value does not follow the lexicon keeps it."""
    if g.get("obs_2d") == reducer.value(g["critic"], g["phrases"])[0]:
        return reducer.value(name, phrases)
    return g["obs_2d"], float(g.get("fit_weight") or 1.0)


def join(a: dict, b: dict) -> dict:
    """Two verdicts of one man on one narrator: the lower value on each axis, as the engine joins the words of one verdict."""
    low, spread = [], 0
    for pair in zip(a["obs_2d"], b["obs_2d"]):
        known = [v for v in pair if v is not None]
        low.append(min(known) if known else None)
        spread = max(spread, max(known) - min(known)) if known else spread
    weight = 1 / (1 + spread) if spread >= 2 else min(float(a.get("fit_weight") or 1.0), float(b.get("fit_weight") or 1.0))
    return {**a, "phrases": list(dict.fromkeys([*a["phrases"], *b["phrases"]])), "obs_2d": low, "fit_weight": weight}


def one_name(uid: int, groups: list, skip: set, names: dict, places: dict, reducer, kinds: set) -> tuple:
    """-> (the verdicts with one name per critic, what was done).  Only verdicts the fit takes; those of `kinds` are renamed."""
    kept, given, done = [], [], []
    for i, g in enumerate(groups):
        if not neg.in_fit(g) or g["critic"] not in names:
            kept.append(g)
            continue
        to, left = defaultdict(list), []
        for word in dict.fromkeys(g["phrases"]):
            if (uid, i, word) in skip:
                left.append(word)
                continue
            kind, men, why = settle(uid, g, word, names, places)
            done.append({"uid": uid, "group": i, "critic": g["critic"], "phrase": word, "kind": kind, "why": why, "men": men})
            if not men or kind not in kinds:
                left.append(word)
            for man in men if kind in kinds else []:
                to[man].append(word)
        for man, his in to.items():
            value, weight = value_as(g, man, his, reducer)
            new = {**g, "critic": man, "phrases": his, "obs_2d": list(value), "fit_weight": weight}
            if neg.in_fit(new):
                given.append(new)
            elif neg.ce.critic(new) == neg.ce.LISTING:       # «يروي الموضوعات عن الثقات» under «ابن حبان»: the fit would take the blame for a listing
                left += his
        if len(left) == len(set(g["phrases"])):
            kept.append(g)
        elif left:
            value, weight = value_as(g, g["critic"], left, reducer)
            kept.append({**g, "phrases": left, "obs_2d": list(value), "fit_weight": weight})
    for new in given:
        at = next((n for n, g in enumerate(kept) if g["critic"] == new["critic"] and g["scope_kind"] == new["scope_kind"] and neg.in_fit(g)), None)
        if at is None:
            kept.append(new)
        else:
            kept = [*kept[:at], join(kept[at], new), *kept[at + 1:]]
    return kept, done


def renamed(table: list, before: dict, skip: set, kinds: set) -> tuple:
    """-> ({row: its new form}, every word with the man who says it).  `before`: rows already corrected by earlier audits."""
    names, places, reducer, rows, done = read_names(), read_places(), neg.Reducer(), dict(before), []
    for uid, stored in enumerate(table):
        row = before.get(uid, stored)
        groups = row.get("groups") or []
        if any(neg.in_fit(g) and g["critic"] in names for g in groups):
            new, what = one_name(uid, groups, skip, names, places, reducer, kinds)
            done += what
            if new != groups:
                rows[uid] = {**row, "groups": new}
    return rows, done


# ---------------------------------------------------------------- narrators and hadiths

def effect(job: tuple) -> tuple:
    """Narrators and scores for the names of some kinds (in a process of its own).  `earlier`: make the repairs of B21, B25, B30 and B34 first."""
    name, kinds, earlier, scores = job
    table, params = neg.flag.read_jsonl(neg.ce.FIT_INPUT), json.loads(neg.ce.PARAMS.read_text(encoding="utf-8"))
    before = earlier_repairs(table) if earlier else {}
    rows, _ = renamed(table, before, not_his(table), set(kinds))
    change = {u: {a: {"old": neg.axis_mean(table[u], a, params), "new": neg.axis_mean(r, a, params)} for a in ("mem", "hon")} for u, r in rows.items()}
    change = {u: v for u, v in change.items() if any((v[a]["old"] is None) != (v[a]["new"] is None) or abs((v[a]["new"] or 0) - (v[a]["old"] or 0)) > 1e-9 for a in v)}
    out = {"rows": len(rows), **critic.books.narrators_moved(change)}
    by_size = sorted(change, key=lambda u: (change[u]["mem"]["new"] or 0) - (change[u]["mem"]["old"] or 0))
    for label, uids in (("largest_falls_of_memory", by_size[:10]), ("largest_rises_of_memory", by_size[::-1][:10])):
        out[label] = [{"uid": u, "header": table[u]["header"].strip()[:60], **{a: [round(change[u][a][k] or 0, 2) for k in ("old", "new")] for a in ("mem", "hon")}} for u in uids]
    if scores:
        out["hadiths"] = {k: v for k, v in neg.hadiths(change, set()).items() if k != "with_a_man_called_not_trustworthy"}
    return name, out


def earlier_repairs(table: list) -> dict:
    """The rows after B21, B25, B30 and B34, put together as `no_verdict_words.measure` does it."""
    false = neg.flag.read_jsonl(words.OUT_ROWS)
    gone = {(r["uid"], r["group"], r["phrase"]) for r in false}
    moves = [m for m in neg.flag.read_jsonl(critic.OUT_ROWS) if m["in_fit"] and (m["uid"], m["group"], m["phrase"]) not in gone]
    fixes = words.corrections([r for r in false if r["in_fit"]], table, critic.earlier_corrections(), neg.Reducer())
    return critic.corrected_table(table, moves, fixes, neg.Reducer())


# ---------------------------------------------------------------- report

def blame_read_as_listing(table: list) -> list:
    """Ibn Hibban's blame that holds the word «الثقات» ("he narrates forgeries from trustworthy men"): the fit takes it for a listing in his Thiqat."""
    listed = re.compile(r"(?:ذكره|قال) .*الثقات|^(?:في )?(?:كتاب )?الثقات")
    return [{"uid": uid, "header": r["header"].strip()[:60], "phrases": g["phrases"], "value": g["obs_2d"]} for uid, r in enumerate(table) for g in r.get("groups") or []
            if g.get("grm_eligible") and neg.ce.critic(g) == neg.ce.LISTING and any(v is not None and v <= 1 for v in g.get("obs_2d") or [])
            and any("الثقات" in p for p in g["phrases"]) and not any(listed.search(p) for p in g["phrases"])]


def verdicts_by_man(uid: int, row: dict, names: dict, places: dict, skip: set) -> dict:
    """{(man, scope): his verdicts in the fit on this narrator, under whatever name}"""
    his = defaultdict(list)
    for i, g in enumerate(row.get("groups") or []):
        if neg.in_fit(g):
            for man in {m for w in g["phrases"] if (uid, i, w) not in skip for m in settle(uid, g, w, names, places)[1]}:
                his[man, g["scope_kind"]].append(g)
    return his


def who_is_meant(table: list) -> list:
    """One line per verdict and man meant, for every verdict under a name of the tables.  `also`: the names under which the fit counts the same man
    on this narrator, his own name first, where there are two or more.  A verdict the fit does not take is there only when its name alone settles it."""
    names, places, skip, out = read_names(), read_places(), not_his(table), []
    for uid, row in enumerate(table):
        groups = row.get("groups") or []
        if not any(g["critic"] in names for g in groups):
            continue
        his = verdicts_by_man(uid, row, names, places, skip)
        for i, g in enumerate(groups):
            used = neg.in_fit(g)
            if g["critic"] not in names or (not used and names[g["critic"]][0] == "place"):
                continue
            by_men = defaultdict(list)
            for word in dict.fromkeys(g["phrases"]):
                if (uid, i, word) not in skip:
                    kind, men, why = settle(uid, g, word, names, places)
                    by_men[kind, why, tuple(men)].append(word)
            for (kind, why, men), phrases in by_men.items():
                also = {m: sorted({v["critic"] for v in his[m, g["scope_kind"]]}, key=lambda n, m=m: (n != m, n)) for m in men} if used else {}
                out.append({"uid": uid, "header": row["header"].strip()[:60], "group": i, "critic": g["critic"], "scope": g["scope_kind"], "phrases": phrases,
                            "kind": kind, "why": why, "men": list(men), "in_fit": used, "also": {m: n for m, n in also.items() if len(n) > 1}})
    return out


def counted_twice(table: list, names: dict, places: dict, skip: set) -> dict:
    """Narrators on whom one man has two or more verdicts in the fit, under different names."""
    extra, same, by_man, rows, mine = 0, 0, Counter(), set(), 0
    for uid, r in enumerate(table):
        for (man, _), gs in verdicts_by_man(uid, r, names, places, skip).items():
            if len({g["critic"] for g in gs}) > 1:
                rows.add(uid)
                mine += 1
                extra += len(gs) - 1
                by_man[man] += len(gs) - 1
                same += any(set(a["phrases"]) & set(b["phrases"]) for n, a in enumerate(gs) for b in gs[n + 1:])
    return {"narrators": len(rows), "critic_and_narrator": mine, "verdicts_too_many": extra, "of_these_pairs_with_the_same_word_twice": same, "by_critic": dict(sorted(by_man.items(), key=lambda m: (-m[1], m[0]))[:15])}


def weights(used: Counter, names: dict, params: dict) -> list:
    """The stored weight (the slope of the fit) of the spellings of one man, where two of them have fifty verdicts or more, or one stands out."""
    out = []
    for man in {m for k, men in names.values() if k == "spelling" for m in men}:
        forms = [man, *(n for n, (k, men) in names.items() if k == "spelling" and men == [man])]
        slopes = [{"name": n, "verdicts": used[n], **{a: round(params[a]["critics"][n]["alpha"], 2) for a in ("mem", "hon") if n in params[a]["critics"]}} for n in forms]
        out.append({"man": man, "verdicts": sum(used[n] for n in forms), "names": sorted(slopes, key=lambda s: -s["verdicts"])})
    return sorted(out, key=lambda m: (-m["verdicts"], m["man"]))


def summary(table: list) -> dict:
    names, places, skip, params = read_names(), read_places(), not_his(table), json.loads(neg.ce.PARAMS.read_text(encoding="utf-8"))
    check(table, names, places)
    used = Counter(g["critic"] for r in table for g in r.get("groups") or [] if neg.in_fit(g))
    _, done = renamed(table, {}, skip, set(KINDS))
    spelled = {m for k, men in names.values() if k == "spelling" for m in men}
    place = [d for d in done if d["kind"] == "place"]
    verdicts = lambda ds: len({(d["uid"], d["group"]) for d in ds})  # noqa: E731
    slopes = {a: [c["alpha"] for c in params[a]["critics"].values()] for a in ("mem", "hon")}
    return {"verdicts_in_the_fit": sum(used.values()), "names_in_the_fit": len(used),
            "names_by_kind": {k: {"names": sum(v[0] == k for v in names.values()), "verdicts": sum(used[n] for n, v in names.items() if v[0] == k)} for k in KINDS},
            "critics_with_several_spellings": len(spelled), "left_alone_b30_or_b34": {"words": sum((u, i, p) in skip for u, r in enumerate(table) for i, g in enumerate(r.get("groups") or [])
                                                                                                if neg.in_fit(g) and g["critic"] in names for p in set(g["phrases"]))},
            "settled_by_place": {"verdicts": verdicts(place), "by_name": {n: dict(Counter("+".join(d["men"]) or d["why"] for d in place if d["critic"] == n).most_common())
                                                                          for n, _ in Counter(d["critic"] for d in place).most_common()},
                                 "words": len(place), "words_by_reason": dict(Counter(d["why"] for d in place).most_common())},
            "counted_twice": counted_twice(table, names, places, skip), "blame_read_as_a_listing": blame_read_as_listing(table),
            "the_fit": {"critics_with_any_strictness": sum(abs(c["beta"]) > 1e-6 for a in ("mem", "hon") for c in params[a]["critics"].values()),
                        "sigma_beta": {a: params[a].get("sigma_beta") for a in ("mem", "hon")}, "slope_range": {a: [round(min(s), 2), round(max(s), 2)] for a, s in slopes.items()},
                        "slope_of_everyone_with_few_verdicts": {a: round(params[a]["abar"], 2) for a in ("mem", "hon")}},
            "weights": weights(used, names, params)}


def other_table(path: Path) -> dict:
    """The same names in another version of the table."""
    there, names = neg.flag.read_jsonl(path), read_names()
    used = Counter(g["critic"] for r in there for g in r.get("groups") or [] if neg.in_fit(g))
    return {"verdicts_in_the_fit": sum(used.values()), "names_in_the_fit": len(used), "names_of_the_table_there": sum(n in used for n in names),
            "by_kind": {k: {"names": sum(n in used for n, v in names.items() if v[0] == k), "verdicts": sum(used[n] for n, v in names.items() if v[0] == k)} for k in KINDS}}


def uncovered(table: list) -> dict:
    """Rows with verdicts of the fit that no entry of the Tahdhib leads to.  B21, B30 and B34 missed 974 rows until B41 (later_entries.py)."""
    stored = neg.flag.read_jsonl(neg.ART / "tahdhib_stage1_v13_raw.jsonl")
    reached = set().union(*neg.rows_of_entries([(r["header"], None) for r in stored] + [(e.header, None) for e in neg.later_entries.entries()], table))
    mine = {u: [g for g in table[u].get("groups") or [] if neg.in_fit(g)] for u in range(9831) if u not in reached}
    rows = {u for u, gs in mine.items() if gs}
    student, _, by_unit = neg.ce.chain_use(neg.ce.scored_units())
    return {"rows": len(rows), "first": min(rows), "last": max(rows), "verdicts_in_the_fit": sum(map(len, mine.values())), "scored_hadiths_with_one_of_them": sum(bool(s & rows) for _, s in by_unit),
            "scored_hadiths": len(by_unit), "most_used": [{"uid": u, "header": table[u]["header"].strip()[:60], "hadiths": student[u]} for u in sorted(rows, key=lambda u: -student[u])[:8]]}


def measure(table: list, scores: bool, other: Path | None) -> dict:
    result = {**summary(table), "rows_the_earlier_audits_did_not_reach": uncovered(table)}
    spelled = ("spelling", "pupil")
    jobs = [("one_spelling", spelled, False), ("by_place", ("place",), False), ("several_men", ("several", "second"), False), ("all_names", KINDS, False),
            ("b21_b25_b30_b34", (), True), ("all_names_with_b21_b25_b30_b34", KINDS, True)]
    with ProcessPoolExecutor(6) as pool:
        result["effect"] = dict(pool.map(effect, [(n, k, e, scores) for n, k, e in jobs]))
    if other:
        result["other_table"] = other_table(other)
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help=f"write {OUT.relative_to(neg.ROOT)} and {OUT_ROWS.name}")
    ap.add_argument("--no-scores", action="store_true")
    ap.add_argument("--other-table", type=Path, help="another version of the narrator table, same row numbers")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    table = neg.flag.read_jsonl(neg.ce.FIT_INPUT)
    text = json.dumps(measure(table, not args.no_scores, args.other_table), ensure_ascii=False, indent=1)
    print(text)
    if args.write:
        OUT.write_text(text + "\n", encoding="utf-8", newline="\n")
        OUT_ROWS.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in who_is_meant(table)), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
