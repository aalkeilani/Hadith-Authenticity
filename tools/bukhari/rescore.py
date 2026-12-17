"""K5: score candidate Bukhari chains with the canonical v61 fusion (sidecar).

Imports engine/fusion_v49e11.py read-only (its module-level loaders read the
canonical inputs from the working directory; the `__main__` block that writes
six_books_fused_v61.json does not run). Then:
  1. regression: re-fuse v61's own stored bound_chains and compare with the
     stored `fused` (must match);
  2. fuse the candidate chains (docs/proposals/bukhari/bukhari_v2_chains.json)
     the same way, with the same dedupe;
  3. write docs/proposals/bukhari/bukhari_candidate_scores.json and a diff
     report. NOT canonical: Pax adopts or rejects.

    WORK=/tmp/k5 python3 tools/bukhari/rescore.py
WORK must hold (or link) tahdhib_merged_v49ks.jsonl, graph_v49g2.jsonl,
fit_pass1_ent19_posteriors.json, pass2_delta_pair_rank5b.jsonl,
layer3_edges_ent20h.jsonl (data/canonical) and tadlis_tiers_e4_flat.json,
itemA_stub_audit.json (`git show HEAD:data/artifacts/<f>`).
"""
import importlib.util
import json
import os
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "proposals" / "bukhari"
AR = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def _expit_shim():
    """The engine imports scipy.special.expit only. Without scipy, supply the
    same logistic function (numerically stable form)."""
    try:
        import scipy.special  # noqa: F401
        return
    except ImportError:
        pass
    import types
    import numpy as np

    def expit(x):
        x = np.asarray(x, dtype=float)
        return np.where(x >= 0, 1.0 / (1.0 + np.exp(-x)), np.exp(x) / (1.0 + np.exp(x)))
    scipy = types.ModuleType("scipy")
    special = types.ModuleType("scipy.special")
    special.expit = expit
    scipy.special = special
    sys.modules["scipy"], sys.modules["scipy.special"] = scipy, special


def load_engine(work):
    _expit_shim()
    cwd = os.getcwd()
    os.chdir(work)
    try:
        spec = importlib.util.spec_from_file_location("fusion_v49e11_ro", ROOT / "engine" / "fusion_v49e11.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        os.chdir(cwd)
    return mod


def fuse(mod, chains):
    uniq, seen = [], set()
    for b in chains:
        key = tuple(-1 if x is None else x for x in b)
        if key not in seen:
            seen.add(key)
            uniq.append(b)
    return mod.fuse_unit(uniq)


def pct(xs, q):
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(q * len(xs)))], 4) if xs else None


def by_len(out, cand, canon):
    """Median score change grouped by whether the candidate's longest bound
    chain has more, the same or fewer bound links than v61's. A longer chain
    (e.g. the Companion hop v61 dropped) multiplies in one more hop factor."""
    def n(chs):
        return max((sum(x is not None for x in c) for c in chs), default=0)
    g = {"longer": [], "same": [], "shorter": []}
    for k, v in out.items():
        if v["fused"] is None or v["v61_fused"] is None:
            continue
        d = n(cand[k]) - n(canon[k]["bound_chains"])
        g["longer" if d > 0 else "same" if d == 0 else "shorter"].append(v["fused"] - v["v61_fused"])
    return {k: {"units": len(xs), "median_diff": round(statistics.median(xs), 4) if xs else None} for k, xs in g.items()}


def main():
    work = os.environ.get("WORK", "/tmp/k5")
    mod = load_engine(work)
    v61 = json.loads((ROOT / "data" / "canonical" / "six_books_fused_v61.json").read_text(encoding="utf-8"))
    canon = {}
    for u in v61["units"]["bukhari"]:
        canon.setdefault(u["num"].translate(AR), u)
    # 1. regression identity
    n_reg, n_bad = 0, []
    for k, u in canon.items():
        if u.get("fused") is None:
            continue
        f, *_ = fuse(mod, u["bound_chains"])
        n_reg += 1
        if f is None or abs(f - u["fused"]) > 1e-9:
            n_bad.append(k)
    print(f"regression: {n_reg} scored v61 units re-fused, {len(n_bad)} mismatches {n_bad[:10]}")
    # 2. candidate chains
    cand = json.loads((OUT / "bukhari_v2_chains.json").read_text(encoding="utf-8"))
    out = {}
    for k, chains in cand.items():
        f, single, bn, n_used = fuse(mod, chains)
        c = canon.get(k, {})
        out[k] = {"fused": f, "best_single": single, "bottleneck": bn, "n_used": n_used,
                  "v61_fused": c.get("fused"), "v61_bottleneck": c.get("bottleneck")}
    both = [(v["v61_fused"], v["fused"]) for v in out.values() if v["fused"] is not None and v["v61_fused"] is not None]
    only_new = sum(1 for v in out.values() if v["fused"] is not None and v["v61_fused"] is None)
    only_old = sum(1 for v in out.values() if v["fused"] is None and v["v61_fused"] is not None)
    diffs = [b - a for a, b in both]
    report = {
        "status": "CANDIDATE - not canonical; Pax adopts or rejects",
        "engine": "engine/fusion_v49e11.py fuse_unit (imported read-only)",
        "chains": "docs/proposals/bukhari/bukhari_v2_chains.json (binder v2.2, K4 re-cut text)",
        "regression": {"v61_units_refused": n_reg, "mismatches": len(n_bad)},
        "units": len(out),
        "scored_candidate": sum(1 for v in out.values() if v["fused"] is not None),
        "scored_v61": sum(1 for v in canon.values() if v.get("fused") is not None),
        "scored_both": len(both), "scored_only_candidate": only_new, "scored_only_v61": only_old,
        "candidate_p10_p50_p90": [pct([v["fused"] for v in out.values() if v["fused"] is not None], q) for q in (.1, .5, .9)],
        "v61_p10_p50_p90": [pct([v.get("fused") for v in canon.values() if v.get("fused") is not None], q) for q in (.1, .5, .9)],
        "diff_on_both": {"median": round(statistics.median(diffs), 4) if diffs else None,
                         "mean": round(statistics.mean(diffs), 4) if diffs else None,
                         "up_by_0.1": sum(d > 0.1 for d in diffs), "down_by_0.1": sum(d < -0.1 for d in diffs),
                         "within_0.01": sum(abs(d) <= 0.01 for d in diffs)},
        "diff_by_bound_length_vs_v61": by_len(out, cand, canon),
        "bottleneck_changed_on_both": sum(1 for v in out.values() if v["fused"] is not None and v["v61_fused"] is not None
                                          and v["bottleneck"] != v["v61_bottleneck"]),
    }
    (OUT / "bukhari_candidate_scores.json").write_text(
        json.dumps({"report": report, "units": out}, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
