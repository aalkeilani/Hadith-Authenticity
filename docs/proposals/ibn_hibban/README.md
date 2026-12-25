# R11: Ibn Ḥibbān page re-cut — PROPOSAL, not canonical (2026-12-25)

Nothing under `data/` changed. This folder holds candidate unit texts, chains
and scores for Pax to adopt or reject. Tool: `tools/recut/ibn_hibban_recut.py`.

## Answer

- **3,991 of 7,699 units (52%) have the wrong text today.** They stop at a page
  break, carry a piece of another hadith, or both. 3,344 of them are scored.
- **716 chains change; 713 of them get longer**, because the text stopped in
  the middle of the isnad.
- **Cut-off chains were scored too high.** 555 scores change: 536 fall, 19 rise.
  169 of the changed chains scored above 0.5; 2 of them still do. 53 of the
  book's 100 highest stored scores belong to chains that change.
- **No unit is lost or added.**

## The fault

The export runs two passes over the book at the same time. One emits the pieces
that open with a heading, the other the pieces that carry a text on from the
page before. A hadith that crosses a page break is therefore followed by
whatever came next, often from another volume. D2 counted 2,505 units with other
text after a gap. The number here is higher because it also counts texts that
simply stop.

## The rule

1. Order the pieces by volume, then page.
2. On one page, the carried-on piece comes first, then the pieces that open
   with a heading or number, as emitted. It is the other way round when the
   page's last hadith is unfinished, the page before is finished and the next
   page carries nothing on (this decides page 5/501).
3. Leave out the 975 pieces without a letter (rows of dots for pages that hold
   only footnotes).
4. Pieces emitted twice stay, next to each other, so that no unit is lost.

The units are cut and the chains read by the engine's own parser, with the
settings that made the stored file. The tool stops unless it first reproduces
all 7,699 stored units exactly.

## What changed

| | units |
|---|---:|
| regained pages of their own | 2,646 |
| lost pages of another hadith | 2,128 |
| own text changed (either or both) | **3,991** |
| next hadith's heading, trailing the unit, changed | 129 |
| text the same, chain read differently | 25 |
| all changed units | 4,049 |
| extracted chain changed | 716 (599 scored today) |

| Scores | |
|---|---:|
| change | 555 (536 down, 19 up; 255 by more than 0.1) |
| gain a score / lose it | 64 / 43 |
| scored units | 6,312 → 6,333 |
| median of the book | 0.110 → 0.103 |

Scores come from the engine's own functions. For all 716 changed chains the old
chain gives exactly the stored result.

## Is the order right?

The check looks for a piece that is certainly unfinished (it ends in a comma,
«قال:», «حدثنا», «بن» and so on) followed by a new heading. It uses no page or
hadith numbers. The exception in rule 2 uses the same test, so there the check
is not independent.

| | emitted | re-cut |
|---|---:|---:|
| such joins | 612 | 7 |
| hadith number steps back | 10 | 5 |

All 7 were read. 5 are stray punctuation after a finished text. At 5/61, hadith
1764 stops at «قال حدثنا» and its ending is not in the export. At 15/287 the
same opening is printed under two headings. The 5 steps back were not traced.

## Examples read by eye

Ten units were drawn at random (seed 2026) from the units whose own text
changed. The draw was made before the last three small ordering fixes, which
left these ten as they were. All ten read on correctly.

| Hadith | Before | After |
|---|---|---|
| 803, greeting during ablution | goes on with a poor woman and her two daughters (vol. 2) | goes on with al-Ḥasan's practice and Ibn Ḥibbān's comment |
| 2217, Umm Ḥumayd on praying at home | her chain leads into a hadith on prayer times (vol. 4) | her own hadith; the chain gains «عمته» |
| 3595, fasting on the day of doubt | stops in the isnad | whole |
| 7373, «ولو بشق تمرة» | the closing comment is cut | whole |
| 3671, Ṣafiyya's visit | stops at «قال إن» | «… الشيطان يجري من الإنسان مجرى الدم» |
| 4819, the man who said «اعدل يا محمد» | stops at Abū al-Zubayr | whole; the chain reaches Jābir |
| 6763, excess in supplication | a page on collecting the Quran inside (vol. 10) | that page is gone |
| 7385, the lowest rank in Paradise | stops after two names; 0.58 | whole; 0.30 |
| 690, «بلاء وفتنة» | a comment from another page inside | that page is gone |
| 6921, Fāṭima and the hand-mill | «في سبيل الله سنام العمل …» at the end (vol. 10) | that page is gone |

The largest falls were read as well. Hadith 1793 («لا صلاة لمن لم يقرأ بأم القرآن»)
and 6070 each stopped after two names and scored 0.81. Whole, they score 0.004
and 0.001.

## Do the other books have the same fault?

Counted only (`--faults`). A unit counts when its stored text runs over a jump
in the page order.

| Book | Units | Over a jump | of these only a heading follows | Pieces cut mid-sentence at a jump |
|---|---:|---:|---:|---:|
| Musnad Aḥmad | 27,028 | **3,457** | 15 | **1,095** |
| Ibn Khuzayma | 4,559 | 911 | 831 | 4 |
| al-Dārimī | 3,565 | 534 | 486 | 1 |
| Muwaṭṭaʾ | 1,893 | 47 | 7 | 5 |
| Ibn Ḥibbān, for comparison | 7,699 | 2,931 | 782 | 737 |

- **Aḥmad has the same serious fault** (queued as R13).
- **Al-Dārimī and Ibn Khuzayma are mild.** Their pieces are whole hadiths, so a
  jump mostly attaches the wrong chapter heading. In the Muwaṭṭaʾ a few units
  carry another report. Queued together as R14.
- These counts are too low: they miss a text that stops and has nothing after
  it. For Ibn Ḥibbān the count gives 2,931 and the full re-cut 3,991. Units that could
  not be located (Aḥmad 385, Ibn Khuzayma 551, others under 100) are not counted.

## Files

- `ibn_hibban_recut_units.jsonl`: the 4,049 changed units, with old and new
  text (devocalised), pages, chains and scores. Use `canonical_pos` (from 0) or
  `seq` (from 1), not `num`, which also numbers chapter headings.
- `ibn_hibban_recut_stats.json`: the counts above.

## Not checked

- 18 units were read, not all 4,049: the ten, the two largest falls, the two
  largest rises and four that lose their score.
- The new chains were not compared with a golden set. Longer chains also mean
  more names for the binder to get wrong.
- Clusters, intervals and the Tahdhib-core column were not recomputed.
- 201 page numbers do not occur in the export. Most are probably pages of
  footnotes; I did not compare with the printed edition.
- The next hadith's heading still trails the unit before it, as in every book (B2).

## Reproduce

    python tools/recut/ibn_hibban_recut.py --score --work <folder outside the repo>
    python tools/recut/ibn_hibban_recut.py --faults

The first needs numpy and scipy and takes about 25 seconds. Without `--score`
it needs neither, but writes the files without scores.
