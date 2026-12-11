# Part (b), b2: the rejected side, three sanitizer reasons

Status: diagnostic census; proposal tables only. This closes the death-date audit.

**Files:**
* `census_b2_rejected_classified.csv`: all 448 records, with verdict and evidence.
* `ceiling_losses.csv`: the 84 ceiling rejections, with their readings and row status (section 3).
* `census_b2_summary.json`.
* `census_b2.py`: reuses the b1 tests from census.py; output identical across hash seeds.
* `census_adjudication.json`: updated with 5 b2 rulings.

Run as: `python3 census_b2.py census_rejected.jsonl census_candidates.jsonl census_chunks.jsonl census_rows.csv conflict_classes.csv census_adjudication.json OUTDIR`

## 1. Answer: discarded candidates that were the subject's own correct date

| Reason | Records | Rows | **Correct date lost** | Competing report lost | Not lost (copy still kept) | Rightly discarded: foreign | Rightly discarded: Tahdhib-side error | Own, misparsed (no correct value lost) | Undecidable |
|---|---|---|---|---|---|---|---|---|---|
| taqrib_conflict | 272 | 164 | **144 in 79 rows** | 41 | 6 | 16 | 2 | 21 | 42 |
| superseded_by_zone | 91 | 72 | **0** | 20 | 21 | 11 | 0 | 6 | 33 |
| taqrib_unconfirmed | 85 | 57 | **1** (row 8750, via misparse) | 33 | 4 | 38 | 0 | 6 | 3 |

**Definitions:**
* **Correct date lost:** the subject's own clause, parsed right, and absent from the kept set, where either the row's surviving clean evidence agrees with it (b1 clean median) or the Taqrib value that replaced it is the parse-error side.
* **Correct date lost via misparse:** the stored value was a parse artifact, but the clause's true reading matches Taqrib or the clean median and is more than 2 years from every kept value.
* **Competing report lost:** the subject's own report, parsed right, neither confirmed nor shown wrong. Losing it narrows the uncertainty interval; whether that is acceptable is a design question.

## 2. Reason by reason

### taqrib_conflict (the override): the real loss
**79 rows lost their correct Tahdhib date to a wrong Taqrib value.** That figure inherits round 3's evidence strength, so it is split:
* 8 rows proven from raw text;
* 4 century cases;
* 67 probable (summing signature).

The full list of 79 rows is in the CSV (verdict = CORRECT_LOST). It includes Dawud al-Ta'i, 'Amr ibn Zurara, Yahya ibn Salama, Ghundar, Hafs ibn Ghiyath, al-Walid ibn Muslim, Hisham ibn 'Urwa and Thawr ibn Yazid.

**The rejected side also corrects round 3:**
* **12 round-3 "Taqrib error" rows are not supported here.** No own, correctly parsed Tahdhib date survives the b1 tests in rows 504, 534, 564, 572, 624, 944, 1057, 2901, 3987, 4082, 5323 and 9168. In most of these the row's identity is uncertain; in the others the span was foreign (3987) or itself misparsed. The override may have been harmless or helpful in those rows.
* **Row 2263 is now doubtful.** 4 of its 6 span candidates belong to the next entry, Sulayman ibn 'Abd al-Rahman al-Dimashqi (d. 233). The Taqrib value 252 for al-Talhi may be right, and my round-3 "probable Taqrib error" there rested partly on foreign values. It stays in the 79 only through its remaining 246/247.
* **16 discarded span candidates were foreign anyway.** Examples: Jubayr ibn Mut'im's 75 is Jubayr ibn Nufayr's (next entry); Sulayman al-Talhi's 232 to 235 are al-Dimashqi's; Dawud al-Ta'i's 139/140 match the next entry. The override discarded these correctly, by accident.

### superseded_by_zone ("zone is primary"): no correct date lost
* **21 of 91** are discarded *copies*: the old-set copy was rejected while the zone copy of the same value survived (Jarhad's 61, Ka'b al-Ahbar's 32/34, Ka'b ibn 'Asim's 51/52, Yazid ibn 'Abd al-Malik's 130).
* **20** are competing reports.
* **11** are foreign.
* **33** are undecidable: 30 of them sit in identity-uncertain rows.

**This revises round-2 S2's impact.** The eviction mechanism is real (reproduced in round 2), but on the canonical data it destroyed no correct date. S2's measured harm is on the kept side: wrong zone values *retained* beside correct ones (b1 ARTIFACT/FOREIGN_SHIFTS rows).

### taqrib_unconfirmed: mostly foreign or competing reports
* **38 of 85 are foreign:** neighbour-entry bleed, and named others (al-Shafi'i and Khalaf in al-Hasan ibn 'Arafa's row; al-Hajjaj in 'Amr ibn Qays's).
* **33 are competing reports;** 4 are copies still kept.
* **1 correct date was lost through a misparse:** row 8750, Zubayd ibn al-Harith. The clause "مات سنة أربع وعشرين ومئة بعد طلحة بعشر سنين" was stored as 134 (the "بعشر" was added). Its true reading, 124, matches Taqrib (122 ±2) but is 4 years from the kept 120.

## 3. The ceiling rejections: a loss outside the three reasons (severity 1)
**My draft of this section was wrong.** It said the ceiling only discarded x1000 copies whose old-set copies death_fix had repaired. I measured before sending; the opposite holds for most of them. File: `ceiling_losses.csv`.

**The 84 ceiling-rejected records sit in 62 rows:**
* origin: 53 unaligned (the older lineage), 21 zone re-harvest, 10 old-set (inputs death_fix missed);
* **30 rows have no death date at all:** no kept candidate and no Taqrib value. Their only dates were x1000 parses of teen-plus-hundred years, or other above-360 sums, and the ceiling dropped them. **25** of the 30 have a numbered entry header.
* **19 rows** keep a date that disagrees with every discarded reading (for example 1796 Abu al-'Aliya, discarded 111, kept the Taqrib 183; 3828, discarded 114 to 117, kept 136);
* **13 rows** still hold one of the readings.

**Named narrators now undated** (the clause reading is in parentheses):

| Row | Narrator | Clause reading |
|---|---|---|
| 2667 | al-Sha'bi | 103 or 104 |
| 9811 | 'Ata' ibn Abi Rabah | 114 or 115 |
| 6190 | Wahb ibn Munabbih | 114 |
| 1019 | Habib ibn Abi Thabit | 119 |
| 3961 | 'Ali ibn 'Abd Allah ibn 'Abbas | 114 / 117 |
| 2786 | 'Abd Allah ibn Burayda | 115 |
| 6335 | Yazid ibn al-Asamm | 103 / 104 |
| 6382 | Yazid ibn 'Abd Allah ibn al-Shikhkhir | 111 |
| 4732 | Muhammad ibn Ibrahim al-Taymi | 119 |
| 2970 | Ibn Abi Mulayka | 117 |

Two of the 30 are not narrator deaths: row 14 (the editor's introduction, "سنة ٧١٨") and row 1090 (a digit year, "٤٠٩").

**Mechanism.** These are round-4 D8 measured: death_fix repaired only the v33 data, so every x1000 produced later (the zone re-harvest) or carried in another lineage was dropped by the ceiling. Re-reading these clauses with a correct parser would restore 25+ dated narrators. That is a fix, so it goes to the design chair, not to me.

**Era-window rejections** (373 + 867) were not censused, as you specified.

## 4. Undecidables (78 records), listed in the CSV
| Count | Cause |
|---|---|
| 32 | taqrib_conflict rows that round 3 left undetermined or century-unclear |
| 30 | identity-uncertain rows (header is not an entry header) |
| 15 | no tabaqa window or outside it, and no corroboration |
| 1 | Taqrib side in error, but this value is outside the tabaqa window |

## 5. What I did not check
* **The raw Taqrib clauses for the 67 probable rows.** The 79-row figure stands or falls with them; 8 are proven.
* **The 556 unaligned rejections in other reasons** (the older "outside tabaqa window" lineage, 867 records), as instructed.
* **The rejected side's chunk text beyond the supplied ±300/150-character window.** The b1 lower-bound caveats apply here too: line-start headers only, and exact-match neighbour detection.

## 6. Death-date audit: closing summary for the design chair
| Population | Rows | Effect |
|---|---|---|
| Kept side: med_death from someone else's death | 106 | become undated once cleaned; lower bound |
| Kept side: med_death moved by foreign clauses | 15 | |
| Kept side: med_death moved or produced by parse artifacts | 122 | |
| Rejected side: correct date replaced by a wrong Taqrib value | 79 | 8 proven, 4 century, 67 probable |
| Rejected side: correct date evicted by the zone median | 0 | |
| Rejected side: correct date lost to a misparse | 1 | |
| Rejected side: ceiling dropped the row's only dates (x1000 parses) | 30 | undated now; 25 with a numbered header; includes al-Sha'bi, 'Ata', Wahb ibn Munabbih |
| Rejected side: ceiling dropped readings that disagree with the kept date | 19 | |
| Unverifiable from stored data | 523 | old-set-only rows |
| Identity-uncertain rows | 227 | |
