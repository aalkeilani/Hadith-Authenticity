"""B34: words of Tahdhib al-Kamal that the table holds as a critic's verdict and that are no verdict on the man, and what they did to the
scores.  Read-only.

engine/extract13.py looks for the letters of each phrase (`if p in clause`).  So «في ذي الحجة» (a month) gives «حجة» (a proof), «حج ستين حجة»
(sixty pilgrimages) too, «إذا روى عنه ثقة» (if a trustworthy man narrates from him) gives «ثقة», and «كتبت عن ألف شيخ» gives «شيخ».
Two rules of B30 find the month and «شيخ آخر» (`no_verdict` in wrong_critic.py).  Everything else was read by eye and stands in
docs/proposals/no_verdict_words.tsv, one line per place: the entry, the word, the kind, and the passage with the word between ⟦ and ⟧.  The
tool stops when a line no longer fits the book.

A word is taken out of a critic's verdict only if he says it in no other place.  A word the text denies («أثقة هو؟ قال: لا») becomes
«ليس بثقة» where it was «ثقة», as in B21.  Narrators and hadiths are worked out as in B21, alone and with B21, B25 and B30.

  python tools/audits/no_verdict_words.py [--write] [--no-scores] [--other-table FILE] [--sample N]      (about 2 minutes; scores need numpy, scipy)
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wrong_critic as critic  # noqa: E402

merged, neg = critic.merged, critic.neg
PROPOSALS = neg.ROOT / "docs" / "proposals"
WORDS = PROPOSALS / "no_verdict_words.tsv"
OUT = PROPOSALS / "no_verdict_words.json"
OUT_ROWS = PROPOSALS / "no_verdict_words_rows.jsonl"
A26 = PROPOSALS / "merged_biographies_no_verdict.tsv"
KINDS = {"month": "the month Dhu al-Hijja", "namesake": "another man of the same name", "story": "in a story: an old man, an unnamed shaykh, somebody's teacher",
         "others": "said of other people", "denied": "the text denies it", "question": "asked, and not answered with yes", "pilgrimage": "a pilgrimage, or a year of a life",
         "argument": "an argument for something", "name": "part of a name", "hadith": "said of a hadith", "letters": "the letters stand inside another word",
         "other sense": "another sense of the word"}


def hand() -> dict:
    """{entry: [(word, passage without the marks, place of the word in it, kind)]}"""
    out = defaultdict(list)
    for line in WORDS.read_text(encoding="utf-8").splitlines()[1:]:
        entry, word, kind, passage = line.split("\t")
        if kind not in KINDS:
            raise SystemExit(f"unknown kind {kind}")
        before, rest = passage.split("⟦")
        form, after = rest.split("⟧")
        if word not in form and not (form + after).startswith(word):
            raise SystemExit(f"the word is not in its place: {line}")
        out[int(entry)].append((word, before + form + after, len(before) + max(form.find(word), 0), kind))
    return out


def kind_of(text: str, place: int, phrase: str, lines: list) -> str | None:
    """Why the word at this place is no verdict, or None."""
    for word, passage, at, kind in lines:
        if word == phrase and place >= at and text.startswith(passage, place - at):
            return kind
    if critic.no_verdict(text, place, phrase):
        return "month" if phrase == "حجة" else "namesake"
    return None


def judge(t: dict, lines: list) -> dict:
    """{word: (kind or «said» or «denied in B21», used lines)} for one clause of the extractor."""
    out = {}
    for phrase in dict.fromkeys(t["phrases"]):
        if not t.get("segment"):                          # «وثقه النسائي»: the critic is named with the word
            out[phrase] = "said"
            continue
        text, clause = " ".join(t["segment"].split()), " ".join(t["clause"].split())
        kinds = [kind_of(text, p, phrase, lines) for p in critic.places_of(text, clause, phrase)]
        if kinds and None not in kinds:
            out[phrase] = kinds[0]
        else:
            out[phrase] = "denied in B21" if neg.reading(phrase, t["clause"]) else "said"
    return out


def lines_for(k: int, lines: dict) -> list:
    """The lines of entry k; a later entry (B41) also has those of the entry of the man before, in which it stands."""
    later = neg.later_entries.entries()[k - neg.FIRST_CUT].parents if k >= neg.FIRST_CUT else ()
    return [line for e in (k, *later) for line in lines.get(e, [])]


def check_lines(entries: list, lines: dict) -> None:
    """Every line of the table must still be a place where the extractor finds the word."""
    for k, mine in lines.items():
        for word, passage, _at, kind in mine:
            texts = (" ".join(t["segment"].split()) for t in entries[k][1] if t.get("segment") and word in t["phrases"])
            if not any(passage in text for text in texts):
                raise SystemExit(f"entry {k} no longer holds: {word} | {passage} ({kind})")


def shown(clause: str, phrase: str, text: str) -> str:
    """The clause.  The extractor cuts it after 130 letters; where the word stands later, the words round it in the whole passage."""
    at = (critic.places_of(text, clause, phrase) or [-1])[0]
    if phrase in clause or at < 0:
        return clause[:130]
    return "… " + text[text.rfind(" ", 0, max(at - 45, 0)) + 1:at + len(phrase) + 30].rsplit(" ", 1)[0] + " …"


def find(entries: list, table: list) -> tuple:
    """-> (words of the table that are no verdict, counts)"""
    lines = hand()
    check_lines(entries, lines)
    seen, count = defaultdict(list), Counter()
    for k, uids in enumerate(neg.rows_of_entries(entries, table)):
        mine = lines_for(k, lines)
        for t in entries[k][1]:
            for phrase, how in judge(t, mine).items():
                count["clauses"] += how in KINDS and not t.get("again")
                for uid in uids:
                    for i in critic.in_row(table[uid], t["critic"], phrase, t["scope_kind"]):
                        seen[(uid, i, phrase)].append((how, shown(" ".join(t["clause"].split()), phrase, " ".join((t.get("segment") or "").split()))))
    foreign = {(r["uid"], r["group"], f["phrase"]) for r in neg.flag.read_jsonl(merged.OUT_ROWS) for f in r["others"]}
    rows = []
    for (uid, i, phrase), found in sorted(seen.items()):
        hows, g = [h for h, _ in found], table[uid]["groups"][i]
        mine = [h for h in hows if h in KINDS]
        if not mine:
            continue
        if "said" in hows:
            count["the critic says the word elsewhere"] += 1
            continue
        if merged.from_other_books(g):
            count["left alone: another book gives the verdict too"] += 1
            continue
        denied = phrase == neg.TRUST and bool({"denied", "denied in B21"} & set(hows))
        rows.append({"uid": uid, "group": i, "critic": g["critic"], "scope": g["scope_kind"], "phrase": phrase, "kind": mine[0], "instead": neg.NOT_TRUST if denied else None,
                     "in_fit": neg.in_fit(g), "about_another_man": (uid, i, phrase) in foreign, "clause": next(c for h, c in found if h in KINDS)})
    return rows, dict(count)


def with_change(rows: list, table: list, reducer) -> list:
    """Each row with `changes`: would the fit read another value, or another weight, without the false words of this verdict?"""
    right = {(c["uid"], c["group"]): (c["right"], c["right_weight"]) for c in corrections(rows, table, [], reducer)}
    stored = {k: reducer.value(table[k[0]]["groups"][k[1]]["critic"], table[k[0]]["groups"][k[1]]["phrases"]) for k in right}
    return [r | {"changes": r["in_fit"] and right[r["uid"], r["group"]] != stored[r["uid"], r["group"]]} for r in rows]


# ---------------------------------------------------------------- the right verdicts

def corrections(rows: list, table: list, earlier: list, reducer) -> list:
    """One correction per verdict, in the form `wrong_critic.corrected_table` takes; `earlier` holds those of B21 and B25."""
    out = {(c["uid"], c["group"]): c for c in earlier}
    for r in rows:
        key = (r["uid"], r["group"])
        g = table[r["uid"]]["groups"][r["group"]]
        words = [p for p in (out[key]["right_phrases"] if key in out else g["phrases"]) if p != r["phrase"]]
        if r["instead"] and r["instead"] not in words:
            words.append(r["instead"])
        value, weight = reducer.value(g["critic"], words)
        out[key] = {"uid": r["uid"], "group": r["group"], "right_phrases": words, "right": value, "right_weight": weight}
    return list(out.values())


def run(job: tuple) -> tuple:
    """`wrong_critic.effect` for one set of corrections."""
    name, rows, moves, earlier, scores = job
    table = neg.flag.read_jsonl(neg.ce.FIT_INPUT)
    return critic.effect((name, moves, corrections(rows, table, earlier, neg.Reducer()), scores))


# ---------------------------------------------------------------- report

def other_table(path: Path, rows: list) -> dict:
    there, found, used = neg.flag.read_jsonl(path), 0, 0
    for r in rows:
        twins = [g for g in there[r["uid"]].get("groups") or [] if g["critic"] == r["critic"] and g["scope_kind"] == r["scope"] and r["phrase"] in g["phrases"]]
        found += bool(twins)
        used += any(map(neg.in_fit, twins))
    return {"words": len(rows), "same_word_under_the_same_critic_there": found, "used_by_the_fit_there": used}


def known_before(rows: list) -> dict:
    """What B30's two rules and A26's list, read by hand, already had."""
    mine = {(r["uid"], r["group"], r["phrase"]) for r in rows}
    b30 = {tuple(x) for x in json.loads(critic.OUT.read_text(encoding="utf-8"))["no_verdict"]["row_group_word"]}
    a26 = {(int(u), int(g), w) for u, g, w, *_ in (line.split("\t") for line in A26.read_text(encoding="utf-8").splitlines()[1:])}
    return {"b30": len(b30), "b30_found_again": len(b30 & mine), "a26": len(a26), "a26_found_again": len(a26 & mine), "new": len(mine - b30 - a26)}


def moved_by_b30(rows: list, moves: list) -> list:
    """Words B30 would give to another critic although they are no verdict."""
    mine = {(r["uid"], r["group"], r["phrase"]) for r in rows}
    return [m for m in moves if (m["uid"], m["group"], m["phrase"]) in mine]


def summary(rows: list, count: dict, table: list, moves: list) -> dict:
    fit, reducer = [r for r in rows if r["in_fit"]], neg.Reducer()
    by_rule = lambda r: (g := table[r["uid"]]["groups"][r["group"]]).get("obs_2d") == reducer.value(g["critic"], g["phrases"])[0]  # noqa: E731
    outside = lambda m: not m["in_fit"] and not m["about_another_man"]  # noqa: E731
    table_of = lambda key, rs: dict(Counter(r[key] for r in rs).most_common())  # noqa: E731
    return {"places_read_by_hand": sum(map(len, hand().values())), "counts": count, "words_in_the_table": len(rows), "verdicts": len({(r["uid"], r["group"]) for r in rows}),
            "rows": len({r["uid"] for r in rows}), "in_the_fit": len(fit), "rows_in_the_fit": len({r["uid"] for r in fit}), "by_kind": table_of("kind", rows),
            "in_the_fit_by_kind": table_of("kind", fit), "by_word": table_of("phrase", rows), "in_the_fit_by_word": table_of("phrase", fit),
            "in_the_fit_about_another_man_b26": sum(r["about_another_man"] for r in fit), "in_the_fit_nothing_else_in_the_verdict": sum(len(table[r["uid"]]["groups"][r["group"]]["phrases"]) == 1 for r in fit),
            "in_the_fit_stored_value_follows_the_rule": sum(map(by_rule, fit)), "becomes_not_trustworthy": sum(bool(r["instead"]) for r in fit),
            "known_before": known_before(rows), "moved_by_b30_though_no_verdict": len(moved_by_b30(rows, moves)), "of_these_in_the_fit": sum(m["in_fit"] for m in moved_by_b30(rows, moves)),
            "b30_words_outside_the_fit": {"about_the_man_himself": sum(map(outside, moves)), "no_verdict": sum(map(outside, moved_by_b30(rows, moves)))}}


def measure(table: list, scores: bool, other: Path | None) -> tuple:
    with ProcessPoolExecutor(6) as pool:
        waiting = pool.submit(critic.earlier_corrections)
        rows, count = find(critic.passages(), table)
        moves = neg.flag.read_jsonl(critic.OUT_ROWS)
        result = summary(rows, count, table, moves)
        fit = [r for r in rows if r["in_fit"]]
        gone = {(m["uid"], m["group"], m["phrase"]) for m in moved_by_b30(rows, moves)}
        used = [m for m in moves if m["in_fit"] and (m["uid"], m["group"], m["phrase"]) not in gone]
        b30 = {tuple(x) for x in json.loads(critic.OUT.read_text(encoding="utf-8"))["no_verdict"]["row_group_word"]}
        jobs = [pool.submit(run, job) for job in (("alone", fit, [], [], scores), ("month_and_namesake_alone", [r for r in fit if (r["uid"], r["group"], r["phrase"]) in b30], [], [], scores),
                                                  ("not_about_another_man_alone", [r for r in fit if not r["about_another_man"]], [], [], scores))]
        # B30 measured its words of critics whom the fit leaves out apart, because many are false; here without the false ones
        sound = [m for m in moves if (m["uid"], m["group"], m["phrase"]) not in gone]
        jobs.append(pool.submit(run, ("b30_with_all_sound_words", [], sound, [], scores)))
        jobs.append(pool.submit(run, ("with_b21_b25_and_b30", fit, used, waiting.result(), scores)))
        result["effect"] = dict(j.result() for j in jobs)
    if other:
        result["other_table"] = other_table(other, rows)
    return result, rows


def rest(entries: list, table: list, number: int, seed: int) -> None:
    """Random words of the fit that no line and no rule calls false, to read."""
    lines, pool = hand(), []
    for k, uids in enumerate(neg.rows_of_entries(entries, table)):
        for t in entries[k][1]:
            for phrase, how in judge(t, lines_for(k, lines)).items():
                if how == "said" and t.get("segment") and any(neg.in_fit(table[u]["groups"][i]) for u in uids for i in critic.in_row(table[u], t["critic"], phrase, t["scope_kind"])):
                    text, clause = " ".join(t["segment"].split()), " ".join(t["clause"].split())
                    at = critic.places_of(text, clause, phrase)[0]
                    pool.append(f"{k} {t['critic'][:25]} | {text[max(0, at - 60):at]}[{phrase}]{text[at + len(phrase):][:40]}")
    print(len(pool))
    print("\n".join(random.Random(seed).sample(pool, number)))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help="write the two files in docs/proposals")
    ap.add_argument("--no-scores", action="store_true")
    ap.add_argument("--other-table", type=Path, help="another version of the narrator table, same row numbers")
    ap.add_argument("--sample", type=int, help="print this many random words of the fit that were NOT called false, and stop")
    ap.add_argument("--seed", type=int, default=34)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    table = neg.flag.read_jsonl(neg.ce.FIT_INPUT)
    if args.sample:
        return rest(critic.passages(), table, args.sample, args.seed)
    result, rows = measure(table, not args.no_scores, args.other_table)
    text = json.dumps(result, ensure_ascii=False, indent=1)
    print(text)
    if args.write:
        OUT.write_text(text + "\n", encoding="utf-8", newline="\n")
        OUT_ROWS.write_text("".join(json.dumps({"header": table[r["uid"]]["header"].strip()[:60], **r}, ensure_ascii=False) + "\n" for r in with_change(rows, table, neg.Reducer())), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
