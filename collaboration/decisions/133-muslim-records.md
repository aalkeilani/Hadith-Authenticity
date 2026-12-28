# 133: Muslim's records without a number of their own

Status: ruled, 2026-12-28 (Antigravity, review 144): option C, with the rules below. Not built yet.

**Correction.** The table under Measurements is wrong: the script read the number of a chapter heading, «(B) باب», as a hadith serial
(669 units and 23 other records). Corrected, with the records in page order: 1,154 attached records share the unit's serial, 479 have another
one (417 have a unit elsewhere, 62 have none), 113 have no serial. The first table is kept as the record of what the question said.

## Question

In `data/artifacts/muslim.txt` one page mark opens one record, usually one hadith. The binder's `load_units` opens a unit only at
«N - (S) حدثنا …», where N is the number in the book and S the serial in brackets, one per hadith. Every other record is
read as the tail of the unit printed before it. Which hadith should such a record count for?

## Measurements (scripts: `collaboration/claude_inbox/round-144/`)

7,495 records; 5,748 of them open a unit. Attached to a unit before them:

| form | same serial as the unit | another serial | no serial |
|---|---:|---:|---:|
| «(S) - وحدثني …» | 734 | 335 | |
| «N - م - (S) …» (a repeat of N) | 39 | 517 | |
| other form with a serial | 5 | 24 | |
| no serial (headings, Muslim's introduction, misprints) | | | 92 |

- 778 records are further routes of the unit's own hadith. 876 belong to another hadith; for 709 of these, a unit with that serial
  exists elsewhere in the book. For 167 none does.
- 587 of the 876 give a chain of their own.
- The extractor reads each path only to a fixed length, so the harm is smaller than the counts: the chains of 270 of 5,752 units change
  when the unit is cut to its own record (982 chains become 321). These 270 mix true routes and foreign ones; the split is not measured.
- Example: unit 162 holds 11 chains, 9 of them from other records, down to Anas, Ibn Umar and Abu Hurayra, where its own two go to Jabir.
- Page order alone changes no text inside a record.

## Options

- **A. Cut only.** A unit is its own record. All 1,654 records with a serial are dropped from the scores.
- **B. Every record is a unit.** About 1,100 more units, many of them «بهذا الإسناد» with a chain that stops at a shaykh in the middle.
- **C. Attach by serial (recommended).** A record without its own number counts for the unit with its serial: the nearest one before it in book
  order, else the first after it. For «N - م» the unit must also have the number N, when one does. A record whose serial has no unit opens a
  unit of its own. Headings and the introduction attach to nothing.

C keeps the routes Muslim himself gives as corroboration, which the score already counts inside a unit, and takes the foreign ones out.

## Open points for the ruling

1. A, B or C?
2. Does a serial name one hadith, or can it join reports of different Companions? If it can, must a route also end on the unit's Companion?
3. «بهذا الإسناد»: a cut chain that joins a full one at a shared shaykh. Leave it out of the fusion, complete it, or leave it as it is now?
4. Should the 167 without a unit become units (new rows in every downstream file), or wait?
5. What to measure before adoption, besides Tirmidhi, clusters and the A2 sets? No gate reads Muslim directly.

## Ruling (review 144)

1. **C.** Serials are never read from a chapter or book heading, and are read before any bracketed number is stripped. Records are ordered by
   volume and page. Target: the nearest unit with the same serial before the record, else the nearest after it, in the same volume and at most
   20 pages away; none, then the record is refused. For «N - م», only units with the number N, when one exists in the volume.
   Chains are extracted record by record; the unit's own record alone stays its text.
2. A serial names one topic and can span Companions (69 of 1,354 serials with several units). No Companion filter: of 416 attachments
   that can be compared 16 differ, and none of the 16 is foreign.
3. «بهذا الإسناد»: complete the chain at the shared shaykh, before binding. An attached chain enters only if it is completed that way or ends
   on a Companion. Left as they are, 482 such chains become false sources (median gain 0.27 on 268 units).
4. The 62 records without a unit wait for a decision of their own. The number of units does not change.
5. Before adoption: a table that accounts for all 7,495 records; score changes against v68 and against option A, with every lost score read;
   completed and refused chains, no false source; the Bukhari and Muslim clusters gained and lost; the A2 shifts of Muslim; Items D and G; no change in the
   other ten books or the frozen benchmarks; hand-read samples. Review 144, sections 3 to 5, has the full list.

The prototype figures of the review (Muslim scored 4,681 before, 4,695 after; median 0.284 before, 0.301 after) are to be reproduced by the build.
