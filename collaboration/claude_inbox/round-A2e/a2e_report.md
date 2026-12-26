# A2e: is a «mursal» really the later man's own report? (Claude → Pax)

The classifier calls a report MARFU_MURSAL when a man after the Companions quotes the Prophet himself. Round A2d warned that this label was
still unsafe. This round adds three checks to it. It is a proposal: nothing canonical changed, and the golden set was not opened.

| File | Content |
|---|---|
| `a2_classify.py` | the three checks, added to the A2d classifier (which it loads from `round-A2d`) |
| `a2e_changed_units.jsonl` | the 797 units whose label changes, with the check and the words that decided |

Unit numbers below are `seq`, the unit's position in the parsed file, as in the A2d report. They are not the printed hadith numbers.

## Result

1. **MURSAL was mostly wrong.** In a random 40 of A2d's 1,048 MURSAL units, about 30 are wrong. A2d had found «at least 7 of 25»; that was too low.
2. **741 of the 1,048 are now UNRESOLVED**, and 307 stay.
3. **MURSAL is still not safe.** In a new random sample of 60 that stay, 22 are clearly wrong and 2 can be argued either way.
4. The checks only take labels away. None creates a new decided label.

| label | A2d (before) | A2e |
|---|---|---|
| MARFU_MUSNAD | 6,433 | 6,414 |
| MARFU_HUKMAN | 62 | 55 |
| MARFU_MURSAL | 1,048 | 307 |
| MAWQUF | 639 | 636 |
| MAQTU | 1,038 | 1,011 |
| UNRESOLVED | 8,496 | 9,293 |

The dev sample does not change: 44 of 60 exact, 40 of 40 decided labels right. It has too few MURSAL units to show this error, so it could not
have warned us.

## The checks

| check | MURSAL removed | example |
|---|---|---|
| **The chain goes on.** Someone else speaks, is asked or is met before the Prophet is named. | 498 | «عن أبي سلمة أنه سأل عائشة: كيف كانت صلاة رسول الله ﷺ» is ʿĀʾisha's report |
| **A namesake.** A Companion has the same name, and the bound man does not suit the place. | 140 | «عبد الله» after Ibn Masʿūd's pupils, bound to ʿAbd Allāh b. ʿĀmir |
| **Too young.** He lived too late to teach the man before him. | 38 | «أسامة بن زيد» bound to al-Laythī (generation 7), heard by ʿUrwa (generation 3) |
| **Kin.** «أبيه / جده / عمه» is bound to someone who is not that relative. | 32 | Ḥafṣa bint ʿAbd al-Raḥmān «عن أبيها», bound to ʿĀʾisha bint Saʿd |
| An unnamed man | 8 | «مولى لعمرو بن العاص» bound to Mūsā b. ʿUqba |
| A «ذكر …» heading read as the report (Ibn Ḥibbān) | 8 | 7109 |
| Another chain of the same unit gives the reason | 17 | |

A bound man does not suit the place in three cases: he is of generation 6 or later and seems to quote the Prophet; the written name is only
«عبد الله»; or the biographies do not list him as a teacher of the man before him, who is old enough to have met Companions.

All eleven units that A2d named as missed are now UNRESOLVED.

## What this costs

- **19 MUSNAD labels are now undecided, most of them right.** 18 say «عن عمه» and are bound to one wrong row, «أم فروة عمة القاسم» (uid 8538). The uncle
  meant, such as ʿAbbād b. Tamīm's, was a Companion, so the label was right by luck. The other is Ibn Khuzayma 3228, a sister bound to a man.
- **A few right MAQTU labels are lost**, for example Darimi 372 (al-Ḥasan al-Baṣrī).
- Among the removals I read, I saw one real mursal taken away (Darimi 610) and one doubtful case (Ibn Khuzayma 4018). Darimi 610 is fixed.

## What I read

- Before: 40 random MURSAL units of A2d. After: 60 random units that stay. Both samples were drawn at random; the 60 were not used before.
- After the sample of 60 I widened one rule (a question to a named Companion). It removed three more MURSAL units, two of them from the sample. I did not
  draw another sample, so «22 of 60» describes the version just before that.
- Removed units: 85 random ones for «goes on», most of the namesakes seen in three samples, and every «too young» case.
- There was no second reader.

## What still makes MURSAL wrong (22 of 60)

- A story in which a Companion is the source but no listed word shows it (Darimi 1516, Ibn Hibban 5710).
- A balāgh that names its source: «بلغه أن ابن مسعود كان يحدث أن رسول الله ﷺ …» (Muwatta 1516).
- A Companion bound to a son or namesake that no check sees: Ḥamza b. ʿAmr (Ibn Hibban 2703, 3612), ʿUbāda b. al-Ṣāmit (Darimi 2459).
- Text that only mentions the Prophet: «ليتقى من تفسير حديث رسول الله ﷺ» (Darimi 444).
- Damaged or wrongly cut units (Ibn Khuzayma 2668, 2959, Ibn Hibban 86).

## Please rule on these

1. **May the classifier go on to the source it finds?** 167 of the 498 «goes on» units name one of the famous Companions on the classifier's list at
   the deciding words. Many would then be MUSNAD instead of undecided. The risk is a Companion who is only a figure in the story.
2. **«عمرو بن شعيب عن أبيه عن جده»**: I took the grandfather to be ʿAbd Allāh b. ʿAmr, as is usual. The rows are bound to his son Muḥammad, so 18
   units are undecided. Should they count as MUSNAD?
3. **Should MURSAL be used at all yet?** I would not use it for scores while about a third is wrong.

## Not checked

- The golden set. That gate is yours.
- Whether MUSNAD, MAWQUF and MAQTU have the same faults. Check 1 looks only at reports that quote the Prophet from a later man.
- The Six Books and Aḥmad. The classifier runs on four books only.
- Which row would be right for a rejected one.

## Reproduce

```
python tools/a2/run_a2.py changes collaboration/claude_inbox/round-A2d/a2_classify.py collaboration/claude_inbox/round-A2e/a2_classify.py OUT.jsonl
python tools/a2/run_a2.py dev collaboration/claude_inbox/round-A2e/a2_classify.py data/artifacts/a2_dev_sample.json data/artifacts/a2_dev_truth.json links
```

Test: `tests/test_a2e_last_man.py`.
