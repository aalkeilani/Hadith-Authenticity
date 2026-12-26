# B10: links that go to the wrong man

Task B10, 2026-12-26. Report only: nothing in `data/` or `engine/` changed, and no hadith was rescored.

A chain is a list of names in the text. The engine links each name to a row of the narrator table, and the score uses that row. This audit asks
of every link in all eleven books: can the written name be the name of that row's man?

## Answer

1. **One link in five goes to a man the written name cannot be:** 65,228 of 325,394 (20.0%).
2. **59% of the scores rest on at least one such link:** 36,069 of 60,842 scored hadiths.
3. **The true number is higher.** The check sees only names that do not fit. In 119 Bukhari hadiths read by hand, it found 81 of 177 wrong links.
4. **A few rows cause much of it.** 15 rows take 23,166 of the wrong links (36%).
5. **Mālik is never linked to himself in the Muwaṭṭaʾ.** He is linked to Yaḥyā b. Saʿīd in 1,108 chains and to Anas b. Mālik in 759 (and to a third man in 5). This touches
   1,398 of its 1,403 scores.

I did not measure how much any score would change.

## By book

| Book | Links | Wrong | First link | Middle | Last | Scored hadiths with a wrong link |
|---|---|---|---|---|---|---|
| Bukhari | 29,147 | 22.3% | 10.6% | 26.7% | 24.0% | 3,733 of 5,834 (64%) |
| Muslim | 14,797 | 24.5% | 29.9% | 22.2% | 22.2% | 2,009 of 3,649 (55%) |
| Abū Dāwūd | 22,450 | 18.3% | 14.9% | 18.4% | 21.9% | 2,251 of 4,045 (56%) |
| Tirmidhī | 20,323 | 13.9% | 7.7% | 14.5% | 18.7% | 1,696 of 3,603 (47%) |
| Nasāʾī | 29,487 | 19.4% | 5.7% | 21.8% | 27.4% | 2,905 of 4,588 (63%) |
| Ibn Mājah | 19,324 | 11.6% | 6.4% | 11.8% | 16.5% | 1,503 of 3,758 (40%) |
| Muwaṭṭaʾ | 5,525 | 44.7% | 99.7% | 20.9% | 10.2% | 1,398 of 1,403 (99.6%) |
| Dārimī | 16,851 | 15.0% | 6.3% | 17.7% | 16.9% | 1,662 of 3,196 (52%) |
| Ibn Khuzayma | 23,409 | 14.0% | 7.8% | 15.9% | 14.0% | 1,375 of 2,455 (56%) |
| Ibn Ḥibbān | 47,046 | 24.8% | 78.3% | 14.4% | 14.1% | 5,550 of 6,312 (88%) |
| Aḥmad | 97,035 | 20.9% | 18.5% | 20.9% | 23.3% | 11,987 of 21,999 (54%) |

«First» is the collector's own teacher, «last» the man nearest the Prophet. Ibn Ḥibbān's first links fail because most of his teachers lived too late
to be in the table. His teacher al-Ḥasan b. Sufyān, for example, is linked to ʿImrān b. ʿUyayna 808 times.

## How it goes wrong

| The written name in the wrong row | Links | Example |
|---|---|---|
| is an ancestor's | 37,667 | «شعبة» → Ibrāhīm b. Ṭahmān **b. Shuʿba** |
| is not there | 12,246 | «الحسن بن سفيان» → ʿImrān b. ʿUyayna, Abū **l-Ḥasan**, brother of **Sufyān** |
| fits, but the father does not | 6,735 | «أحمد بن علي بن المثنى» → Aḥmad **b. Ḥarb** |
| is another person's (brother, patron, son) | 4,910 | «سفيان» → Muḥammad b. ʿUyayna, **brother of Sufyān** |
| comes later in the entry | 3,670 | «الأعمش» → al-Firyābī, whose entry says he met him |

The rows that take the most wrong links:

| Row | Man | Wrong links | Mostly written |
|---|---|---|---|
| 212 | Ibrāhīm b. Ṭahmān b. Shuʿba | 4,249 | شعبة |
| 6241 | Yaḥyā b. Saʿīd al-Anṣārī (**Mālik** is a distant ancestor) | 3,552 | مالك |
| 2573 | ʿAbd Allāh, Abū Mūsā al-Hamdānī (no father given) | 2,110 | any «عبد الله بن …» |
| 8871 | Saʿīd b. Manṣūr b. Shuʿba | 1,682 | شعبة |
| 9437 | al-Zuhrī | 1,571 | عبيد الله، عبد الله |
| 407 | Isrāʾīl b. Yūnus | 1,569 | يونس |
| 8990 | Shuʿayb b. al-Layth | 1,557 | الليث |
| 574 | Anas b. Mālik | 1,205 | مالك |

## Which row would be right

For 18,577 wrong links (28%) exactly one row can be meant, either by the name alone (6,531) or because only one such man is a known teacher or student of
his neighbours in the chain (12,046). For 35,087 several men fit, and for 11,564 no row fits. The column `likely_uid` in the table gives the proposal.
**It is a proposal, not a correction:** against the hand-read chains 29 of 34 were right.

## How sure is this

- **The written names are exact.** The stored files keep only row numbers. I ran the engine's own binder again on every hadith of the eleven books. It gave
  the stored rows every time, so each name is paired with the row it was really given.
- **Against the hand-read Bukhari chains** (Claude's drafts, not checked by a person): 45 links were flagged in the development half and 36 in the held-out
  half, and all 81 are wrong. I tuned on the development half only. No right link was flagged, out of 266.
- **What it misses:** 93 links in the same chains go to another row whose name also fits, such as «سفيان» (al-Thawrī or Ibn ʿUyayna). Some of these are a second
  row for the same man, such as Ādam b. Abī Iyās.
- **60 random flagged links, read one by one:** none of the rows is the man written. In two of the 60 the words name nobody («two brothers from the Anṣār»).
- D4 counted 2,857 wrong last links in four books. Here the same books give 2,435. The 282 chains that hold only Mālik now count as first links. The rest
  comes from cleaner names: «الليث» and «ليث» are one name here, and two men joined by «و» are wrong only if neither fits.

## Files

| File | Content |
|---|---|
| `wrong_bindings.tsv` | 9,536 pairs of written name and wrong row, the most frequent first, with counts per book and the likely row |
| `wrong_bindings_units.jsonl` | the wrong links of each of the 43,053 hadiths: chain, place, written name, likely row |
| `wrong_bindings.json` | all counts |

## For Pax

1. **Should the binder use this check?** It would refuse a row whose own name does not fit. The binder now gives points for any word found in a heading, and
   that is why descendants win.
2. **Ten or so rows are worth fixing first:** the table above, and Mālik as the first link of the Muwaṭṭaʾ (row 9459, as `item6_fusion.py` says it intends).

## Not checked

- How much the scores would change. That needs new chains and a rescore.
- Links whose name fits but whose man is wrong, beyond the 119 Bukhari hadiths.
- 10,769 links that cannot be compared («أبيه», unnamed men, rows without a kunya, broken headings), 15,400 names the engine left unlinked, and 160 of
  Aḥmad's that were taken from the section heading.
- The likely rows outside Bukhari. There was no second reader.

## Reproduce

```
python tools/audits/written_names.py --work DIR --workers 12
python tools/audits/wrong_bindings.py DIR/written_names.jsonl --write --gold dev dev2 --sample 60
```

The first step needs numpy and scipy and takes about 4 minutes; the second takes about 20 seconds. Test: `tests/test_wrong_bindings.py`.
