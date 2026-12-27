# data/canonical — the frozen stack: binder e16 on graph g6 (decisions 126–128)

Promotion of 2026-12-26, after reviews 126, 127 and 132. Before/after counts: `collaboration/decisions/128-g5-graph-v49g6.md`,
section K. The files it replaced (e14 on g4, decision 124) are archived, byte for byte, in
`data/artifacts/canonical_pre132/`, with their manifest; the stack before that is in `canonical_pre124/`.

Scores are evidence-weighted estimates with intervals, not rulings.

## Files

| file | what | built by | sha256 (first 16) |
|---|---|---|---|
| `tahdhib_merged_v49ksc.jsonl` | narrator table, E2 (11,047 rows; uid = row); unchanged | decisions 119–120 (E2) | `E5493CCE6E50253D` |
| `graph_v49g6.jsonl` | transmission graph g6 (one row per narrator) | `engine/graph_rebuild_g12.py` (decision 128) | `32986B2B1F06A942` |
| `graph_v49g6_edges.jsonl` | g6 edge list (71,904 edges) | `engine/graph_rebuild_g12.py` (decision 128) | `BD1ACFC1F6EA3DCF` |
| `fit_pass1_ent21_posteriors.json` | Pass-1 posteriors, ent21; unchanged (Pass 1 does not read the graph) | decision 121 | `60DD93941350C435` |
| `pass2_delta_pair_rank10.jsonl` | Pass-2 pair deltas, rank10 | `engine/fit_pass2_rank9.py` on g6 | `727817B562CD8FFE` |
| `pass2_bt_rank5.json` | Pass-2 Bradley-Terry comparatives; unchanged | pre-124 stack | `803494F5EFC3782F` |
| `layer3_edges_ent23.jsonl` | Layer-3 P_link edges, ent23 | `engine/layer3_build_ent22.py` on g6 | `A66E45768209825B` |
| `six_books_fused_v66.json` | Six Books scores | `engine/fusion_v49e16.py` | `85E55C48B84F8C35` |
| `musnad_ahmad_scored_v9.json` | Musnad Aḥmad scores | `engine/musnad_fusion12.py` | `9FD2B6F4B2E72307` |
| `item6_books_fused_v6.json` | Muwaṭṭaʾ, Dārimī, Ibn Khuzayma, Ibn Ḥibbān scores | `engine/item6_fusion6.py` | `BFA50DAB2E641358` |
| `a2_labels_v4.jsonl` | A2 terminal labels (MARFU_MUSNAD … UNRESOLVED), a column beside the score | `engine/a2_run4.py` + `a2_classify3.py` | `F83DC61DCB3B6B48` |
| `eleven_books_clusters_stem11.json` | matn clusters (5,127), deterministic | `engine/cluster_stem11.py` | `98A97CC7E3268969` |
| `item7_cluster_units_v6.jsonl` | per-unit stem signatures and Companion anchors | `engine/cluster_stem11.py` | `868D44237F7E08EC` |
| `eleven_books_clusters_fused_stem11.json` | cluster-level fused scores | `engine/cluster_fuse19.py` | `55685F7788D93798` |
| `tahdhib_core_columns_v6.jsonl` | Item D core columns | `engine/itemD_build6.py` | `EB7975676D237FF8` |
| `report_layer_intervals_v6.jsonl` | Item G Monte Carlo intervals (S_05 / S_50 / S_95) | `engine/itemG_mc6.py` | `1CD87F688F9793F2` |

The hashes are of the bytes as stored. `.gitattributes` keeps `data/**` free of end-of-line
conversion, so a checkout gives the same hashes.

## Staging: the names the scripts open

The scripts open fixed filenames in their working directory, often older ones. Copy each canonical
file into a scratch directory under the name the script opens. Never run a script inside
`data/canonical/`.

| canonical file | staged as |
|---|---|
| `tahdhib_merged_v49ksc.jsonl` | `tahdhib_merged_v49ks.jsonl` for the binder and the scripts after it; the same name for `fit_pass2_rank9.py` and `layer3_build_ent22.py` |
| `graph_v49g6.jsonl` | `graph_v49g2.jsonl` for the binder; `graph_v49g4.jsonl` for `fit_pass2_rank9.py` and `layer3_build_ent22.py` |
| `fit_pass1_ent21_posteriors.json` | `fit_pass1_ent19_posteriors.json` for the binder; the same name for `fit_pass2_rank9.py` and `layer3_build_ent22.py` |
| `pass2_delta_pair_rank10.jsonl` | `pass2_delta_pair_rank5b.jsonl` for the binder; `pass2_delta_pair_rank9.jsonl` for `layer3_build_ent22.py` |
| `layer3_edges_ent23.jsonl` | `layer3_edges_ent20h.jsonl` |
| `six_books_fused_v66.json`, `musnad_ahmad_scored_v9.json`, `item6_books_fused_v6.json` | the same names for A2 (`a2_run4.py`), clusters, Item D and Item G |

Other inputs, from the repo:
- `data/artifacts/`: `tadlis_tiers_e4_flat.json`, `itemA_stub_audit.json`, `tirmidhi_grades.json`; also `fit_pass1_ent21_params.json`
  for `fit_pass2_rank9.py` and `sama_e4.jsonl` for `layer3_build_ent22.py`;
- `engine/`: `stemmer.py` beside `cluster_stem11.py`, `tirmidhi_validate_v62.py` beside `itemG_calibrate6.py`;
- the Six Books texts: `data/artifacts/{bukhari,muslim,abudawud,tirmidhi,nasai,ibnmajah}.txt`;
- `data/units/`: `musnad_units.jsonl` and the guard-on `item6_units_*_prod.jsonl`.
Graph staging: `collaboration/claude_inbox/round-130/README.md`. Binder run order: `round-124/README.md`, with the e16 scripts above.

## Provenance kept beside the stack (`data/artifacts/`)

`fit_pass1_ent21_params.json` (`CA71AF7AF564DF3A`), `pass2_rank10_resolutions.jsonl`
(`4503217190EB4078`), `ilal_bound_ent4_g6.jsonl` (`1A35D80152962844`: the ʿIlal cases bound by e16 on g6;
stage it as `ilal_bound_ent4.jsonl`).
