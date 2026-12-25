# R13: Musnad Aḥmad page re-cut — PROPOSAL, not canonical (2026-12-25)

Nothing under `data/` changed. This folder holds candidate unit texts, chains
and scores for Pax to adopt or reject. Tool: `tools/recut/ahmad_recut.py`.

## Answer

- **5,147 of 27,028 units (19%) have the wrong text today.** They stop at a page
  break, carry a page of another hadith or a title page, or both. 4,028 of them
  are scored.
- **1,614 extracted chains change.** 817 get longer, because the text stopped in
  the isnad. 651 get shorter; in the
  five drawn at random, the old chain ran on into names from other text.
- **926 units gain a score and 150 lose it.** 1,011 other scores change: 480 rise
  and 531 fall, so there is no one-sided bias as in Ibn Ḥibbān.
- **651 of the 926 gains have another cause: the volumes' title pages.** See below.
- **No unit is lost or added.**

## The fault

The export jumps between volumes. A hadith that crosses a page break is
therefore often followed by a page of another volume, or by nothing.

## The rule

1. Order the pages by volume, then page. A page number occurs once in each
   volume (29/241 occurs twice, once as a row of dots), so nothing is guessed.
2. Leave out the 1,868 pages without a letter (rows of dots for pages that hold
   only footnotes).
3. Leave out the 219 pages before the first hadith of a volume: title page, list
   of manuscripts, preface (149 of them in volume 1). A page that opens with a
   «مسند X» heading stays.

The engine's own segmenter (`musnad_segment.py`) cuts the units, unmodified. The
tool stops unless it first reproduces all 27,028 stored units exactly.

## Title pages switch off the Companion clamp

When the engine cannot bind the last name of a chain, it uses the Companion of
the section («مسند أبي هريرة»). It reads the section from the last line that
begins with «مسند». Every volume's title page also begins that way: «مسند
الإمام أحمد بن حنبل». After it, no section is known, and the clamp is off.

| | stored | re-cut |
|---|---:|---:|
| units clamped, among the changed units | 83 | 793 |

529 of the 793 are Abū Hurayra's, 127 Anas's. For all 793, the Companion used is
the one named by the heading directly above the unit. 668 units change for this
reason alone: 633 gain a clamp and 35 lose one that came from the wrong section. Their text is the same.

If Pax adopts only one thing, it can be this: skip the title pages when reading
sections. The segmenter also ignores «حديث X» headings, so in the smaller
musnads no Companion is ever clamped. And `resolve_section` strips the
sign ﵁ but not ﵄, so «عبد الله بن عمر ﵄» and «عبد الله بن عمرو بن العاص ﵄» match no
narrator. Both are safe but leave chains without a score; I did not change them.

## What changed

| | units |
|---|---:|
| regained pages of their own | 2,607 |
| lost pages of another hadith | 2,932 |
| lost title or preface pages | 160 |
| own text changed (any of these) | **5,147** |
| only the next heading, or the order of pages, changed | 96 |
| same words, but a row of dots inside the isnad had cut the chain | 121 |
| only the section's Companion changed | 668 |
| all changed units | 6,032 |
| extracted chain changed | 1,614 |
| bound chain changed (clamp included) | 2,362 |

| Scores | |
|---|---:|
| change | 1,011 (480 up, 531 down; 732 by more than 0.1) |
| gain a score / lose it | 926 / 150 |
| scored units | 21,999 → 22,775 |
| median of the book | 0.360 → 0.355 |
| of the 100 highest stored scores, on a chain that changes | 8 |

Scores come from the engine's own functions. For all 12,926 units computed again,
the old text gives exactly the stored chains and score.

## Is the order right?

The check looks for a page that is certainly unfinished (it ends in a comma,
«قال:», «حدثنا», «بن» and so on) followed by a new hadith or heading. It uses no
page or hadith numbers.

| | emitted | re-cut |
|---|---:|---:|
| such joins | 505 | 5 |
| hadith number steps back | 219 | 4 |

All 5 were read and none is a fault: three end a finished hadith with a comma, two
continue correctly with «ذُكر». The 4 steps back (after hadiths 13548, 22775, 24008 and
25753) were located but not traced to a cause.

## Examples read by eye

Ten units were drawn at random (seed 2026) from the 5,147. All ten read on correctly.

| Hadith | Before | After |
|---|---|---|
| 4844, the first ṭawāf | «الطواف» is followed by Khālid and the captives (vol. 10) | «الطواف الأول، خب ثلاثة ومشى أربعة» |
| 14272, praying on a mount | the deathbed words of another man inside (vol. 29) | «فاستقبل القبلة» |
| 20483, delaying ʿishāʾ | goes on with the verse of tayammum (vol. 40) | ends with its own variants |
| 20845, sitting until sunrise | stops at «عن سماك» | whole |
| 4096, the unmilked ewe | stops before the ruling; 0.37 | whole; 0.59 |
| 10628, three days of hospitality | goes on with Abū Ṭalḥa at Uḥud (vol. 21) | that page is gone |
| 25089, the trial of the grave | stops in the questioning | whole |
| 27223, spitting in prayer | stops at «أو تحت» | «… تحت قدمك ثم ادلكه» |
| 22509, the sheep taken without leave | stops at «فلم» | whole, with «أطعموها الأسارى» |
| 17599, ʿumra in Ramaḍān | goes on with the bad neighbour (vol. 35) | that page is gone |

The largest moves were read too. Hadith 399 stopped at «قال أبي» with two names and
scored 0.81; whole, it scores 0.01. Hadith 17478 had the chain of a hadith of Ubayy
attached and scored 0.00002; alone it scores 0.78. That is a chain of two names: the
engine rates short chains high, as R11 found.

## Files

- `ahmad_recut_units.jsonl`: the 6,032 changed units, with new text (devocalised),
  pages, sections, chains, bound narrators and scores. `canonical_pos` (from 0) is the
  line in `data/units/musnad_units.jsonl` and the place in `musnad_ahmad_scored_v4.json`.
  The old text is that line's `body`; it is not repeated here.
- `ahmad_recut_stats.json`: the counts above.

## Not checked

- 30 changed units were read, some only at their start and end, not all 6,032.
- The new chains were not compared with a golden set; there is none for Aḥmad.
- Clusters, intervals and the Tahdhib-core column were not recomputed.
- 266 page numbers do not occur in the export. I did not compare with the printed edition.
- Hadiths without a printed number stay attached to the one before them, for example
  85 pages of a supplement at the end of volume 39.
- The next hadith's heading still trails the unit before it, as in every book (B2).

## Reproduce

    python tools/recut/ahmad_recut.py --work <folder outside the repo>

Needs numpy and scipy; takes about 90 seconds with five processes.
