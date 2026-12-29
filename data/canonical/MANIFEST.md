# data/canonical — the frozen stack: binder e22 on graph g6, source texts in page order (decisions 126–139)

Promotion of decision 139 (`collaboration/decisions/139-rating-by-uid.md`, with before/after counts), under review 155: every narrator is rated by his own row, and the recovered rows keep only the critics' verdicts
that are said of them. Chains, labels and matn clusters are those of decision 138; graph g6 and `header_names_v2.jsonl` are unchanged. Thirteen files have a new name; `a2_labels_v13.jsonl` and `eleven_books_clusters_stem20.json` have the bytes of the ones before.
The files replaced are archived, byte for byte, in `data/artifacts/canonical_pre155/`, with their manifest; older stacks are in `canonical_pre154/`, `canonical_pre153/`, `canonical_pre151/`, `canonical_pre150/`,
`canonical_pre146/`, `canonical_pre143/`, `canonical_pre141/` (e17, decision 129), `canonical_pre135/`, `canonical_pre132/` and `canonical_pre124/`.
`collaboration/claude_inbox/round-155/build_139.py` rebuilds all thirteen from this repository.

Scores are evidence-weighted estimates with intervals, not rulings.

## Files

| file | what | built by | sha256 (first 16) |
|---|---|---|---|
| `tahdhib_merged_v49kt.jsonl` | narrator table (11,047 rows; uid = row); verdicts of the recovered rows matched to the man, `same_man` | `engine/synth_verdicts.py` on v49ksc (decision 139) | `17AD218DD42B2DD7` |
| `header_names_v2.jsonl` | names the 120-character header cut lost (260 rows), read by the binder | `engine/header_names2.py` (decision 129) | `00C1F58E6FA6C1A5` |
| `graph_v49g6.jsonl` | transmission graph g6 (one row per narrator) | `engine/graph_rebuild_g12.py` (decision 128) | `32986B2B1F06A942` |
| `graph_v49g6_edges.jsonl` | g6 edge list (71,904 edges) | `engine/graph_rebuild_g12.py` (decision 128) | `BD1ACFC1F6EA3DCF` |
| `fit_pass1_ent22_posteriors.json` | Pass-1 posteriors, ent22; each record carries `uid` | `engine/fit_pass1_ent22.py` | `2B271E1152E37791` |
| `pass2_delta_pair_rank11.jsonl` | Pass-2 pair deltas, rank11 | `engine/fit_pass2_rank11.py` on g6 | `D73C52DF1A2273EE` |
| `pass2_bt_rank5.json` | Pass-2 Bradley-Terry comparatives; unchanged | pre-124 stack | `803494F5EFC3782F` |
| `layer3_edges_ent24.jsonl` | Layer-3 P_link edges, ent24 | `engine/layer3_build_ent24.py` on g6 | `01D209BB28FD24A2` |
| `six_books_fused_v72.json` | Six Books scores; Muslim rows also carry `unit`, `n_own`, `attached` | `engine/fusion_v49e22.py` | `B06FB94047D966AE` |
| `musnad_ahmad_scored_v14.json` | Musnad Aḥmad scores | `engine/musnad_fusion17.py` | `5B127CA0098253C6` |
| `item6_books_fused_v13.json` | Muwaṭṭaʾ, Dārimī, Ibn Khuzayma, Ibn Ḥibbān scores | `engine/item6_fusion13.py` | `F4A02B60490801C7` |
| `a2_labels_v13.jsonl` | A2 terminal labels (MARFU_MUSNAD … UNRESOLVED), a column beside the score | `engine/a2_run13.py` + `a2_classify3.py` | `AF3F7FFA66B62B7D` |
| `eleven_books_clusters_stem20.json` | matn clusters (6,848), deterministic | `engine/cluster_stem20.py` | `5E53CBC87260E65E` |
| `item7_cluster_units_v15.jsonl` | per-unit stem signatures and Companion anchors | `engine/cluster_stem20.py` | `77D085068E39806A` |
| `eleven_books_clusters_fused_stem20.json` | cluster-level fused scores | `engine/cluster_fuse28.py` | `3657642563F807C4` |
| `tahdhib_core_columns_v15.jsonl` | Item D core columns | `engine/itemD_build15.py` | `E7748AF31E6117AA` |
| `report_layer_intervals_v15.jsonl` | Item G Monte Carlo intervals (S_05 / S_50 / S_95) | `engine/itemG_mc15.py` | `86709DDE3407F28D` |

The hashes are of the bytes as stored. `.gitattributes` keeps `data/**` free of end-of-line
conversion, so a checkout gives the same hashes.

## Staging: the names the scripts open

The scripts open fixed filenames in their working directory, often older ones. Copy each canonical
file into a scratch directory under the name the script opens. Never run a script inside
`data/canonical/`.

| canonical file | staged as |
|---|---|
| `tahdhib_merged_v49kt.jsonl` | `tahdhib_merged_v49ks.jsonl` for the binder and the scripts after it; the same name for Pass 1, Pass 2 and Layer 3 |
| `graph_v49g6.jsonl` | `graph_v49g2.jsonl` for the binder; the same name for Pass 2 and Layer 3 |
| `fit_pass1_ent22_posteriors.json` | `fit_pass1_ent19_posteriors.json` for the binder; the same name for Pass 2 and Layer 3 |
| `pass2_delta_pair_rank11.jsonl` | `pass2_delta_pair_rank5b.jsonl` for the binder; the same name for Layer 3 |
| `layer3_edges_ent24.jsonl` | `layer3_edges_ent20h.jsonl` |
| `header_names_v2.jsonl` | the same name for the binder |
| `six_books_fused_v72.json`, `musnad_ahmad_scored_v14.json`, `item6_books_fused_v13.json` | the same names for A2 (`a2_run13.py`), clusters, Item D and Item G |

Other inputs, from the repo:
- `data/artifacts/`: `tadlis_tiers_e4_flat.json`, `itemA_stub_audit.json`, `tirmidhi_grades.json`; also `fit_pass1_ent22_params.json`
  for `fit_pass2_rank11.py` and `sama_e4.jsonl` for `layer3_build_ent24.py`;
- `engine/`: `muslim_attach.py` beside `fusion_v49e22.py`, that binder beside `musnad_fusion17.py`, `stemmer.py` beside `cluster_stem20.py`, `tirmidhi_validate_v62.py` beside `itemG_calibrate15.py`;
- the Six Books texts in page order: `data/artifacts/ordered_131/{bukhari,abudawud,tirmidhi,nasai,ibnmajah}.txt`, made by `engine/page_order.py`
  from the files of the same name in `data/artifacts/`; `data/artifacts/muslim.txt` as it is;
- `data/artifacts/ordered_131/musnad_units.jsonl` (`B3079D650E63600F`), made from `data/texts/musnad_ahmad_raw.txt` by `page_order.py ahmad` and `engine/musnad_segment2.py`. It replaces
  `data/units/musnad_units.jsonl`, which stays for the older stacks;
- `data/artifacts/routes_137/`: `item6_units_*_prod.jsonl` of the four Item-6 books (`037FBDC3FA9EEA26` Muwatta, `BF775C808490EE3A` Darimi, `9E8E8EDFE77BDFC6` Ibn Khuzayma, `35874320B2BA8889` Ibn Hibban),
  made from `data/texts/` by `round-151/make_units.py`. They replace the files of the same names in `skipped_136/`, `headings_134/`, `ordered_132/` and `data/units/`, which stay for the older stacks.
Graph staging: `collaboration/claude_inbox/round-130/README.md`. Binder run order: `round-124/README.md`, with the scripts above, or the three build scripts.

## Provenance kept beside the stack (`data/artifacts/`)

`fit_pass1_ent22_params.json` (`5038216B98A601A1`), `pass2_rank11_resolutions.jsonl`
(`4503217190EB4078`), `synth_verdicts_kept.jsonl` (`1E978D85417C2F9C`: every critic's entry looked at for a recovered row, with the reason), `ilal_bound_ent4_e17.jsonl` (`C3DB8C03B2EF3D4E`: the ʿIlal cases bound by e17 on g6; e18, e20 and e21 give the same bytes;
stage it as `ilal_bound_ent4.jsonl`), `ilal_bound_ent4_g6.jsonl` (the same cases bound by e16).
