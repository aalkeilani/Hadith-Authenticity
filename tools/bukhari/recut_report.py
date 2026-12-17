"""K4: write candidate Bukhari unit texts after the page re-cut, with counts.

    git show HEAD:data/artifacts/bukhari.txt > /tmp/bukhari.txt
    BUKHARI_TEXT=/tmp/bukhari.txt python3 tools/bukhari/recut_report.py

Writes docs/proposals/bukhari/bukhari_recut_units.jsonl (changed units only,
old and new body, devocalised as engine/six_books.py does) and
docs/proposals/bukhari/bukhari_recut_stats.json. Read-only over data/.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import extract  # noqa: E402
import pages  # noqa: E402
from common import ROOT, norm  # noqa: E402

OUT = ROOT / "docs" / "proposals" / "bukhari"
AR = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
BULLET = re.compile(r"•\s*\[(\d+|[٠-٩]+)\]")
PAGE = re.compile(r"--- \[صفحة (\d+)\] ---")
FRONT = ("المقدمة", "المقدّمة", "إن الحمد للَّه", "رفع الالتباس", "دار التأصيل")


def raw_units(txt):
    """Units with page markers kept, the first occurrence of each number."""
    parts = BULLET.split(txt)
    d, dups = {}, Counter()
    for i in range(1, len(parts) - 1, 2):
        k = parts[i].translate(AR)
        dups[k] += 1
        d.setdefault(k, parts[i + 1])
    return d, {k for k, v in dups.items() if v > 1}


def body(raw):
    return norm(extract.clean_body(raw))


def main():
    txt = Path(extract.TEXT).read_text(encoding="utf-8")
    new_txt, vol_stats = pages.recut(txt)
    old, old_dups = raw_units(txt)
    new, new_dups = raw_units(new_txt)
    rows, c = [], Counter()
    for k in new:
        ob, nb = body(old.get(k, "")), body(new[k])
        if ob == nb:
            continue
        op, np_ = set(PAGE.findall(old.get(k, ""))), set(PAGE.findall(new[k]))
        kinds = []
        if any(f in old.get(k, "") for f in FRONT) and not any(f in new[k] for f in FRONT):
            kinds.append("front_matter_removed")
        if np_ - op:
            kinds.append("pages_restored")
        if op - np_:
            kinds.append("foreign_pages_removed")
        if not kinds:
            kinds.append("other")
        for kd in kinds:
            c[kd] += 1
        rows.append({"status": "CANDIDATE - not canonical", "book": "bukhari", "num": k, "change": kinds,
                     "old_len": len(ob), "new_len": len(nb), "body_new": nb, "body_old": ob})
    rows.sort(key=lambda r: int(r["num"]))
    with open(OUT / "bukhari_recut_units.jsonl", "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    stats = {
        "units_old": len(old), "units_new": len(new), "changed_units": len(rows),
        "by_change": dict(c),
        "longer": sum(r["new_len"] > r["old_len"] for r in rows),
        "shorter": sum(r["new_len"] < r["old_len"] for r in rows),
        "chars_old": sum(r["old_len"] for r in rows), "chars_new": sum(r["new_len"] for r in rows),
        "duplicate_bullets_old": sorted(old_dups, key=int), "duplicate_bullets_new": sorted(new_dups, key=int),
        "volumes": vol_stats,
    }
    (OUT / "bukhari_recut_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in stats.items() if k != "volumes"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
