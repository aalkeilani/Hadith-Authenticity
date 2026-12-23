# B5: census of unscored units (why `fused` is None)

Status: report only. Nothing under `data/` was changed.

## Summary

Of 75,807 units in the eleven books, 14,965 (19.7%) have no score. Three
causes cover 94% of them:

| Cause | Units | Share of unscored |
|---|---:|---:|
| The last name in the chain (the Companion end) is unbound | 6,420 | 42.9% |
| An unbound name sits between bound names | 4,743 | 31.7% |
| No chain is stored for the unit | 2,855 | 19.1% |
| Everything else (see table) | 947 | 6.3% |

- **One name away.** 9,647 single-chain units are blocked by exactly one
  unbound name. That is 64% of all unscored units.
- **Ibn Khuzayma is the outlier.** 46.2% of its units are unscored, and 1,664
  of those 2,104 have no chain stored at all.
- **By design.** 190 Muwaṭṭaʾ units are flagged balāgha and 138 Musnad Aḥmad
  units are flagged continuation. These are not defects.
- **Bukhari, Track K candidate.** The candidate chains (a proposal, not
  canonical) score 1,132 of the 1,230 canonical-unscored Bukhari units. The
  candidate itself leaves 463 of 7,318 units unscored, 358 of them with an
  unbound name inside the chain.

## The rule

Restated from `engine/fusion_v49e11.py` `fuse_unit`. A chain is stored
collector first, Companion last; `null` is a name the binder could not bind.
A chain is used when it has at least 2 names, its bound names form a clean
Companion-side suffix, that suffix is at least half the chain, and the suffix
holds at least 2 distinct narrators. A unit is scored when one chain is used.

Check on the restatement: no scored unit fails it, and no unscored unit
passes it (0 and 0 of 75,807).

## Per book

| Book | Units | Unscored | Share | Companion end unbound | gap inside | no chain | one name | one narrator only | balāgha | continuation | suffix under half | mixed | sludge |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| bukhari | 7,064 | 1,230 | 17.4% | 931 | 286 | · | · | 11 | · | · | 1 | 1 | · |
| muslim | 4,638 | 989 | 21.3% | 564 | 235 | · | · | 153 | · | · | 29 | 8 | · |
| abudawud | 5,131 | 1,086 | 21.2% | 499 | 579 | · | · | 5 | · | · | 1 | 2 | · |
| tirmidhi | 4,216 | 613 | 14.5% | 352 | 259 | · | · | 2 | · | · | · | · | · |
| nasai | 5,702 | 1,114 | 19.5% | 687 | 427 | · | · | · | · | · | · | · | · |
| ibnmajah | 4,312 | 554 | 12.8% | 328 | 226 | · | · | · | · | · | · | · | · |
| muwatta | 1,893 | 490 | 25.9% | 57 | 48 | 64 | 92 | 38 | 190 | · | · | · | 1 |
| darimi | 3,565 | 369 | 10.3% | 125 | 171 | 49 | 23 | 1 | · | · | · | · | · |
| ibn_khuzayma | 4,559 | 2,104 | 46.2% | 138 | 270 | 1,664 | 31 | · | · | · | · | · | 1 |
| ibn_hibban | 7,699 | 1,387 | 18.0% | 274 | 646 | 313 | 138 | 12 | · | · | · | · | 4 |
| ahmad | 27,028 | 5,029 | 18.6% | 2,465 | 1,596 | 765 | · | 59 | · | 138 | 6 | · | · |
| **all** | 75,807 | 14,965 | 19.7% | 6,420 | 4,743 | 2,855 | 284 | 281 | 190 | 138 | 37 | 11 | 6 |

"Mixed" is a multi-chain unit whose chains fail for different reasons.

## How many unbound names block a unit

Single-chain units that fail on binding (Companion end unbound, gap inside,
or suffix under half):

| Book | 1 unbound | 2 | 3 | 4+ | The one unbound name is at the Companion end | in the middle |
|---|---:|---:|---:|---:|---:|---:|
| bukhari | 1,096 | 105 | 11 | 0 | 828 | 268 |
| muslim | 615 | 168 | 17 | 3 | 416 | 199 |
| abudawud | 925 | 118 | 21 | 3 | 416 | 509 |
| tirmidhi | 542 | 53 | 3 | 2 | 315 | 227 |
| nasai | 947 | 104 | 5 | 1 | 566 | 381 |
| ibnmajah | 499 | 51 | 1 | 1 | 289 | 210 |
| muwatta | 102 | 0 | 0 | 0 | 56 | 46 |
| darimi | 266 | 20 | 1 | 0 | 111 | 155 |
| ibn_khuzayma | 270 | 24 | 0 | 0 | 79 | 191 |
| ibn_hibban | 773 | 87 | 6 | 0 | 231 | 542 |
| ahmad | 3,612 | 401 | 33 | 7 | 2,116 | 1,496 |

## Examples

Positions are 0-based within the book's unit list.

- **companion_end_unbound** (the last name (Companion end) is unbound, so there is no bound suffix):
  - bukhari position 6, no. ٨: `[[3639, 8704, 3882, null]]`
  - bukhari position 7, no. ٩: `[[3089, 3542, 8908, 9098, 2918, null]]`
  - muslim position 12, no. ٨: `[[4584, 9459, 9956, 9913, 5833, 5306, 2612, null]]`
- **gap_inside** (an unbound name sits between bound names):
  - bukhari position 11, no. ١٣: `[[9492, 9637, 212, 2398, null, null, 2398, 574]]`
  - bukhari position 29, no. ٣١: `[[3404, 1375, null, 8664]]`
  - muslim position 8, no. ٤: `[[9541, null, 6327, 3623, 8803]]`
- **degenerate** (bound suffix names one narrator only):
  - bukhari position 387, no. ٣٩٩: `[[null, 8883]]`
  - bukhari position 1693, no. ١٨٠٣: `[[null, 8883]]`
  - muslim position 11, no. ٧: `[[null, 10499]]`
- **suffix_under_half** (bound suffix is clean but shorter than half the chain):
  - bukhari position 3637, no. ٣٨٩١: `[[null, null, 9596]]`
  - muslim position 237, no. ٢٧٤: `[[null, null, 5837]]`
  - muslim position 406, no. ١١١: `[[null, null, 3566]]`
- **mixed** (several chains, failing for different reasons):
  - bukhari position 4436, no. ٤٧٧٠: `[[null, null, 8620], [null, null, 1262], [null, null, null]]`
  - muslim position 158, no. ١٧٥: `[[6123, 3605, 2918, null], [null, 5591]]`
  - muslim position 688, no. ٢١٣: `[[8990, null], [null, 9456, 105, 218, 2835, 9123, 2745, null, 944, 908, 9439, 2835], [null, 9456, 105, 218, 2835, 2565, 9106, null, 944, 908, 9439, 2835]]`
- **no_chain** (no chain stored for the unit):
  - muwatta position 3, no. 1: `[]`
  - muwatta position 71, no. 2: `[]`
  - darimi position 261, no. 262: `[]`
- **one_name** (chain has a single name):
  - muwatta position 20, no. 1: `[[574]]`
  - muwatta position 64, no. 2: `[[574]]`
  - darimi position 383, no. 384: `[[58]]`
- **balagha** (flagged balagha (a report with no chain, «بلغني»); not scored by design):
  - muwatta position 32, no. 1: `[[574]]`
  - muwatta position 58, no. 1: `[[574]]`
- **sludge** (flagged sludge (text that is not a hadith unit)):
  - muwatta position 1868, no. 43: `[]`
  - ibn_khuzayma position 4558, no. 3079: `[]`
  - ibn_hibban position 7692, no. 50: `[]`
- **continuation** (flagged continuation (Musnad Ahmad: continues the previous unit)):
  - ahmad position 7305, no. 7453: `[]`
  - ahmad position 7962, no. 8117: `[]`

## What this suggests (for Pax to decide)

1. The largest single gain is binding Companion-end names: 6,420 units. The
   canonical files store uids only, so this report cannot say which names
   they are. The Bukhari candidate recovers 882 of Bukhari's 931.
2. Ibn Khuzayma's 1,664 chainless units need a look at extraction, not
   binding. Ibn Ḥibbān (313), Aḥmad (765), Muwaṭṭaʾ (64) and Dārimī (49) have
   the same category at lower rates.
3. "One narrator only" is concentrated in Muslim (153 of 281).

## Not checked

- Which names are unbound. That needs the source texts and an extractor per
  book; only Bukhari has one (Track K).
- Whether chainless units are real hadith with a missed chain, or commentary
  and headings. No unit text was read.
- The split is by the engine's rule as restated; `section_clamps` and other
  engine side paths were not examined because no unit needed them to explain
  a missing score.
- The Bukhari comparison matches units by printed number.

## Reproduce

    python3 tools/audits/unscored_census.py

Writes `docs/proposals/unscored_units_census.json` (counts, per-book tables,
examples). Runs in a few seconds and needs only `data/canonical`.
