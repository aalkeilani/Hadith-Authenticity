# B20: a trial of a better chain reader

Task B20, 2026-12-29. A proposal beside the canonical files: nothing in `data/` or `engine/` changed, and the Explorer still shows the stored chains and scores. It covers the Six Books and Musnad Ahmad.

## Answer

1. **The reading problem can be solved.** On the 60 held-out Bukhari chains that were read by hand, the new reader gets every name right in 55. The engine's reader does so in 13. In a fresh sample of
   100 hadiths from all seven books, 94 were read right.
2. **The scores fall when the whole isnad is read.** For the 44,850 hadiths scored both ways the median goes from 0.333 to 0.222. 31,763 fall, 5,450 rise. The stored scores were too high mainly because names were missing.
3. **Do not adopt the new scores yet.** The new reader finds the last man, but the engine's binder often gives him the wrong row. **ʿĀʾisha stands last in 5,633 chains and gets her own row in none.** Ibn ʿUmar gets his in 524 of 4,014,
   and is mostly taken for his father. The binder has to be repaired first, or together with the reader (queued as B24).

**Continued in `famous.md` (B24):** a table of 117 Companions puts the last man right. It needs Ibn ʿUmar's death year corrected first. `main` has since repaired most of these links.

## What the trial does

`tools/chain_reader/reader.py` reads the same texts as the engine, with other rules:

- A name is whatever follows a link word («عن», «حدثنا», «سمعت»). A comma, a full stop or a speech word ends it. There is no 30-letter stop.
- The chain ends where the report begins.
- «ح» and «وحدثنا» begin a new route. A route that breaks off there gets its other names from the route behind it, or is left out if the text does not show where they meet (820 routes).
- Men named side by side («محمد بن جعفر وحجاج، قالا») give one chain each.

The binder, Ahmad's section rule and the scoring are the engine's own code, run from a scratch copy. **Check:** with the old reader, the same steps give all 58,091 stored rows exactly, chains and scores (47,476 with a score).

## Reading

| Hand-read Bukhari chains | Engine's reader | Trial reader |
|---|---|---|
| All names right, dev and dev2 (used for tuning) | 16 of 60 | 55 of 60 |
| All names right, held out (looked at once, at the end) | 13 of 60 | 55 of 60 |
| Right rows as well, held out | 0 of 60 | 5 of 60 |

The third line shows the binder's part: the names are right, the rows are not. These chains are Claude's drafts and need a human check.

**The sample of 100** (40 from Ahmad, 10 from each other book): 94 right, 6 wrong. Two of the six took a word of the report for a man, one a remark («وهو جده»), one ran into a jump in the source text, and two missed a man. The rule that
let «ما» and «هو» count as names was corrected after that; no new sample was drawn. Earlier samples were used to write the rules, so rare wordings in the Six Books other than Bukhari were partly seen before.

In about ten of the 100 the last man named is a Successor who tells a story in which the Companion speaks («I went to Jābir and he said …»). The reader stops at the Successor. I counted that as right, but the Companion is missing from the chain.

## Scores

| Book | Scored: stored | Scored: trial | Median of those scored both ways: stored | trial | Up by more than 0.01 | Down by more than 0.01 |
|---|---|---|---|---|---|---|
| Bukhari | 5,834 | 6,533 | 0.358 | 0.228 | 688 | 4,173 |
| Muslim | 3,649 | 4,014 | 0.539 | 0.221 | 320 | 2,925 |
| Abū Dāwūd | 4,045 | 4,405 | 0.272 | 0.194 | 525 | 2,657 |
| Tirmidhī | 3,603 | 3,700 | 0.267 | 0.192 | 478 | 2,302 |
| Nasāʾī | 4,588 | 5,038 | 0.258 | 0.185 | 645 | 2,826 |
| Ibn Mājah | 3,758 | 3,806 | 0.250 | 0.166 | 355 | 2,699 |
| Aḥmad | 21,999 | 23,278 | 0.360 | 0.250 | 2,439 | 14,181 |
| **All** | **47,476** | **50,774** | **0.333** | **0.222** | **5,450** | **31,763** |

**Length explains it.** Each link multiplies the score by a factor below 1.

| Longest chain in the score | Hadiths | Median change |
|---|---|---|
| longer than before | 33,466 | -0.124 |
| the same | 9,364 | 0.000 |
| shorter | 2,020 | +0.106 |

- **Muslim falls most**, from the highest median to about the level of Bukhari. His stored chains lacked the first man in 87% of the cases (B19); the mean chain grows from 3.25 to 5.34 names. That Muslim scored so much higher than Bukhari came from the reading, not from his narrators.
- 5,924 hadiths gain a score and 2,626 lose it. In 1,635 of the 2,626 the only open name is «his father» or «his grandfather», whom the binder cannot place; the stored chain simply stopped before him.
- 4,215 scored hadiths now hold a link the engine finds next to impossible (stored: 2,537). In 913 of them the teacher's row is 10503, a later man taken for ʿĀʾisha.

## The binder

| | Stored | Trial |
|---|---|---|
| Links | 232,563 | 330,529 |
| A man the written name cannot be (B10's check) | 45,271 (19.5%) | 51,622 (15.6%) |
| Names without a row | 12,681 | 9,986 |

B10's check looks better, but it does not see the new problem, because «عائشه» does occur in the headings of the wrong rows. So I counted six Companions who often stand last:

| Last man | Chains in the trial | On his own row | Mostly bound to |
|---|---|---|---|
| Abū Hurayra | 8,796 | 7,692 | 11018, an entry for unnamed people (920) |
| ʿĀʾisha | 5,633 | **0** | 9256 ʿAwf b. al-Ḥārith (3,148); 10503 ʿUbayd Allāh b. Muḥammad, called Ibn ʿĀʾisha (2,410) |
| Anas b. Mālik | 4,856 | 4,776 | |
| Ibn ʿAbbās | 4,064 | 3,980 | |
| Ibn ʿUmar | 4,014 | 524 | 9186 ʿUmar b. al-Khaṭṭāb, his father (2,762) |
| Jābir | 2,796 | 1,844 | 5247 Muḥammad b. Wāsiʿ b. Jābir (653) |
| **All six** | **30,159** | **18,816 (62%)** | |

9,104 scored hadiths of the trial rest on such a wrong row. The stored chains have the same fault (0 of 202 for ʿĀʾisha), but there it is rare, because they mostly stop before the last man.

**With the six put on their own rows** and nothing else changed, the median is 0.213 instead of 0.222. So the fall of the scores does not come from these wrong rows. That number is itself too low: Ibn ʿUmar's own row carries another man's death year
(224), which makes the engine doubt every link to him (B11).

## For Pax

1. **Adopt the reading rules, not these scores.** The reader could replace `extract_all_chains` once the binder can place the Companions.
2. **What should the binder do with a short, famous name at the end of a chain?** A list of a few dozen Companions («عائشه», «ابن عمر», «جابر») with their rows would settle most of these cases.
3. **Should a chain that stops at a Successor be scored like a whole one?** It lacks one link and so scores too high. The same question came up for Ibn Hibban (R11).
4. **Until then**, the stored scores of the Six Books and Aḥmad should not be compared with one another, least of all Muslim with Bukhari.

## Not checked

- No row was checked by hand, apart from the six Companions, whose headings I read.
- The texts are the stored ones, with their wrong page order (Track R). 749 texts break off at a volume mark.
- A second isnad after the report («وقال يونس: عن الزهري …») is not read, nor is a second route whose beginning the text leaves open (130 hadiths). The engine sometimes read them.
- Where men stand side by side in two places, each combination gives a chain, at most 8 for one route.
- The part of the fall that comes from wrong rows other than the six Companions was not measured.
- Dārimī, Ibn Khuzayma, Ibn Ḥibbān and the Muwaṭṭaʾ use another reader. The clusters were not rebuilt.
- One reader (Claude) read the samples.

## Files

| File | Content |
|---|---|
| `summary.json` | all counts, per book and together |
| `<book>.jsonl` | one line per hadith: `{"pos", "chains": [[[written name, row], ...], ...], "score", "stored", "end", "left_out"}`. `pos` is the place among the stored units. A third item `true` marks a row that Ahmad's section heading chose. `end` says why the last route ends: `report`, `text`, `page`, `second route` or `limit`. |

## Reproduce

```
python tools/chain_reader/trial.py --write --heldout [--cache FILE]
```

About 5 minutes, one minute with a filled cache; needs numpy and scipy. Tests: `tests/test_chain_reader.py`.
