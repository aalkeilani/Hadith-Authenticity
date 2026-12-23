# R4: Nasāʾī page re-cut — PROPOSAL, not canonical (2026-12-23)

Nothing under `data/` changed. This folder holds candidate unit texts for Pax
to adopt or reject. Tool: `tools/recut/recut.py` (the R2 rule, unchanged).

## Answer

- **463 of 5,718 units (8.1%) change.** 458 of them are in the canonical list
  of 5,702 units.
- **The engine extracts a different chain for 152 of the changed units.**
- **No unit is lost or added**, and every unit still starts on the same page.
- **The page order passes the independent check** (page joins, below).

## What changed

| | units |
|---|---:|
| regained pages of their own | 199 |
| lost pages of another hadith | 207 |
| lost pages of the introduction | 76 |
| **changed in total** (a unit can be in several rows) | **463** |
| longer / shorter after | 187 / 276 |
| extracted chain changed | 152 |

Characters in the changed units went from 323,958 to 225,365. Among the 152
changed chains the longest route got longer in 81, shorter in 53, and stayed
the same length in 18. In another 5 units the letters are identical but the
extracted chain differs, because the blank lines at a page break differ. They
are not in the file.

**The introduction.** It has 109 pages (9–118, no page 100) under its own
volume label, and all 109 page numbers also occur in volume 1. The opening
line of each was read: publisher's preface, Nasāʾī's life and method, earlier
editions, manuscript descriptions, plates. None contains a hadith unit.

**The B2 rule was slightly wrong here.** `tools/bukhari/pages.py` also counts
463 changed units, but it has to guess which text of a repeated page number is
hadith. Apart from left-over volume labels it gave 8 units a different text:
7, 39, 52, 57, 67, 68, 97 and 148. This rule reads the label.

## Is the order right?

Hadith numbers never step back in Nasāʾī, even in emitted order, so they
cannot answer this. The tool counts page joins where a page stops mid-sentence
and the next page opens a new hadith or chapter. It uses no page or hadith
numbers.

| | emitted | re-cut |
|---|---:|---:|
| page joins | 3,999 | 3,922 |
| broken joins | 171 | 5 |

All 5 left were read and are correct: three pages end with a closing line such
as «آخر كتاب المحاربة», one with a long chapter heading, and one is the bare
title «فهرس الموضوعات» at the end of volume 7.

The check first flagged 30 joins after the re-cut (193 before). 25 of them were
the ornament «* * *» that closes a book in this edition, so the check now
accepts it as an ending. All 30 were read. Tirmidhī's figures (88 and 3) do not
change.

Outside the introduction one page number is missing: 632 in volume 7. It lies
between the last hadith of the volume and the index title, so it is most likely
a blank page.

## Examples read by eye

3938 is the largest change. The other six are a random draw (seed 2026). Every
page join in them reads on.

| Hadith | Before | After |
|---|---|---|
| 3938, al-Zuhrī on two partners' slaves | the model contracts that follow it are missing | regains four pages of them (167 → 3,997 letters and spaces). They are Nasāʾī's text but not part of the hadith; see "Not fixed" |
| 88, «من توضأ فليستنثر» | a page describing the manuscripts inside | that page is gone |
| 1053, the man who prayed badly | stops at «ارجع فصل فإنك لم» | whole, with the Prophet's instruction |
| 2328, ʿĀʾisha on breaking a voluntary fast | a page on the digging of the trench from volume 6 inside | that page is gone |
| 2372, fasting ʿĀshūrāʾ | matn replaced by the story of Marthad and ʿAnāq from volume 6 | its own matn, «حدثتني بعض نساء النبي» |
| 2919, touching the two corners | stops at «إني سمعت»; the next chapter's title was read as a narrator | whole; that false narrator is gone |
| 4639, the Prophet buys Jābir's camel | stops mid-story | whole |

## Files

- `nasai_recut_units.jsonl`: the 463 changed units, old and new text
  (devocalised), pages and extracted chains before and after. `canonical_pos`
  is the unit's position in the canonical list. It is null for 5 units that are
  not in it, because no chain was found in their old text: 1404, 2331, 3064 and
  3392 now give one, 1846 still does not.
- `nasai_recut_stats.json`: the counts above, and pages per volume.

Use `canonical_pos`, not `num`: the source prints 3965 on three different hadiths.

## Not fixed

- **42 hadith numbers have no unit of their own.** All are in the text but open
  in a way the engine does not recognise: 35 with «قال الحارث بن مسكين قراءة عليه
  وأنا أسمع», a regular formula of Nasāʾī's. The other seven are 2388, 2707,
  4000, 4578, 4647 (a typo, «اخيرنا»), 4939 and 5480 (printed as 5480/1 and
  5480/2). Their text stays inside the unit before.
- **Text between hadiths** stays with the unit before it: chapter headings (B2),
  and the model contracts after 3938.

## Not checked

- Seven units were read, not all 463.
- Chains were extracted, not bound or scored, so the effect on scores is unknown.
- No comparison with the printed edition.

## Reproduce

    git show HEAD:data/artifacts/nasai.txt > /tmp/texts/nasai.txt
    TEXT_DIR=/tmp/texts python3 tools/recut/recut.py nasai
