"""K10: page-order audit of every Shamela export (report only, read-only).

The Bukhari export emits pages out of order (K4). This applies the same
check to the other texts in data/artifacts.

    TEXT_DIR=/tmp/k10 python3 tools/bukhari/page_order_audit.py
TEXT_DIR holds <name>.txt (`git show HEAD:data/artifacts/<name>.txt`).

Per volume («########## الجزء N ##########»), the emitted page sequence
(«--- [صفحة P] ---») is measured by:
  descents   times a page number is lower than the one before it
  displaced  pages that must move to make the volume increasing
             (pages minus the longest increasing subsequence)
  duplicates page numbers emitted again later in the volume (back-to-back
             repeats of one marker are collapsed first)
  bad_transitions  page breaks where the next page is not the following page
             (missing blank pages count too, so this is an upper bound)
Writes docs/proposals/page_order_audit.json and .md.
"""
import bisect
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "proposals"
TOKEN = re.compile(r"########## الجزء (\d+) ##########|--- \[صفحة (\d+)\] ---")
NAMES = ["bukhari", "muslim", "abudawud", "tirmidhi", "nasai", "ibnmajah", "tarikh_kabir", "jarh_wa_tadil",
         "kamil", "mizan", "lisan", "kashif", "majruhin", "uqayli", "ilal_ibn_abi_hatim", "ilal_tirmidhi_kabir"]


def lis_len(seq):
    tails = []
    for x in seq:
        i = bisect.bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return len(tails)


def audit(txt):
    vols, juz = {}, None
    for m in TOKEN.finditer(txt):
        if m.group(1):
            juz = int(m.group(1))
        else:
            vols.setdefault(juz, []).append(int(m.group(2)))
    out, tot = {}, {"volumes": 0, "pages": 0, "descents": 0, "displaced": 0, "duplicates": 0}
    tot["bad_transitions"] = 0
    for j, raw in sorted(vols.items(), key=lambda kv: (kv[0] is None, kv[0] or 0)):
        # a page marker repeated back to back (Muslim prints «951 951 951») is
        # one page, not disorder
        seq = [x for i, x in enumerate(raw) if i == 0 or x != raw[i - 1]]
        uniq = list(dict.fromkeys(seq))
        r = {"pages": len(uniq), "descents": sum(1 for a, b in zip(seq, seq[1:]) if b < a),
             "displaced": len(uniq) - lis_len(uniq), "duplicates": len(seq) - len(uniq),
             # text runs across these page breaks into the wrong page
             "bad_transitions": sum(1 for a, b in zip(seq, seq[1:]) if b != a + 1)}
        out[str(j)] = r
        tot["volumes"] += 1
        for k in ("pages", "descents", "displaced", "duplicates", "bad_transitions"):
            tot[k] += r[k]
    # volume labels that recur non-contiguously (pages of one volume emitted
    # among another's, as in Bukhari: «الجزء 2» page 14 inside volume 1)
    labels = [int(m.group(1)) for m in TOKEN.finditer(txt) if m.group(1)]
    tot["volume_label_switches"] = sum(1 for a, b in zip(labels, labels[1:]) if a != b)
    tot["distinct_volume_labels"] = len(set(labels))
    return tot, out


def main():
    d = Path(os.environ.get("TEXT_DIR", "/tmp/k10"))
    res = {}
    for n in NAMES:
        f = d / f"{n}.txt"
        if not f.exists():
            continue
        tot, vols = audit(f.read_text(encoding="utf-8"))
        res[n] = {"total": tot, "volumes": vols}
        print(f"{n:22s} " + " ".join(f"{k}={v}" for k, v in tot.items()))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "page_order_audit.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    main()
