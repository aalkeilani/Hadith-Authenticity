# Decision 134: chapter headings inside the hadith texts of the Muwatta, Darimi and Ibn Khuzayma

Status: **ruled (147), built; code review open (149).** The canonical files wait for the shared rebuild of decision 135.

## Question

The exports of these three books print their pages out of order, and on a page the hadiths first and the headings after them. The parsers gave a hadith the last
heading printed before it as its `section`, and left many headings inside the text of the hadith before them. What should be done with both?

## Ruling 147

- **Take the headings out of `body`; leave order, `seq`, chains and `section` as they are.** No script after the parsers reads `section` of these books; labels and clusters read `body`.
- **Do not sort the pages** with `page_order_hibban.py`: it moves text to the wrong hadith in these three books (for example Muwatta 1/245).
- **Do not guess a heading's place.** Word overlap placed 5 of 16 Muwatta headings and 5 of 25 of Ibn Khuzayma wrongly. The text decides the chapter of only 643, 1,475 and 271 hadiths. An
  optional table of chapters is left for later; until then `section` of these books is not to be trusted.

## Rule

A line after the first line of a unit that begins with باب, كتاب, جماع, أبواب or فصل (a number, «(و)من» or «هذا» may stand before) is a heading and leaves the
body, whatever its length. A line that also holds a numbered hadith stays. `strip_headings` in the three parsers.

## Before and after (`claude_inbox/round-149/`; new units in `data/artifacts/headings_134/`)

| | Muwatta | Darimi | Ibn Khuzayma |
|---|---|---|---|
| units (all other fields equal) | 1,893 | 3,565 | 4,559 |
| bodies changed | 20 | 488 | 906 |
| lines taken out | 25 | 857 | 1,628 |
| heading lines left | 0 | 0 | 0 |
| units in a cluster, before / after | 284 / 285 | 302 / 336 | 481 / 540 |

- The last unit of Ibn Khuzayma falls from 177,073 to 10,353 characters: the export prints 703 headings after it.
- Four long lines of the Muwatta (units 1831, 1848, 1849, 1869) are whole chapters «باب … قال مالك …» without a number. They belong to no hadith before them and leave its body with the heading.
- **A2:** four labels change, all in these books: Darimi 498 and Ibn Khuzayma 524 MARFU_MUSNAD to MAWQUF, 3400 MAWQUF to MARFU_MUSNAD, 4439 MARFU_MUSNAD to UNRESOLVED. The Prophet or the speaker stood in the heading.
- **Clusters:** 6,094 before, 6,132 after; fused 5,151 and 5,185; negative gains 5 and 5. Pairs: 324 gained, 22 lost.
- **The 22 lost pairs, all read:** 16 have the same words as before and are lost because the search follows the rarest word; they are real matches. Two were false, held together by the same
  headings (Darimi 1403/1404, Ibn Khuzayma 4251/4273). Four are real matches of one unit, Ibn Khuzayma 475: its text loses the heading that ended it, and the matn cutter then fails (backlog).
- Scores and chains do not change, so the Six Books, Musnad and Item-6 score files stay.

## Corrections to the first version of this record

The first counts of pieces per page missed Darimi's «باب:» and headings of 400 letters or more. The Muwatta's numbers begin again at each book, not at each chapter. A page with one hadith does
not decide its heading. The 701 units that did not pair were short editorial notes whose first 90 letters ran into a heading.
