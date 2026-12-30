# B26: narrator rows that hold two men's biographies

Task B26, 2026-12-30. Report only: nothing in `data/` or `engine/` changed, and no stored score changed. For Pax.

The Tahdhīb was cut into entries at the titles of its table of contents. Many entries run on into the next man's biography, and the critics' words about him are stored for the first man.

## Answer

1. **2,825 of the 10,415 entries hold a second biography** with a number or sigla of its own. A23's rough count was 1,658. Short «•» references are not counted; with them it is 4,409 entries.
2. **2,261 stored verdicts on 712 rows hold a word that was said only of another man.** 1,622 of them (612 rows) entered the fit, 585 with the best value there is. In 2,054 of the 2,261 nothing is left when those words are taken out.
3. **Most are counted twice.** Later versions of the table gave the second man a row of his own, but left his verdicts in the first row too. 2,270 of the 2,784 words also stand in his own row.
4. **Without the other men's words 597 narrators change and 14,777 stored scores move**: 7,279 fall and 7,498 rise. Most moves are tiny (median +0.1%); 966 scores fall by more than 5% and 45 by more than 20%.
5. **B21 again, with no value for words about another man:** 231 narrators and 5,232 scores change (3,550 fall, 1,682 rise, median −1.4%). B21 said 224 and 5,227. Both repairs together: 757 narrators, 18,310 scores (9,842 fall, 8,468 rise, median −0.6%).
6. **The table on `main` has the same fault**: 2,243 of the 2,261 verdicts stand there with the same words.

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

- **A heading without a title** (2,469 of the 2,784 words). The next man has a printed heading, but the table of contents does not list him. 1,570 men are in this position; 1,237 of them have a row in the table by now.
- **Two titles on one page** (190 words). `load_book_hybrid` in `engine/extract13.py` takes the page from the first title to its end, and then again from its top to the second title. So the page's other men come in. This happens in 1,371 of the 2,825 entries, mostly short ones without verdicts.
- **Two entries joined in one row** (125 words). 251 rows join men whom the edition numbers separately. In 109 of them the two share a printed number: the edition prints 606 numbers for two men, nine in ten of them between 3416 and 3983.

## Companions, teachers and students

- **253 rows are marked as Companions only because of words about another man.** B9 had judged 65 of them not Companions and 103 no narrators; 66 were undecided, 5 disputed and 14 are Companions all the same.
- 42 rows of Companions hold verdicts about other men.
- **In 435 rows the lists of teachers and students that the engine read are another man's.** These rows have 5,112 links in the graph. That is an upper limit, not a count of wrong links: the graph was built later from other lists as well. For 254 of the rows the other man has a row, and 875 of their 2,875 links are also his.

## How it was measured

- The engine's cutting was run again. It gives the same entries, and also says from which place in the book each one came. The printed headings were found in the whole book: 8,000 numbers, the unnumbered «- ق:» and the «•» references.
- Each critic's sentence was placed under the heading before it. A word counts as another man's only if the row's own man is nowhere given that word by that critic, also not in his own full text.
- Narrators and scores were computed as in B21, with the stored parameters. All 14,925 hadiths concerned (18,514 for both repairs) first came out exactly as stored.
- Read by eye: 50 random entries, and 80 random verdicts in two rounds of 40. All 50 entries hold another man. In the first round one verdict was the row's own; the rule was corrected (row 3990). In the second round one word was no verdict at all («ولهم شيخ آخر», "they have another shaykh").
- Check against A23: 88 of its 91 verdicts read by hand are found.

    python tools/audits/merged_biographies.py --write

Under a minute. Each verdict, with the sentence, the man meant and his row, is in `merged_biographies_rows.jsonl`; the counts are in `merged_biographies.json`.

## What this does not say

- **It is not a new fit**, which would also change the critics' own parameters. The 91 narrators left without any verdict are given the average value here; the engine has a rule of its own for them.
- **It was not checked which man the chains mean.** Row 5809 is headed Maymūn b. ʿAbd Allāh and is used in 230 hadiths, but it holds the verdicts on Maymūn b. Mihrān. If the chains mean Ibn Mihrān, the link is wrong and the verdicts are right. The same may hold for rows 2935 and 4757. Queued as B31.
- 129 rows begin in the middle of a text and name nobody. Their verdicts are not judged here.
- 23 verdicts that also come from another book were left alone, and so were 505 words whose sentence stands under both men.
- Verdicts added in a later stage (`STAGE2`) keep no sentence. They were compared by critic and word only.
- `main` was compared, not scored. One reader (Claude).

## For Pax

1. Should `load_book_hybrid` cut at the printed headings instead of the titles? That would cure the first two causes at the source.
2. Until then: should the 2,261 verdicts be taken out of the first man's row? Where the second man has a row, 2,270 words are already there.
3. The 109 rows joined by a number printed twice need to be split. Ibn ʿUmar's is one of them.
4. B21's repair must not be used without this one: 92 of its 404 verdicts are about another man.
