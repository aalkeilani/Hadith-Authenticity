# B26: narrator rows that hold two men's biographies

Task B26, 2026-12-30. Report only: nothing in `data/` or `engine/` changed, and no stored score changed. For Pax.

The Tahdhīb was cut into entries at the titles of its table of contents. Many entries run on into the next man's biography, and the critics' words about him are stored for the first man.

**Correction (A26, 2026-12-30).** Where two titles stand on one page, a row can be headed by the first man although its entry carries the second man's title. The first version took the title for the row's man; the row's own header now decides. 7 words left the list and 3 joined it, and 45 now name the other man or his row differently. In rows 136, 282, 687, 1885 and 6064 the "other man" had been the row's own. All numbers below are the corrected ones; the scores hardly move (14,777 before, 14,774 now).

## Answer

1. **2,825 of the 10,415 entries hold a second biography** with a number or sigla of its own. A23's rough count was 1,658. Short «•» references are not counted; with them it is 4,409 entries.
2. **2,257 stored verdicts on 709 rows hold a word that was said only of another man.** 1,620 of them (610 rows) entered the fit, 583 with the best value there is. In 2,050 of the 2,257 nothing is left when those words are taken out.
3. **Most are counted twice.** Later versions of the table gave the second man a row of his own, but left his verdicts in the first row too. 2,298 of the 2,780 words also stand in his own row.
4. **Without the other men's words 595 narrators change and 14,774 stored scores move**: 7,274 fall and 7,500 rise. Most moves are tiny (median +0.1%); 964 scores fall by more than 5% and 45 by more than 20%.
5. **B21 again, with no value for words about another man:** 231 narrators and 5,232 scores change (3,550 fall, 1,682 rise, median −1.4%). B21 said 224 and 5,227. Both repairs together: 755 narrators, 18,307 scores (9,837 fall, 8,470 rise, median −0.6%).
6. **The table on `main` has the same fault**: 2,239 of the 2,257 verdicts stand there with the same words.

## Examples

| Row | Its man | Holds the critics' words about |
|---|---|---|
| 3482 | ʿAbd Allāh b. ʿUmar, the Companion | ʿAbd al-ʿAzīz b. al-Khaṭṭāb of Kufa, three critics |
| 5895 | al-Nuʿmān b. Bashīr, a Companion | Abū Ḥanīfa and al-Nuʿmān b. Rāshid |
| 2322 | Sahl b. Saʿd, a Companion | Sahl b. Ṣāliḥ of Antioch |
| 4727 | al-Layth b. Saʿd | Layth b. Abī Sulaym: "weak", "confused in hadith" |
| 1376 | Ḥammād b. Salama | Ḥammād b. Abī Sulaymān |
| 2282 | al-Aʿmash | Sulaymān b. Mūsā |

With the foreign words gone, al-Layth's memory rises from 0.34 to 0.60; that of Ḥammād b. Salama falls from 0.94 to 0.70.

## The causes

- **A heading without a title** (2,464 of the 2,780 words). The next man has a printed heading, but the table of contents does not list him. 1,570 men are in this position; 1,319 of them have a row in the table by now.
- **Two titles on one page** (185 words). `load_book_hybrid` in `engine/extract13.py` takes the page from the first title to its end, and then again from its top to the second title. So the page's other men come in. This happens in 1,371 of the 2,825 entries, mostly short ones without verdicts.
- **Two entries joined in one row** (131 words). 302 rows join men whom the edition numbers separately. In 109 of them the two share a printed number: the edition prints 606 numbers for two men, nine in ten of them between 3416 and 3983.

## Companions, teachers and students

- **251 rows are marked as Companions only because of words about another man.** B9 had judged 64 of them not Companions and 103 no narrators; 67 were undecided, 5 disputed and 12 are Companions all the same.
- 42 rows of Companions hold verdicts about other men.
- **In 428 rows the lists of teachers and students that the engine read are another man's.** These rows have 4,983 links in the graph. That is an upper limit, not a count of wrong links: the graph was built later from other lists as well. For 271 of the rows the other man has a row, and 888 of their 3,008 links are also his.

## How it was measured

- The engine's cutting was run again. It gives the same entries, and also says from which place in the book each one came. The printed headings were found in the whole book: 8,000 numbers, the unnumbered «- ق:» and the «•» references.
- Each critic's sentence was placed under the heading before it. A word counts as another man's only if the row's own man is nowhere given that word by that critic, also not in his own full text.
- Narrators and scores were computed as in B21, with the stored parameters. All 14,922 hadiths concerned (18,511 for both repairs) first came out exactly as stored.
- Read by eye: 50 random entries, and 80 random verdicts in two rounds of 40. All 50 entries hold another man. In the first round one verdict was the row's own; the rule was corrected (row 3990). These rounds did not catch the fault corrected in A26. In the second round one word was no verdict at all («ولهم شيخ آخر», "they have another shaykh").
- A26 read every sentence behind «شيخ», «حجة», «يخطئ», «اختلط», «مضطرب» and «أثبت الناس», and those longer than 25 letters behind the other words: 232 words are no verdict on anybody («ذو الحجة», the month, read as "proof"; «ولهم شيخ آخر»). They stand in `merged_biographies_no_verdict.tsv`; the counts above still include them.
- Check against A23: 88 of its 91 verdicts read by hand are found.

    python tools/audits/merged_biographies.py --write

Under a minute. Each verdict, with the sentence, the man meant and his row, is in `merged_biographies_rows.jsonl`; the 251 Companion marks are in `merged_biographies_companions.jsonl`; the counts are in `merged_biographies.json`.

## What this does not say

- **It is not a new fit**, which would also change the critics' own parameters. The 90 narrators left without any verdict are given the average value here; the engine has a rule of its own for them.
- **It was not checked which man the chains mean.** Row 5809 is headed Maymūn b. ʿAbd Allāh and is used in 230 hadiths, but it holds the verdicts on Maymūn b. Mihrān. If the chains mean Ibn Mihrān, the link is wrong and the verdicts are right. The same may hold for rows 2935 and 4757. Queued as B31.
- 99 rows begin in the middle of a text and name nobody. Their verdicts are not judged here.
- 21 verdicts that also come from another book were left alone, and so were 511 words whose sentence stands under both men.
- Verdicts added in a later stage (`STAGE2`) keep no sentence. They were compared by critic and word only.
- `main` was compared, not scored. One reader (Claude).

## For Pax

1. Should `load_book_hybrid` cut at the printed headings instead of the titles? That would cure the first two causes at the source.
2. Until then: should the 2,257 verdicts be taken out of the first man's row? Where the second man has a row, 2,298 words are already there.
3. The 109 rows joined by a number printed twice need to be split. Ibn ʿUmar's is one of them.
4. B21's repair must not be used without this one: 92 of its 404 verdicts are about another man.
