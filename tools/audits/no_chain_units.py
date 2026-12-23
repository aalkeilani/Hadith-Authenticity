"""Why the Six Books summaries count units the unit lists do not hold (C2).

    TEXT_DIR=/tmp/texts python3 tools/audits/no_chain_units.py

engine/fusion_v49e11.py main loop: `chains = extract_all_chains(body)`, then
`if not chains: continue`, so a unit with no extracted chain is counted in the
summary and never stored. This runs the engine's own cut and extractor (taken
from its source, read-only, without its other inputs) and counts such units.
"""
import ast
import json
import os
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KINDS = {"bukhari": "bullet", "muslim": "numbered", "abudawud": "numbered", "tirmidhi": "numbered",
         "nasai": "numbered", "ibnmajah": "numbered"}
FUNCS = {"devoc", "norm", "load_units", "extract_all_chains"}


def engine_functions():
    src = (ROOT / "engine" / "fusion_v49e11.py").read_text(encoding="utf-8")
    ns = {"re": re, "unicodedata": unicodedata}
    for n in ast.parse(src).body:
        named = isinstance(n, ast.FunctionDef) and n.name in FUNCS
        const = isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ("VERBS", "CHAIN_RE")
        if named or const:
            exec(ast.get_source_segment(src, n), ns)
    return ns


def main():
    ns, d = engine_functions(), Path(os.environ.get("TEXT_DIR", "/tmp/texts"))
    st = json.loads((ROOT / "data/canonical/six_books_fused_v61.json").read_text(encoding="utf-8"))
    for book, kind in KINDS.items():
        if not (d / f"{book}.txt").exists():
            continue
        ns["BOOKS"] = {book: (str(d / f"{book}.txt"), kind)}
        units = ns["load_units"](book)
        none = sum(not ns["extract_all_chains"](b) for _, b in units)
        stored = len(st["units"][book])
        print(f"{book:9s} cut {len(units):5d} | no chain {none:5d} | stored {stored:5d} | cut - stored {len(units) - stored:5d}"
              f" | {'ok' if none == len(units) - stored else 'DIFF'}")


if __name__ == "__main__":
    main()
