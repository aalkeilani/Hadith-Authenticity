"""B21: critics' words read inside their own negation, and what that did to the fit and the scores.  Read-only.

engine/extract13.py looks for each phrase as a piece of text (`if p in clause`), so «ليس بثقة» (not trustworthy) is
stored as «ثقة» (trustworthy), and «لا يكتب حديثه» also as «يكتب حديثه».  This tool runs the extractor again on the
Tahdhib's text (it must give the stored extraction exactly), reads the words before each phrase, finds the stored verdict
group of the fit's own input, and works out the value the right reading would have given.  The narrators' values are then
computed again with the stored parameters of the fit (no new fit), and every hadith that uses one of them with the engine's
own `fuse_unit`.

  python tools/audits/negated_readings.py [--write] [--no-scores] [--other-table FILE]      (about 1 minute; scores need numpy, scipy)
"""
from __future__ import annotations

import argparse
import ast
import json
import math
import re
import statistics
import sys
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import companion_effect as ce  # noqa: E402
import companion_flag as flag  # noqa: E402
import later_entries  # noqa: E402

ROOT = flag.ROOT
ART, ENGINE = ROOT / "data" / "artifacts", ROOT / "engine"
OUT = ROOT / "docs" / "proposals" / "negated_readings.json"
OUT_ROWS = ROOT / "docs" / "proposals" / "negated_readings_rows.jsonl"

TRUST, NOT_TRUST = "ثقة", "ليس بثقة"
WRITTEN, NOT_WRITTEN, WRITTEN_NOT_PROOF = "يكتب حديثه", "لا يكتب حديثه", "يكتب حديثه ولا يحتج به"
GREAT, NOT_GREAT = "من كبار أصحاب", "ليس من كبار أصحاب"
INSIDE = {WRITTEN: (NOT_WRITTEN,), GREAT: (NOT_GREAT,)}      # phrase -> the longer phrase that holds and denies it

FIRST_CUT = 10456                                             # entries of the first cutting; the later ones follow them in every list (B41)
START, END = r"(?:^|[\s:؟])[وف]?", r"\s+(?:بال|ب|ح)?$"
BETWEEN = r"(?:\s+(?:هو|هذا|هؤلاء|ذاك|عندهم|عندي|عندنا|عنده|حديث\S*))*"
DENIED = re.compile("|".join([
    START + r"(?:ليس|ليسوا|ليست|ليسا|لست)" + BETWEEN + END,
    START + r"لم\s+(?:يكن|يكونوا)" + BETWEEN + END,
    START + r"غير\s+$",
    START + r"ولا\s+(?:هو\s+|نصف\s+)?(?:بال|ب)?$",
    START + r"ما\s+هو" + END]))
DOUBTED = re.compile(START + r"ما\s+(?:أظنه|علمته|أراه)\s+$")        # «I do not think him …»: no value is put in its place
OTHERS = re.compile(START + r"عن\s+غير\s+$")                          # «he narrates from men who are not …»
SUPPOSED = re.compile(r"(?:^|\s)(?:لو|إذا|إن|ولم)\s+(?:لم|لا)\s")     # «if he were not …», «why do you not say …»


# ---------------------------------------------------------------- the text

def reading(phrase: str, clause: str) -> str | None:
    """How `phrase` stands in the clause: None if it is really said, else denied / doubted / others / inside."""
    kinds = []
    for m in re.finditer(re.escape(phrase), clause):
        left = clause[:m.start()]
        longer = any(m.start() >= (at := clause.find(p, max(0, m.start() - len(p)))) >= 0 and at + len(p) >= m.end()
                     for p in INSIDE.get(phrase, ()))
        if longer:
            kinds.append("inside")
        elif SUPPOSED.search(left[-30:]):
            kinds.append(None)
        elif OTHERS.search(left):
            kinds.append("others")
        elif DOUBTED.search(left):
            kinds.append("doubted")
        else:
            kinds.append("denied" if DENIED.search(left) else None)
    return None if not kinds or None in kinds else kinds[0]


def extractor():
    sys.dont_write_bytecode = True
    if str(ENGINE) not in sys.path:
        sys.path.insert(0, str(ENGINE))
    import extract13
    return extract13


def replay() -> list:
    """-> [(header, tuples)] per entry of the Tahdhib, then the later entries (B41); stops unless the stored extraction comes out exactly."""
    x = extractor()
    stored = flag.read_jsonl(ART / "tahdhib_stage1_v13_raw.jsonl")
    out = []
    for no, _name, text, _notes, reference in x.load_book_hybrid(str(ART / "tahdhib_pages.jsonl"), str(ART / "tahdhib_toc.jsonl")):
        if reference:
            continue
        section, tuples, *_ = x.extract_entry(text)
        old = stored[len(out)]
        if old["header"] != section["header"][:120] or old["groups"] != json.loads(json.dumps(x.pool(tuples), ensure_ascii=False)):
            raise SystemExit(f"the extractor does not give the stored entry {len(out)} ({no})")
        out.append((old["header"], tuples))
    if len(out) != len(stored):
        raise SystemExit("entries missing")
    return out + [(e.header, later_entries.mark_again(x.extract_entry(e.text)[1], e.parents, out)) for e in later_entries.entries()]


# ---------------------------------------------------------------- from a clause to the stored verdict

def header_key(header: str) -> str:
    return " ".join(re.sub(r"[^ء-ي ]", "", header or "").split())[:60]


def rows_of_entries(entries: list, table: list) -> list:
    """For each entry the rows of the table made from it, by the header of the row and of its member rows; later entries know theirs (B41)."""
    by_key, members = defaultdict(set), flag.read_jsonl(ART / "tahdhib_stage1_v24_raw.jsonl")
    for uid, row in enumerate(table):
        for header in [row.get("header"), *(members[m]["header"] for m in row.get("member_rows") or [] if m < len(members))]:
            by_key[header_key(header)].add(uid)
    later = later_entries.entries() if entries[FIRST_CUT:] else ()
    return [by_key.get(header_key(h), set()) for h, _ in entries[:FIRST_CUT]] + [set(e.rows) for e in later]


def critic_names(critic: str) -> set:
    """«النسائي ، وأبو بشر الدولابي» -> both; «النسائي في موضع آخر» -> النسائي."""
    critic = re.sub(r"\bأبي\b", "أبو", critic or "")
    parts = re.split(r"\s*،\s*و?|\s+و(?=[اأ])", critic)
    names = {re.sub(r"\s+(?:في موضع آخر|في رواية.*|أيضا|مرة.*)$", "", p).strip(" .،") for p in parts}
    alias = {"أبو حاتم الرازي": "أبو حاتم", "أبو زرعة الرازي": "أبو زرعة", "يحيى": "يحيى بن معين", "ابن معين": "يحيى بن معين",
             "يحيى ابن معين": "يحيى بن معين"}
    return {alias.get(n, n) for n in names if n}


def false_groups(entries: list, table: list) -> tuple:
    """-> (groups with a false reading, clauses, clauses without a group).  «يكتب حديثه ولا يحتج به» is not counted: it does
    say that his hadith is written.

    A group is one critic's pooled verdict on one narrator.  A phrase is false there only if the critic never really says it."""
    rows = rows_of_entries(entries, table)
    said, false, lost = defaultdict(set), defaultdict(list), []
    clauses = Counter()
    for (header, tuples), uids in zip(entries, rows):
        for t in tuples:
            names = critic_names(t["critic"])
            for phrase in dict.fromkeys(t["phrases"]):
                how = reading(phrase, t["clause"])
                keys = [(u, i) for u in uids for i, g in enumerate(table[u].get("groups") or [])
                        if phrase in g["phrases"] and g["scope_kind"] == t["scope_kind"] and critic_names(g["critic"]) & names]
                if how is None:
                    for k in keys:
                        said[k].add(phrase)
                    continue
                clauses[(phrase, how)] += not t.get("again")
                for k in keys:
                    false[k].append({"phrase": phrase, "how": how, "clause": t["clause"]})
                if not keys and not t.get("again"):
                    lost.append({"header": header.strip()[:60], "critic": t["critic"], "phrase": phrase, "how": how, "clause": t["clause"]})
    out = []
    for (uid, i), found in sorted(false.items()):
        never = [f for f in found if f["phrase"] not in said[(uid, i)]]
        out.append({"uid": uid, "group": i, "false": never, "also_said": sorted({f["phrase"] for f in found} & said[(uid, i)])})
    return out, clauses, lost


# ---------------------------------------------------------------- the value of a verdict

class Reducer:
    """`reduce_group` of engine/build_v32_final.py with the lexicon stored today; the patch is that of engine/reduce_patched.py."""

    def __init__(self):
        lexicon = json.loads((ART / "lexicon_axis.json").read_text(encoding="utf-8"))
        self.own = {(e["override_for"], e["phrase"]): (e["hon_tier"], e["mem_tier"]) for e in lexicon if e.get("override_for")}
        self.words = {e["phrase"]: (e["hon_tier"], e["mem_tier"]) for e in reversed(lexicon) if not e.get("override_for")}
        self.tokens = self._literal("fix_round23.py", "TOKEN_2D_V3")
        self.patch = self._literal("reduce_patched.py", "PATCH")

    @staticmethod
    def _literal(script: str, name: str) -> dict:
        for node in ast.parse((ENGINE / script).read_text(encoding="utf-8")).body:
            if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", None) == name:
                return ast.literal_eval(node.value)
        raise SystemExit(f"{name} not found in {script}")

    def value(self, critic: str, phrases: list) -> tuple:
        """-> ([honesty, memory], weight in the fit): the lowest value on each axis."""
        hits = [self.own.get((critic, p)) or self.words.get(p) or self.patch.get(p) or (None, None) for p in phrases]
        axes = [[h[a] for h in hits if h[a] is not None] for a in (0, 1)]
        spread = max((max(v) - min(v) for v in axes if v), default=0)
        return [min(v) if v else None for v in axes], (1 / (1 + spread) if spread >= 2 else 1.0)


def right_phrases(group: dict, found: list) -> list:
    wrong = {f["phrase"] for f in found}
    out = [p for p in group["phrases"] if p not in wrong]
    if denied_trust({"false": found}) and NOT_TRUST not in out:
        out.append(NOT_TRUST)
    return out


def in_fit(g: dict) -> bool:
    return bool(g.get("grm_eligible")) and g.get("scope_kind") in ("GLOBAL", "GLOBAL_EXCEPT_PAIR") and ce.critic(g) != ce.LISTING \
        and any(v is not None for v in g.get("obs_2d") or [])


def corrected(cases: list, table: list, reducer: Reducer) -> list:
    """Adds to each case the stored and the right value."""
    out = []
    for c in cases:
        if not c["false"]:
            continue
        g = table[c["uid"]]["groups"][c["group"]]
        phrases = right_phrases(g, c["false"])
        value, weight = reducer.value(g["critic"], phrases)
        out.append({**c, "critic": g["critic"], "scope": g["scope_kind"], "in_fit": in_fit(g), "phrases": g["phrases"], "right_phrases": phrases,
                    "stored": g.get("obs_2d"), "stored_weight": round(float(g.get("fit_weight") or 1.0), 4),
                    "as_rule": reducer.value(g["critic"], g["phrases"])[0], "right": value, "right_weight": round(weight, 4)})
    return out


# ---------------------------------------------------------------- narrators and hadiths

def axis_mean(row: dict, axis: str, params: dict) -> float | None:
    """The narrator's value with the stored parameters, and the priors of engine/fit_pass1_ent19.py."""
    index, companion = ce.AXES[axis]
    obs = ce.observations(row, index)
    listed = any(ce.critic(g) == ce.LISTING and g.get("grm_eligible") for g in row.get("groups") or [])
    prior = companion if row.get("is_sahabi") else (0.0, 1.0)
    if not obs:
        return (0.5 if axis == "hon" else 0.15) if listed else None
    new = {"beta": 0.0, "alpha": params[axis]["abar"]}
    known = {**params[axis], "critics": {**{n: new for n, *_ in obs}, **params[axis]["critics"]}}
    return ce.posterior_mean(obs, known, prior)


def corrected_row(row: dict, cases: list) -> dict:
    groups = [dict(g) for g in row["groups"]]
    for c in cases:
        groups[c["group"]] = {**groups[c["group"]], "phrases": c["right_phrases"], "obs_2d": c["right"], "fit_weight": c["right_weight"]}
    return {**row, "groups": groups}


def narrators(cases: list, table: list) -> dict:
    params = json.loads(ce.PARAMS.read_text(encoding="utf-8"))
    by_uid = defaultdict(list)
    for c in cases:
        if c["in_fit"]:
            by_uid[c["uid"]].append(c)
    out = {}
    for uid, mine in by_uid.items():
        old, new = table[uid], corrected_row(table[uid], mine)
        out[uid] = {a: {"old": axis_mean(old, a, params), "new": axis_mean(new, a, params)} for a in ("mem", "hon")}
    return out


def logit(p: float) -> float:
    return math.log(p / (1 - p))


def patch_engine(fus, change: dict) -> None:
    """Give the engine the corrected narrators: their fitted values and the hops of Layer 3 made from them."""
    shift = {u: {a: (v[a]["new"] or 0.0) - (v[a]["old"] or 0.0) for a in v} for u, v in change.items()}
    for uid, s in shift.items():
        if uid in fus.post:
            o = fus.post[uid]
            fus.post[uid] = {**o, "mem_mean": o.get("mem_mean", 0.0) + s["mem"], "hon_mean": o.get("hon_mean", 0.0) + s["hon"]}
    for (student, teacher), e in list(fus.edges.items()):
        if student in shift and student in fus.post:
            s = shift[student]
            fus.edges[(student, teacher)] = {**e, "hop_fidelity": ce.expit(logit(e["hop_fidelity"]) + s["mem"]),
                                             "honesty": ce.expit(logit(e["honesty"]) + 0.7 * s["hon"])}


def edge_check(fus, uids) -> dict:
    """Layer 3 must be made from the fitted values as `hop_params` makes the other hops, or `patch_engine` is wrong."""
    gaps = []
    for (s, t), e in fus.edges.items():
        if s in uids and s in fus.post:
            o = fus.post[s]
            gaps.append(max(abs(logit(e["hop_fidelity"]) - 1.4 - o.get("mem_mean", 0.0) - fus.delta.get((s, t), 0.0)),
                            abs(logit(e["honesty"]) - 3.0 - 0.7 * o.get("hon_mean", 0.0))))
    return {"hops": len(gaps), "within_0.02": sum(g <= 0.02 for g in gaps), "largest_gap": round(max(gaps, default=0), 3)}


def hadiths(change: dict, distrusted: set) -> dict:
    """Score every stored hadith with one of these narrators again, first as stored, then corrected."""
    from provenance_replay import prepare
    from provenance_sample import load_module, unique
    import contextlib
    import io
    import os
    home = os.getcwd()
    with tempfile.TemporaryDirectory() as scratch:
        folder, _missing = prepare(Path(scratch), "fusion_v49e10.py", [])
        try:
            os.chdir(folder)
            with contextlib.redirect_stdout(io.StringIO()):
                fus = load_module("fusion_ro", folder / "fusion_v49e10.py")
        finally:
            os.chdir(home)
    units = []
    for name in ce.SCORED:
        for book, listed in json.loads((ce.CANON / name).read_text(encoding="utf-8"))["units"].items():
            for pos, u in enumerate(listed):
                chains = unique([list(c) for c in u.get("bound_chains") or []])
                if u.get("fused") is not None and any(x in change for c in chains for x in c[:-1]):
                    units.append((book, pos, u["fused"], chains))
    check = edge_check(fus, set(change))
    before = [fus.fuse_unit(c)[0] for *_, c in units]
    patch_engine(fus, change)
    after = [fus.fuse_unit(c)[0] for *_, c in units]
    good = [(u, a, b) for u, b, a in zip(units, before, after) if b is not None and abs(b - u[2]) <= 1e-9]
    moved = [(u, new, old) for u, new, old in good if abs(new - old) > 1e-9]
    ratios = [new / old - 1 for _, new, old in moved]
    theirs = [new / old - 1 for u, new, old in good if any(x in distrusted for c in u[3] for x in c[:-1])]
    top = sorted(moved, key=lambda m: m[1] - m[2])
    return {"layer3_check": check, "with_such_a_narrator": len(units), "stored_score_reproduced": len(good), "score_changes": len(moved),
            "falls": sum(r < 0 for r in ratios), "rises": sum(r > 0 for r in ratios),
            "falls_by_more_than_5_percent": sum(r < -0.05 for r in ratios), "falls_by_more_than_20_percent": sum(r < -0.2 for r in ratios),
            "median_change": round(statistics.median(ratios), 4) if ratios else None,
            "with_a_man_called_not_trustworthy": {"hadiths": len(theirs), "falls": sum(r < -1e-9 for r in theirs),
                                                  "rises": sum(r > 1e-9 for r in theirs), "median_change": round(statistics.median(theirs), 4) if theirs else None},
            "by_book": dict(Counter(u[0] for u, *_ in moved).most_common()),
            "largest_falls": [{"book": u[0], "pos": u[1], "stored": round(old, 4), "corrected": round(new, 4)} for u, new, old in top[:12]]}


# ---------------------------------------------------------------- the rest of B21: verdicts without a reading

def without_reading(table: list, reducer: Reducer) -> dict:
    """Verdicts with words but no token, or with an unknown token: did the fit get a value from them?"""
    out = {"no_token": Counter(), "unknown_token": Counter()}
    left = {"no_token": Counter(), "unknown_token": Counter()}
    patched = Counter()
    for row in table:
        for g in row.get("groups") or []:
            tokens, phrases = g.get("semantics") or g.get("tokens") or [], g.get("phrases") or []
            kind = "no_token" if phrases and not tokens else "unknown_token" if "UNKNOWN" in tokens else None
            if not kind:
                continue
            used = "used by the fit" if in_fit(g) else "listing" if ce.critic(g) == ce.LISTING else \
                "no value" if not any(v is not None for v in g.get("obs_2d") or []) else "not eligible"
            out[kind][used] += 1
            if used == "no value":
                left[kind].update(set(phrases))
                patched.update(p for p in set(phrases) if p in reducer.patch)
    return {k: {"groups": sum(v.values()), **dict(v), "most_frequent_without_value": left[k].most_common(12)} for k, v in out.items()} \
        | {"without_value_though_reduce_patched_has_one": dict(patched)}


def other_table(path: Path, cases: list) -> dict:
    """Are the same false readings in another version of the table (same row numbers)?"""
    rows, found, same_value = flag.read_jsonl(path), 0, 0
    for c in cases:
        twins = [g for g in rows[c["uid"]].get("groups") or [] if g["critic"] == c["critic"] and g["phrases"] == c["phrases"]]
        found += bool(twins)
        same_value += any(g.get("obs_2d") == c["stored"] for g in twins)
    return {"cases": len(cases), "same_words_there": found, "same_value_there": same_value}


def jarh_windows() -> dict | None:
    """The same rule in engine/jarh_extract.py: verdicts read as «ثقة» whose stored window denies it."""
    path = ART / "jarh_verdicts.jsonl"
    if not path.exists():
        return None
    trusted = [v for v in flag.read_jsonl(path) if v["phrase"] == TRUST and v.get("window")]
    return {"read_as_trustworthy": len(trusted), "denied_in_the_window": sum(reading(TRUST, v["window"]) == "denied" for v in trusted)}


# ---------------------------------------------------------------- report

def stored_pairs() -> dict:
    """Verdict groups of the canonical table that hold a phrase together with the longer phrase around it (as A20 saw them)."""
    groups = [g["phrases"] for r in flag.read_jsonl(flag.TABLE) for g in r.get("groups") or []]
    return {f"{long} + {short}": sum(long in p and short in p for p in groups)
            for long, short in ((NOT_WRITTEN, WRITTEN), (WRITTEN_NOT_PROOF, WRITTEN), (NOT_GREAT, GREAT))}


def denied_trust(case: dict) -> bool:
    return any(f["phrase"] == TRUST and f["how"] == "denied" for f in case["false"])


def summary(cases, clauses, lost, change, table, reducer) -> dict:
    trust = [c for c in cases if denied_trust(c)]
    fitted = [c for c in cases if c["in_fit"]]
    moves = lambda a: [(v[a]["new"] or 0.0) - (v[a]["old"] or 0.0) for v in change.values()]  # noqa: E731
    big = sorted(change, key=lambda u: (change[u]["mem"]["new"] or 0) - (change[u]["mem"]["old"] or 0))
    return {
        "clauses": [{"phrase": p, "how": h, "clauses": n} for (p, h), n in clauses.most_common()],
        "stored_pairs": stored_pairs(),
        "clauses_that_name_another_critic": sum(bool(re.search(r"(?:^|\s)و?قال\s+(?!في)[^:]{3,40}:\s*$", f["clause"].split("ليس")[0])) for c in trust for f in c["false"]),
        "clauses_without_a_group": len(lost),
        "groups_with_a_false_reading": len(cases), "narrators": len({c["uid"] for c in cases}),
        "groups_in_the_fit": len(fitted), "groups_in_the_fit_whose_value_or_weight_changes":
            sum(c["stored"] != c["right"] or c["stored_weight"] != c["right_weight"] for c in fitted),
        "stored_value_follows_the_rule": sum(c["stored"] == c["as_rule"] for c in cases),
        "not_trustworthy_read_as_trustworthy": {
            "groups": len(trust), "narrators": len({c["uid"] for c in trust}), "in_the_fit": sum(c["in_fit"] for c in trust),
            "stored_values": Counter(str(c["stored"]) for c in trust if c["in_fit"]).most_common(),
            "critics": Counter(c["critic"] for c in trust).most_common(8)},
        "only_inside_a_longer_phrase": dict(Counter(
            ("value changes" if c["stored"] != c["right"] else "weight changes" if c["stored_weight"] != c["right_weight"] else "no change")
            for c in cases if all(f["how"] == "inside" for f in c["false"]) and c["in_fit"])),
        "narrators_whose_value_changes": sum(any(abs((v[a]["new"] or 0) - (v[a]["old"] or 0)) > 0.005 for a in v) for v in change.values()),
        "memory": {"falls": sum(m < -0.005 for m in moves("mem")), "rises": sum(m > 0.005 for m in moves("mem")),
                   "median": round(statistics.median(moves("mem")), 3)},
        "honesty": {"falls": sum(m < -0.005 for m in moves("hon")), "rises": sum(m > 0.005 for m in moves("hon")),
                    "median": round(statistics.median(moves("hon")), 3)},
        "largest_falls_of_memory": [{"uid": u, "header": table[u]["header"].strip()[:60],
                                     **{a: [round(change[u][a][k] or 0, 2) for k in ("old", "new")] for a in ("mem", "hon")}} for u in big[:12]],
        "verdicts_without_a_reading": without_reading(table, reducer), "jarh": jarh_windows()}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help="write the two files in docs/proposals")
    ap.add_argument("--no-scores", action="store_true")
    ap.add_argument("--other-table", type=Path, help="another version of the narrator table, same row numbers")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    table, reducer = flag.read_jsonl(ce.FIT_INPUT), Reducer()
    found, clauses, lost = false_groups(replay(), table)
    cases = corrected(found, table, reducer)
    change = narrators(cases, table)
    result = {**summary(cases, clauses, lost, change, table, reducer),
              "groups_where_the_critic_also_says_it": sum(bool(c["also_said"]) for c in found)}
    if not args.no_scores:
        result["hadiths"] = hadiths(change, {c["uid"] for c in cases if c["in_fit"] and denied_trust(c)})
    if args.other_table:
        result["other_table"] = other_table(args.other_table, cases)
    print(json.dumps(result, ensure_ascii=False, indent=1))
    if args.write:
        OUT.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
        lines = [json.dumps({"header": table[c["uid"]]["header"].strip()[:60], **c}, ensure_ascii=False) for c in cases]
        OUT_ROWS.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
