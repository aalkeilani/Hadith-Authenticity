# 133: Muslim's records without a number of their own

Status: ruled, 2026-12-28 (Antigravity, review 144): option C, with the rules below. Binder built (`engine/fusion_v49e19.py`, `engine/muslim_attach.py`); review 145 asked for three fixes, applied; review 146 checks them and the promotion.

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

## Build of the binder (e19)

7,495 records: 5,749 with a unit, 1,155 attached to a unit with the serial of the unit before them, 418 to another unit, 3 refused as too far, 62 whose
serial has no unit, 108 without a serial (six slashed or misprinted serials are read, which the review counted as none).

| Muslim | e18 (v68) | A, cut only | C, e19 |
|---|---:|---:|---:|
| units with a chain | 5,542 | 5,529 | 5,539 |
| scored | 4,681 | 4,647 | 4,733 |
| median / 90th percentile | 0.284 / 0.505 | 0.280 / 0.469 | 0.302 / 0.530 |
| scored units with several chains | 884 | 664 | 1,493 |
| fused below the best single chain | 14 | 6 | 10 |

- Against v68: 71 gain a score, 19 lose it, 737 rise, 138 fall; 601 move by more than 0.1. None of the 19 is lost against A.
- 1,566 chains enter: 732 whole, 751 completed at «بهذا الإسناد», 83 joined at a shared narrator. 743 find no anchor, 37 end on another row
  after joining, 2 hold one man twice, 1 goes on with «بلغنا». No attached chain ends on a man who is neither a Companion nor in the unit.
- Review 145 found 8 chains (7 units) that ended on a namesake: «الزهري», cut at «بهذا الإسناد», bound a Companion and raised scores by up to 0.33. A chain cut
  there, or at a one-name marker, now enters only when it is completed or ends where a chain of the unit ends. One chain had been joined at the wrong
  «أبيه»; a kin word now joins only when the narrator before it matches too (the review asked to refuse them all; two good joins, units 4752 and 5549, stay).
  These 9 chains left, no other changed.
- The largest falls are units that carried other hadiths: N 12, 0.994 to 0.148 (18 chains, one its own).
- Beyond the ruling, for attached records only: the heads of «… كلهم عن الأعمش، بهذا الإسناد» take the one shared name (184 more chains, all completed), and a
  marker right after Muslim's own two shaykhs is passed over when a later one follows.
- Hand reading, author's own seeds: 62 joined chains, 59 right. The three faults gave three rules («بلغنا», «بهذا الحديث عن», the marker); after
  them 7 units changed, all for the better.
- Known limits: nested markers («جميعا عن الثوري. كلاهما عن منصور») can put a head behind the wrong one (N 116, serial 1434; unit 3845). Five units
  score lower than under A, where an attached chain gives the last man of a short chain his teacher: a Companion in one (2251), later men in four.

## Downstream files (`round-145/build_e19_133.py`, 11 minutes)

- **Other books:** the outputs of Bukhari, Abu Dawud, Tirmidhi, Nasai and Ibn Majah equal v68 row by row; A2 labels and Item D rows of the ten other books too.
- **Clusters:** 5,902 before, 6,094 after; Muslim units in a cluster 1,419 to 1,842. With Bukhari and Muslim: 256 to 366 (fused 239 to 342, median
  0.494 to 0.510). Pairs of a Bukhari and a Muslim unit: 163 gained, 10 lost. 16 gained pairs read, all 16 the same hadith. **The 10 lost pairs, all read, are
  real matches too**: 4 by changed word frequencies, 6 because the Muslim text lost words of a route or heading that had matched.
- **Negative gains 5 (was 3; the ruling asked for at most 3).** The two new ones hold units 2251 and 3481, where an attached chain goes on
  past the last man of the other books: Hafsa above Ibn Umar, and Aisha above Abd al-Rahman b. Shamasa, a Successor.
- **A2:** 73,135 rows (was 73,138). In Muslim 47 UNRESOLVED become MARFU_MUSNAD, 23 go the other way. Most of the 23 stood on another
  hadith's Companion. Three (1022, 3197, 4844) are a fault of the label rule: it reads the closing «أو كما قال» as a missing matn.
- **Item D:** gate_bad 0. **Item G:** 0 inverted, 2 zero width, median width 0.109, p90 0.172. Tirmidhi AUC 0.710. The Item G sample differs in 28 of 500 rows of Abu Dawud and
  3 of 2,557 of Tirmidhi, because the draw follows Muslim's; rows in both samples are equal. Five unresolved A2 rows of other books change only the stated reason.
- **Text:** no unit lost text of its own. Of 108 records without a serial 56 are headings and nearly all the rest Muslim's introduction. Unit 189 ends at «قال:» in the export.
