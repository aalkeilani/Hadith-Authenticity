# B16: chains that stop before the last name

Task B16, 2026-12-27. Report only: nothing in `data/` or `engine/` changed, and no hadith was rescored. It covers the Six Books and Musnad Ahmad, the seven books
whose chains the engine cuts itself (`extract_all_chains`, `engine/fusion_v49e10.py` line 71). The other four books use another reader and were not checked.

## Answer

1. **Two thirds of the stored chains end too early: 40,147 of 58,855 (68%).** The text goes straight on with a link word and a name that the chain does not have. Usually it is the
   last man, the one who reports from the Prophet: «Mālik < Nāfiʿ» is stored, «from Ibn ʿUmar» is left out.
2. **34,846 of the 47,476 scored hadiths (73%) have such a chain in their score.** One hop or more is missing there.
3. **The rule B14 found explains only a fifth of them.** The larger cause is that the reader takes a name only when it recognises what follows it, and after the last man
   it mostly does not.
4. **At least 24,033 chains (60% of the short ones) lose a Companion.** In 3,245 more the missing man is «his father» or another relative, and I did not look up who that is.

K5 saw this in Bukhari in the comparison with the K2 chains. This report shows that it holds for all seven books, and why.

## How many

| Book | Chains | End too early | Scored hadiths | Scored with a short chain |
|---|---|---|---|---|
| Bukhari | 7,173 | 4,900 (68%) | 5,834 | 4,519 (77%) |
| Muslim | 5,111 | 3,854 (75%) | 3,649 | 2,922 (80%) |
| Abū Dāwūd | 5,257 | 3,728 (71%) | 4,045 | 3,042 (75%) |
| Tirmidhī | 4,319 | 3,096 (72%) | 3,603 | 2,693 (75%) |
| Nasāʾī | 6,284 | 3,590 (57%) | 4,588 | 2,965 (65%) |
| Ibn Mājah | 4,343 | 3,466 (80%) | 3,758 | 3,092 (82%) |
| Aḥmad | 26,368 | 17,513 (66%) | 21,999 | 15,613 (71%) |
| **Total** | **58,855** | **40,147 (68%)** | **47,476** | **34,846 (73%)** |

- 39,148 hadiths have a short chain; in 39,030 of them every stored chain is short.
- 37,846 chains lack one name, 2,023 lack two, 278 lack three or more.
- In 70 short chains of Aḥmad the section heading chose the last row, so the score may use the right Companion there although his name was not read.

**Who is left out last:**

| | Chains |
|---|---|
| A famous Companion by name (Abū Hurayra 4 thousand, ʿĀʾisha 3 thousand, Ibn ʿAbbās and Ibn ʿUmar 2 thousand each) | 21,380 |
| Another name that fits only Companions in the biographies | 2,653 |
| A relative: «his father», «his grandfather», «his uncle» | 3,245 |
| Somebody unnamed: «a man», «some shaykhs of Juhayna» | 475 |
| Another name: Successors, and Companions whose name others share | 12,394 |

## Why

| Cause | Chains |
|---|---|
| The reader does not see where the name ends | 32,515 (81%) |
| «رسول الله» or «ﷺ» within 30 letters after a name ends the chain | 7,486 (19%) |
| The limit of 12 names or 1,200 letters | 146 |

**The first cause.** A name counts only if one of these follows it, after at most a comma and one «he said»: another «from» or «he told us», «رسول الله», «ﷺ», a
quotation mark, or the end of the text. A name may not contain a comma. So:

- «عن نافع، **عن ابن عمر**، قال: كان …» loses Ibn ʿUmar, because «he said: he used to …» is not on the list.
- «عن أبي سلمة، **عن أبي هريرة**، قال: قال رسول الله …» loses Abū Hurayra, because «he said» stands there twice.
- «عن أبي هريرة، عن النبي …» keeps him, because another «from» follows.
- «عن جابر قال: قال رسول الله …» without a comma keeps him too, but as the name «جابر قال:».

So whether a chain is whole depends on the editor's commas and on the wording, not on the isnad. That fits the
Nasāʾī edition doing best: only 6% of its «قال» near the start of a hadith have a comma before them, against 59% to 86% in the other books except Muslim (17%, where full stops do the same).

**The second cause** is the stop B14 found (line 83): «عن نافع، عن ابن عمر، قال رسول الله» ends at Nāfiʿ.

## What this means for the scores

I did not measure it here. Each missing hop is a factor below 1 that was never applied, so a short chain tends to score too high. K5 measured it for Bukhari, with other changes mixed
in: where the candidate chain was longer, the median score fell by 0.136; at equal length it rose by 0.030. The scores of these seven books also cannot be compared with
one another as they stand, because the share of short chains differs.

## How sure is this?

- **Read by eye:** 40 random short chains, all 40 short. An earlier 40 held one mistake («لا يمنعن رجلا», a word of the report); the rule was then
  tightened, and the second 40 were drawn after that. The version reported here has 69 more short chains than the one the 40 came from (two forms were missing: «the father of both» and «told him that he heard Anas»). I read 20 of the 32 of the second form: all are short.
- **The other way round:** of 40 random chains called whole, 37 are. The other 3 lose a man too, so the total is, if anything, too low.
- **Against the K2 names of Bukhari:** the K2 reading has the stored last name in 4,490 of the short chains and goes on after it in 4,341 (97%). I read 14 of those where it stops too: in most the
  name stands in the text and K2 missed it. Of 1,721 chains called whole, K2 goes on in 63.
- **Against the hand-read chains (dev and dev2 only):** 33 short chains agree, 20 whole ones agree, 1 disagrees (3710: the stored text runs on into
  hadith 3711, and the stored chain ends there). 6 could not be paired.
  These chains are Claude's drafts.

## Also found: names left out in the middle

9,691 chains (16%) skip a name between two stored ones, mostly because the reader does not see where it ends: «محمد بن جعفر، حدثنا شعبة. وحجاج، …» loses Shuʿba. Of the chains that are not short, 5,105 have such a gap. So at most about 23% of all
chains have neither fault. In many of these the last stored «name» is a piece of the report, or two routes were joined into one. I looked at 25 but did not judge them one by one, so take the number as an
estimate (queued as B19). In 341 chains two men were read as one name («نافع أنه سمع ابن عمر»).

## For Pax

1. **Should the reader take every name that follows a link word, and end it at a comma or a speech word?** I would say yes. This is how the K2 reader for Bukhari works, and it
   reads the last man in 97% of the cases above. The 30-letter stop should then go.
2. **Should these seven books be bound and scored again before anyone quotes their scores?** 73% of the scores rest on an unfinished chain. A trial beside the canonical files, as K5
   did for Bukhari, would show the size of the change first (queued as B20).
3. The missing names will meet the binder's known faults (B10, B11): «his father» and by-names need care, and Ibn ʿUmar's row carries another man's dates.

## Not checked

- No score was recomputed.
- The rows of the missing men were not looked up, except to see whether a name fits only Companions.
- «Short» means short of what the text says next. Where the source text itself is cut or out of order (Track R), the end can be wrong for that reason.
- Dārimī, Ibn Khuzayma, Ibn Ḥibbān and the Muwaṭṭaʾ.
- There was no second reader.

## Files

| File | Content |
|---|---|
| `short_chains.json` | all counts per book, the comparisons, the 40 names left out most often |
| `short_chains_units.jsonl` | one line per hadith: `{"book", "pos", "short": [[chain, cause, [names left out]], ...]}`, with `"heading"` as a fourth item in the 70 chains of Aḥmad whose last row the section heading chose (A14) |

## Reproduce

```
python tools/audits/written_names.py --work DIR --workers 12
python tools/audits/short_chains.py DIR/written_names.jsonl --write
python tools/audits/short_chains.py DIR/written_names.jsonl --sample 40 --seed 17 [--whole]
```

The first step takes about 5 minutes, the others about 20 seconds each; both need numpy and scipy. The tool runs the engine's own reader beside its copy and stops if the names differ.
Tests: `tests/test_short_chains.py`.
