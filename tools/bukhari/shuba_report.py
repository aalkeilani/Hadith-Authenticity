"""K9: where does v61 send the word «شعبة»? (report only, read-only)

Replays v61's own extraction and binding (engine/fusion_v49e11.py imported
read-only, as in rescore.py) over the Six Books' texts, and counts, for every
mention whose name is Shuʿba («شعبه», «شعبه بن الحجاج», ...), the row it was
bound to. The replay is checked against the stored v61 bound_chains.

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
    work = os.environ.get("WORK", "/tmp/k5")
    mod = rescore.load_engine(work)
    v61 = json.loads((ROOT / "data" / "canonical" / "six_books_fused_v61.json").read_text(encoding="utf-8"))
    cwd = os.getcwd()
    os.chdir(work)
    try:
        report = {}
        for book in mod.BOOKS:
            units = mod.load_units(book)
            stored = v61["units"][book]
            to = Counter()
            units_by = defaultdict(set)
            same = checked = 0
            for pos, (num, body) in enumerate(units):
                chains = mod.extract_all_chains(body)
                if not chains:
                    continue
                bound = [mod.bind_chain(m) for m in chains]
                # replay check on positionally aligned stored units
                if pos < len(stored) and str(stored[pos]["num"]) == str(num):
                    checked += 1
                    uniq, seen = [], set()
                    for b in bound:
                        k = tuple(-1 if x is None else x for x in b)
                        if k not in seen:
                            seen.add(k)
                            uniq.append(b)
                    same += uniq == stored[pos].get("bound_chains")
                for m, b in zip(chains, bound):
                    for name, uid in zip(m, b):
                        if IS_SHUBA.match(mod.norm(name).strip()):
                            to[uid] += 1
                            units_by[uid].add(pos)
            report[book] = {
                "shuba_mentions": sum(to.values()),
                "bound_to": {str(k): v for k, v in to.most_common(8)},
                "units_by_target": {str(k): len(v) for k, v in sorted(units_by.items(), key=lambda kv: -len(kv[1]))[:8]},
                "to_shuba_2432": to.get(SHUBA, 0),
                "replay_check": {"units_compared": checked, "identical_bound_chains": same},
            }
            print(book, json.dumps(report[book], ensure_ascii=False))
    finally:
        os.chdir(cwd)
    names = {}
    rows = mod.rows
    for b in report.values():
        for k in b["bound_to"]:
            if k != "None":
                names[k] = (rows[int(k)].get("header") or "").strip()[:80]
    OUT.write_text(json.dumps({"status": "REPORT - read-only replay of v61 binding", "books": report,
                               "row_headers": names}, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
