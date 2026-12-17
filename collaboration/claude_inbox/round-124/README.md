# Round 124 bundle: e13, A2 on e13, step 7, gate table

Decision: `collaboration/decisions/124-rescore-a2-step7-gates.md`. The e13 build itself is in
decision 123's last section. Nothing here is canonical. The large outputs are not committed;
the reviewer regenerates them as below.

## Files

| file | what it is |
|---|---|
| `mk_e13.py` | builds `engine/fusion_v49e13.py` from e12 (28 asserted exact-match edits) |
| `cmp_v63.py`, `cmp_v63.json` | Six Books R (e12) → e13, unit by unit, text-order aligned |
| `extract_stats_e12_e13.json` | extraction counters, e12 vs e13 |
| `coverage_lost_canonical_to_e13.txt`, `lostcan.py` | Abū Dāwūd / Tirmidhī scored units, v61 → v63, lost / gained by cause, with samples |
| `mk_step7_e13.py` | makes the step-7 successors (filename swaps only) |
| `a2patch20.py`, `a2patch21.py`, `a2patch21b.py`, `a2hdr22.py` | the A2 rule patches applied to `engine/a2_classify2.py`, and its header update |
| `a2_dev_e13.txt` | the 60 dev units (round A2, Pax's verdicts): truth, label, reasons |
| `a2_sample_e13_109.txt` | seed-109 hand sample, by label pool (drawn before patch 21) |
| `a2_stats_v2.json`, `a2full21b.log` | full A2 run on e13 (patch 21b): counts per book, raf / ḥukman formulas |
| `bm_sample15.txt` | 15 random Bukhārī–Muslim clusters (stem7, e12) |
| `stem8.log`, `fuse16.log` | cluster build and cluster fusion on e13 |
| `itemD.log`, `itemD_stats_v3.json` | Item D on e13 |
| `itemG_calibrate3.log` | Item G interval calibration on e13 |

## Reproduce (scratch directory, never `data/canonical/`)

Stage the rescore stack under the names fusion opens (ksc as `tahdhib_merged_v49ks.jsonl`, g4 as
`graph_v49g2.jsonl`, ent21 posteriors as `fit_pass1_ent19_posteriors.json`, rank9 as
`pass2_delta_pair_rank5b.jsonl`, ent22 as `layer3_edges_ent20h.jsonl`, plus
`tadlis_tiers_e4_flat.json`, `itemA_stub_audit.json` and the book texts). Then:

```
python engine/fusion_v49e13.py          # six_books_fused_v63.json
python engine/musnad_fusion9.py         # musnad_ahmad_scored_v6.json
python engine/item6_fusion3.py          # item6_books_fused_v3.json
python engine/a2_run2.py                # a2_labels_v2.jsonl, a2_stats_v2.json
python engine/a2_run2.py --dev a2_dev_truth.json
python engine/cluster_stem8.py          # eleven_books_clusters_stem8.json, item7_cluster_units_v3.jsonl
python engine/cluster_fuse16.py         # eleven_books_clusters_fused_stem8.json
python engine/itemD_build3.py           # tahdhib_core_columns_v3.jsonl, itemD_stats_v3.json
python engine/itemG_mc3.py              # report_layer_intervals_v3.jsonl (200 draws, the slow step)
python engine/itemG_calibrate3.py
```

Script hashes (sha256, first 12): e13 `2725EED12763`, musnad_fusion9 `8FEB85EEDC80`,
item6_fusion3 `5A8B09FD31CB`, a2_run2 `9CEE61CC73A3`, a2_classify2 `2E013FB7C58F` (header text updated after the runs; code as run `0434257F739E`),
cluster_stem8 `87770A569DD0`, cluster_fuse16 `2685CC63321D`, itemD_build3 `564AAB75FFB5`,
itemG_mc3 `016A76ACBCAF`, itemG_calibrate3 `D38DCF9C49A8`.
