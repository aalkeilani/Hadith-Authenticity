"""B7, second part: which chains and scores depend on the Companion flag?  Read-only.

The flag enters a score at one place only: the memory (and honesty) of a narrator
*as a student*, on the hop to the man he heard from. The last man of a chain has no
such hop, so there the flag does nothing. For a student it works in two ways:
  prior     he has critics' verdicts: the fit starts him at 1.64 (sd 0.55) instead of 0 (sd 1);
  footprint he has no fitted value: the rule on his number of students is switched off.
Both are recomputed here for each narrator with the flag turned over, using the stored
parameters of the fit, and nothing else changes. No hadith is rescored.

  python tools/audits/companion_effect.py [--write]
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import statistics
import sys

import companion_flag as flag

ROOT = flag.ROOT
CANON = ROOT / "data" / "canonical"
FIT_INPUT = ROOT / "data" / "artifacts" / "tahdhib_merged_v49is.jsonl"
PARAMS = ROOT / "data" / "artifacts" / "fit_pass1_ent19_params.json"
SCORED = ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json")
OUT = ROOT / "docs" / "proposals" / "companion_effect.json"
GRID = [-6.0 + 0.1 * i for i in range(151)]       # the engine's posterior grid
AXES = {"hon": (0, (2.33, 0.45)), "mem": (1, (1.64, 0.55))}   # axis -> (index, Companion prior)
EPS, LISTING = 0.05, "ابن حبان [ثقات]"


def expit(x: float) -> float:
    return 1 / (1 + math.exp(-x)) if x > -700 else 0.0


def critic(g: dict) -> str:
    """As critic_key in engine/fit_pass1_ent19.py."""
    listing = g["critic"] == "ابن حبان" and ("الثقات" in " ".join(g.get("phrases", [])) or g.get("semantics") == ["LISTING_POS"])
    return LISTING if listing else g["critic"]


def observations(row: dict, axis: int) -> list:
    """The verdicts the fit reads for this narrator, without the bare listings."""
    return [(critic(g), int(g["obs_2d"][axis]), float(g.get("fit_weight", 1.0))) for g in row.get("groups") or []
            if g.get("grm_eligible") and g.get("scope_kind") in ("GLOBAL", "GLOBAL_EXCEPT_PAIR")
            and (g.get("obs_2d") or [None, None])[axis] is not None and critic(g) != LISTING]


def posterior_mean(obs: list, params: dict, prior: tuple) -> float:
    """The engine's posterior mean with its stored cut points and critic parameters."""
    cuts, (mu, sd) = [-math.inf, *params["cutpoints"], math.inf], prior
    logp = []
    for x in GRID:
        lp = -0.5 * ((x - mu) / sd) ** 2
        for name, y, weight in obs:
            c = params["critics"][name]
            hi, lo = (expit(cuts[k] - c["beta"] - c["alpha"] * x) if math.isfinite(cuts[k]) else float(k > 0) for k in (y + 1, y))
            lp += weight * math.log((1 - EPS) * max(hi - lo, 0.0) + EPS / (len(cuts) - 1))
        logp.append(lp)
    top = max(logp)
    w = [math.exp(v - top) for v in logp]
    return sum(a * b for a, b in zip(w, GRID)) / sum(w)


def footprint(row: dict) -> float:
    n = row.get("students_n") or 0
    return 0.25 if n >= 5 else -0.45 if n <= 1 else 0.0


def hop_value(row: dict, fit_row: dict, stored: dict | None, params: dict, flagged: bool) -> dict:
    """How the narrator counts as a student: fidelity x honesty, under either flag."""
    if stored is None:
        eta = {"mem": 0.0 if flagged else footprint(row), "hon": 0.0}
        way = "footprint"
    else:
        eta, way = {}, "none"
        for name, (axis, companion) in AXES.items():
            obs = observations(fit_row, axis)
            if obs:
                eta[name], way = posterior_mean(obs, params[name], companion if flagged else (0.0, 1.0)), "prior"
            else:                                     # a listing only: its fixed prior overrides the flag
                eta[name] = stored.get(f"{name}_mean", 0.0)
    return {"way": way, "mem": eta["mem"], "factor": expit(1.4 + eta["mem"]) * expit(3.0 + 0.7 * eta["hon"])}


def used_part(chain: list) -> list:
    """The part of a chain that is scored (as `fuse_unit` in engine/fusion_v49e10.py)."""
    k = len(chain)
    while k and chain[k - 1] is not None:
        k -= 1
    if len(chain) < 2 or any(x is not None for x in chain[:k]) or (len(chain) - k) / len(chain) < 0.5:
        return []
    seg = [x for i, x in enumerate(chain[k:]) if i == 0 or x != chain[k:][i - 1]]
    return seg if len(seg) > 1 else []


def scored_units():
    for name in SCORED:
        for book, units in json.loads((CANON / name).read_text(encoding="utf-8"))["units"].items():
            for pos, u in enumerate(units):
                if u.get("fused") is not None:
                    yield book, pos, [s for s in map(used_part, u.get("bound_chains") or []) if s]


def chain_use(units) -> tuple:
    """uid -> units where he is a student / only the last man; and the student sets per unit."""
    student, last, by_unit = collections.Counter(), collections.Counter(), []
    for book, _pos, chains in units:
        inside = {x for c in chains for x in c[:-1]}
        student.update(inside)
        last.update({c[-1] for c in chains} - inside)
        by_unit.append((book, inside))
    return student, last, by_unit


def load_posteriors(rows: list) -> list:
    post = {f"{o['entry']}|{o['header'][:20]}": o
            for o in json.loads((CANON / "fit_pass1_ent19_posteriors.json").read_text(encoding="utf-8"))}
    return [post.get(f"{r.get('entry')}|{(r.get('header') or '')[:20]}") for r in rows]


def check_reproduction(rows, fit_rows, posts, params) -> dict:
    """Do the stored parameters give back the stored memory values?"""
    gaps = [abs(posterior_mean(obs, params["mem"], AXES["mem"][1] if f["is_sahabi"] else (0.0, 1.0)) - p["mem_mean"])
            for f, p in zip(fit_rows, posts) if p and "mem_mean" in p and p["header"] == f["header"]
            for obs in [observations(f, 1)] if obs]
    return {"narrators": len(gaps), "largest_gap": round(max(gaps), 4), "within_0.01": sum(g <= 0.01 for g in gaps)}


def group_effect(uids, rows, fit_rows, posts, params, student, last, by_unit) -> dict:
    """The effect of the present flag against its opposite, for one group of narrators."""
    changes, ways = {}, collections.Counter()
    for u in uids:
        now = hop_value(rows[u], fit_rows[u], posts[u], params, bool(rows[u]["is_sahabi"]))
        other = hop_value(rows[u], fit_rows[u], posts[u], params, not rows[u]["is_sahabi"])
        ways[now["way"]] += 1
        if abs(now["factor"] - other["factor"]) > 1e-9:
            changes[u] = other["factor"] / now["factor"] - 1
    touched = [(book, s & changes.keys()) for book, s in by_unit if s & changes.keys()]
    sizes = [changes[u] for u in changes if student[u]]
    top = sorted(changes, key=lambda u: -student[u])[:12]
    return {
        "narrators": len(uids), "flag_works_through": dict(ways),
        "units_only_as_last_man": sum(last[u] for u in uids), "units_as_student": sum(1 for _b, s in by_unit if s & uids),
        "narrators_whose_hop_would_change": len(sizes), "units_whose_score_would_change": len(touched),
        "units_by_book": dict(collections.Counter(b for b, _ in touched).most_common()),
        "median_change_of_the_hop": round(statistics.median(sizes), 3) if sizes else None,
        "hop_would_fall": sum(c < 0 for c in sizes), "hop_would_rise": sum(c > 0 for c in sizes),
        "largest_fall_and_rise": [round(min(sizes), 3), round(max(sizes), 3)] if sizes else None,
        "most_used": [{"uid": u, "header": rows[u]["header"].strip()[:60], "units_as_student": student[u],
                       "change": round(changes[u], 3)} for u in top if student[u]],
    }


def blocked_repairs(rows: list, wrong: set) -> int:
    """Ahmad's units where the last name is unbound and the man before it carries a wrong flag.
    engine/musnad_fusion7.py then takes him for the Companion and leaves the gap open."""
    units = json.loads((CANON / "musnad_ahmad_scored_v4.json").read_text(encoding="utf-8"))["units"]["ahmad"]

    def blocked(chain):
        bound = [x for x in chain if x is not None]
        return bool(bound) and chain[-1] is None and bound[-1] in wrong and (flag.death(rows[bound[-1]]) or 999) > 110
    return sum(any(blocked(c) for c in u.get("bound_chains") or []) for u in units)


def measure(judged=None) -> dict:
    rows, fit_rows = flag.read_jsonl(flag.TABLE), flag.read_jsonl(FIT_INPUT)
    judged = judged or flag.rows_judged(rows)
    params, posts = json.loads(PARAMS.read_text(encoding="utf-8")), load_posteriors(rows)
    student, last, by_unit = chain_use(scored_units())
    groups = collections.defaultdict(set)
    for r in judged:
        if r["flag"] or r["verdict"] == "companion":
            groups[f"{'flagged' if r['flag'] else 'not flagged'}, {r['verdict']}"].add(r["uid"])
    flagged = {r["uid"] for r in judged if r["flag"]}
    wrong = groups["flagged, wrongly (not + no narrator)"] = groups["flagged, not"] | groups["flagged, no narrator"]
    return {"scored_units": len(by_unit), "reproduction": check_reproduction(rows, fit_rows, posts, params),
            "ahmad_units_with_a_gap_left_open": blocked_repairs(rows, wrong),
            "all_flagged": group_effect(flagged, rows, fit_rows, posts, params, student, last, by_unit),
            **{g: group_effect(u, rows, fit_rows, posts, params, student, last, by_unit) for g, u in sorted(groups.items())}}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help=f"write {OUT.relative_to(ROOT)}")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    text = json.dumps(measure(), ensure_ascii=False, indent=1)
    print(text)
    if args.write:
        OUT.write_text(text + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
