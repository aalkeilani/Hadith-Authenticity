"""B2: matn-bleed audit of the Six Books (report only, read-only).

    TEXT_DIR=/tmp/texts python3 tools/audits/matn_bleed.py
TEXT_DIR holds <book>.txt for bukhari, muslim, abudawud, tirmidhi, nasai,
ibnmajah (`git show HEAD:data/artifacts/<book>.txt > TEXT_DIR/<book>.txt`).

A unit's text "bleeds" when it holds material that is not its own. Three
causes are measured, per book:
  1. page order   the export emits pages out of order (K4, K10), so a unit
                  that crosses a page break continues on the wrong page. Each
                  book is re-cut (pages sorted per volume, tools/bukhari/
                  pages.py) and every unit is compared before and after;
  2. front matter the editor's introduction inside a unit (Bukhari only has
                  one in the export);
  3. headings     the next chapter heading («باب ...», «كتاب ...») trailing
                  the unit before it.
The unit cut is the engine's own (engine/fusion_v49e11.py load_units),
copied here so the audit runs without the engine's inputs.
Writes docs/proposals/matn_bleed_audit.json.
"""
import json
import os
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "bukhari"))
import pages  # noqa: E402

OUT = ROOT / "docs" / "proposals" / "matn_bleed_audit.json"
BOOKS = {"bukhari": "bullet", "muslim": "numbered", "abudawud": "numbered", "tirmidhi": "numbered",
         "nasai": "numbered", "ibnmajah": "numbered"}
AR = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
HEADING = re.compile(r"^\s*[\d٠-٩]*\s*-?\s*\(?\s*(?:باب|كتاب|ابواب|أبواب)\b")
FRONT = ("المقدمه ان الحمد لله", "رفع الالتباس", "دار التاصيل")


def devoc(s):
    return "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))


def cut(txt, kind):
    """engine/fusion_v49e11.py load_units, verbatim logic."""
    txt = re.sub(r"--- \[صفحة \d+\] ---", "\n", txt)
    txt = re.sub(r"########## الجزء \d+ ##########", "\n", txt)
    txt = re.sub(r"\(¬\d+\)", " ", txt)
    txt = re.sub(r"\(\d+\)", " ", txt)
    txt = devoc(txt)
    if kind == "bullet":
        parts = re.split(r"•\s*\[(\d+|[٠-٩]+)\]", txt)
        return [(parts[i], parts[i + 1]) for i in range(1, len(parts) - 1, 2)]
    pat = re.compile(r"(?m)^\s*([٠-٩\d]+)\s*-\s+(?=\(?[٠-٩\d]*\)?\s*و?(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا))")
    ms = list(pat.finditer(txt))
    return [(m.group(1), txt[m.end():(ms[i + 1].start() if i + 1 < len(ms) else len(txt))]) for i, m in enumerate(ms)]


def squash(s):
    s = re.sub(r"[إأآٱ]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    return re.sub(r"\s+", " ", re.sub(r"[^\u0621-\u064A\s]", " ", s)).strip()


def keyed(units):
    """(num, k-th occurrence) -> body, so repeated numbers stay distinct."""
    seen, out = Counter(), {}
    for num, body in units:
        n = num.translate(AR)
        out[(n, seen[n])] = body
        seen[n] += 1
    return out


def trailing_heading(body):
    lines = [x for x in body.strip().split("\n") if x.strip()]
    return len(lines) > 1 and bool(HEADING.match(lines[-1]))


def main():
    d = Path(os.environ.get("TEXT_DIR", "/tmp/texts"))
    rep = {}
    for book, kind in BOOKS.items():
        f = d / f"{book}.txt"
        if not f.exists():
            continue
        txt = f.read_text(encoding="utf-8")
        new_txt, vol = pages.recut(txt)
        old, new = cut(txt, kind), cut(new_txt, kind)
        ko, kn = keyed(old), keyed(new)
        common = [k for k in kn if k in ko]
        changed = [k for k in common if squash(ko[k]) != squash(kn[k])]
        lens = [(len(squash(ko[k])), len(squash(kn[k]))) for k in changed]
        ex = sorted(changed, key=lambda k: -abs(len(ko[k]) - len(kn[k])))[:5]
        rep[book] = {
            "units_emitted_order": len(old), "units_after_recut": len(new),
            "same_number_sequence": [n for n, _ in old] == [n for n, _ in new],
            "units_only_in_emitted_order": len([k for k in ko if k not in kn]),
            "units_only_after_recut": len([k for k in kn if k not in ko]),
            "units_compared": len(common), "units_changed_by_page_order": len(changed),
            "changed_pct": round(100 * len(changed) / max(len(common), 1), 1),
            "longer_after_recut": sum(b > a for a, b in lens), "shorter_after_recut": sum(b < a for a, b in lens),
            "front_matter_units_emitted_order": sum(1 for _, b in old if any(x in squash(b) for x in FRONT)),
            "front_matter_units_after_recut": sum(1 for _, b in new if any(x in squash(b) for x in FRONT)),
            "trailing_heading_units_emitted_order": sum(trailing_heading(b) for _, b in old),
            "trailing_heading_units_after_recut": sum(trailing_heading(b) for _, b in new),
            "pages_out_of_order": sum(v["out_of_order"] for v in vol.values()),
            "front_pages_dropped": sum(v["dropped_front"] for v in vol.values()),
            "second_stream_chunks_dropped": sum(v["dropped_second_stream_chunks"] for v in vol.values()),
            "largest_changes": [{"num": k[0], "occurrence": k[1], "old_len": len(ko[k]), "new_len": len(kn[k]),
                                 "old_tail": squash(ko[k])[-90:], "new_tail": squash(kn[k])[-90:]} for k in ex],
        }
        r = rep[book]
        print(f"{book:9s} units {r['units_emitted_order']:5d} -> {r['units_after_recut']:5d} | changed {r['units_changed_by_page_order']:5d} ({r['changed_pct']}%)"
              f" | only-old {r['units_only_in_emitted_order']} only-new {r['units_only_after_recut']} | headings {r['trailing_heading_units_emitted_order']} -> {r['trailing_heading_units_after_recut']}"
              f" | 2nd-stream chunks dropped {r['second_stream_chunks_dropped']} | seq same {r['same_number_sequence']}")
    OUT.write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
