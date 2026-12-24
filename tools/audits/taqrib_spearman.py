"""C4: re-measure the headline Spearman against the held-out Taqrib grades.

Read-only. Nothing here feeds back into any score; the Taqrib stays held out.
The headline (README, docs/BENCHMARKS.md) is 0.708 on the "frozen cohort":
the narrators of results/frozen_cohort_keys.json that have, in the fit being
measured, at least 3 verdicts and a Taqrib grade other than maqbul / mastur.
The grade scale is read from the engine's own source (GRADE_MAP), as
engine/frozen_eval_ent19.py does.

  python tools/audits/taqrib_spearman.py            print the results
  python tools/audits/taqrib_spearman.py --write    also write the JSON

Stdlib only. Needs data/canonical, results/, engine/ and, for the comparison
with earlier fits, data/artifacts/.
"""
from __future__ import annotations

import argparse
import collections
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "explorer"))
from calibration import _ranks, taqrib_rank  # noqa: E402

CANONICAL = ROOT / "data" / "canonical" / "fit_pass1_ent19_posteriors.json"
TABLE = ROOT / "data" / "canonical" / "tahdhib_merged_v49ks.jsonl"
FIT_INPUT = ROOT / "data" / "artifacts" / "tahdhib_merged_v49is.jsonl"
COHORT = ROOT / "results" / "frozen_cohort_keys.json"
GRADE_SOURCE = ROOT / "engine" / "fit_pass1_ent19.py"
OUT = ROOT / "docs" / "proposals" / "taqrib_spearman.json"
FITS = {
    "ent12": "fit_pass1_ent12_posteriors.json",
    "ent15": "fit_pass1_ent15_posteriors_plus.json",
    "ent18": "fit_pass1_ent18_posteriors.json",
}
BOOT, SEED, MIN_OBS = 2000, 2026, 3
# Words that say "Companion" in a Taqrib entry (including "saw the Prophet").
COMPANION_WORDS = re.compile("صحاب|صحب|أم المؤمنين|رؤية")


def key(o: dict) -> str:
    """The engine's narrator key: entry number and the first 20 letters of the header."""
    return f"{o.get('entry')}|{(o.get('header') or '')[:20]}"


def load(path: Path) -> dict:
    return {key(o): o for o in json.loads(path.read_text(encoding="utf-8"))}


def engine_grade_rank():
    """GRADE_MAP and grade_rank, taken unchanged from the engine's source."""
    src = GRADE_SOURCE.read_text(encoding="utf-8")
    ns: dict = {}
    exec(src[src.index("GRADE_MAP"):src.index("A_x, A_y")], ns)  # noqa: S102 (our own engine file)
    return ns["grade_rank"]


def spearman(x, y) -> float:
    rx, ry = _ranks(x), _ranks(y)
    m = (len(x) + 1) / 2
    cov = sum((a - m) * (b - m) for a, b in zip(rx, ry))
    return cov / (sum((a - m) ** 2 for a in rx) * sum((b - m) ** 2 for b in ry)) ** 0.5


def grades(post: dict, keys, grade_rank, min_obs=MIN_OBS, keep_b=False) -> dict:
    """key -> grade rank for the narrators the engine's evaluation would use."""
    out = {}
    for k in keys:
        o = post.get(k)
        if o is None or "mem_mean" not in o or o.get("n_obs", 0) < min_obs:
            continue
        rk, is_b = grade_rank(o.get("grade_raw"))
        if rk is not None and (keep_b or not is_b):
            out[k] = rk
    return out


def score(post: dict, answer: dict) -> dict:
    ks = [k for k in answer if k in post and "mem_mean" in post[k]]
    return {"n": len(ks), "rho": round(spearman([post[k]["mem_mean"] for k in ks], [answer[k] for k in ks]), 4)}


def concordance(post: dict, answer: dict) -> float:
    """Of all pairs with different grades, the share the engine puts in the same order."""
    by = collections.defaultdict(list)
    for k, g in answer.items():
        by[g].append(post[k]["mem_mean"])
    gs, good, total = sorted(by), 0.0, 0
    for i, lo in enumerate(gs):
        for hi in gs[i + 1:]:
            for a in by[lo]:
                good += sum((b > a) + 0.5 * (b == a) for b in by[hi])
            total += len(by[lo]) * len(by[hi])
    return round(good / total, 4)


def bootstrap(new: dict, answer: dict, old: dict | None = None) -> dict:
    """95% interval by resampling narrators; with `old`, also of the difference new - old."""
    rnd, ks = random.Random(SEED), list(answer)
    rho, diff = [], []
    for _ in range(BOOT):
        s = rnd.choices(ks, k=len(ks))
        y = [answer[k] for k in s]
        r = spearman([new[k]["mem_mean"] for k in s], y)
        rho.append(r)
        if old is not None:
            diff.append(r - spearman([old[k]["mem_mean"] for k in s], y))

    def ends(v):
        v = sorted(v)
        return [round(v[int(0.025 * len(v))], 3), round(v[int(0.975 * len(v)) - 1], 3)]
    return {"rho": ends(rho), **({"difference": ends(diff)} if old is not None else {})}


def why_left_out(post: dict, cohort, grade_rank) -> dict:
    c = collections.Counter()
    for k in cohort:
        o = post.get(k)
        rk, is_b = grade_rank((o or {}).get("grade_raw"))
        c["not in the fit" if o is None else "no Taqrib grade linked" if not o.get("grade_raw")
          else "maqbul or mastur (left out by design)" if is_b
          else "grade wording not on the engine's scale" if rk is None
          else "fewer than 3 verdicts" if o.get("n_obs", 0) < MIN_OBS else "used"] += 1
    return dict(c)


def fitted_ibn_hajar_keys(rows) -> set:
    """Narrators with a verdict credited to Ibn Hajar that the fit reads on either axis."""
    return {key(r) for r in rows for g in r.get("groups") or []
            if g.get("critic") == "ابن حجر" and g.get("grm_eligible")
            and g.get("scope_kind") in ("GLOBAL", "GLOBAL_EXCEPT_PAIR") and any(v is not None for v in g.get("obs_2d") or [])}


def read_rows(path: Path) -> list:
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def companion_flag(rows) -> dict:
    """is_sahabi rows whose Taqrib entry gives an ordinary grade, not Companionship."""
    flagged = [r for r in rows if r.get("is_sahabi")]
    raw = [(r, (r.get("taqrib") or {}).get("grade_raw")) for r in flagged]
    ordinary = [r for r, g in raw if g and not COMPANION_WORDS.search(g)]
    late = [r for r in ordinary if isinstance(r.get("med_death"), (int, float)) and r["med_death"] > 120]
    return {"flagged": len(flagged), "with_taqrib_grade": sum(bool(g) for _, g in raw),
            "ordinary_grade": len(ordinary), "ordinary_grade_and_died_after_120": len(late)}


def measure_canonical() -> dict:
    """What needs only data/canonical and engine/: the two whole-population values."""
    gr, post = engine_grade_rank(), load(CANONICAL)
    return {"all_graded": score(post, grades(post, post, gr, min_obs=0)),
            "all_graded_3_verdicts": score(post, grades(post, post, gr))}


def sensitivity(post: dict, answer: dict, cohort, grade_rank, rows, flagged: set) -> dict:
    hajar = fitted_ibn_hajar_keys(rows)
    links = collections.Counter(post[k]["taqrib_no"] for k in answer)
    fine = {k: -taqrib_rank(post[k]["grade_raw"])[0] for k in answer if taqrib_rank(post[k]["grade_raw"])}
    without = lambda drop: score(post, {k: g for k, g in answer.items() if k not in drop})  # noqa: E731
    return {
        "without narrators Ibn Hajar himself judges in the fit": without(hajar),
        "without narrators flagged as Companions": without(flagged),
        "without Taqrib entries linked to two narrators": without({k for k in answer if links[post[k]["taqrib_no"]] > 1}),
        "with maqbul and mastur added at 2.5": score(post, grades(post, cohort, grade_rank, keep_b=True)),
        "same narrators, the Explorer's finer grade scale": score(post, fine),
    }


def common_cohort(fits: dict, grade_rank) -> dict:
    """The second quoted number (0.581): narrators with 3 verdicts in both ent15 and ent19.
    engine/frozen_eval_ent19.py takes their grades from ent15's file, so from the old links."""
    old, new = fits["ent15"], fits["ent19"]
    def answer(source):
        g = grades(source, old.keys() & new.keys(), grade_rank)
        return {k: v for k, v in g.items() if min(old[k].get("n_obs", 0), new[k].get("n_obs", 0)) >= MIN_OBS
                and "mem_mean" in old[k] and "mem_mean" in new[k]}
    old_links, new_links = answer(old), answer(new)
    return {"quoted": 0.581, **{f"{m}, {name}": score(fits[m], a) for m in ("ent15", "ent18", "ent19")
                                for name, a in (("old links", old_links), ("today's links", new_links))},
            "interval_95_ent18_to_ent19_todays_links": bootstrap(new, new_links, fits["ent18"])["difference"]}


def measure() -> dict:
    gr = engine_grade_rank()
    cohort = sorted(json.loads(COHORT.read_text(encoding="utf-8")))
    new = load(CANONICAL)
    fits = {n: load(ROOT / "data" / "artifacts" / f) for n, f in FITS.items()} | {"ent19": new}
    answers = {n: grades(p, cohort, gr) for n, p in fits.items()}
    old_a, new_a = answers["ent15"], answers["ent19"]
    both = old_a.keys() & new_a.keys()
    changed = {k for k in both if old_a[k] != new_a[k]}
    pick = lambda a, ks: {k: a[k] for k in sorted(ks)}  # noqa: E731
    rows = read_rows(FIT_INPUT)
    flagged = {k for k in new_a if new[k]["sahabi"]}
    return {
        "headline": {**score(new, new_a), "quoted": 0.708, "interval_95": bootstrap(new, new_a)["rho"],
                     "pairs_in_same_order": concordance(new, new_a)},
        "harness_check_ent15": {**score(fits["ent15"], old_a), "quoted": 0.602},
        "cohort": {"keys": len(cohort), **why_left_out(new, cohort, gr)},
        "memory_by_answer_key": {m: {f"grades of {a}": score(fits[m], answers[a]) for a in ("ent15", "ent18", "ent19")}
                                 for m in fits},
        "answer_key_change_ent15_to_ent19": {
            "in_both": len(both), "left": len(old_a) - len(both), "entered": len(new_a) - len(both), "grade_changed": len(changed),
            "changed_old_memory_old_grade": score(fits["ent15"], pick(old_a, changed)),
            "changed_old_memory_new_grade": score(fits["ent15"], pick(new_a, changed)),
            "unchanged_old_memory": score(fits["ent15"], pick(new_a, both - changed)),
            "unchanged_new_memory": score(new, pick(new_a, both - changed)),
        },
        "fit_change_on_todays_grades": {"from": "ent15", "to": "ent19",
                                        **bootstrap(new, new_a, fits["ent15"])},
        "common_cohort": common_cohort(fits, gr),
        "wider_populations": {**measure_canonical(),
                              "3_verdicts_outside_cohort": score(new, grades(new, new.keys() - set(cohort), gr))},
        "sensitivity": sensitivity(new, new_a, cohort, gr, rows, flagged),
        "ibn_hajar_in_the_fit": {"narrators": len(fitted_ibn_hajar_keys(rows)),
                                 "in_measured_cohort": len(fitted_ibn_hajar_keys(rows) & new_a.keys())},
        "companion_flag": {**companion_flag(read_rows(TABLE)), "in_measured_cohort": len(flagged)},
        "bootstrap": {"resamples": BOOT, "seed": SEED},
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write", action="store_true", help=f"write {OUT.relative_to(ROOT)}")
    args = ap.parse_args()
    text = json.dumps(measure(), ensure_ascii=False, indent=1)
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)
    if args.write:
        OUT.write_text(text + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
