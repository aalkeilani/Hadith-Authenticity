# B24: the famous Companions at the end of a chain

Task B24, 2026-12-30. A proposal beside the canonical files: nothing in `data/` or `engine/` changed, and the Explorer still shows the stored chains and scores. It continues B20 (`README.md`) and uses its chains.

## Read this first: `main` has repaired most of it

This branch still works with the older stack (v61, v49ks, binder e10), and so does the Explorer. Looked up on `origin/main` on 2026-12-30:

- The binder `fusion_v49e22.py` cuts the Arabic comma off (since v49e12), and it no longer counts an entry as empty when the graph knows its teachers or students.
- Ibn ʿUmar's row in `tahdhib_merged_v49kt.jsonl` has the years 73 and 74.
- In `six_books_fused_v72.json`, 2,951 of 35,993 chains end on ʿĀʾisha's own row, 2,754 on Ibn ʿUmar's and 933 on Abū Saʿīd al-Khudrī's. None ends on 9256 or 7286, the wrong rows found below.

So the causes below explain the older stack. What is new is the table: it can serve to check the binder on `main`. That was not done here.

## Answer

1. **A table of 117 Companions repairs the last man.** In B20's trial, 46,768 chains end with one of them, and the binder gives him his own row in 28,110 (60%). With the table the last man agrees with the hand-read Bukhari chains
   in 49 of 58 held-out hadiths, before in 30.
2. **Do not use the table without correcting Ibn ʿUmar's death year.** His row (3482) says 224, another man's year; he died in 73 or 74. With the table alone, the hadiths that end with him fall from a median of 0.269 to 0.007.
   With his own year they stand at 0.259.
3. **The binder has a small fault with a wide reach.** It does not cut the Arabic comma «،» off the words of a heading (line 136 of `engine/fusion_v49e10.py`). «الخدري،» is then another word than «الخدري», and Abū Saʿīd al-Khudrī's row cannot be found by his name. 7,722 of
   11,047 rows have such a word.

## Why the binder misses them

18,658 chains end with a man of the table on a wrong row or on none («his father» not counted). `bind_chain` in `engine/fusion_v49e10.py`, by cause:

| Cause | Chains | Example |
|---|---|---|
| His row is among the best four, but another row fits the man before better | 7,590 | «ابن عمر»: the word «ابن» is dropped, so only «عمر» is looked up. His father ʿUmar and he get the same 1.83 |
| His row counts as an empty entry and loses 1.2 points | 7,131 | ʿĀʾisha (8417): 0.59 points, place 38 |
| His row is not among the best four, and only those are kept | 1,976 | «أبو موسى»: the row is headed ʿAbd Allāh b. Qays, place 20 |
| The name does not lead to his row at all | 1,961 | «أبو سعيد الخدري»: the comma |

- **Empty entries are mostly women.** A row without teachers, students and verdicts is «empty». In the women's part of the table (rows 8310 to 8559) 249 of 250 rows have no teacher or student, because the extraction found none, and 218
  count as empty. So ʿĀʾisha, Umm Salama, Ḥafṣa and Umm ʿAṭiyya can hardly be bound.
- **30 of the 117 never get their own row**, among them ʿĀʾisha (5,700 chains), Abū Saʿīd al-Khudrī (1,807) and Umm Salama (491). B20 looked at six Companions only and did not see the last two.
- **Cutting the comma off is not enough.** Then 112 of the table's 150 names have the right row among the best four, now 107; and 6 names lead nowhere, now 14.

## The table

`famous_companions.tsv`: 117 men and women, 150 ways to write them, and 17 lines for «his father» behind a known son («سالم عن أبيه»). It holds the names that stand last 20 times or more.

- Each row was chosen by its heading, and the tool checks at every run that the heading holds the words written beside it.
- **Left out**, because several Companions fit: «عبد الله» (1,454 chains; Ibn Masʿūd, but Ibn ʿUmar behind Nāfiʿ), «سعد», «أسماء», «أبو رافع», «أبو بكر», «سهل», «عبد الله بن زيد», «سعد بن مالك». Jundub b. ʿAbd Allāh has no row of his own.
- It is used only for the last man of a chain of three names or more. It is not used behind men who met no Companion, such as Shuʿba or Wakīʿ: «شعبة عن جابر» is al-Juʿfī.
- «حفصة» behind Ayyūb or Hishām is Ḥafṣa bt. Sīrīn, and «أبو أمامة» behind al-Zuhrī is Ibn Sahl. The table has a column for that.

## Scores

Everything else is as in B20: same names, same other rows, same scoring.

| Median of the hadiths scored in B20 | Hadiths | B20 | With the table | With the table and Ibn ʿUmar's own year |
|---|---|---|---|---|
| All seven books | 50,774 | 0.224 | 0.217 | 0.230 |
| Those that end with Ibn ʿUmar | 3,330 | 0.269 | 0.007 | 0.259 |

- The last man changes in 16,803 hadiths. 3,413 scores rise and 4,752 fall by more than 0.01. 2,352 of the falls end with Ibn ʿUmar.
- **So B20's result stands:** the scores fall because the whole isnad is read, not because the last man was wrong.
- 751 hadiths gain a score, because «his father» gets a row; none loses one. Of the 2,626 hadiths that lost their stored score in B20, 627 have one again.
- Behind Sālim, «his father» stays open for the same reason: the binder wants a father who died 15 to 60 years before his son, and 224 does not fit.

| Hand-read Bukhari chains | B20 | With the table |
|---|---|---|
| Last man on the right row, dev and dev2 | 36 of 60 | 52 of 60 |
| Last man on the right row, held out (looked at once, at the end) | 30 of 58 | 49 of 58 |
| Whole chain on the right rows, held out | 5 of 60 | 9 of 60 |

The rest of the chain is still mostly bound wrongly somewhere. The table does not touch that.

## The stored chains

The stored chains seldom reach the Companion. 9,215 end with a man of the table.

| | Chains |
|---|---|
| On his own row | 5,357 |
| On a wrong row, already marked by B10 to B23 | 1,370 |
| **On a wrong row, not marked** | **1,849** |
| No row | 86 |
| Left out: the text goes on after him, so he may be a namesake | 553 |

The 1,849 stand on 1,714 hadith pages, 1,597 of them scored. Mostly it is Ibn ʿUmar, taken for his father (895), for ʿAbd Allāh al-ʿUmarī (203) or for ʿUbayd Allāh b. ʿUmar (189); then Abū Saʿīd al-Khudrī (151). They are queued as B28.

**Correction (B28, 2026-12-30).** The counts of this section are too low. The tool did not see names written with «ة» or «أ» («أبو هريرة»), as Dārimī, the Muwaṭṭaʾ, Ibn Khuzayma and Ibn Ḥibbān have them. With every
spelling 2,633 last links are off the row of the table without a mark, not 1,849; the other rows of the table above were not counted again. The trial of the seven books is not affected. See `../namesake_bindings.md`, «B28».

## For Pax

1. Ibn ʿUmar's death year and the comma: done on `main`. Nothing to decide.
2. Use the table to test the binder on `main`: which of its last men still go to another row (queued as B29)?
3. The 1.2 points for an empty entry are still in e22, for fewer rows. Should they stay when the entry is a known Companion's?
4. If the check finds many: adopt the table for the last man?

## Not checked

- How the table does on the chains of `main`. Only the four points at the top were looked up there.
- 70 random changed links were read, all right. The other names were judged by the men before them, not link by link. One reader (Claude) did this.
- The rows were chosen from their headings. Whether their other data are right was not checked, except for Ibn ʿUmar's year. Some chosen rows are nearly empty (ʿĀʾisha, Rāfiʿ b. Khadīj), so the engine treats a link to them as unknown.
- The table comes after the binder. The rows of the men before the last were not chosen again with it, and neither were they with Ibn ʿUmar's new year.
- Names that stand last fewer than 20 times are not in the table.
- The causes are counted for each name alone; a chain can have more than one.

## Files and reproduction

| File | Content |
|---|---|
| `famous_companions.tsv` | the table |
| `famous.json` | all counts, per book and per man |
| `famous_scores.jsonl` | the hadiths whose last man changes: `{"book", "pos", "score", "last": [[chain, row], ...]}`, scored with the table and the stored year 224 |

```
python tools/audits/written_names.py --work DIR --workers 12
python tools/chain_reader/famous.py --names DIR/written_names.jsonl --write --heldout
```

The second takes about 20 seconds and needs numpy and scipy. It first scores B20's chains as they are and stops if one score differs. Tests: `tests/test_famous.py`.
