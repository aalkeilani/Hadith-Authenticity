"""K1b: draw the 60 gold units for part 2 (seed 2027) and print their isnads.

    BUKHARI_TEXT=/tmp/bukhari.txt python3 tools/bukhari/sample_gold.py [--show N-M]

Population: units of the K4 re-cut whose body opens with a transmission
formula (a full isnad, not a ta'liq), minus the 60 part-1 units. The draw is
sorted by number; then shuffled with the same seed and dealt alternately to
dev and held-out.
"""
import json
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import extract  # noqa: E402
from common import norm  # noqa: E402

AR = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
GOLD = Path(__file__).resolve().parents[2] / "docs" / "proposals" / "bukhari"
OPEN = re.compile(r"^\s*(?:و)?(?:حدثنا|حدثني|اخبرنا|اخبرني)\s")


def draw(seed=2027, n=60):
    units = {}
    for num, body in extract.load_units():
        units.setdefault(num.translate(AR), body)
    used = set()
    for split in ("dev", "heldout"):
        for line in open(GOLD / f"bukhari_gold_{split}.jsonl", encoding="utf-8"):
            used.add(json.loads(line)["num"])
    pop = sorted((k for k, b in units.items() if k not in used and OPEN.match(norm(b))), key=int)
    rng = random.Random(seed)
    picked = sorted(rng.sample(pop, n), key=int)
    order = list(picked)
    rng.shuffle(order)
    split = {k: ("dev" if i % 2 == 0 else "heldout") for i, k in enumerate(order)}
    return [(k, split[k], units[k]) for k in order], len(pop)


def main():
    rows, npop = draw()
    lo, hi = 1, len(rows)
    if "--show" in sys.argv:
        lo, hi = map(int, sys.argv[sys.argv.index("--show") + 1].split("-"))
    print(f"population {npop}")
    for i, (k, sp, body) in enumerate(rows, 1):
        if lo <= i <= hi:
            t = re.sub(r"\s+", " ", body)[:420]
            print(f"#{i} {k} [{sp}] {t}\n   routes: {extract.routes_of(body)}")


if __name__ == "__main__":
    main()
