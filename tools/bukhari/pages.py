"""Page stream analysis for the Bukhari edition text (K4, read-only).

The Shamela export of Dar al-Ta'sil interleaves two page streams in some
volumes: the hadith pages (e.g. 179, 180, ...) and the editor's front matter
(27, 28, ...). A front-matter page lands inside whichever hadith straddles the
page break, e.g. Bukhari 1 reads «... الى دنيا يصيبها، او» + the muqaddima +
«الى امراه ينكحها».

The export also emits hadith pages out of order, in every volume: page 181
(the rest of Bukhari 3) appears after page 305, and volume labels alternate
(«الجزء 2» page 14 sits among volume 1's pages 632-633).

Rule: gather each volume's pages wherever they occur, sort them by page
number, and drop the pages numbered below the volume's first page carrying a
hadith bullet «• [n]» (the editor's sample bullets «مثل: • [n]» do not count).

    python3 tools/bukhari/pages.py [--text PATH]   # per-volume counts
"""
import re
import sys
from pathlib import Path

PAGE_RE = re.compile(r"(########## الجزء (\d+) ##########|--- \[صفحة (\d+)\] ---)")


def split_pages(txt):
    """-> list of (juz, page or None, text). The text before the first marker has page None."""
    out, juz, page, pos = [], None, None, 0
    for m in PAGE_RE.finditer(txt):
        out.append((juz, page, txt[pos:m.start()]))
        if m.group(2):
            juz, page = int(m.group(2)), None
        else:
            page = int(m.group(3))
        pos = m.end()
    out.append((juz, page, txt[pos:]))
    return out


EXAMPLE_RE = re.compile(r"مثل:\s*•\s*\[")   # «مثل: • [٦٢] ...» = the editor's sample bullets


def has_bullet(text):
    return text.count("• [") > len(EXAMPLE_RE.findall(text))


def recut(txt):
    """-> (new text, stats). Per volume: gather every page wherever the export
    put it, sort by page number, and drop pages numbered below the volume's
    first hadith page (title pages, the editor's muqaddima)."""
    pages = split_pages(txt)
    vols = {}
    for juz, page, text in pages:
        if juz is None or page is None:
            continue                       # file header; text right after a volume marker is blank
        vols.setdefault(juz, {})[page] = text
    parts, stats = [], {}
    for juz in sorted(vols):
        pg = vols[juz]
        floor = min((p for p, t in pg.items() if has_bullet(t)), default=0)
        kept = sorted(p for p in pg if p >= floor)
        order = [p for juz2, p, _ in pages if juz2 == juz and p is not None and p >= floor]
        stats[juz] = {"pages": len(pg), "dropped_front": len(pg) - len(kept), "floor": floor,
                      "out_of_order": sum(1 for a, b in zip(order, order[1:]) if b < a)}
        parts.append(f"\n########## الجزء {juz} ##########\n")
        for p in kept:
            parts.append(f"\n--- [صفحة {p}] ---\n" + pg[p])
    return "".join(parts), stats


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from extract import TEXT
    path = sys.argv[sys.argv.index("--text") + 1] if "--text" in sys.argv else TEXT
    txt = Path(path).read_text(encoding="utf-8")
    _, stats = recut(txt)
    for j, st in stats.items():
        print(f"juz {j}: {st}")


if __name__ == "__main__":
    main()
