# R3: Tirmidhī page re-cut — PROPOSAL, not canonical (2026-12-23)

Nothing under `data/` changed. This folder holds candidate unit texts for Pax
to adopt or reject. Tool: `tools/recut/recut.py` (the R2 rule, unchanged).

## Answer

- **737 of 4,249 units (17.3%) change.** 722 of them are in the canonical list
  of 4,216 units.
- **The engine extracts a different chain for 357 of the changed units.**
- **No unit is lost or added**, and every unit still starts on the same page.
- **The page order passes an independent check** (page joins, below).

## What changed

| | units |
|---|---:|
| regained pages of their own | 320 |
| lost pages of another hadith | 344 |
| lost pages of the introduction | 167 |
| **changed in total** (a unit can be in several rows) | **737** |
| longer / shorter after | 259 / 478 |
| extracted chain changed | 357 |

Characters in the changed units went from 607,170 to 455,052. Among the 357
changed chains the longest route got longer in 192, shorter in 141, and stayed
the same length in 24.

**The introduction.** It has 195 pages (5–199) under its own volume label. The
opening line of each was read: publisher's preface, Tirmidhī's life and method,
manuscript descriptions, plates. None contains a hadith unit.

**The B2 rule was wrong here.** `tools/bukhari/pages.py` had to guess which text
of a repeated page number was hadith, and in volume 1 it often kept the
introduction. Apart from left-over volume labels, that gave 35 units the wrong
text. This rule reads the label and does not guess.

## Is the order right?

Hadith numbers cannot answer this for Tirmidhī: they never step back, even in
emitted order. The displaced pages are ones where no new hadith starts. So a
second check was added to the tool. It counts page joins where a page stops
mid-sentence and the next page opens a new hadith or chapter. It uses no page
or hadith numbers.

| | emitted | re-cut |
|---|---:|---:|
| page joins | 3,458 | 3,289 |
| broken joins | 88 | 3 |

All 3 left were read and are correct joins: two pages end with a chapter
heading, and one sentence continues with «باب الجنة» (the gate of Paradise).

26 page numbers do not occur in the export. Each comes just before the first
page of a new section («أبواب …»), so they are most likely blank pages.

## Examples read by eye

3454 is the largest change. The other six are a random draw (seed 2026). Every
page join in them reads on.

| Hadith | Before | After |
|---|---|---|
| 3454, ʿĀʾisha on the slander (ḥadīth al-ifk) | two pages of six (547 letters and spaces); the story is missing | whole (4,012) |
| 144, tayammum | an introduction page in place of two of its pages; no chain extracted | whole; a chain is extracted, but its last name picks up extra words («عمار في التيمم انه») |
| 655, zakāt of Abū Juḥayfa's people | a page from volume 1 on the tashahhud inside | that page is gone |
| 1734, «عينان لا تمسهما النار» | chain jumps to another hadith's critics (Saʿīd b. Abī Ayyūb, ʿAṭāʾ b. Dīnār) | Shuʿayb b. Ruzayq, ʿAṭāʾ al-Khurāsānī, ʿAṭāʾ b. Abī Rabāḥ, Ibn ʿAbbās |
| 1854, kohl with ithmid | al-Zuhrī and Sālim added to the chain from p. 575 | they are gone |
| 3130, al-Ḥārith al-Aʿwar on the Qurʾān | stops before al-Ḥārith; the report is missing | whole |
| 126, the mustaḥāḍa | a manuscript note from the introduction inside | that page is gone |

## Files

- `tirmidhi_recut_units.jsonl`: the 737 changed units, old and new text
  (devocalised), pages and extracted chains before and after. `canonical_pos`
  is the unit's position in the canonical list (null for 15 units not in it, because no chain was found in
  their old text; all 15 now give one).
- `tirmidhi_recut_stats.json`: the counts above, and pages per volume.

## Not fixed

- **51 hadiths have no unit of their own.** The numbers run from 1 to 4,300 and
  the engine cuts 4,249. All 51 are in the text, but open in a way the engine
  does not recognise: 22 with «وبهذا الإسناد …» or «وبإسناده …», the rest mostly with
  «قال محمد بن بشار: …» or «قالت زينب: …». Their text stays inside the unit before.
- **Chapter headings** still trail the unit before them (B2).

## Not checked

- Seven units were read, not all 737.
- Chains were extracted, not bound or scored, so the effect on scores is unknown.
- No comparison with the printed edition.
- No Tirmidhī grade was used or looked at for this work.

## Reproduce

    git show HEAD:data/artifacts/tirmidhi.txt > /tmp/texts/tirmidhi.txt
    TEXT_DIR=/tmp/texts python3 tools/recut/recut.py tirmidhi
