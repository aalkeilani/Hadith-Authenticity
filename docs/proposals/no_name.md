# B13: links behind words that name nobody

**Corrected 2026-12-27 (B15):** three links are no longer marked, because their row is the biographical work's own entry for that unnamed man («ʿAṭāʾ b. Yasār, from a man of Egypt»; Tirmidhī
@3298, Aḥmad @26939, Dārimī @1669). The numbers below are the corrected ones. The phrases that hold a name are now in `phrase_links.md`.

Task B13, 2026-12-27. Report only: nothing in `data/` or `engine/` changed, and no hadith was rescored.

Where a text says «a man told me», the chain has a gap that nobody can fill from the words alone. The engine fills it anyway: it looks «رجل» up like a
name and takes a row whose heading happens to hold the word.

## Answer

1. **744 more links go to the wrong row**, on 706 hadiths. The Explorer now marks them.
2. **578 stored scores use one.** Counting B10, B11 and B12 as well, 39,719 of 60,842 scored hadiths (65%) rest on at least one marked link, 228 more than
   before.
3. **530 of the 744 stand for a real person the text does not name** («رجل», «شيخ من أهل المدينة»). The other 214 are no person at all: the chain reader took
   part of the sentence for a name («هذا من» in «سمعت هذا من …», «بشيء», «ذلك»).
4. A bound «رجل» hides a gap. The score then treats an unnamed man as a known narrator, sometimes a famous one.

I did not measure how much any score would change.

## Where they go

| Row | Whose entry | Links | Why the row holds the word |
|---|---|---|---|
| 8211 | ʿAbd Allāh b. Shaqīq | 168 | the entry begins «عن: رجل من الصحابة» |
| 11018 | ʿAṭāʾ b. Yasār | 68 | «عن بعض الصحابة … وعن رجل من أهل مصر» |
| 11011 | Ḥumayd b. ʿAbd al-Raḥmān | 52 | «عن رجل صحب النبي»; takes «رجل من الأنصار» |
| 5187 | Muḥammad b. Muzāḥim | 44 | «وهو أقدم من هذا»; takes «هذا من» |
| 3607 | ʿUbayd Allāh b. Salmān | 16 | «عن: رجل من أصحاب النبي» |
| 5276 | Muḥammad b. Yazīd al-Adamī | 12 | «وليس بشيء» ("he is worth nothing"); takes «بشيء» |
| 9580 | **Abū Ḥanīfa** | 4 | «إمام أصحاب الرأي»; takes «رجل من أصحاب» |
| 0 | no narrator: the preface of the biographical work | 7 | «ووجدت بدمشق من أهل العلم»; takes «أهل العلم» |

In Musnad Aḥmad position 1860 (`ahmad/@1859`) Ibn ʿAbbās says «men of the Anṣār, of the Companions, told me». The stored chain has Abū Ḥanīfa there, who was
born after Ibn ʿAbbās died.

## By book

| Book | Links | Hadiths | Of these scored with such a link |
|---|---|---|---|
| Bukhari | 37 | 37 | 31 |
| Muslim | 36 | 33 | 27 |
| Abū Dāwūd | 81 | 76 | 60 |
| Tirmidhī | 39 | 37 | 30 |
| Nasāʾī | 45 | 43 | 30 |
| Ibn Mājah | 14 | 14 | 13 |
| Muwaṭṭaʾ | 42 | 40 | 37 |
| Dārimī | 44 | 42 | 39 |
| Ibn Khuzayma | 26 | 18 | 16 |
| Ibn Ḥibbān | 40 | 32 | 29 |
| Aḥmad | 340 | 334 | 266 |

## How it was done, and how sure it is

- The word lists in `tools/audits/no_name.py` are closed. A phrase counts only if every word in it is listed: «a man», «a shaykh», «some», and after them only
  tribes, towns and words such as «of his people». I went through all pairs of phrase and row, and read the chains
  for about 45 phrases where the row could belong to the group.
- In a random sample of 45 links of each group I found none that was right.
- **Five links are left out**, because the row belongs to the group the text names and the man could be meant: ʿIkrima for «a man» or «a shaykh of Medina» (2),
  Abū Juḥayfa for «a man of Banū Suwāʾa» (2), ʿAmr b. ʿUbayd for «a shaykh of Banū Tamīm» (1).
- Some words look like this but are real names and are not marked: «حكم» (al-Ḥakam), «سواء», «عسل», «مسكين».
- 33 more links were marked by B10, B11 or B12 already.
- There was no second reader.

## For Pax

**Should the binder leave these words unbound?** `fusion_v49e11.py` already has a rule for this (`ANON_TERMINAL`), but only at the end of a chain and for a few
words. It would stop 188 of the first 747 links. The word lists here cover all of them, in every place. An unbound link in the middle also changes which part of
the chain is scored, so this needs a rescore.

## Not checked

- How much the scores would change.
- **287 links behind phrases that do hold a name** («رجل يقال له ديسم», «من سمع أبا هريرة يقول»). Such a link can be right. Read in B15 (`phrase_links.md`).
- Longer pieces of sentences («لبس الحرير والديباج»). Read in B15 as far as their first word is no name.
- Who the unnamed men were. The biographical works name some of them.

## Files

| File | Content |
|---|---|
| `no_name.json` | all counts, the rows, and every phrase with its rows |
| `no_name_units.jsonl` | the links of each of the 706 hadiths: chain, place, written words |

## Reproduce

```
python tools/audits/written_names.py --work DIR --workers 12
python tools/audits/no_name.py DIR/written_names.jsonl --write --sample 45 --seed 13
```

The first step needs numpy and scipy and takes about 5 minutes; the second takes a few seconds. Tests: `tests/test_no_name.py`, `tests/test_wrong_panel.py`.
