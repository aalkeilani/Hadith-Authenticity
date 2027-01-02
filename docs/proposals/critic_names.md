# B35: one critic, one name

Task B35, 2027-01-01. Report only: nothing in `data/` or `engine/` changed, and no stored score changed. For Pax.

The fit takes the written name of a critic for the man. Ibn ʿAdī stands there as «أبو أحمد بن عدي» and as «ابن عدي», and the fit treats them as two people. "His father" («أبيه») and "another time" («مرة») are critics too. This report gives every such name its man and measures the effect.

## Answer

1. **201 of the 538 names in the fit are not one critic's usual name.** 1,970 of the 19,329 verdicts stand under them.
2. **On 318 narrators a critic counts more than once**, 414 verdicts too many. In 218 cases he says the same word under both names.
3. **With one name per critic 1,003 narrators and 39,869 of the 60,842 stored scores change, nearly all very little.** 22,566 rise, 17,303 fall, the median is +0.03%. 754 fall by more than 5%, 46 by more than 20%.
4. **Together with B21, B25, B30 and B34, 54,989 scores change**: 32,416 rise, 22,573 fall, 2,926 fall by more than 5%. Without the names it is 51,622.
5. **No critic in the fit is strict or mild.** That number is 0 for every one of them. Critics differ only in how sharply their words count, and that differs wildly between two names of the same man (see below).
6. **Found on the way: B21, B30 and B34 missed 974 rows**, among them Ibn ʿUyayna, al-Zuhrī and Hishām b. ʿUrwa. Done in B41 (`negated_books.md`). The numbers here were renewed after it: more words now belong to B30 and B34, so fewer are left to the names.
7. **`main` (v49kt) has the same names**: 200 of the 201, with 1,635 of its 17,157 verdicts.

## The names

| Kind | Names | Verdicts | Example |
|---|---|---|---|
| Another spelling | 95 | 1,228 | «ابن عدي», «العجلي», «يحيى ابن معين» |
| A pupil before his teacher | 4 | 34 | «إسحاق بن منصور عن يحيى بن معين» |
| Several men in one name | 48 | 163 | «أبو حاتم ، والنسائي» |
| A second man glued on | 7 | 45 | «النسائي. وقال أبو حاتم»: the word is Abū Ḥātim's |
| Only the sentence can tell | 47 | 500 | «أبيه», «يحيى», «مرة», «له» |

65 critics have more than one spelling. B30 counted 34, because it compared only the spellings it knew.

### The names that only the sentence settles

Words that B30 gives to somebody else, or that B34 calls no verdict, are left out here. That leaves 440 words in 384 verdicts:

- **«أبيه» is always Aḥmad b. Ḥanbal** (all 100 verdicts). The speaker is his son ʿAbd Allāh or Ṣāliḥ each time.
- **«يحيى» is Ibn Maʿīn** in 106 of 112 words. Once it is al-Qaṭṭān (row 5283), whom Ibn Maʿīn quotes: «وقال لي يحيى».
- **«مرة», «مرة أخرى» and «في موضع أخر»** ("and he said another time", "elsewhere") are the critic of the sentence before: Ibn Maʿīn, al-Nasāʾī, Aḥmad, Abū Ḥātim and others.
- **«قال» and «زاد»** ("he said", "he added") are mostly Ibn Saʿd or Ibn Maʿīn, cut off from their names.
- **76 words keep their name.** 47 are open, 6 are no verdict, 13 come from unnamed people («بعضهم», "some of them"), and 10 are said by someone the table does not know. «أبو نعيم» is among the open ones: the name joins al-Faḍl b. Dukayn and Abū Nuʿaym al-Iṣbahānī, two centuries apart.

## What the fit learned about each name

The fit has two numbers per critic: how strict he is, and how sharply his words separate good narrators from bad.

- **The strictness is 0 for all critics, and so is its spread.** `docs/PROVENANCE.md` already asks for a floor there (C3). B30 and B35's task text say that each name has "a strictness of its own"; that is wrong.
- **The sharpness depends on the name, not on the man.** Memory axis:

| Critic | Name | Verdicts | Sharpness |
|---|---|---|---|
| al-ʿIjlī | «أحمد بن عبد الله العجلي» | 811 | 75.94 |
| | «العجلي» | 60 | 0.25 |
| Aḥmad | «أحمد بن حنبل» | 721 | 3.95 |
| | «أحمد» | 80 | 0.74 |
| | «أبيه» | 100 | 17.46 |
| Ibn ʿAdī | «أبو أحمد بن عدي» | 398 | 0.02 |
| | «ابن عدي» | 355 | 0.46 |
| Ibn Abī Ḥātim | «عبد الرحمن بن أبي حاتم» | 415 | 0.05 |
| | «ابن أبي حاتم» | 70 | 0.01 |
| al-Khaṭīb | «الخطيب» | 102 | 5.19 |
| | «أبو بكر الخطيب» | 81 | 5.52 |

Names with few verdicts all get 3.26. Over all names the number runs from 0.01 to 294.17 (Ibn Saʿd). Near 0 the critic's word hardly counts. At 75 or 294 his word only says on which side of one point a man stands.
So a large part of the movement in point 3 comes from these numbers, not from the repaired names. Only a new fit can show what one name per critic is worth.

## Examples

- **Hishām b. ʿUrwa (9596), in 2,094 scored hadiths.** «ثقة» and «حجة» stand under «يحيى». Ibn Saʿd and al-ʿIjlī say them. Memory from 1.68 to 1.47.
- **Abū Salama b. ʿAbd al-Raḥmān (6869), in 2,583.** «ثقة» stands under a critic called «قال», "he said". It is Ibn Saʿd. Memory from 1.38 to 1.17, only because Ibn Saʿd's name has another sharpness.
- **Saʿīd b. Manṣūr (8871), in 1,278.** «ثقة» stands under «له», "to him". Ibn Numayr, Ibn Saʿd, Abū Ḥātim and Ibn Khirāsh say it. Memory from 0.87 to 1.09.
- **ʿAbd al-Razzāq (3463), in 2,544.** «لا بأس به» counts twice, as «أبو أحمد بن عدي» and as «ابن عدي».
- **Wahb b. Munabbih (6190), in 22.** Al-ʿIjlī's «ثقة» stands under «العجلي». Memory from −0.52 to 0.19.

## Two smaller faults of the same kind

- **Blame read as praise.** The fit takes every verdict of Ibn Ḥibbān with the letters «الثقات» for a listing in his book of trustworthy men. So «كان يروي الموضوعات عن الثقات», "he narrated forgeries from trustworthy men", counts as a listing. Four rows: 9071, 9201, 9543, 9590.
- **Ibn Maʿīn's «ليس به بأس».** The lexicon says that he means "trustworthy" by it (value 2, 4). All 150 verdicts of his that hold only this or «لا بأس به» are stored with the ordinary value (2, 3).

## The rows the earlier audits did not reach

B21, B30 and B34 went from the entries of the Tahdhīb to the rows by the heading of the entry. 974 rows (8596 to 9830), with 3,921 verdicts of the fit, were cut out of joined biographies later, and their headings are not among those entries. 38,658 of the 60,842 scored hadiths have one of these men as a student.
**Since B41 (2027-01-02) they are read**, in the three audits and in the Explorer. Two rows are left, 9827 and 9830, with 10 verdicts and 128 scored hadiths: the book has no text that could be cut for them.

## How it was measured

- `critic_names.tsv` has one line per name, `critic_names_places.tsv` one line per place of a name that only the sentence settles. The tool stops when a name or place has no line, or when a line no longer fits the data.
- The usual name is the most frequent one. Two verdicts of one man on one narrator become one, with the lower value on each axis, as the engine joins the words of one verdict.
- Each part by itself: other spellings 26,103 scores, names settled by the sentence 20,857, several men in one name 8,104.
- Narrators and scores were worked out as in B21, with the stored parameters and the engine's own `fuse_unit`. All 40,060 hadiths concerned (55,068 with the earlier repairs) first came out exactly as stored. The earlier repairs alone give B34's numbers again (51,622).
- The counts were renewed after B36 (42,088 scores before, 42,074 then) and after B41 (39,869).

      python tools/audits/critic_names.py --write --other-table <v49kt.jsonl from main>

  Under a minute. All counts are in `critic_names.json`.

## What this does not say

- **It is not a new fit** (see above).
- The men in both tables are one reader's judgement (Claude's). I read the passages of the names that only the sentence settles. The other spellings were joined by the name, not read one by one.
- Short names from the other books («ابن عمار», «يحيى بن سعيد», «الحاكم») were taken for the famous man of that name.
- Names of pupils who mostly hand on a teacher's words («عثمان بن سعيد الدارمي», «أبو عبيد الآجري») stay critics of their own. Where the teacher says the word, B30 has it.
- Since A30 (2027-01-02) the narrator page says below such a verdict who is meant, and names the critics who count twice. `critic_names_rows.jsonl` holds the lines. It also covers verdicts the fit does not take, where the name alone settles who is meant; this report did not look at those.

## For Pax

1. Should each critic have one name before the next fit? `critic_names.tsv` can be applied as it stands; `critic_names_places.tsv` goes by row.
2. Should «أبيه» be resolved by whose son speaks? The later step that splits lists of critics keeps the word as it is. `extract13.py` itself always takes it for Abū Ḥātim (B30).
3. Should people without a name («غيره», «بعضهم», «غير واحد») count as critics at all?
4. Should the sharpness get a tighter prior on the memory axis? On the honesty axis every critic has one. On memory only the deviation from the mean has one, and the range from 0.01 to 294 shows that it does not hold.
