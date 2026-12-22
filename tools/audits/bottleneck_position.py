"""B4: where does the 'bottleneck' fall in a chain, and why? (report only)

    WORK=/tmp/k5 python3 tools/audits/bottleneck_position.py
WORK holds the canonical inputs listed in tools/bukhari/rescore.py (the engine
module is imported read-only to reuse its hop parameters; nothing is rescored
or written under data/).

The engine's bottleneck (engine/fusion_v49e11.py fuse_unit) is the node with
the lowest `faithful` value, and `faithful` is CUMULATIVE from the Companion
side: faithful(v) = TH_v * F_v * (1 - prod(1 - faithful(teacher) * p_link)).
On a single chain it can only fall toward the collector, so the minimum sits
at the collector's shaykh (position 0) by construction.

Measured here, over the eleven books:
  1. the position of the stored bottleneck in its chain;
  2. the per-hop alternative: the hop with the lowest own factor
     p_link * F * TH, and the narrators it would name.
Writes docs/proposals/bottleneck_position_audit.json.
"""
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "bukhari"))
import rescore  # noqa: E402

CANON = ROOT / "data" / "canonical"
OUT = ROOT / "docs" / "proposals" / "bottleneck_position_audit.json"


def used_suffix(mod, bound):
    """The part of a chain fuse_unit uses: the bound Companion-side suffix."""
    if not bound or len(bound) < 2:
        return None
    k = mod.bound_suffix(bound)
    if k is None or (len(bound) - k) / len(bound) < 0.5:
        return None
    seg = bound[k:]
    seg = [x for i, x in enumerate(seg) if i == 0 or x != seg[i - 1]]
    return seg if len(seg) >= 2 else None


def main():
    mod = rescore.load_engine(os.environ.get("WORK", "/tmp/k5"))
    rows = mod.rows
    name = lambda u: (rows[u].get("header") or "").strip()[:70]  # noqa: E731
    books, pos_all, weak_pos_all = {}, Counter(), Counter()
    bn_count, weak_count = Counter(), Counter()
    same_node = total_single = 0
    cache = {}

    def hop(s, t):
        if (s, t) not in cache:
            p, f, th = mod.hop_params(s, t)
            cache[(s, t)] = p * f * th
        return cache[(s, t)]

    for fname in ("six_books_fused_v61.json", "item6_books_fused.json", "musnad_ahmad_scored_v4.json"):
        for book, us in json.loads((CANON / fname).read_text(encoding="utf-8"))["units"].items():
            b = {"scored": 0, "single_chain": 0, "single_bn_at_0": 0, "multi": 0, "multi_bn_at_0_of_some_chain": 0,
                 "bn_not_in_chain": 0, "weak_hop_pos": Counter(), "chain_len": Counter()}
            for u in us:
                bn = u.get("bottleneck")
                if u.get("fused") is None or bn is None:
                    continue
                b["scored"] += 1
                segs = [s for s in (used_suffix(mod, c) for c in u.get("bound_chains") or []) if s]
                if not segs:
                    continue
                positions = [s.index(bn) for s in segs if bn in s]
                if not positions:
                    b["bn_not_in_chain"] += 1
                    continue
                if len(segs) == 1:
                    s = segs[0]
                    b["single_chain"] += 1
                    b["single_bn_at_0"] += positions[0] == 0
                    pos_all[min(positions[0], 6)] += 1
                    b["chain_len"][min(len(s), 8)] += 1
                    # per-hop alternative: hop i is student s[i] <- teacher s[i+1]
                    f = [hop(s[i], s[i + 1]) for i in range(len(s) - 1)]
                    i = min(range(len(f)), key=lambda j: f[j])
                    b["weak_hop_pos"][min(i, 6)] += 1
                    weak_pos_all[min(i, 6)] += 1
                    weak_count[s[i]] += 1
                    bn_count[bn] += 1
                    total_single += 1
                    same_node += s[i] == bn
                else:
                    b["multi"] += 1
                    b["multi_bn_at_0_of_some_chain"] += 0 in positions
            b["weak_hop_pos"] = dict(sorted(b["weak_hop_pos"].items()))
            b["chain_len"] = dict(sorted(b["chain_len"].items()))
            books[book] = b
            print(f"{book:13s} scored {b['scored']:6d} | single-chain {b['single_chain']:6d}, bottleneck at position 0: {b['single_bn_at_0']:6d}"
                  f" | multi {b['multi']:5d}, at position 0 of some chain: {b['multi_bn_at_0_of_some_chain']:5d} | weakest hop pos {b['weak_hop_pos']}")

    def top(c, n=15):
        return [{"uid": u, "units": k, "header": name(u), "as_engine_bottleneck": bn_count[u], "as_weakest_hop": weak_count[u]}
                for u, k in c.most_common(n)]

    rep = {
        "books": books,
        "single_chain_units": total_single,
        "single_chain_bottleneck_position": dict(sorted(pos_all.items())),
        "single_chain_weakest_hop_position": dict(sorted(weak_pos_all.items())),
        "weakest_hop_student_equals_engine_bottleneck": same_node,
        "top_engine_bottlenecks_single_chain": top(bn_count),
        "top_weakest_hop_students_single_chain": top(weak_count),
    }
    OUT.write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if k not in ("books", "top_engine_bottlenecks_single_chain", "top_weakest_hop_students_single_chain")}, ensure_ascii=False))
    for t in rep["top_engine_bottlenecks_single_chain"][:6]:
        print("ENGINE", t)
    for t in rep["top_weakest_hop_students_single_chain"][:6]:
        print("HOP   ", t)


if __name__ == "__main__":
    main()
