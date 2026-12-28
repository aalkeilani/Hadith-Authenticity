# B11: links that go to another man of the same name

Task B11, 2026-12-26. Report only: nothing in `data/` or `engine/` changed, and no hadith was rescored.

B10 found the links whose written name cannot be the name of the row's man. It could not see a link that goes to a *different man of the same
name*. This audit looks for those among the 260,166 links that B10 did not call wrong.

## Answer

1. **10,550 more links go to the wrong man**, on 9,157 hadiths. With B10's 65,207 that makes 75,757 of 325,394 links (23.3%, was 20.0%).
2. **65% of the scores now rest on at least one wrong link:** 39,363 of 60,842 scored hadiths (B10: 36,063).
3. **Two thirds of it is a handful of famous by-names.** «الزهري» after the first link is linked to al-Zuhrī's own row in 2 of 3,946 places. «الأوزاعي»
   (876) and «أبو قلابة» (196) never reach their man, and «الشعبي» (832) reaches him only by a second row, 119 times.
4. **The true number is still higher.** In the hand-read Bukhari chains these checks find 21 of the 71 wrong links that B10 missed.

I did not measure how much any score would change.

## The checks

| Check | Links | What it asks | Example |
|---|---|---|---|
| **By-name** | 6,886 | Does the name belong to one man in an isnad, and is the row not his? | «الأوزاعي» → Nahīk b. Yarīm al-Awzāʿī |
| **Neighbour** | 3,068 | Do the biographies not know this man beside the men before and after him, but know another of the same name there? | «علي بن يزيد» → ʿAlī b. ʿAbd al-Ḥamīd **b. Muṣʿab b. Yazīd**; meant is al-Alhānī |
| **Companion** | 1,513 | Is it a famous Companion's name on a row that is not a Companion? | «عائشة» → ʿAwf b. al-Ḥārith, her foster-brother |
| **Too young** | 988 | Did he live two generations or more after the man who heard him? | «أبي صالح», heard by al-Aʿmash → the scribe of al-Layth, died 222 |

A link can fail several checks, so the rows add up to more than 10,550. The by-names are a list of ten that I wrote by hand (`OWNER` in the script).

**D5's own two checks could not be used as they were.** They flag 6,346 and 5,206 links. I read 25 of each: about 8 and 11 were not wrong. D5 only
withholds a label, so a false alarm costs little there. The causes, now guarded against: the *student* was the wrong man; a second isnad starts in
the middle of a chain; the row was a second row of the right man; the lists of teachers have gaps.

## By book

| Book | Wrong links, B10 | New | Wrong links now | Scored hadiths with a wrong link |
|---|---|---|---|---|
| Bukhari | 22.3% | 1,078 | 26.0% | 4,017 of 5,834 (69%) |
| Muslim | 24.5% | 436 | 27.5% | 2,168 of 3,649 (59%) |
| Abū Dāwūd | 18.3% | 567 | 20.9% | 2,444 of 4,045 (60%) |
| Tirmidhī | 13.9% | 591 | 16.8% | 1,930 of 3,603 (54%) |
| Nasāʾī | 19.4% | 985 | 22.8% | 3,170 of 4,588 (69%) |
| Ibn Mājah | 11.6% | 534 | 14.3% | 1,802 of 3,758 (48%) |
| Muwaṭṭaʾ | 44.7% | 97 | 46.5% | 1,398 of 1,403 (99.6%) |
| Dārimī | 15.0% | 919 | 20.5% | 2,029 of 3,196 (63%) |
| Ibn Khuzayma | 14.0% | 933 | 18.0% | 1,619 of 2,455 (66%) |
| Ibn Ḥibbān | 24.8% | 1,733 | 28.5% | 5,709 of 6,312 (90%) |
| Aḥmad | 20.9% | 2,677 | 23.6% | 13,082 of 21,999 (59%) |

## The rows that take the most

| Row | Man | Links | Written | Meant |
|---|---|---|---|---|
| 6869 | Abū Salama b. ʿAbd al-Raḥmān al-Zuhrī | 3,106 | الزهري | Ibn Shihāb, 9437 |
| 5931 | Nahīk b. Yarīm al-Awzāʿī | 863 | الأوزاعي | ʿAbd al-Raḥmān b. ʿAmr, 9760 |
| 5563 | Muʿāwiya b. Ḥafṣ al-Shaʿbī | 652 | الشعبي | ʿĀmir b. Sharāḥīl, 2667 |
| 10973 | Yazīd b. ʿAṭāʾ, patron of Abū ʿAwāna | 634 | أبو عوانة | al-Waḍḍāḥ, 9608 |
| 10503 | ʿUbayd Allāh b. Muḥammad, «Ibn ʿĀʾisha» | 622 | عائشة | ʿĀʾisha |
| 6463 | Yaʿqūb b. Muḥammad al-Zuhrī | 610 | الزهري | Ibn Shihāb, 9437 |
| 9256 | ʿAwf b. al-Ḥārith | 590 | عائشة | ʿĀʾisha |
| 3605 | ʿUbayd Allāh b. Saʿīd, guide of al-Aʿmash | 401 | الأعمش | Sulaymān b. Mihrān, 2282 |

A likely row is given for 7,726 links: the owner of the by-name, or the one man who fits and whose entry opens with the name.

## How sure is this

| Hand-read Bukhari chains (Claude's drafts) | Wrong links, flagged | Right links, flagged |
|---|---|---|
| Development half (used to build the checks) | 13 of 36 | 0 of 133 |
| Held-out half (run once, at the end) | 8 of 35 | 0 of 133 |

Links to a second row of the right man (13 and 12) are not counted as wrong; none is flagged. The proposed row was right in all 20 cases with one.
Eighteen of the 21 hits are by-names, so this test says little about the other checks. For those I read links myself, after the last change to a rule:

| Check | Read | Not wrong after all |
|---|---|---|
| By-name | 30 (not al-Zuhrī or al-Awzāʿī) | 0 |
| Companion | 19 (not ʿĀʾisha) | 0 |
| Neighbour, no other check | 34 | 2, and 1 unclear |
| Too young, no other check, not Abū Ṣāliḥ | 29 | 1 |

So about one in fifteen «neighbour» links may be a false alarm. There was no second reader.

## Found on the way

- **The table gives some men another man's dates.** Ibn ʿUmar (row 3482) has generation 9 and death year 224, from the entry of ʿAbd Allāh b. ʿUmar
  al-Numayrī. 25 rows judged Companions have a late generation or death year. Of 7,318 rows with a Taqrib generation, 468 do not fit it: the books
  named in the two entries differ widely, or the death year does. I did not use those generations. This also weakens D5's check `too_late`.
- «ابن شهاب» is linked rightly in 2,445 of 2,480 places. The same man written «الزهري» is not. So al-Zuhrī's transmissions are split over several rows.

## For Pax

1. **Should the binder get a list of by-names?** Ten names repair 6,886 links, and it is the safest of the four checks.
2. **Rows 3482 and the like:** relink their Taqrib entries before the next fit?

## Not checked

- How much the scores would change. That needs new chains and a rescore.
- What is still missed: 50 of the 71 wrong links in the hand-read chains, such as «سفيان» (al-Thawrī or Ibn ʿUyayna), «أبو اليمان» and «أبو الوليد».
- A wrong man as the collector's own teacher: only the neighbour check looks at the first link (241 found).
- Whether the 468 rows with doubtful dates each hold another man's entry. I looked at about 30.
- The likely rows outside Bukhari.

## Files

| File | Content |
|---|---|
| `namesake_bindings.tsv` | 653 pairs of written name and wrong row, with counts per book, the checks and the likely row |
| `namesake_bindings_units.jsonl` | the links of each of the 9,157 hadiths: chain, place, written name, likely row, checks. No link is also in B10's file |
| `namesake_bindings.json` | all counts |

## Reproduce

```
python tools/audits/written_names.py --work DIR --workers 12
python tools/audits/namesake_bindings.py DIR/written_names.jsonl --write --gold dev dev2 --d5 --sample 70 --seed 99
```

The first step needs numpy and scipy and takes about 4 minutes; the second takes about 30 seconds. Test: `tests/test_namesake_bindings.py`.
