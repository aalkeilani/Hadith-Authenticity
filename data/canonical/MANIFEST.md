# data/canonical — the frozen stack: binder e21 on graph g6, source texts in page order (decisions 126–138)

Promotion of decision 138 (`collaboration/decisions/138-binder-e21.md`, with before/after counts), under review 154: the reader of the Six Books and the Musnad knows more second routes and more ways
of introducing a man. It changes nine files (`item6_books_fused_v12.json` has the bytes of v11); the narrator table, graph g6, Pass-1, Pass-2 and Layer-3 are the files of the stack of decision 135.
The nine files it replaced are archived, byte for byte, in `data/artifacts/canonical_pre154/`, with their manifest; older stacks are in `canonical_pre153/`, `canonical_pre151/`, `canonical_pre150/`,
`canonical_pre146/`, `canonical_pre143/`, `canonical_pre141/` (e17, decision 129), `canonical_pre135/`, `canonical_pre132/` and `canonical_pre124/`.
`collaboration/claude_inbox/round-154/build_138.py` rebuilds all nine from this repository.

Scores are evidence-weighted estimates with intervals, not rulings.

## Files

| file | what | built by | sha256 (first 16) |
|---|---|---|---|
| `tahdhib_merged_v49ksc.jsonl` | narrator table, E2 (11,047 rows; uid = row); unchanged | decisions 119–120 (E2) | `E5493CCE6E50253D` |
| `header_names_v2.jsonl` | names the 120-character header cut lost (260 rows), read by the binder | `engine/header_names2.py` (decision 129) | `00C1F58E6FA6C1A5` |
| `graph_v49g6.jsonl` | transmission graph g6 (one row per narrator) | `engine/graph_rebuild_g12.py` (decision 128) | `32986B2B1F06A942` |
| `graph_v49g6_edges.jsonl` | g6 edge list (71,904 edges) | `engine/graph_rebuild_g12.py` (decision 128) | `BD1ACFC1F6EA3DCF` |
| `fit_pass1_ent21_posteriors.json` | Pass-1 posteriors, ent21; unchanged (Pass 1 does not read the graph) | decision 121 | `60DD93941350C435` |
| `pass2_delta_pair_rank10.jsonl` | Pass-2 pair deltas, rank10 | `engine/fit_pass2_rank9.py` on g6 | `727817B562CD8FFE` |
| `pass2_bt_rank5.json` | Pass-2 Bradley-Terry comparatives; unchanged | pre-124 stack | `803494F5EFC3782F` |
| `layer3_edges_ent23.jsonl` | Layer-3 P_link edges, ent23 | `engine/layer3_build_ent22.py` on g6 | `A66E45768209825B` |
| `six_books_fused_v71.json` | Six Books scores; Muslim rows also carry `unit`, `n_own`, `attached` | `engine/fusion_v49e21.py` | `0FDDFB887511C1E4` |
| `musnad_ahmad_scored_v13.json` | Musnad Aḥmad scores | `engine/musnad_fusion16.py` | `9F3C1830B49913BE` |
| `item6_books_fused_v12.json` | Muwaṭṭaʾ, Dārimī, Ibn Khuzayma, Ibn Ḥibbān scores | `engine/item6_fusion12.py` | `0100168FF7E75830` |
| `a2_labels_v12.jsonl` | A2 terminal labels (MARFU_MUSNAD … UNRESOLVED), a column beside the score | `engine/a2_run12.py` + `a2_classify3.py` | `AF3F7FFA66B62B7D` |
| `eleven_books_clusters_stem19.json` | matn clusters (6,848), deterministic | `engine/cluster_stem19.py` | `5E53CBC87260E65E` |
| `item7_cluster_units_v14.jsonl` | per-unit stem signatures and Companion anchors | `engine/cluster_stem19.py` | `ABEFA22E3B96A8B1` |
| `eleven_books_clusters_fused_stem19.json` | cluster-level fused scores | `engine/cluster_fuse27.py` | `22C25AA390531AC0` |
| `tahdhib_core_columns_v14.jsonl` | Item D core columns | `engine/itemD_build14.py` | `041E41EDC80E7FE7` |
| `report_layer_intervals_v14.jsonl` | Item G Monte Carlo intervals (S_05 / S_50 / S_95) | `engine/itemG_mc14.py` | `55192C690FE2B13E` |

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
| `header_names_v2.jsonl` | the same name for the binder |
| `six_books_fused_v71.json`, `musnad_ahmad_scored_v13.json`, `item6_books_fused_v12.json` | the same names for A2 (`a2_run12.py`), clusters, Item D and Item G |

Other inputs, from the repo:
- `data/artifacts/`: `tadlis_tiers_e4_flat.json`, `itemA_stub_audit.json`, `tirmidhi_grades.json`; also `fit_pass1_ent21_params.json`
  for `fit_pass2_rank9.py` and `sama_e4.jsonl` for `layer3_build_ent22.py`;
- `engine/`: `muslim_attach.py` beside `fusion_v49e21.py`, that binder beside `musnad_fusion16.py`, `stemmer.py` beside `cluster_stem19.py`, `tirmidhi_validate_v62.py` beside `itemG_calibrate14.py`;
- the Six Books texts in page order: `data/artifacts/ordered_131/{bukhari,abudawud,tirmidhi,nasai,ibnmajah}.txt`, made by `engine/page_order.py`
  from the files of the same name in `data/artifacts/`; `data/artifacts/muslim.txt` as it is;
- `data/artifacts/ordered_131/musnad_units.jsonl` (`B3079D650E63600F`), made from `data/texts/musnad_ahmad_raw.txt` by `page_order.py ahmad` and `engine/musnad_segment2.py`. It replaces
  `data/units/musnad_units.jsonl`, which stays for the older stacks;
- `data/artifacts/routes_137/`: `item6_units_*_prod.jsonl` of the four Item-6 books (`037FBDC3FA9EEA26` Muwatta, `BF775C808490EE3A` Darimi, `9E8E8EDFE77BDFC6` Ibn Khuzayma, `35874320B2BA8889` Ibn Hibban),
  made from `data/texts/` by `round-151/make_units.py`. They replace the files of the same names in `skipped_136/`, `headings_134/`, `ordered_132/` and `data/units/`, which stay for the older stacks.
Graph staging: `collaboration/claude_inbox/round-130/README.md`. Binder run order: `round-124/README.md`, with the scripts above, or the three build scripts.

## Provenance kept beside the stack (`data/artifacts/`)

`fit_pass1_ent21_params.json` (`CA71AF7AF564DF3A`), `pass2_rank10_resolutions.jsonl`
(`4503217190EB4078`), `ilal_bound_ent4_e17.jsonl` (`C3DB8C03B2EF3D4E`: the ʿIlal cases bound by e17 on g6; e18, e20 and e21 give the same bytes;
stage it as `ilal_bound_ent4.jsonl`), `ilal_bound_ent4_g6.jsonl` (the same cases bound by e16).
