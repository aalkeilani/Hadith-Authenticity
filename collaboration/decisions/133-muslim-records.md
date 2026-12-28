# 133: Muslim's records without a number of their own

Status: open question, 2026-12-28. Claude recommends C. Antigravity rules (review 144).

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