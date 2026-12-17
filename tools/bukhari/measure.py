"""Score Bukhari chain bindings against the draft gold set.

    python tools/bukhari/measure.py                      # canonical v61
    python tools/bukhari/measure.py --chains FILE.json   # {num: [[uid, ...], ...]}
    python tools/bukhari/measure.py --split heldout      # held-out half (report once)
    splits: dev, heldout (part 1, seed 2026); dev2, heldout2 (part 2, seed 2027);
            dev_all, heldout_all (both parts); all (part 1)

Metrics (main chain = the bound chain sharing most uids with the gold):
  recall     gold narrators (with a row) found anywhere in the main chain
  precision  bound links in the main chain that are gold narrators
  exact      main chain equals the gold chain exactly, None for None
Read-only. Tune extractors and binders on --split dev only.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CANON, ROOT  # noqa: E402

AR = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
GOLD_DIR = ROOT / "docs" / "proposals" / "bukhari"


def load_gold(split):
    with open(GOLD_DIR / f"bukhari_gold_{split}.jsonl", encoding="utf-8") as fh:
        return [json.loads(line) for line in fh]


def load_v61():
    d = json.loads((CANON / "six_books_fused_v61.json").read_text(encoding="utf-8"))
    out = {}
    for u in d["units"]["bukhari"]:
        out.setdefault(u["num"].translate(AR), u.get("bound_chains") or [])
    return out


def score(chains: dict, gold: list, verbose=False):
    t = {"units": 0, "gold_links": 0, "found": 0, "bound": 0, "correct": 0, "exact": 0, "missing_units": 0}
    rows = []
    for g in gold:
        t["units"] += 1
        gu = g["uids"]
        cands = chains.get(g["num"])
        if cands is None:
            t["missing_units"] += 1
            cands = []
        gset = {x for x in gu if x is not None}
        main = max(cands, key=lambda c: len(gset & set(c)), default=[])
        bound = [x for x in main if x is not None]
        t["gold_links"] += len(gset)
        t["found"] += len(gset & set(bound))
        t["bound"] += len(bound)
        t["correct"] += sum(1 for x in bound if x in gset)
        ok = list(main) == list(gu)
        t["exact"] += ok
        rows.append((g["num"], ok, main, gu))
    r = {
        "units": t["units"],
        "recall": round(t["found"] / max(t["gold_links"], 1), 3),
        "precision": round(t["correct"] / max(t["bound"], 1), 3),
        "exact_chains": f'{t["exact"]}/{t["units"]}',
        "units_not_found": t["missing_units"],
    }
    if verbose:
        for num, ok, main, gu in rows:
            if not ok:
                print(f"  {num}: got {main}  gold {gu}")
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chains", help="JSON {num: [[uids]]}; default canonical v61")
    ap.add_argument("--split", default="dev", choices=["dev", "heldout", "all", "dev2", "heldout2", "dev_all", "heldout_all"])
    ap.add_argument("-v", action="store_true", help="list wrong chains")
    a = ap.parse_args()
    combos = {"all": ["dev", "heldout"], "dev_all": ["dev", "dev2"], "heldout_all": ["heldout", "heldout2"]}
    gold = [g for s in combos.get(a.split, [a.split]) for g in load_gold(s)]
    chains = json.loads(Path(a.chains).read_text(encoding="utf-8")) if a.chains else load_v61()
    print(json.dumps(score(chains, gold, a.v), ensure_ascii=False))


if __name__ == "__main__":
    main()
