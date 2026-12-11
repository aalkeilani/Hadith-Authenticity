# Part (a), round 3: the 164 overrides, 432 Taqrib-only rows, big movers, entry 623

Status: diagnostic report; proposals only. Severity scale as agreed. This updates the round-2 report; where the two conflict, this one stands.
Companion files: `conflict_classes.csv` (all 164 conflicts with class and evidence) and `gains_review.csv` (Taqrib-only rows that fail a screen).

## 0. Correction to round 2: the "third parser" framing

**I accept your per-phrase test:** extract7 to extract13 return 1004/1009, and stage-1 v13 stores 1004/1009 for entries 7150, 7151 and 7219. My round-2 statement that "a parser that is neither extract9 nor extract13 produced 115" is withdrawn as a claim; it stands as an open question.

**Your min/max explanation doesn't match the table you sent me:**
1. **The table stores per-candidate values with their own snippets.** Row 6508 holds (113, "مات سنة ثلاث عشرة ومئة") and (104, "مات سنة أربع وعشرة ومئة"). Row 6592 holds (117, "...سبع عشرة ومئة") and (109, "...تسع  عشرة ومئة"). 104 isn't the minimum of {113, 1004}, and 109 isn't the minimum of {117, 1009}.
2. **The table's med_death is computed with them.** Row 6508 has 108.5 = median(113, 104); row 6592 has 113 = median(117, 109).
3. **The sibling values still need a producer.** 113 and 117 are correct teen readings that, by your own test, extract7 to extract13 cannot produce. And the 360 ceiling (death_sanitize.py 128) rejects old candidates too, so a 1004 in v49e4 cannot reach v49e4s's kept candidates.

The same applies to 11 more teen-plus-hundred candidates holding correct values: rows 2283 (115, 119), 2398, 3934, 5347, 5577, 9312, 9380, 9413, 9564 (116, 117).

**Request:** for rows 2283, 6508 and 6592, print `death_candidates`, `death_rejected` and `med_death` directly from tahdhib_merged_v49e4s.jsonl, and from v49e4_clean before sanitizing. Also send the code that produced claude_dates_table.jsonl. Either the canonical file holds 104/109/113/117 (a producer exists that I haven't seen) or the export changed values (an export defect). Both are worth knowing; I can't tell which from here.

## 1. The 164 Taqrib conflict overrides (S1, severity 1)

### Classification
Method: arithmetic signatures of the round-1 defects, tabaqa windows, and the 8 cases already proven from raw text. The "probable" classes are inferences, not proofs. Every row's evidence is in the CSV.

| Count | Class | Who carries the error |
|---|---|---|
| 8 | TAQRIB_ERROR (raw text) | Taqrib, proven in round 1 |
| 40 | TAQRIB_ERROR (probable: unit-alternative sum) | Taqrib, F2: "U1 أو U2 وT" read as U1+U2+T |
| 38 | TAQRIB_ERROR (probable: year-alternative sum) | Taqrib, F2: "Y1 وقيل Y2" summed |
| 5 | TAQRIB_ERROR (century) | Taqrib value outside its tabaqa window, span inside |
| 3 | SPAN_ERROR (century) | Tahdhib side (here the override helped) |
| 4 | CENTURY_CONFLICT (side unclear) | exactly 100 apart; needs raw text |
| 2 | SPAN_INCOHERENT | Tahdhib candidates 40+ years apart |
| 38 | REPORT_DISAGREEMENT | no parse signature, gap ≤12; possibly a genuine difference of reports |
| 26 | UNDETERMINED | needs raw text |

### Independent check: direction of the gap
Summing can only push a Taqrib value **up**, while honest disagreement between reports should fall on both sides. Measured on all 164, against the nearest Tahdhib candidate:
* **Gap of 3 to 12 years:** Taqrib is higher in **82** conflicts and lower in **19**.
* **Gap above 12:** Taqrib is higher in **42** and lower in **21**.

The excess on the high side is about 60 to 85 conflicts. That agrees with the 86 found by signature (40 + 38 + 8), from a method that doesn't depend on the signature tests.

### Examples you can check by eye
| Row | Narrator | Taqrib (now canonical) | Tahdhib (rejected) | Reading |
|---|---|---|---|---|
| 1312 | Hafs ibn Ghiyath | 199 | 194, 196 | "أربع أو خمس وتسعين" = 4+5+90 |
| 6161 | al-Walid ibn Muslim | 199 | 194 to 196 | same pattern |
| 9596 | Hisham ibn 'Urwa | 151 | 145 to 147 | "خمس أو ست وأربعين" |
| 304 | al-Ahnaf ibn Qays | 139 | 67 | 67 + 72 summed |
| 1796 | Abu al-'Aliya | 183 | 93 | 90 + 93 summed |
| 6533 | Yunus ibn Yazid | 119 | 152, 159, 160 | 59 + 60 summed (no century added because the sum passed 100) |
| 9758 | 'Abd al-Rahman ibn 'Abd Allah ibn 'Utba | 125 | 160 | 60 + 65 (the Dawud al-Ta'i pattern) |
| 829 | Thawr ibn Yazid | 108 | 150 to 155 | multi-alternative sum |
| 8601 | Ibrahim al-Nakha'i | 196 | 96 | century: F6 |
| 284 | Ibrahim al-Taymi | 192 | 92, 96 | century: F6 |

**Net effect:** about 91 rows now carry a Taqrib parse error as their canonical death date, and their correct Tahdhib candidates sit in `death_rejected` with reason `taqrib_conflict`.

## 2. The 432 Taqrib-only rows ("taqrib gains")
With nothing to compare against, only plausibility screens are possible:
* **37 rows** break Ibn Hajar's stated century bands. Several are probably legitimate explicit exceptions (for example 'Asim ibn Damra, 74, which the edition marks [دون المائة]). This is a review list in `gains_review.csv` (with the 4 no-tabaqa rows and the proven case), not 37 errors.
* **3 rows** fall outside WINDOWS ±20.
* **1 row is a proven error:** 6246, Yahya ibn Sulayman al-Ju'fi, 245, where Taqrib gives 237 or 238 (round-1 sample, F2).
* **Projection, not measurement:** 17 of 111 non-null Taqrib deaths in the 40-page sample were wrong, which would put roughly 60 to 70 of the 432 gains in error.

## 3. New severity-1 findings from the big movers and the snippets

### S7. Other people's deaths are harvested as the subject's
* **File/line:** extract13.py 645 (DEATH_RE allows any 0 to 3 words between the verb and سنة); death_sanitize.py 114.
* **Mechanism:** "مات X سنة ..." with X a different named person passes as the subject's death. The kinship filter (F11) only knows kin words.
* **Measured:** 64 candidates in 56 rows name a person or place absent from the row header. By hand, about 22 rows carry another person's date. The clear ones:

| Row | Subject | Harvested death | med_death |
|---|---|---|---|
| 875 | Jarhad (a Companion) | Jarir, 170 | 115.5 (true 61) |
| 5895 | al-Nu'man ibn Bashir | Yazid, 64 | 108.5 |
| 4231 | 'Amr ibn Quhayd | al-Hajjaj 95, 'Amr ibn Qays 140, al-Walid 26 | 110 |
| 4154 | 'Amr ibn Aws | Sa'id ibn Jubayr, 95 | |
| 4400 | 'Isa ibn 'Ali | Shu'ba, 164 | |
| 5538 | Mu'adh ibn Anas | Mu'adh ibn Jabal, 17 | 24 |
| 3390, 9762 | 'Abd al-Rahman ibn Farrukh, 'Abd al-Rahman ibn al-Qasim | Marwan ibn Muhammad, 131 (plus 5 from F2) | |
| 3735 | 'Uthman ibn al-Aswad | Ibn Jurayj, 150 | |
| 3510 | 'Abd al-Ghaffar ibn al-Hakam | Abu Salih, 224 | |
| 3547 | 'Abd al-Malik ibn Qudama | al-Asma'i, 233 (F2) | |
| 9075 | 'Abbad ibn 'Abbad | Hammad, 179 | |

  Others where the value lands near the true year by coincidence: 2635, 4727, 5189.
* Five of the 64 flagged candidates have a row header that is not an entry header at all (rows 127, 1013, 1097, 1045, 2100). That is a slicing question for part (b).

### S8. Text crossing between entries
* **Mechanism unproven:** the intra-page slicer, member_rows, or both. It needs the chunk texts.

| Row | Entry | What it holds | med_death | True |
|---|---|---|---|---|
| 3482 | 'Abd Allah ibn 'Umar | 224 (Abu Ma'mar's death year); old 74 superseded; Taqrib link gives tabaqa 9 | 224 | 73 or 74 |
| 3006 | Abu Ma'mar 'Abd Allah ibn 'Amr ibn Abi al-Hajjaj | 65 and 68 ('Abd Allah ibn 'Amr ibn al-'As) | 67.5 | 224 |
| 3019 | 'Abd Allah ibn 'Anama (entry 3468) | entry 3469's text, Ibn 'Awn's list of deaths | 101 | |
| 9719 | Ibn 'Awn (entry 3469) | parsed elliptical and F2 values of that same list | 61 | 151 |
| 3936 | 'Ali ibn Ziyad al-Yamami (entry 4069) | entry 4070's dates ('Ali ibn Zayd ibn Jud'an, Thabit) | | |

The 3468/3469 and 4069/4070 pairs look like the next entry's text spilling into the previous one.

### S2 footprint (was "not measurable"; now partly measured)
Among the 45 "span_only" big movers, the new median is pulled by a defective zone candidate sitting beside a correct one:

| Row | Narrator | med_death | Expected | Cause |
|---|---|---|---|---|
| 1592 | Khalaf ibn Khalid | 226 | 181 | 271 from an age added |
| 6390 | | 166 | 130 | 202 from an age added |
| 894 | Ja'far ibn Burd | 177.5 | about 150 to 154 | 201 from an alternative summed |
| 2022, 8826 | Sa'd ibn Malik (Abu Sa'id al-Khudri) | 106 | 64 or 74 | age added |
| 2387 | | 230 | | 254 from an alternative summed |
| 1105 | Hariz ibn 'Uthman | 115.5 | 163 | 68, another person's death |

The merge rule keeps both; the median then lands between a right and a wrong value.

## 4. Taqrib 623
**Conclusion: a numbering error in the corpus text; no entry is missing.**
* Your corrected stream (620, 621, 622, 622, 624) shows the second "622" (Ayyub ibn Abi Miskin) occupying 623's slot.
* Tahdhib al-Kamal confirms it from the other side. Its Ayyub sequence runs al-Salihi (row 630) → Ibn Abi Miskin (631) → Ibn Mansur (632), with nothing in between that Taqrib could have lost. So the key space is complete, with 623 printed as 622.
* **Not verified against a printed edition.** Two web searches found no edition citing a Taqrib number for either man. The duplicate may come from the digital source rather than the print.
* **Recommendation:** key Ibn Abi Miskin as 623, with a provenance note. That is your call.
* **Side finding for part (b):** Ayyub ibn Muhammad ibn Ziyad al-Wazzan (d. 249, narrator in Abu Dawud, al-Nasa'i and Ibn Majah) has no Tahdhib row of his own among the 9,831. He appears only in the nisba-index stubs (rows 7778, 7779). Either his chunk was merged into another row (row 630, al-Salihi, is the other "Ayyub ibn Muhammad") or it was lost. Worth checking member_rows of row 630.

## What I did not check
* **The raw text behind the 164 overrides.** The "probable" classes are signatures. Pulling each conflict's Taqrib death clause and its rejected Tahdhib snippets would let the round-1 reference reader settle all of them deterministically.
* **The 26 undetermined and 4 century-unclear conflicts:** same need.
* **The 432 gains beyond plausibility screens.**
* **The S7 and S8 mechanisms:** I need chunk texts and member_rows for rows 3006, 3019, 3482, 3936, 9719 and 630.
* **The provenance of 113/115/117/119 and 104/109** (section 0).
