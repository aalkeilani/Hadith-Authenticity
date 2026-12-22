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


ISNAD_WORDS = re.compile(r"حدثنا|حدثني|اخبرنا|اخبرني|انبانا|سمعت")
UNIT_MARK = re.compile(r"(?m)^\s*[٠-٩\d]+\s*-\s+\(?[٠-٩\d]*\)?\s*و?(?:حدثنا|حدثني|اخبرنا|اخبرني|انبانا)|•\s*\[")
_COMBINING = re.compile("[\u064B-\u0652\u0670\u0640]")


def hadith_likeness(text):
    """How much a page chunk reads like hadith text: unit markers count most,
    then transmission formulas per 1,000 characters."""
    t = _COMBINING.sub("", text)
    t = t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    return 5 * len(UNIT_MARK.findall(t)) + 1000 * len(ISNAD_WORDS.findall(t)) / max(len(t), 200)


def has_unit(text):
    t = _COMBINING.sub("", text).replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    return bool(UNIT_MARK.search(t))


def recut(txt):
    """-> (new text, stats). Per volume:
      1. merge back-to-back repeats of one page marker (one page, several chunks);
      2. where a page number recurs non-adjacently, two page streams share the
         numbering (an editor's introduction paginated from 1 beside the hadith
         pages): keep the chunk that reads most like hadith, plus any other
         chunk that starts a hadith unit; drop the rest;
      3. sort the pages by number;
      4. drop pages numbered below the first page carrying a hadith bullet
         «• [n]» (Bukhari's front matter; other books have no bullets).
    """
    pages = split_pages(txt)
    vols, last = {}, None
    for juz, page, text in pages:
        if juz is None or page is None:
            last = None                    # file header; text right after a volume marker is blank
            continue
        chunks = vols.setdefault(juz, {}).setdefault(page, [])
        if last == (juz, page) and chunks:
            chunks[-1] += "\n" + text      # same page emitted again at once: one page
        else:
            chunks.append(text)
        last = (juz, page)
    parts, stats = [], {}
    for juz in sorted(vols):
        dropped_dup = 0
        pg = {}
        for p, chunks in vols[juz].items():
            if len(chunks) > 1:
                best = max(range(len(chunks)), key=lambda i: hadith_likeness(chunks[i]))
                # never drop a chunk that itself starts a hadith unit (Muslim's
                # repeated page numbers are real hadith pages): keep those too
                keep = [c for i, c in enumerate(chunks) if i == best or has_unit(c)]
                dropped_dup += len(chunks) - len(keep)
                pg[p] = "\n".join(keep)
            else:
                pg[p] = chunks[0]
        floor = min((p for p, t in pg.items() if has_bullet(t)), default=0)
        kept = sorted(p for p in pg if p >= floor)
        order = [p for juz2, p, _ in pages if juz2 == juz and p is not None and p >= floor]
        stats[juz] = {"pages": len(pg), "dropped_front": len(pg) - len(kept), "floor": floor,
                      "dropped_second_stream_chunks": dropped_dup,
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
