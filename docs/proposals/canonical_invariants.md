# C2: canonical invariants, re-measured

Status: report and tests only. Nothing under `data/` was changed, and no
document was edited to make a number fit.

## Summary

All 25 headline numbers quoted in `README.md` and `docs/BENCHMARKS.md` match
`data/canonical` when re-measured. They are now tests, so a later drift in
the data or the documents fails the suite.

One gap was found inside the data files themselves (not in the documents):
for the Six Books, the stored per-book summary counts more units than the
unit list holds. 1,506 units are counted but not stored.

## Quoted against measured

| Number | Quoted | Measured | Quoted in |
|---|---:|---:|---|
| narrator_rows | 11,047 | 11,047 | README Phase 3; BENCHMARKS «FINAL locked stack» |
| graph_edges | 88,405 | 88,405 | README Phase 3; BENCHMARKS |
| layer3_edges | 88,697 | 88,697 | BENCHMARKS |
| layer3_mean_p_link | 0.823 | 0.8231 | BENCHMARKS |
| scored_units_all | 60,842 | 60,842 | README Phase 3 |
| six_books_scored | 25,477 | 25,477 | BENCHMARKS |
| ahmad_scored | 21,999 | 21,999 | BENCHMARKS |
| ahmad_units | 27,028 | 27,028 | BENCHMARKS |
| muwatta_scored | 1,403 | 1,403 | BENCHMARKS |
| darimi_scored | 3,196 | 3,196 | BENCHMARKS |
| ibn_khuzayma_scored | 2,455 | 2,455 | BENCHMARKS |
| ibn_hibban_scored | 6,312 | 6,312 | BENCHMARKS |
| median_bukhari | 0.358 | 0.3578 | BENCHMARKS |
| median_muslim | 0.542 | 0.5421 | BENCHMARKS |
| median_abudawud | 0.273 | 0.273 | BENCHMARKS |
| median_tirmidhi | 0.268 | 0.2679 | BENCHMARKS |
| median_nasai | 0.259 | 0.2589 | BENCHMARKS |
| median_ibnmajah | 0.25 | 0.2499 | BENCHMARKS |
| median_ahmad | 0.36 | 0.3598 | BENCHMARKS |
| median_muwatta | 0.348 | 0.3478 | BENCHMARKS |
| median_darimi | 0.248 | 0.2485 | BENCHMARKS |
| median_ibn_khuzayma | 0.205 | 0.2053 | BENCHMARKS |
| median_ibn_hibban | 0.11 | 0.1095 | BENCHMARKS |
| clusters | 3,666 | 3,666 | BENCHMARKS |
| synthesis_rows_tombstoned | 30 | 30 | BENCHMARKS «30 duplicate syntheses tombstoned» |

Medians are quoted to three decimals; a match means agreement within 0.0005.

## Finding: summary «units» is larger than the stored unit list (Six Books)

`six_books_fused_v61.json` holds a `summaries` entry and a `units` list per
book. The summary's `units` field and the list length differ:

| Book | Summary «units» | Units stored | Not stored |
|---|---:|---:|---:|
| bukhari | 7,320 | 7,064 | 256 |
| muslim | 5,752 | 4,638 | 1,114 |
| abudawud | 5,206 | 5,131 | 75 |
| tirmidhi | 4,249 | 4,216 | 33 |
| nasai | 5,718 | 5,702 | 16 |
| ibnmajah | 4,324 | 4,312 | 12 |
| **all six** | | | **1,506** |

The other five books agree exactly. `scored_units` and the medians agree in
all eleven.

What this means:
- The 60,842 scored-unit headline is unaffected.
- The B5 census counted 75,807 units from the stored lists. With the
  summaries' counts the corpus is 77,313 units, and the Six Books have 1,506
  units that B5 could not see. They are probably units from which no chain
  was extracted (the Six Books lists contain no chainless unit, while the
  other five books do), but the files do not say.
  **Confirmed by R1 (2026-12-23):** the engine skips units with no extracted
  chain; the counts match in all six books (`tools/audits/no_chain_units.py`).
- Muslim accounts for 1,114 of the 1,506.

A second, smaller difference: the summaries' `multi_chain_units` is lower
than the number of stored units with more than one chain in every book (for
example Bukhari 63 against 72). The summary may count units where more than
one chain was used in the score. I did not confirm that.

## Other measurements (not quoted anywhere, for the record)

- Rows carrying `merged_into`: 37 in all; 30 of them are synthesis rows from uid 9875, which is the quoted figure.
- Graph edges are all distinct student-teacher pairs (88,405).
- The fused cluster file holds 2,898 clusters against 3,666 in the membership file.

## Not checked

- Numbers that need the engine or held-out data to re-measure: Spearman
  0.708 (queued as C4), era plausibility 0.987, the ʿIlal and Dāraquṭnī
  benchmarks, the cluster medians.
- The 3,138 sanitized death dates and the Layer-3 clamp counts.
- Why the fused cluster file has fewer clusters than the membership file.
- Earlier sections of BENCHMARKS.md, which describe superseded stacks.

## Reproduce

    python3 tools/audits/canonical_invariants.py
    python3 -m unittest tests.test_canonical_invariants

The first writes `docs/proposals/canonical_invariants.json`.
