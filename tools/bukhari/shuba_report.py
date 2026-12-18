"""K9: where does v61 send the word «شعبة»? (report only, read-only)

Reuses v61's extractor (engine/fusion_v49e11.py imported read-only, as in
rescore.py) over the Six Books' texts and reads, at each mention whose name is
Shuʿba («شعبه», «شعبه بن الحجاج», ...), the row v61's STORED chain holds there.

    WORK=/tmp/k5 python3 tools/bukhari/shuba_report.py
WORK holds the canonical inputs listed in rescore.py plus <book>.txt for the
Six Books (`git show HEAD:data/artifacts/<book>.txt`).
Writes docs/proposals/bukhari/shuba_bindings.json.
"""
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rescore  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "proposals" / "bukhari" / "shuba_bindings.json"
SHUBA = 2432
IS_SHUBA = re.compile(r"^(?:و)?شعبه(?: بن الحجاج.*)?$")


def main():
    """v61's stored bound_chains are the evidence. The engine's binder replayed
    today does not reproduce them (Bukhari: 93 of 387 units identical in the
    first 400), so only its extractor is reused: a «شعبة» mention is read off
    the stored chain when the unit's first extracted chain and its first stored
    chain have the same length (positional alignment)."""
    work = os.environ.get("WORK", "/tmp/k5")
    mod = rescore.load_engine(work)
    v61 = json.loads((ROOT / "data" / "canonical" / "six_books_fused_v61.json").read_text(encoding="utf-8"))
    cwd = os.getcwd()
    os.chdir(work)
    report = {}
    try:
        for book in mod.BOOKS:
            stored = {}
            for u in v61["units"][book]:
                stored.setdefault(u["num"], u)
            to, units_by = Counter(), defaultdict(set)
            aligned = mentions_total = units_seen = 0
            for num, body in mod.load_units(book):
                if num not in stored or not stored[num].get("bound_chains"):
                    continue
                chains = mod.extract_all_chains(body)
                if not chains:
                    continue
                units_seen += 1
                m, b = chains[0], stored[num]["bound_chains"][0]
                hits = [i for i, x in enumerate(m) if IS_SHUBA.match(mod.norm(x).strip())]
                mentions_total += len(hits)
                if len(m) != len(b):
                    continue
                aligned += 1
                for i in hits:
                    to[b[i]] += 1
                    units_by[b[i]].add(num)
            report[book] = {
                "units_with_stored_chain": units_seen, "units_aligned": aligned,
                "shuba_mentions_first_chain": mentions_total,
                "shuba_mentions_aligned": sum(to.values()),
                "stored_as": {str(k): v for k, v in to.most_common(8)},
                "to_shuba_2432": to.get(SHUBA, 0),
            }
            print(book, json.dumps(report[book], ensure_ascii=False))
    finally:
        os.chdir(cwd)
    names = {}
    for b in report.values():
        for k in b["stored_as"]:
            if k != "None":
                names[k] = (mod.rows[int(k)].get("header") or "").strip()[:80]
    OUT.write_text(json.dumps({"status": "REPORT - v61 stored chains read at extracted «شعبة» positions",
                               "books": report, "row_headers": names}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
