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

9,691 chains (16%) skip a name between two stored ones, mostly because the reader does not see where it ends: «محمد بن جعفر، حدثنا شعبة. وحجاج، …» loses Shuʿba. Of the chains that are not short, 5,105 have such a gap. That was an
estimate; B19 below splits it and corrects the share of chains without a fault to 19%. In 341 chains two men were read as one name («نافع أنه سمع ابن عمر»).

## B19: what the gaps are

Task B19, 2026-12-29. Report only; no chain and no score changed. Every place between two stored names was judged by what the text says there, and so was the text before the first name.

**Answer.** Only **11,242 of the 58,855 chains (19%) have no fault of reading**, and only 7,909 of the 47,476 scored hadiths (17%) rest on such chains alone. 46,795 chains (80%) are short or have one of the
faults below. If the links that B10 to B18 mark as wrong are left out too, 3,100 chains (5%) remain.

| Kind | What the text says | Chains | Scored hadiths that use one |
|---|---|---|---|
| **First man missing** | «حدثنا [محمد بن جعفر] وحجاج، قالا: حدثنا شعبة»: the chain starts one man or more too late | 7,132 | 5,234 |
| **The report had begun** | the isnad ends, and the chain goes on into words of the report, a comment or the next isnad | 5,604 | 3,270 |
| **Gap** | «يزيد، أخبرنا [سفيان]، يعني ابن حسين، عن الزهري»: one isnad, one man missing inside | 3,872 | 2,845 |
| **Two routes in one** | «حسن، حدثنا [ابن لهيعة]، قال: وحدثنا يحيى بن غيلان»: Ḥasan did not hear from Yaḥyā | 1,410 | 967 |
| **Any of the four** | | **15,472** | **10,804** |

A chain can have more than one.

**B16's 9,691 chains** split like this, each under its heaviest fault: the report had begun 4,779, gap 3,292, two routes 1,029, first man missing 29. **562 have no fault of this kind**: in 483 the man
left out is the next stored name («محمد بن جعفر، حدثنا [شعبة]. وحجاج، حدثنا شعبة»), in 31 he is a second teacher beside the next one, and in 48 no man was left out.

**Three things B16 did not see:**

1. **The first man.** B16 looked only behind the first stored name. In 7,132 chains the man before it is missing, mostly the collector's own teacher.
2. **Muslim is hit hardest.** 4,422 of his 5,111 chains (87%) lack the first man, and only 32 have no fault at all. The edition ends a name with a full stop («حدثنا أبو بكر بن أبي شيبة. حدثنا وكيع»), and the reader
   accepts only a comma or nothing there. In Bukhari it is 66 chains.
3. **2,725 more chains lose their last man.** B16 called them whole, or ending in no name, because the chain runs on after the report. With B16's 40,147 that makes 42,872 (73%).

| Book | Chains | First man missing | Gap | Two routes | Report had begun | No fault | No fault, no link marked |
|---|---|---|---|---|---|---|---|
| Bukhari | 7,173 | 66 | 324 | 111 | 825 | 1,576 (22%) | 374 |
| Muslim | 5,111 | 4,422 | 975 | 54 | 950 | 32 (1%) | 11 |
| Abū Dāwūd | 5,257 | 409 | 278 | 288 | 554 | 807 (15%) | 218 |
| Tirmidhī | 4,319 | 280 | 204 | 78 | 834 | 657 (15%) | 236 |
| Nasāʾī | 6,284 | 87 | 365 | 205 | 412 | 1,846 (29%) | 415 |
| Ibn Mājah | 4,343 | 519 | 380 | 220 | 259 | 460 (11%) | 168 |
| Aḥmad | 26,368 | 1,349 | 1,346 | 454 | 1,770 | 5,864 (22%) | 1,678 |

Not counted as faultless: 414 chains where the stored text itself stops after the last name («عن علقمة بن مرثد، عن سليمان بن بريدة», nothing more), and 5 that end at «ح».

**How sure.** I read 25 random chains of each kind. The kind was right in 25 (same man), 24 (first man), 23 (report had begun), 23 (two routes) and 22 (gap). Of the 8 misses, 5 have a fault, but of another kind. The rules were changed after
earlier samples; these samples were drawn after that, except the one for «first man» and «same man», whose rules changed only slightly later. All 58 places of the rare kind «beside» were read, and 19 set by hand (`HAND`). Of 30 chains without
a fault 26 were right; the other 4 had a text that stops short, and are now counted apart. Longer routes are the weak spot: where three men stand side by side, the kind can be wrong.

**For Pax.** This strengthens question 1 below: a reader that takes every name behind a link word would also find the first man and close the gaps. It needs two things more: a full stop must be able to end a name (Muslim), and the
chain must end where the report begins. A new route («وحدثنا», «(ح) و») must start a new chain.

**Not checked.** No score was recomputed. The missing men were not looked up. Where a second man stands beside the one left out («وحجاج»), his route is not in the chain either; that is not counted as a fault. Dārimī, Ibn Khuzayma, Ibn
Ḥibbān and the Muwaṭṭaʾ use another reader. There was no second reader of the samples.

## For Pax

1. **Should the reader take every name that follows a link word, and end it at a comma or a speech word?** I would say yes. This is how the K2 reader for Bukhari works, and it
   reads the last man in 97% of the cases above. The 30-letter stop should then go.
2. **Should these seven books be bound and scored again before anyone quotes their scores?** 73% of the scores rest on an unfinished chain. A trial beside the canonical files, as K5
   did for Bukhari, would show the size of the change first. B20 made it: `docs/proposals/chain_reader/README.md`.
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

| `middle_names.json` | B19: all counts per book |
| `middle_names_units.jsonl` | B19: one line per hadith with a fault: `{"book", "pos", "middle": [[chain, link before the place, kind, [names left out]], ...]}`; the link is -1 before the first name; the kinds are `start`, `run-on`, `gap`, `joined` |

## Reproduce

```
python tools/audits/written_names.py --work DIR --workers 12
python tools/audits/short_chains.py DIR/written_names.jsonl --write
python tools/audits/short_chains.py DIR/written_names.jsonl --sample 40 --seed 17 [--whole]
python tools/audits/middle_names.py DIR/written_names.jsonl [--write] [--sample gap --n 25 --seed 2027]
```

The first step takes about 5 minutes, the others about 20 seconds each; both need numpy and scipy. The tool runs the engine's own reader beside its copy and stops if the names differ.
Tests: `tests/test_short_chains.py`, `tests/test_middle_names.py`.
