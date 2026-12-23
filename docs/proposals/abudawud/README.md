# R2: Abū Dāwūd page re-cut — PROPOSAL, not canonical (2026-12-23)

Nothing under `data/` changed. This folder holds candidate unit texts for Pax
to adopt or reject. Tool: `tools/recut/recut.py`.

> **Updated by R5 (2026-12-23).** The first version of this proposal added the
> publisher's title pages (pages 1–4 of volumes 2–7) to six hadiths: 660, 1555,
> 2312, 3088, 3854 and 4595. The tool now leaves those pages out, and the files
> and counts here are the corrected ones. 660 no longer changes at all.

## Answer

- **894 of 5,206 units (17.2%) change.** 884 of them are in the canonical list
  of 5,131 units.
- **The engine extracts a different chain for 289 of the changed units.**
- **No unit is lost or added**, and every unit still starts on the same page.
- **The introduction can be removed exactly, without guessing.** The export
  gives it its own volume label, «الجزء مقدمة».

## The rule, and why it replaces the B2 rule

`tools/bukhari/pages.py` recognises numeric volume labels only. It files the
introduction's 130 pages under volume 1, where 129 page numbers then occur
twice, and keeps whichever text "reads most like hadith". On 10 page numbers
(2, 16, 27, 41, 49, 84, 85, 100, 103, 115) it chose the introduction. That
left the wrong text in 8 units: 19, 35, 54, 66, 117, 142, 146 and 159.

The new rule reads the label:

1. gather each labelled volume's pages wherever they were emitted;
2. leave out the volume labelled as the introduction;
3. sort volumes, then pages.

No page number repeats inside a labelled volume. The tool stops if one does.

**The dropped pages were checked.** The opening of each of the 130 pages was
read: publisher's preface, biography of Abū Dāwūd, his students, earlier
editions, manuscript descriptions and plates. None contains a hadith unit.

## What changed

| | units |
|---|---:|
| regained pages of their own | 426 |
| lost pages of another hadith | 461 |
| lost pages of the introduction | 81 |
| **changed in total** (a unit can be in several rows) | **894** |
| longer / shorter after | 385 / 509 |
| extracted chain changed | 289 |

Characters in the changed units went from 513,442 to 406,847. Among the 289
changed chains the longest route got longer in 164, shorter in 103, and stayed
the same length in 22. A longer chain is not always better: in unit 14 the
extractor now also picks up Abū Dāwūd's closing remark on al-Aʿmash.

In another 24 units the letters are identical but the extracted chain differs,
because the blank lines at a page break differ. They are not in the file.

## Is the order right?

| | emitted | re-cut |
|---|---:|---:|
| hadith number steps back | 36 | 26 |
| next unit has the next number | 5,050 | 5,087 |
| one number missing | 69 | 61 |

Page joins (the check added in R3): 238 broken as emitted, 1 after. The one left
is a correct join after a footnote.

All 26 remaining backward steps come from wrong or repeated numbers in the
source, not from page order. In most, a single unit is misnumbered between
correct neighbours: 17, **81**, 19; 1822, **1833**, 1824; 3144, **5314**, 3146.
One is a pair: 3707, **3758**, **3759**, 3710, on consecutive pages.

## Examples read by eye

1905 was chosen as the largest change. The others are a random draw of six
(seed 2026); the sixth, 4946, regained page 302 of volume 7 and also reads correctly.

| Hadith | Before | After |
|---|---|---|
| 1905, Jābir's account of the Ḥajj | stops after one page (1,092 letters and spaces) | whole, six pages (6,522); each page join reads on |
| 384, the path to the mosque | a passage on tayammum from page 254 in the middle | question and answer join up |
| 1769, Anas on the talbiya | ends in the chapter «أنزل القرآن على سبعة أحرف» from volume 2 | ends with Abū Dāwūd's own remark |
| 2768, Kaʿb b. al-Ashraf | stops mid-story | whole |
| 2852, hunting with dogs | stops at Abū Idrīs al-Khawlānī | regains the Companion, Abū Thaʿlaba, and the matn |
| 3587 (position 3516) | a report about al-Ḥārith b. Ḥarrāth from volume 6 inside | that page is gone |

## Files

- `abudawud_recut_units.jsonl`: the 894 changed units, old and new text
  (devocalised), pages before and after, extracted chains before and after.
  `canonical_pos` is the unit's position in the canonical list; the Explorer
  uses it in its links. Use it, not `num`: 22 printed numbers are repeats.
- `abudawud_recut_stats.json`: the counts above, and pages per volume.

## Not fixed

- **Missing units.** 61 single hadith numbers have no unit of their own. Those
  looked at have a typo in the source («حاثنا» for «حدثنا» in 239) or an
  unusual opening («قال أبو داود …» in 1242). Their text stays inside the unit before.
- **Chapter headings** still trail the unit before them (B2).
- **Missing pages.** 13 page numbers do not occur in the export (290 in volume
  1, 126 and 144 in volume 3, and others). Not checked: whether they are blank.

## Not checked

- Seven units were read, not all 894. The rest rests on the counts above.
- Chains were extracted, not bound or scored, so the effect on scores is unknown.
- No comparison with the printed edition.

## Reproduce

    git show HEAD:data/artifacts/abudawud.txt > /tmp/texts/abudawud.txt
    TEXT_DIR=/tmp/texts python3 tools/recut/recut.py abudawud
