# Part (b), first half: death-date contamination census over the v49e4s kept sets

**Revision 2 (after Pax's verification):**
* **Row 3019:** wording amended as requested.
* **Row 875 (Jarhad): resolved as slicer bleed.** Pax re-measured in the chunk text, withdrew the correction and reported it to the design chair as resolved. The evidence table stays in section 3.
* **Consequence added to section 1:** about 106 rows become undated.

Status: diagnostic census; proposal tables only. Patch sketches in section 6 are sketches, not designs.

**Files:**
* `census_rows.csv`: all 2,489 rows with a med_death; status, mechanism, med_death, med without foreign clauses, med without foreign clauses or artifacts, and the snippet evidence.
* `census_candidates_classified.csv`: all 3,387 kept candidates with class, mechanism, artifact flag and evidence.
* `census_adjudication.json`: every manual ruling, listed so each can be audited or reversed.
* `census.py`: the tool. Run as `python3 census.py census_candidates.jsonl census_chunks.jsonl OUTDIR census_adjudication.json`. Output is identical across hash seeds (checked with 3).
* `census_summary.json`.

## 1. Headline

| Population | Rows |
|---|---|
| Rows with a med_death | 2,489 |
| Rows whose kept set holds at least one foreign clause | **143** |
| ...of which med_death comes **entirely** from foreign clauses | **106** (91 with a reliable row identity) |
| ...of which foreign clauses move med_death by more than 2 years | 15 (11 by >10 years, 5 by >25) |
| ...of which foreign clauses are present but don't move the median | 22 |
| Rows whose med_death is shifted (37) or wholly produced (85) by parse artifacts | 122 |
| Rows that can't be verified (old-set candidates only, no context, no Taqrib) | 523 |
| Rows with uncertain identity (header is not an entry header) | 227, counted separately below |
| Clean | 1,621 |

**Dataset consequence:** in the 106 FOREIGN_ONLY rows, every kept candidate belongs to someone else. Once foreign clauses are removed, these rows have **no death date from Tahdhib at all**; they become UNDATED unless Taqrib supplies one (none does at present, or the override would already have replaced the foreign value). This is a change to the dataset's coverage, not a correction of a date: these narrators never had a dated death in the extracted text. 91 of the 106 have a reliable row identity.

**Mechanism counts** (rows with foreign clauses; a row can have more than one):

| Mechanism | Rows | Share of the 143 |
|---|---|---|
| **Slicer bleed** (the next entry's text inside this row's chunk) | **122** | 85% |
| Comparison passage (other men's deaths listed in the entry) | 17 | 12% |
| Event about another person (قتل X) | 2 | |
| Duplicate harvest (same clause, same source, same position, kept twice) | 3 | |
| Kin notice (the father's death) | 1 | |
| Teacher-student notice | **0 detected** | |

**This revises your round-4 conclusion.** The closing-zone harvest does take every death clause in the zone, as you said. But measured, most foreign clauses are in the zone because the chunk itself runs into the next one to three entries, not because the entry discusses other men. Comparison passages are real (17 rows) but secondary.

## 2. How each class was decided

**Bleed, zone candidates (140):** the nearest numbered header before the clause in the member chunk belongs to another entry (number and name both checked).
* That foreign header is the next entry in 88 cases, two entries on in 12, three on in 4.
* A hand sample of 25 was 25/25 correct.
* Only 1 of the 140 lies within ±2 of the row's own Taqrib death.

**Bleed, old set (50):** these have no offsets. A candidate counts as bleed when its exact clause and value appear in the kept set of entry +1, +2 or +3, unless the value is within ±2 of the row's own Taqrib death (5 such coincidences were kept as own).

**Named other (25) and kin (1):** the clause names a person other than the subject between the verb and the year.
* All 43 first-pass hits were adjudicated by hand.
* 14 turned out to be the subject's own: places (بسر من رأى), the subject's own nisba or kunya, events he died in (قتل مع ابن الزبير), a demonstrative (مات هذا), and one regex straddle (Qutayba, 240).
* These rulings are in the adjudication file.

**Duplicate:** same normalized clause, same source and same chunk offset, kept twice. Independent reports that happen to share wording are **not** duplicates; they corroborate each other.

**Artifacts** (orthogonal to the foreign classes): the stored value differs from a reference reading of the clause's first year phrase.

| Artifact | Count | Meaning |
|---|---|---|
| ALT_SUM | 121 | alternatives added together |
| WORDFORM | 47 | a missing word form (ثنتين, اثنتي...) |
| AGE_SUM | 28 | an age added to the year |
| CALIPH_MAP | 23 | F9: reign mapped by dictionary order |
| ELLIPTICAL | 12 | probable: century left out inside a quotation |
| REL_SUM | 9 | relational or day-of-month numbers added |
| OTHER_PARSE | 7 | other |

## 3. Your confirmed cases, re-read with context

| Row | Narrator | Class | med_death | Without foreign / artifacts | Note |
|---|---|---|---|---|---|
| 875 | Jarhad | **Bleed** | 115.5 | 61 | The 170 clause sits under header "٩١٣ - ع:" (Jarir ibn Hazim, d. 170). Foreign either way; the disposition (61) is the same. |
| 9719 | Ibn 'Awn | Comparison + quoted elliptical years | 61 | **151** | His own entry lists the deaths of Ayyub, Mansur and Yunus. |
| 3019 | 'Abd Allah ibn 'Anama | Bleed, whole row | 101 (from Ibn 'Awn's list) | none | The member chunk (7,881 characters) holds Ibn 'Awn's comparative-deaths passage and the reports of his own death (8 clauses at offsets 5,319 to 7,797) inside Ibn 'Anama's entry. The build recorded no foreign header in that chunk (section 5). |

**Jarhad, evidence for the bleed reading** (resolved; member chunk 982, length 6,530; offsets from census_chunks.jsonl and census_candidates.jsonl):

| Offset | Content |
|---|---|
| 0 | "٩١٢ - خت د ت ك ن: جرهد الأسلمي": his own header |
| 368 | his own clause, "مات سنة إحدى وستين"; its after-context runs straight into the next header |
| 458 | "٩١٣ - ع: جرير بن حازم بن زيد بن عبد الله بن شجاع الأزدي" |
| 6,476 | "مات جرير سنة سبعين ومئة", preceded by "قال أبو نصر الكلاباذي: حكى عنه ابنه إنه قال: مات أنس سنة تسعين، وأنا ابن خمس سنين" (Jarir's son quoting Jarir) and followed by "روى له الجماعة" |
| 6,520 | "٩١٤ - عس:" |

The clause therefore lies about 6,000 characters inside entry 913. Jarhad's own codes (خت د ت ك ن) are not al-jama'a, whereas Jarir ibn Hazim is ع. Pax's independent re-measurement in the chunk text puts entry 913's header at 467 rather than 458. The two figures probably mark different points of the header line, and the conclusion doesn't change.
| 1592 | Khalaf ibn Khalid | **Bleed**; I withdraw my round-4 reclass | 226 | none | 181 is the next entry's death (1707, Khalaf ibn Khalifa); 271 is that clause with his age of 90 added. |
| 5895 | al-Nu'man ibn Bashir | Comparison + bleed | 108.5 | 66 | 64 is Yazid's death; 151 and 153 are **Abu Hanifa's** (entry 6439, al-Nu'man ibn Thabit). |
| 8826, 2022 | Abu Sa'id al-Khudri | Age artifact (reclass stands) | 106 | **74** | |
| 3482 | 'Abd Allah ibn 'Umar | **Unverifiable** | 224 | | One old-set clause with no context; the clause appears in no other row, so the bleed test can't place it. Needs the chunk text. |
| 4558 | al-Qasim ibn Muhammad | Kin | 36 | none | "قتل أبوه": his father's killing. |

Further foreign-only rows (identity reliable) in the same pattern:
* 315 Arbada ← Artat ibn al-Mundhir (163)
* 2663 'Amir ibn Jushayb ← 'Amir ibn Rabi'a (32 to 37)
* 4624 Qays ibn al-Harith ← Qays ibn Abi Hazim (84, 98)
* 672, 1166, 1175, 1252, 1285 and more

The full list is in `census_rows.csv` (filter status = FOREIGN_ONLY).

Comparison rows: 127, 1097, 2100, 2635, 3586, 3735, 3759, 3850, 4231, 4400, 4727, 5189, 5895, 8715, 9075, 9162, 9719.
Event rows: 4154, 4231. Kin: 4558. Duplicate harvest: 1910, 6330, 6428.

## 4. Undecidables, listed rather than guessed
* **523 rows (UNVERIFIABLE_OLD_ONLY):** every non-Taqrib candidate is old-set with no context and no match in the neighbouring entries. Bleed among them is not detectable from stored data. The zone population's bleed rate (140 of 1,898 candidates, 7.4%) is the only basis for an estimate, and it is a projection.
* **227 identity-uncertain rows:** the header is not an entry header (for example "المنارة، فانظر..."). Of the 143 contaminated rows, 20 are in this group; calling a clause "foreign" there assumes an identity the row doesn't have.
* **Probable rulings (not certain):** 3586 ('Abda ibn Sulayman in 'Abdan ibn Hurayth's row), 3850 (Abu Mahdi), 8715 (Sa'id); also the 12 ELLIPTICAL flags, some of which depend on a Taqrib tabaqa link that may itself be wrong (for example 'Imran ibn Husayn, a Companion, linked at tabaqa 3).

## 5. Limits: these numbers are lower bounds
1. **The foreign-header screen in census_chunks only sees line-start headers.** Row 3019 shows a chunk containing a whole foreign entry with **zero** recorded foreign headers. Any bleed behind a mid-line header is missed.
2. **Old-set bleed is detected only by exact clause and value matches** in the next three entries. Paraphrased, truncated or age-summed copies are missed. Khalaf's 271 was caught by hand.
3. **Named-other detection only sees names between the verb and the year.** A foreign subject named earlier in the sentence ("وأخوه فلان... مات سنة") is classed as own.
4. **The rejected population is not censused.** Correct values evicted by "superseded_by_zone" (round 2, S2) or by the Taqrib override (round 3) are invisible here.

## 6. Patch sketches (boundary only; the design is yours)
* **Chunk end:** close a member chunk at the next numbered header found anywhere in the text (`[٠-٩]{1,4}\s*-\s*` followed by codes or a name), not only at line start. Confirm against the TOC sequence, not by position.
* **Harvest:** skip a death clause whose grammatical subject is a named person not matching the row's subject (the census's named-other test). Treat "مات أبي" / "مات جدي" as the subject's own only when the speaker is the subject's son or grandson.
* **Provenance:** carry origin, member chunk, offset and the generating script on every candidate. Most of this round's effort went into recovering that.

## 7. Yes to the rejected-side table
Please extend the census table to `death_rejected` (same fields, with the rejection reason). It is the only way to measure how many correct dates were evicted, per S2 and the Taqrib override, which section 5.4 can't see.
