"""Isnad extractor v2 for Sahih al-Bukhari (proposal, read-only).

Reads the edition text (data/artifacts/bukhari.txt, Dar al-Ta'sil, Shamela)
and returns, per unit, the narrator mentions of each route, collector's
shaykh first, Companion last. Kinship references (عن أبيه ...) are kept as
KIN tokens for the binder to resolve.

    python tools/bukhari/extract.py [--text PATH]   # prints counts
"""
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, norm  # noqa: E402

TEXT = ROOT / "data" / "artifacts" / "bukhari.txt"
if not TEXT.exists():  # sparse checkout: `git show HEAD:data/artifacts/bukhari.txt > FILE`
    import os
    TEXT = Path(os.environ.get("BUKHARI_TEXT", "/tmp/bukhari.txt"))

MARK = (r"حدثنا|حدثني|حدثتني|حدثه|حدثها|حدثهم|اخبرنا|اخبرني|اخبرتني|اخبره|اخبرها|اخبرتها|اخبرهم|انبانا|انباني|"
        r"سمعت|سمع|سمعا|عن|ان|انه|انها|انهما|قال|قالت|يقول|تقول|يحدث|يخبر|ثنا|نا|انا")
MARK_RE = re.compile(rf"(?:^|\s)(?:و)?(?:{MARK})(?=\s|$)")
STOP_RE = re.compile(r"(?:\s|^)(?:النبي|رسول الله|نبي الله)(?:\s|$)")
KIN = {"ابيه": "KIN:father", "ابي": "KIN:father", "ابوه": "KIN:father", "اباه": "KIN:father", "جده": "KIN:grandfather",
       "عمه": "KIN:uncle", "امه": "KIN:mother", "امي": "KIN:mother", "اخيه": "KIN:brother", "خالته": "KIN:aunt"}
TRAIL = re.compile(r"\s(?:في|علي المنبر|وهو|وكان|وكانت|يوم|حين|زوج|قال|قالت|رضي|ام المومنين|مولي)\s.*$")
NOT_NAME = {"رايت", "سمعته منه", "سمعته", "رجل", "رجلا", "امراه", "بعض", "غير", "انه", "انها", "قوله", "ذلك", "هذا", "نحوه", "مثله", "به", "قال", "بهذا"}
FILLER = {"نحوه", "مثله", "بهذا", "بنحوه", "بمثله", "الحديث", "هذا"}
PREFIXES = ("بن", "ابن", "ابو", "ابي", "ام", "بنت", "عبد")


def devoc(s):
    return "".join(ch for ch in unicodedata.normalize("NFKD", s) if not unicodedata.combining(ch))


def clean_body(txt):
    txt = re.sub(r"--- \[صفحة \d+\] ---", "\n", txt)
    txt = re.sub(r"########## الجزء \d+ ##########", "\n", txt)
    txt = re.sub(r"\(¬\d+\)", " ", txt)
    txt = re.sub(r"\(\d+\)", " ", txt)
    return devoc(txt)


def load_units(path=TEXT, recut=True):
    """Same unit cut as engine/six_books.py (bullet numbering), so nums align.
    recut=True first applies the K4 page re-cut (tools/bukhari/pages.py):
    pages sorted per volume, the editor's front matter dropped."""
    txt = Path(path).read_text(encoding="utf-8")
    if recut:
        import pages
        txt, _ = pages.recut(txt)
    parts = re.split(r"•\s*\[(\d+|[٠-٩]+)\]", clean_body(txt))
    return [(parts[i], parts[i + 1]) for i in range(1, len(parts) - 1, 2)]


def clean_name(seg):
    s = norm(seg)
    s = TRAIL.sub("", " " + s + " ").strip()
    words = [w for w in s.split() if w not in FILLER]
    # co-narrator «يونس ومعمر»: keep the first; not «بن وهب»
    for i in range(1, len(words)):
        if words[i].startswith("و") and len(words[i]) > 2 and words[i - 1] not in PREFIXES:
            words = words[:i]
            break
    s = " ".join(words)
    if s in KIN:
        return KIN[s]
    if s.startswith("ابي ") or s.startswith("ابا "):  # genitive/accusative kunya: «عن أبي هريرة», «سمع أبا هريرة»
        s = "ابو " + s[4:]
    if not s or s in NOT_NAME or len(s) < 2:
        return None
    return s


def routes_of(body):
    t = norm(body)[:1500]
    m = STOP_RE.search(t)
    isnad = t[: m.start()] if m else t[:400]
    segs = re.split(r"\sح\s", isnad)
    routes = []
    for seg in segs:
        pieces = MARK_RE.split(" " + seg)
        names = []
        for p in pieces:
            n = clean_name(p)
            if n and (not names or names[-1] != n):
                names.append(n)
        if names:
            routes.append(names)
    # Edition sometimes drops the ح sign: «حدثنا قبيصة، حدثنا سفيان. حدثني
    # محمد بن بشار، حدثنا ابن مهدي، عن سفيان، عن ...». A name that recurs
    # non-adjacently marks the merge: keep route 1 = before + after.
    if len(routes) == 1:
        r = routes[0]
        for i in range(len(r)):
            j = next((j for j in range(i + 2, len(r)) if r[j] == r[i] and not r[i].startswith("KIN")), None)
            if j is not None:
                routes = [r[: i + 1] + r[j + 1:], r[i + 1:]]
                break
    # A ح route merges into the shared narrators of the last route: give the
    # first route the tail that follows its last name in the last route.
    if len(routes) > 1:
        first, last = routes[0], routes[-1]
        if first[-1] in last:
            tail = last[last.index(first[-1]) + 1:]
            routes[0] = first + tail
    return routes


def main():
    path = sys.argv[sys.argv.index("--text") + 1] if "--text" in sys.argv else TEXT
    units = load_units(path)
    n = sum(1 for _, b in units if routes_of(b))
    print(f"units {len(units)}, with at least one route {n}")


if __name__ == "__main__":
    main()
