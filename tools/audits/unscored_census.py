"""B5: why is `fused` None? A census of unscored units per book (report only).

    python3 tools/audits/unscored_census.py

Reads data/canonical/{six_books_fused_v61,item6_books_fused,musnad_ahmad_scored_v4}.json
and writes docs/proposals/unscored_units_census.json. Nothing under data/ is written.

The rule is the one in engine/fusion_v49e11.py fuse_unit, restated here so the
script needs no engine import. A chain (collector first, Companion last, None =
a name the binder could not bind) is USED when:
  * it has at least 2 names;
  * its bound names form a clean Companion-side suffix (no None after the
    first bound name);
  * that suffix is at least half of the chain;
  * the suffix has at least 2 distinct narrators.
A unit is scored when at least one chain is used. Each unscored unit is given
one reason: a unit flag if present, otherwise the reason its chains fail. A
multi-chain unit whose chains fail for different reasons is counted as "mixed".
"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CANON = ROOT / "data" / "canonical"
OUT = ROOT / "docs" / "proposals" / "unscored_units_census.json"
FILES = ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json")

REASONS = {
    "balagha": "flagged balagha (a report with no chain, «بلغني»); not scored by design",
    "sludge": "flagged sludge (text that is not a hadith unit)",
    "continuation": "flagged continuation (Musnad Ahmad: continues the previous unit)",
    "no_chain": "no chain stored for the unit",
    "one_name": "chain has a single name",
    "companion_end_unbound": "the last name (Companion end) is unbound, so there is no bound suffix",
    "gap_inside": "an unbound name sits between bound names",
    "suffix_under_half": "bound suffix is clean but shorter than half the chain",
    "degenerate": "bound suffix names one narrator only",
    "mixed": "several chains, failing for different reasons",
    "rule_passes": "a chain passes the rule above, yet fused is None (unexplained here)",
}


def chain_reason(c):
    if not c or len(c) < 2:
        return "one_name"
    if c[-1] is None:
        return "companion_end_unbound"
    k = len(c)
    while k > 0 and c[k - 1] is not None:
        k -= 1
    if any(x is not None for x in c[:k]):
        return "gap_inside"
    if (len(c) - k) / len(c) < 0.5:
        return "suffix_under_half"
    seg = c[k:]
    if len([x for i, x in enumerate(seg) if i == 0 or x != seg[i - 1]]) < 2:
        return "degenerate"
    return "rule_passes"


def unit_reason(u):
    for flag in ("balagha", "sludge", "continuation"):
        if u.get(flag):
            return flag
    chains = u.get("bound_chains") or []
    if not chains:
        return "no_chain"
    rs = {chain_reason(c) for c in chains}
    if "rule_passes" in rs:
        return "rule_passes"
    return rs.pop() if len(rs) == 1 else "mixed"


def candidate_bukhari():
    """Same census on the Track K candidate chains (docs/proposals/bukhari, not
    canonical), and how many canonical-unscored Bukhari units it scores.
    Units are matched by printed number."""
    d = ROOT / "docs" / "proposals" / "bukhari"
    try:
        ch = json.loads((d / "bukhari_v2_chains.json").read_text(encoding="utf-8"))
        sc = json.loads((d / "bukhari_candidate_scores.json").read_text(encoding="utf-8"))["units"]
    except FileNotFoundError:
        return None
    c = Counter(unit_reason({"bound_chains": v}) for k, v in ch.items() if (sc.get(k) or {}).get("fused") is None)
    tr = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
    us = json.loads((CANON / FILES[0]).read_text(encoding="utf-8"))["units"]["bukhari"]
    un = [u for u in us if u.get("fused") is None]
    got = Counter(unit_reason(u) for u in un if (sc.get(u["num"].translate(tr)) or {}).get("fused") is not None)
    return {"candidate_units": len(ch), "candidate_unscored": sum(c.values()), "candidate_reasons": dict(c.most_common()),
            "canonical_unscored": len(un), "of_which_scored_by_candidate": sum(got.values()),
            "scored_by_candidate_by_canonical_reason": dict(got.most_common())}


def main():
    books, total, examples = {}, Counter(), {}
    scored_but_fails = 0
    for fname in FILES:
        for book, us in json.loads((CANON / fname).read_text(encoding="utf-8"))["units"].items():
            c, nones, one_gap_pos = Counter(), Counter(), Counter()
            unscored = 0
            for pos, u in enumerate(us):
                if u.get("fused") is not None:
                    if unit_reason(u) != "rule_passes":
                        scored_but_fails += 1
                    continue
                unscored += 1
                r = unit_reason(u)
                c[r] += 1
                total[r] += 1
                ex = examples.setdefault(r, [])
                if len([e for e in ex if e["book"] == book]) < 2 and len(ex) < 8:
                    ex.append({"book": book, "pos": pos, "num": u.get("num"), "bound_chains": (u.get("bound_chains") or [])[:3]})
                chains = u.get("bound_chains") or []
                if r in ("companion_end_unbound", "gap_inside", "suffix_under_half") and len(chains) == 1:
                    ch = chains[0]
                    n = sum(x is None for x in ch)
                    nones[min(n, 4)] += 1
                    if n == 1:
                        i = ch.index(None)
                        one_gap_pos["collector end" if i == 0 else "Companion end" if i == len(ch) - 1 else "middle"] += 1
            books[book] = {"units": len(us), "unscored": unscored, "share": round(unscored / len(us), 4),
                           "reasons": dict(c.most_common()),
                           "single_chain_binding_failures_by_unbound_names": dict(sorted(nones.items())),
                           "one_unbound_name_where": dict(one_gap_pos.most_common())}
            print(f"{book:13s} units {len(us):6d} unscored {unscored:5d} ({unscored / len(us):5.1%})  {dict(c.most_common())}")
            print(f"{'':13s} single-chain binding failures by number of unbound names (4 = 4+): {dict(sorted(nones.items()))}; one unbound name at: {dict(one_gap_pos.most_common())}")
    cand = candidate_bukhari()
    n_units = sum(b["units"] for b in books.values())
    n_un = sum(b["unscored"] for b in books.values())
    one = sum(b["single_chain_binding_failures_by_unbound_names"].get(1, 0) for b in books.values())
    rep = {"rule": __doc__.split("A chain")[1].split("A unit is scored")[0].strip(), "reasons": REASONS,
           "units": n_units, "unscored": n_un, "by_reason": dict(total.most_common()),
           "single_chain_units_blocked_by_exactly_one_unbound_name": one,
           "scored_units_that_fail_the_restated_rule": scored_but_fails,
           "bukhari_candidate_comparison": cand, "books": books, "examples": examples}
    OUT.write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"TOTAL units {n_units} unscored {n_un} ({n_un / n_units:.1%}) {dict(total.most_common())}")
    print(f"Bukhari, Track K candidate (not canonical): {cand}")
    print(f"blocked by exactly one unbound name (single-chain): {one}; scored units failing the restated rule: {scored_but_fails}")


if __name__ == "__main__":
    main()
