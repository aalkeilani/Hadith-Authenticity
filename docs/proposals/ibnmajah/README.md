# R5: Ibn Mājah page re-cut — PROPOSAL, not canonical (2026-12-23)

Nothing under `data/` changed. This folder holds candidate unit texts for Pax
to adopt or reject. Tool: `tools/recut/recut.py` (the R2 rule plus title pages,
below).

## Answer

- **273 of 4,324 units (6.3%) change.** 271 of them are in the canonical list
  of 4,312 units.
- **The engine extracts a different chain for 103 of the changed units.**
- **No unit is lost or added**, and every unit still starts on the same page.
- **The page order passes the independent check** (page joins, below).

## What changed

| | units |
|---|---:|
| regained pages of their own | 114 |
| lost pages of another hadith | 130 |
| lost pages of the introduction | 37 |
| **changed in total** (a unit can be in several rows) | **273** |
| longer / shorter after | 109 / 164 |
| extracted chain changed | 103 |

Characters in the changed units went from 164,544 to 125,871. Among the 103
changed chains the longest route got longer in 57, shorter in 32, and stayed
the same length in 14. In another 11 units the letters are identical but the
extracted chain differs, because the blank lines at a page break differ. They
are not in the file.

**The introduction.** It has 59 pages (1–60, no page 34) under its own volume
label. The opening line of each was read: title and copyright pages, Ibn
Mājah's life and book, manuscript descriptions, plates. None contains a hadith
unit. B2's rule, which guesses, gave 3 units a different text: 4, 15 and 71.

## A flaw found in the re-cut tool, and fixed

Volumes 2–5 open with the publisher's title and copyright pages. Sorting the
pages put them after the last hadith of the volume before, so the first run
added the publisher's address to four hadiths that did not have it: 802, 1782,
2694 and 3826.

The tool now leaves out each volume's copyright page and the pages before it. It
stops if one of them holds a hadith. All four books were run again:

| Book | Effect |
|---|---|
| Abū Dāwūd (R2) | same flaw; 6 hadiths corrected (660, 1555, 2312, 3088, 3854, 4595). Changed units 895 → 894 |
| Tirmidhī (R3), Nasāʾī (R4) | no title pages; units unchanged |

## Is the order right?

| | emitted | re-cut |
|---|---:|---:|
| page joins | 3,001 | 2,951 |
| broken joins | 95 | 4 |
| hadith number steps back | 3 | 2 |

All 4 joins left were read and are correct: each is the closing line of a
volume («تم الجزء الأول … ويليه الجزء الثاني»). Both backward steps are
misprints in the source: 945 is printed 942, and 1458 is printed 1485.

22 page numbers do not occur in the hadith volumes. Page 2 of each volume
follows its title page, and the other 17 come just before a new section
(«أبواب …»), so they are most likely blank pages.

## Examples read by eye

3074 is the largest change. The other six are a random draw (seed 2026). Every
page join in them reads on.

| Hadith | Before | After |
|---|---|---|
| 3074, Jābir's account of the Ḥajj | stops at «فعقد تسعا وقال» (506 letters and spaces) | whole, six pages (5,790) |
| 2174, «لا تناجشوا» | three pages of Jābir's Ḥajj account inside (3,688) | its own one line (153) |
| 636, ʿĀʾisha on the izār | another hadith's chain inside; five wrong names in the extracted chain | that page is gone; chain ends at al-Aswad |
| 514, doubt during prayer | the wording of the adhān from page 456 inside | that page is gone |
| 1368, the last two verses of al-Baqara | a hadith on marriage from volume 3 inside | that page is gone |
| 4058, «أمتي على خمس طبقات» | stops at the second generation | whole |
| 4082, the black banners | stops at «فيملؤها» | whole |

## Files

- `ibnmajah_recut_units.jsonl`: the 273 changed units, old and new text
  (devocalised), pages and extracted chains before and after. `canonical_pos`
  is the unit's position in the canonical list. It is null for 2 units not in
  it, because no chain was found in their old text: 2532 now gives one, 1241
  still does not. Use it, not `num`: 942, 1485, 2116 and 4228 are printed twice.
- `ibnmajah_recut_stats.json`: the counts above, and pages per volume.

## Not fixed

- **21 hadith numbers have no unit of their own.** 945 and 1458 are the two
  misprints and do have a unit. 7 are additions by Ibn Mājah's transmitter Abū
  al-Ḥasan al-Qaṭṭān (74, 75, 321, 451, 596, 988, 2723) and are not Ibn Mājah's
  own reports. 5 stand in square brackets (537, 1301, 2702, 3390, 3607). 5
  have an unusual opening or a stray mark (1681, 1840, 2173, 4142, 4256). 1293
  is in the text without its number. 3533 is not in the export: its chapter goes
  from 3532 to 3534. Except for 3533, the text stays inside the unit before.
- **Closing lines and headings** still trail the unit before them (B2).

## Not checked

- Seven units were read, plus the four with title pages; not all 273.
- Chains were extracted, not bound or scored, so the effect on scores is unknown.
- No comparison with the printed edition, so I cannot say whether 3533 is
  missing from the print or only from the export.

## Reproduce

    git show HEAD:data/artifacts/ibnmajah.txt > /tmp/texts/ibnmajah.txt
    TEXT_DIR=/tmp/texts python3 tools/recut/recut.py ibnmajah
