"""C2: re-measure the headline counts quoted in README.md and docs/BENCHMARKS.md
from data/canonical. Read-only. A mismatch is reported, never "fixed".

    python3 tools/audits/canonical_invariants.py

Writes docs/proposals/canonical_invariants.json. tests/test_canonical_invariants.py
runs the same measurement and fails if the data drifts from the quoted numbers.
"""
import json
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CANON = ROOT / "data" / "canonical"
OUT = ROOT / "docs" / "proposals" / "canonical_invariants.json"

# (id, quoted value, where it is quoted, tolerance). Medians are quoted to 3 decimals.
QUOTED = [
    ("narrator_rows", 11047, "README Phase 3; BENCHMARKS «FINAL locked stack»", 0),
    ("graph_edges", 88405, "README Phase 3; BENCHMARKS", 0),
    ("layer3_edges", 88697, "BENCHMARKS", 0),
    ("layer3_mean_p_link", 0.823, "BENCHMARKS", 0.0005),
    ("scored_units_all", 60842, "README Phase 3", 0),
    ("six_books_scored", 25477, "BENCHMARKS", 0),
    ("ahmad_scored", 21999, "BENCHMARKS", 0),
    ("ahmad_units", 27028, "BENCHMARKS", 0),
    ("muwatta_scored", 1403, "BENCHMARKS", 0),
    ("darimi_scored", 3196, "BENCHMARKS", 0),
    ("ibn_khuzayma_scored", 2455, "BENCHMARKS", 0),
    ("ibn_hibban_scored", 6312, "BENCHMARKS", 0),
    ("median_bukhari", 0.358, "BENCHMARKS", 0.0005),
    ("median_muslim", 0.542, "BENCHMARKS", 0.0005),
    ("median_abudawud", 0.273, "BENCHMARKS", 0.0005),
    ("median_tirmidhi", 0.268, "BENCHMARKS", 0.0005),
    ("median_nasai", 0.259, "BENCHMARKS", 0.0005),
    ("median_ibnmajah", 0.250, "BENCHMARKS", 0.0005),
    ("median_ahmad", 0.360, "BENCHMARKS", 0.0005),
    ("median_muwatta", 0.348, "BENCHMARKS", 0.0005),
    ("median_darimi", 0.248, "BENCHMARKS", 0.0005),
    ("median_ibn_khuzayma", 0.205, "BENCHMARKS", 0.0005),
    ("median_ibn_hibban", 0.110, "BENCHMARKS", 0.0005),
    ("clusters", 3666, "BENCHMARKS", 0),
    ("synthesis_rows_tombstoned", 30, "BENCHMARKS «30 duplicate syntheses tombstoned»", 0),
]


def jsonl(name):
    with (CANON / name).open(encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def measure():
    m = {}
    rows = jsonl("tahdhib_merged_v49ks.jsonl")
    m["narrator_rows"] = len(rows)
    m["rows_tombstoned_all"] = sum(1 for r in rows if r.get("merged_into") is not None)
    m["synthesis_rows_tombstoned"] = sum(1 for i, r in enumerate(rows) if i >= 9875 and r.get("merged_into") is not None)
    edges = jsonl("graph_v49g2_edges.jsonl")
    m["graph_edges"] = len(edges)
    m["graph_edges_distinct_pairs"] = len({(e["student"], e["teacher"]) for e in edges})
    l3 = jsonl("layer3_edges_ent20h.jsonl")
    m["layer3_edges"] = len(l3)
    m["layer3_mean_p_link"] = sum(e["p_link"] for e in l3) / len(l3)
    total = units_all = 0
    for fname, key in (("six_books_fused_v61.json", "six_books_scored"), ("item6_books_fused.json", None), ("musnad_ahmad_scored_v4.json", None)):
        d = json.loads((CANON / fname).read_text(encoding="utf-8"))
        file_scored = 0
        for book, us in d["units"].items():
            f = [u["fused"] for u in us if u.get("fused") is not None]
            m[f"{book}_units"], m[f"{book}_scored"] = len(us), len(f)
            m[f"median_{book}"] = statistics.median(f)
            file_scored += len(f)
            units_all += len(us)
            stored = next((s for s in d.get("summaries", []) if s.get("book") == book), None)
            if stored:
                m[f"summary_units_{book}"] = stored.get("units")
                m[f"summary_agrees_{book}"] = stored.get("scored_units") == len(f) and abs(stored.get("fused_p50", 0) - m[f"median_{book}"]) < 0.02
        if key:
            m[key] = file_scored
        total += file_scored
    m["scored_units_all"], m["units_all"] = total, units_all
    m["clusters"] = len(json.loads((CANON / "eleven_books_clusters_stem6.json").read_text(encoding="utf-8"))["clusters"])
    m["clusters_fused"] = len(json.loads((CANON / "eleven_books_clusters_fused_stem6.json").read_text(encoding="utf-8"))["clusters"])
    return m


def compare(m):
    out = []
    for key, quoted, where, tol in QUOTED:
        got = m.get(key)
        ok = got is not None and abs(got - quoted) <= tol
        out.append({"id": key, "quoted": quoted, "measured": round(got, 4) if isinstance(got, float) else got, "where": where, "match": ok})
    return out


def main():
    m = measure()
    rows = compare(m)
    bad = [r for r in rows if not r["match"]]
    OUT.write_text(json.dumps({"checks": rows, "mismatches": len(bad),
                               "all_measurements": {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items()}},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    for r in rows:
        print(f"{'ok  ' if r['match'] else 'DIFF'} {r['id']:28s} quoted {r['quoted']!s:>8} measured {r['measured']!s:>8}")
    print(f"{len(rows) - len(bad)} of {len(rows)} match")
    gaps = {k[14:]: (m[k], m[k[14:] + "_units"]) for k in m if k.startswith("summary_units_") and m[k] != m[k[14:] + "_units"]}
    print("summary «units» vs stored unit list:", gaps)
    print({k: v for k, v in m.items() if k.startswith(("summary_agrees", "rows_tomb", "graph_edges_d", "units_all", "clusters_f"))})


if __name__ == "__main__":
    main()
