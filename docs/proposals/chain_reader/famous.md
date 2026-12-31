# B24: the famous Companions at the end of a chain

Task B24, 2026-12-30. A proposal beside the canonical files: nothing in `data/` or `engine/` changed, and the Explorer still shows the stored chains and scores. It continues B20 (`README.md`) and uses its chains.

## Read this first: `main` has repaired most of it

This branch still works with the older stack (v61, v49ks, binder e10), and so does the Explorer. Looked up on `origin/main` on 2026-12-30:

- The binder `fusion_v49e22.py` cuts the Arabic comma off (since v49e12), and it no longer counts an entry as empty when the graph knows its teachers or students.
- Ibn ʿUmar's row in `tahdhib_merged_v49kt.jsonl` has the years 73 and 74.
- In `six_books_fused_v72.json`, 2,951 of 35,993 chains end on ʿĀʾisha's own row, 2,754 on Ibn ʿUmar's and 933 on Abū Saʿīd al-Khudrī's. None ends on 9256 or 7286, the wrong rows found below.

So the causes below explain the older stack. What is new is the table. B29 has since checked the binder of `main` with it: 95% of these last men are on their own row there (section «main»).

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

## main

Task B29, 2026-12-31. The table against the stored chains of `main` (commit `3adbc44`: binder e22, table v49kt, `six_books_fused_v72.json`, `musnad_ahmad_scored_v14.json`, `item6_books_fused_v13.json`). Read with `git show` only; nothing merged, nothing changed.

**Answer: `main` puts 95% of these last men on the right row.** ʿĀʾisha, Ibn ʿUmar and Abū Saʿīd al-Khudrī, the worst cases on the older stack, reach their own rows in 6,269 of 6,271, 4,893 of 4,945 and 2,165 of 2,184 chains there. What is left are 42 names of 36 men, each with one to three wrong rows.

- **The table fits `main`.** All 122 rows (117 Companions and 5 men who only occur as «his father») have the same heading there, and none is merged into another.
- **The chains were reproduced.** `main`'s own reader and binder give exactly the stored chains for every unit of all eleven books (81,782 chains). So the written name behind each row is certain.

| Last man, by the table | Named | «his father» |
|---|---|---|
| On his own row | 51,660 of 54,062 | 1,187 of 1,701 |
| On another row | 2,367 | 178 |
| No row | 35 | 336 |

The 2,916 that are not on the row of the table stand on 2,661 hadiths, 2,086 of them scored. Judged by name, row and student (`famous_main.tsv`):

| Verdict | Chains |
|---|---|
| Wrong: another man is meant | 1,470 |
| A second row of the same Companion | 755 |
| No row, although he is meant | 357 |
| Open | 160 |
| Not read (pairs of fewer than 5 chains) | 159 |
| The row is right, the table is not | 15 |

**Split in two.** Umm Salama and Abū al-Dardāʾ never stand on their full entry.

| Companion | Full entry | Chains go to | Students in the graph of `main` |
|---|---|---|---|
| Umm Salama | 8477, none | 8511 «Umm Salama, wife of the Prophet» 527 | 51 and 40, 12 of them in both |
| Abū al-Dardāʾ | 9260, none | 6779 «Abū al-Dardāʾ al-Anṣārī» 203, 8008 16 | 10 and 80, 9 of them in both |

**Wrong, most frequent first**

| Who is meant | Goes to | Chains |
|---|---|---|
| Abū Qatāda, «his father» behind ʿAbd Allāh b. Abī Qatāda | 3673 ʿUbayd b. ʿUmayr b. Qatāda | 173 |
| Abū Mūsā al-Ashʿarī | 5168 Muḥammad b. al-Muthannā (62), 7264 Abū Mūsā al-Ḥadhdhāʾ (62), 2573 Abū Mūsā al-Hamdānī (34) | 158 |
| Abū Umāma al-Bāhilī | 6575 Abū Umāma b. Thaʿlaba, 408 Abū Umāma b. Sahl | 136 |
| Asmāʾ bt. Abī Bakr | 8319 Asmāʾ bt. ʿAbd al-Raḥmān b. Abī Bakr, her niece | 103 |
| Abū Ayyūb al-Anṣārī | 6585 Abū Ayyūb al-Marāghī | 98 |
| Abū Masʿūd al-Anṣārī | 119 Abū Masʿūd al-Rāzī (37), 7215 Abū Masʿūd al-Zuraqī (40) | 77 |
| Maymūna | 7273 Abū Maymūna | 74 |
| Ibn Abī Awfā | 9846 Awfā b. Dalham (37), 10336 Ibn Abī al-Mujālid (19) | 56 |
| ʿAwf b. Mālik al-Ashjaʿī | 4327 ʿAwf b. Mālik b. Naḍla, Abū al-Aḥwaṣ | 50 |
| al-Faḍl b. ʿAbbās | 2752 a scrap of another entry (36), 3361 ʿAbd al-Raḥmān b. ʿUbayd Allāh (12); never his own row 9288 | 48 |

ʿUthmān b. Abī al-ʿĀṣ is taken for the caliph ʿUthmān 39 times, and al-Miqdād b. al-Aswad for his daughter Ḍubāʿa all 28 times.

**No row.** «His father» fails behind sons whose father is known by a kunya or a grandfather's name: Iyās b. Salama b. al-Akwaʿ, Abū Burda b. Abī Mūsā, ʿAwn b. Abī Juḥayfa, Ṣafwān b. Yaʿlā. «Tamīm al-Dārī» never gets a row (33): the heading of his row 782 does not reach «al-Dārī».

**The table is wrong too, 15 times.** «جابر» behind Simāk is Jābir b. Samura, «أبو أمامة» behind ʿAbd Allāh b. Kaʿb is Ibn Thaʿlaba. The binder is right there.

**Rows from 9831 on do worse.** Those are entries made from other books; the binder takes 0.4 points off them at the end of a chain. Of 523 chains that mean such a Companion, 300 reach him. That may be a cause for Asmāʾ and ʿUthmān b. Abī al-ʿĀṣ; it was not tested.

**Not checked:** what the right rows would do to the scores of `main`; the 159 chains in small pairs; men before the last. The verdicts go by name, row and list of students, by one reader (Claude). 60 random links called wrong or missed were read one by one, and 60 on the row of the table: all as judged.
481 chains of Ahmad whose last row came from the section heading are left out, and so are names that several Companions share.

## For Pax

1. Ibn ʿUmar's death year and the comma: done on `main`. Nothing to decide.
2. On `main` (B29, section «main»): merge 8511 into 8477 (Umm Salama), and 6779 and 8008 into 9260 (Abū al-Dardāʾ)? And may a short table of names settle the 42 that still go wrong, 1,470 chains?
3. The 1.2 points for an empty entry are still in e22, for fewer rows. Should they stay when the entry is a known Companion's?
4. If the table is adopted, first add the 15 exceptions of «main» to it (Jābir b. Samura behind Simāk, Abū Umāma behind ʿAbd Allāh b. Kaʿb).

## Not checked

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
| `famous_main.tsv`, `famous_main.json`, `famous_main_units.jsonl` | B29: verdicts, counts, and the hadiths on `main` whose last man is off the row of the table |
| `famous_scores.jsonl` | the hadiths whose last man changes: `{"book", "pos", "score", "last": [[chain, row], ...]}`, scored with the table and the stored year 224 |

```
python tools/audits/written_names.py --work DIR --workers 12
python tools/chain_reader/famous.py --names DIR/written_names.jsonl --write --heldout
python tools/chain_reader/main_names.py --work DIR          (B29; about 20 minutes)
python tools/chain_reader/famous_main.py --work DIR --write
```

The second takes about 20 seconds and needs numpy and scipy. It first scores B20's chains as they are and stops if one score differs. Tests: `tests/test_famous.py`.
