# B2: Matn-bleed audit of the Six Books (report, 2026-12-22)

This report is read-only; nothing under `data/` changed. Tool: `tools/audits/matn_bleed.py`. Numbers: `matn_bleed_audit.json`. It extends finding F-5 (Bukhari 1 runs into the editor's introduction) to all Six Books.

> **Correction (R1, 2026-12-23):** the Muslim row below is wrong. Its 2,620 changed units (45.6%) came from matching units by repeated number; matched by record it is 419 of 5,749 (7.3%). The 386 "introduction chunks dropped" were mostly real hadith text. So the 5,901 total is overstated. See `docs/proposals/muslim/README.md`.

> **Correction (R2, 2026-12-23):** Abū Dāwūd's true count is 894, not 903. The re-cut used here kept the introduction instead of the hadith page on 10 page numbers. `tools/recut/recut.py` reads the introduction's own volume label instead. See `docs/proposals/abudawud/README.md`.
>
> **Correction (R3, 2026-12-23):** Tirmidhī's true count is 737, not 736, and the re-cut used here gave 35 units the wrong text. See `docs/proposals/tirmidhi/README.md`.
>
> **Correction (R4, 2026-12-23):** Nasāʾī's count of 463 stands, but the re-cut used here gave 8 units a different text. See `docs/proposals/nasai/README.md`.
>
> **Correction (R5, 2026-12-23):** Ibn Mājah's true count is 273, not 275, and the re-cut used here gave 3 units a different text. See `docs/proposals/ibnmajah/README.md`.

## Summary

- **5,901 of 32,566 units (18.1%) hold text that is not their own, or lack text that is.** The cause is the source files, not the unit cut: pages are emitted out of order, and in five books an editor's introduction is paginated from 1 alongside the hadith pages.
- **Re-cutting the pages fixes this without changing the unit cut.** Unit counts are preserved in every book but Muslim (one unit lost).
- **Muslim needs a human look** before its re-cut is trusted: 45.6% of its units change.
- **Chapter headings trail the unit before them** in about a third of units (11,495 of 32,569). This is a property of the unit cut and is not fixed here.

## What was measured

Each book's text was cut into units with the engine's own rule (`engine/fusion_v49e11.py` `load_units`, copied into the tool). It was cut twice: once in emitted page order, as the canonical stack was built, and once after the page re-cut (`tools/bukhari/pages.py`). The re-cut works per volume:

1. Back-to-back repeats of a page marker are merged into one page.
2. Where a page number recurs non-adjacently, two page streams share the numbering. The chunk that reads most like hadith is kept, along with any other chunk that starts a hadith unit. The rest (the editor's introduction) is dropped.
3. Pages are sorted by number.
4. In Bukhari, pages before the first hadith bullet are dropped.

Units are compared by (number, k-th occurrence), with vowels and punctuation ignored.

## Results

| book | units | changed by the re-cut | longer / shorter after | introduction chunks dropped | pages out of order |
|---|---|---|---|---|---|
| Bukhari | 7,320 | 904 (12.4%) | 350 / 554 | 153 | 73 |
| Muslim | 5,752 | 2,620 (45.6%) | 1,278 / 1,340 | 386 | 183 |
| Abū Dāwūd | 5,206 | 903 (17.3%) | 394 / 509 | 129 | 331 |
| Tirmidhī | 4,249 | 736 (17.3%) | 274 / 462 | 192 | 418 |
| Nasāʾī | 5,718 | 463 (8.1%) | 188 / 275 | 107 | 141 |
| Ibn Mājah | 4,324 | 275 (6.4%) | 111 / 164 | 56 | 97 |

Bukhari's row reproduces K4 exactly (904 units), so the tool changes made here leave the Bukhari proposal files unchanged.

## Is the re-cut order right? An independent check

Hadith numbers should run upward through a book. If the re-cut order is right, the number sequence should step backward less often, and more units should be followed by the next number.

| book | backward steps, before → after | consecutive-number pairs, before → after |
|---|---|---|
| Bukhari | 2 → 0 | 7,211 → 7,213 |
| Muslim | 333 → 247 | 4,802 → 5,089 |
| Abū Dāwūd | 36 → 26 | 5,050 → 5,087 |
| Tirmidhī | 0 → 0 | 4,203 → 4,203 |
| Nasāʾī | 0 → 0 | 5,673 → 5,673 |
| Ibn Mājah | 3 → 2 | 4,298 → 4,299 |

No book gets worse, and every book that had backward steps improves. Muslim's remaining backward steps are expected: its numbers restart in each kitāb.

## Examples

Abū Dāwūd, the largest changes:

- **1905**: 1,134 → 7,027 characters. New ending: «…ان يغلبكم الناس علي سقايتكم لنزعت معكم فناولوه دلوا فشرب منه»
- **115**: 3,748 → 270 characters. New ending: «…سح براسه واحده ثم قال هكذا توضا رسول الله صلي الله عليه وسلم»
- **106**: 3,566 → 536 characters. New ending: «…ذا ثم صلي ركعتين لا يحدث فيهما نفسه غفر الله ما تقدم من ذنبه»
- **11**: 3,065 → 342 characters. New ending: «…اذا كان بينك وبين القبله شيء يسترك فلا باس باب الرخصه في ذلك»

Unit 1905 is the long Ḥajj report of Jābir. In emitted order it stopped after one page. Units 106 and 115 held about 3,000 characters of the editor's biography of Abū Dāwūd, whose pages are numbered like the hadith pages around them.

## Chapter headings (not fixed)

| book | units ending with the next chapter's heading |
|---|---|
| Bukhari | 2,457 of 7,320 |
| Muslim | 1,332 of 5,752 |
| Abū Dāwūd | 1,829 of 5,206 |
| Tirmidhī | 2,121 of 4,249 |
| Nasāʾī | 2,252 of 5,718 |
| Ibn Mājah | 1,504 of 4,324 |

The unit cut runs from one hadith number to the next, so a «باب …» or «كتاب …» line before the next hadith stays with the unit above it. This does not corrupt isnads, which sit at the start of a unit, but it adds foreign words to the matn signature used for clustering. A fix belongs in the unit cut: strip a trailing heading line, or attach it to the following unit as its section.

## For Pax

1. The canonical unit texts and chains for these six books were built in emitted order. A rebuild from re-cut texts would change roughly the units counted above. For Bukhari, K4 and K5 measured the effect on chains (208 changed) and scores.
2. `tools/bukhari/pages.py` is the proposed re-cut. It is validated on Bukhari (K4) and checked here by number continuity. Abū Dāwūd, Tirmidhī, Nasāʾī and Ibn Mājah look sound.
3. Muslim should be inspected first. Its repeated page numbers are a second numbering system, not an introduction, and the re-cut keeps both chunks of such pages in emitted order.
4. A re-cut changes unit positions only in Bukhari (two duplicate bullets go). B1 asks for a position map with any re-cut.

## Not checked
- The changed units were not read one by one. The evidence is the unit counts, the number-continuity check and the Abū Dāwūd examples.
- Candidate texts for the five other books were not written to the repo (they would add about 15 MB). The tool regenerates them.
- `data/units/matn_units.jsonl` was not compared row by row. It derives from the same emitted-order cut.
- The other five books (Aḥmad and the Item-6 books) use different sources and were not audited.
