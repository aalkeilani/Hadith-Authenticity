# data/canonical — the frozen rescore stack (decision 124, rounds 122–124)

Promoted 2026-12-17 through PR #1, after review 124 and review 124b accepted it. Before/after counts:
`collaboration/decisions/124-rescore-a2-step7-gates.md`, section "Promotion". The files it replaced
are archived, byte for byte, in `data/artifacts/canonical_pre124/`.

Scores are evidence-weighted estimates with intervals, not rulings.

## Files

| file | what | built by | sha256 (first 16) |
|---|---|---|---|
| `tahdhib_merged_v49ksc.jsonl` | narrator table, E2 (11,047 rows; uid = row) | decisions 119–120 (E2) | `E5493CCE6E50253D` |
| `graph_v49g4.jsonl` | transmission graph g4 (one row per narrator) | decisions 120, 122 | `2A9AFDB6F7782717` |
| `graph_v49g4_edges.jsonl` | g4 edge list (69,030 edges) | decisions 120, 122 | `A8724B61F814CB1A` |
| `fit_pass1_ent21_posteriors.json` | Pass-1 posteriors, ent21 | decision 121 | `60DD93941350C435` |
| `pass2_delta_pair_rank9.jsonl` | Pass-2 pair deltas, rank9 | decision 122 | `0B4787F2D0ED3EE6` |
| `pass2_bt_rank5.json` | Pass-2 Bradley-Terry comparatives (unchanged; rank9 keeps them frozen) | pre-124 stack, unchanged | `803494F5EFC3782F` |
| `layer3_edges_ent22.jsonl` | Layer-3 P_link edges, ent22 | decision 122 | `F417BD28650879D7` |
| `six_books_fused_v64.json` | Six Books scores | `engine/fusion_v49e14.py` | `992ABE3B527725A8` |
| `musnad_ahmad_scored_v7.json` | Musnad Aḥmad scores | `engine/musnad_fusion10.py` | `9DD407F5CC0F11CE` |
| `item6_books_fused_v4.json` | Muwaṭṭaʾ, Dārimī, Ibn Khuzayma, Ibn Ḥibbān scores | `engine/item6_fusion4.py` | `D34F5AFB2AF79CF2` |
| `a2_labels_v2.jsonl` | A2 terminal labels (MARFU_MUSNAD … UNRESOLVED), a column beside the score | `engine/a2_run2.py` + `a2_classify2.py` | `087B72DDBCE43C71` |
| `eleven_books_clusters_stem9.json` | matn clusters (5,091), deterministic | `engine/cluster_stem9.py` | `FE774EA7C78C5272` |
| `item7_cluster_units_v4.jsonl` | per-unit stem signatures and Companion anchors | `engine/cluster_stem9.py` | `DF7DE513561F62C2` |
| `eleven_books_clusters_fused_stem9.json` | cluster-level fused scores | `engine/cluster_fuse17.py` | `E34332127C45E3B7` |
| `tahdhib_core_columns_v4.jsonl` | Item D core columns | `engine/itemD_build4.py` | `7F735B99D58B6168` |
| `report_layer_intervals_v4.jsonl` | Item G Monte Carlo intervals (S_05 / S_50 / S_95) | `engine/itemG_mc4.py` | `9304F0432446D39E` |

The hashes are of the bytes as stored. `.gitattributes` keeps `data/**` free of end-of-line
conversion, so a checkout gives the same hashes.

## Staging: the names the scripts open

The scripts open fixed filenames in their working directory, often older ones. Copy each canonical
file into a scratch directory under the name the script opens. Never run a script inside
`data/canonical/`.

| canonical file | staged as |
|---|---|
| `tahdhib_merged_v49ksc.jsonl` | `tahdhib_merged_v49ks.jsonl` |
| `graph_v49g4.jsonl` | `graph_v49g2.jsonl` |
| `fit_pass1_ent21_posteriors.json` | `fit_pass1_ent19_posteriors.json` |
| `pass2_delta_pair_rank9.jsonl` | `pass2_delta_pair_rank5b.jsonl` |
| `layer3_edges_ent22.jsonl` | `layer3_edges_ent20h.jsonl` |
| `six_books_fused_v64.json`, `musnad_ahmad_scored_v7.json`, `item6_books_fused_v4.json` | the same names for step 7. `a2_run2.py` opens `six_books_fused_v63.json`, `musnad_ahmad_scored_v6.json` and `item6_books_fused_v3.json`: stage the v64 / v7 / v4 files under those names. Review 124b reran it that way and got a byte-identical `a2_labels_v2.jsonl`. A2 reads chains and the None-ness of scores, which e13 and e14 share. |

Other inputs, from the repo:
- `data/artifacts/`: `tadlis_tiers_e4_flat.json`, `itemA_stub_audit.json`, `tirmidhi_grades.json`;
- the Six Books texts: `data/artifacts/{bukhari,muslim,abudawud,tirmidhi,nasai,ibnmajah}.txt`;
- `data/units/`: `musnad_units.jsonl` and the guard-on `item6_units_*_prod.jsonl`.
Run order and commands: `collaboration/claude_inbox/round-124/README.md`.

## Provenance kept beside the stack (`data/artifacts/`)

`fit_pass1_ent21_params.json` (`CA71AF7AF564DF3A`), `pass2_rank9_resolutions.jsonl`
(`C93013A604AB15DA`), `ilal_bound_ent4.jsonl` (`E13F31E0BCF0B258`).
