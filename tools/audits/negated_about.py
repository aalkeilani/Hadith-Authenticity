"""A23: whose biography holds the sentences of B21?  Read-only.

The Tahdhib's text was cut at the headings the table of contents lists, so an entry can go on with the next man's biography, and his
critics' words are stored in the first man's row.  This tool looks for the printed heading («٢١٤٣ - بخ ت: …») that stands last before
each sentence of negated_readings_rows.jsonl.  Every case it finds was read by hand and is in negated_readings_about.tsv; the tool
fails when a man named there is not in such a heading, or when it finds a case that is not there.

  python tools/audits/negated_about.py      (about 20 seconds; needs engine/ and data/artifacts/)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "explorer"))
import misread_panel  # noqa: E402
import negated_readings as neg  # noqa: E402

SIGLA = r"[خمدتسقبصفلعزيرنهجو٤٦() ]{0,28}"
HEADING = re.compile(r"(?:(?<=[ .])|^)(?:[٠-٩]{1,4} ?-?\)? ?-? ?(?:" + SIGLA + r"|تمييز ?):? ?-? ?|- ?" + SIGLA + r": ?)(?=[ء-ي]{3,})")
BIOGRAPHY = re.compile(r"روى عن(?:ه)? ?:|(?<=\. )عن ?:")
# read and found to be about the man of the row: the pattern stopped at a dash or a page number inside his own entry
HIS_OWN = {(259, 9), (2856, 1), (3016, 4), (5144, 4), (9519, 8)}


def flat(s: str) -> str:
    return " ".join(s.split())


def folded(s: str) -> str:
    return " ".join(re.sub(r"[^ء-ي ]", " ", s.translate(str.maketrans("أإآ", "ااا"))).split())


def texts() -> dict:
    """{key of the heading: [text of the entry, ...]}"""
    x, out = neg.extractor(), {}
    for _no, _name, text, _notes, reference in x.load_book_hybrid(str(neg.ART / "tahdhib_pages.jsonl"), str(neg.ART / "tahdhib_toc.jsonl")):
        if not reference:
            section, *_ = x.extract_entry(text)
            out.setdefault(neg.header_key(section["header"]), []).append(flat(text))
    for e in neg.later_entries.entries():
        out.setdefault(neg.header_key(e.header), []).append(flat(e.text))
    return out


def later_headings(text: str, end: int) -> list:
    """The headings after the entry's own, up to `end`, that open a biography."""
    return [text[m.start():m.start() + 170] for m in HEADING.finditer(text[:end]) if m.start() > 60 and BIOGRAPHY.search(text[m.end():m.end() + 900])]


def critic_near(critic: str, before: str) -> bool:
    names = [c.split(" ")[-1] for c in neg.critic_names(critic) | {critic}]
    return any(n and folded(n) in folded(before) for n in names)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    entry, hand = texts(), misread_panel.by_hand()
    table, members = neg.flag.read_jsonl(neg.ce.FIT_INPUT), neg.flag.read_jsonl(neg.ART / "tahdhib_stage1_v24_raw.jsonl")
    found, bad = {}, []
    for r in neg.flag.read_jsonl(neg.OUT_ROWS):
        key = (r["uid"], r["group"])
        row = table[r["uid"]]
        own = neg.header_key(row["header"])
        keys = [own, *(neg.header_key(members[m]["header"]) for m in row.get("member_rows") or [] if m < len(members))]
        places = []
        for f in r["false"]:
            clause = flat(f["clause"]).strip(" .")
            for k in dict.fromkeys(keys):
                for t in entry.get(k, []):
                    for m in re.finditer(re.escape(clause), t):
                        heads = later_headings(t, m.start())
                        places.append((critic_near(r["critic"], t[max(0, m.start() - 170):m.end()]), ' … '.join(heads) if heads else None if k == own else t[:170]))
        places = [p for p in places if p[0]] or places
        if places and all(h for _, h in places):
            found[key] = places[0][1]
    for key, h in hand.items():
        if h["kind"] == "man" and " ".join(folded(h["name"]).split()[:2]) not in folded(found.get(key, "")):
            bad.append(("the man named is not in the heading", key, h["name"], found.get(key)))
    for key, heading in found.items():
        if key not in hand and key not in HIS_OWN:
            bad.append(("not in the table", key, heading))
    total = sum(len(v) for v in entry.values())
    double = sum(any(re.match(r'[٠-٩]{2,4} ?-', h) for h in later_headings(t, len(t))) for v in entry.values() for t in v)
    men = [k for k, h in hand.items() if h["kind"] == "man"]
    print(json.dumps({"verdicts from another man's biography": len(men), "rows": len({u for u, _ in men}),
                      "entries of the Tahdhib": total, "entries with a second numbered heading that opens a biography": double,
                      "problems": len(bad)}, ensure_ascii=False, indent=1))
    for b in bad:
        print(*b, sep=" | ")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
