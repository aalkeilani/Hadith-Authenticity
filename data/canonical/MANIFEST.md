# data/canonical — the frozen stack: binder e20 on graph g6, source texts in page order (decisions 126–135)

Promotion of decision 135 (`collaboration/decisions/135-skipped-narrators.md`, with before/after counts), after rulings 147 and 148 and review 150: the binder reads the
narrators it used to skip or to lose at the end of a chain, in the Six Books and the Musnad. The Item-6 bodies without section headings (decision 134) enter the clusters
and labels with it. It changes eight files; the rest is the stack of decisions 130 to 133. The narrator table, graph g6, Pass-1, Pass-2 and Layer-3 are the files of the e16 stack.
The Item-6 books were scored through binder e18. The eight files it replaced are archived, byte for byte, in `data/artifacts/canonical_pre150/`, with their manifest;
older stacks are in `canonical_pre146/`, `canonical_pre143/`, `canonical_pre141/` (e17, decision 129), `canonical_pre135/`, `canonical_pre132/` and `canonical_pre124/`.
`collaboration/claude_inbox/round-150/build_e20_135.py` rebuilds those eight files from this repository; `round-143/build_e18_132.py` the Item-6 books
(at the commit of its own promotion, whose canonical files it reads).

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
| `six_books_fused_v70.json` | Six Books scores; Muslim rows also carry `unit`, `n_own`, `attached` | `engine/fusion_v49e20.py` | `A020BB9DFA882754` |
| `musnad_ahmad_scored_v12.json` | Musnad Aḥmad scores | `engine/musnad_fusion15.py` | `5FD1F4C3A40057F3` |
| `item6_books_fused_v9.json` | Muwaṭṭaʾ, Dārimī, Ibn Khuzayma, Ibn Ḥibbān scores | `engine/item6_fusion9.py` | `65FDBA0FF2370A69` |
| `a2_labels_v9.jsonl` | A2 terminal labels (MARFU_MUSNAD … UNRESOLVED), a column beside the score | `engine/a2_run9.py` + `a2_classify3.py` | `31BEF657D40941BC` |
| `eleven_books_clusters_stem16.json` | matn clusters (6,269), deterministic | `engine/cluster_stem16.py` | `00D5A26769FF55A3` |
| `item7_cluster_units_v11.jsonl` | per-unit stem signatures and Companion anchors | `engine/cluster_stem16.py` | `F78F5C0FB71B8BBD` |
| `eleven_books_clusters_fused_stem16.json` | cluster-level fused scores | `engine/cluster_fuse24.py` | `8D59209381583475` |
| `tahdhib_core_columns_v11.jsonl` | Item D core columns | `engine/itemD_build11.py` | `5BE77CFCA9ECB791` |
| `report_layer_intervals_v11.jsonl` | Item G Monte Carlo intervals (S_05 / S_50 / S_95) | `engine/itemG_mc11.py` | `DC2F9DD5BF23ABE1` |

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
| `six_books_fused_v70.json`, `musnad_ahmad_scored_v12.json`, `item6_books_fused_v9.json` | the same names for A2 (`a2_run9.py`), clusters, Item D and Item G |

Other inputs, from the repo:
- `data/artifacts/`: `tadlis_tiers_e4_flat.json`, `itemA_stub_audit.json`, `tirmidhi_grades.json`; also `fit_pass1_ent21_params.json`
  for `fit_pass2_rank9.py` and `sama_e4.jsonl` for `layer3_build_ent22.py`;
- `engine/`: `muslim_attach.py` beside `fusion_v49e20.py`, that binder beside `musnad_fusion15.py`, `stemmer.py` beside `cluster_stem16.py`, `tirmidhi_validate_v62.py` beside `itemG_calibrate11.py`;
- the Six Books texts in page order: `data/artifacts/ordered_131/{bukhari,abudawud,tirmidhi,nasai,ibnmajah}.txt`, made by `engine/page_order.py`
  from the files of the same name in `data/artifacts/`; `data/artifacts/muslim.txt` as it is;
- `data/artifacts/ordered_131/musnad_units.jsonl` (`B3079D650E63600F`), made from `data/texts/musnad_ahmad_raw.txt` by `page_order.py ahmad` and `engine/musnad_segment2.py`. It replaces
  `data/units/musnad_units.jsonl`, which stays for the older stacks;
- `data/artifacts/headings_134/`: `item6_units_*_prod.jsonl` of Muwaṭṭaʾ, Dārimī and Ibn Khuzayma without section headings (decision 134). They replace the files of the same names in `data/units/`, which stay for the older stacks;
- `data/artifacts/ordered_132/item6_units_ibn_hibban_prod.jsonl` (`4A3FC693984EB19D`), made from `data/texts/ibn_hibban_raw.txt` by `engine/page_order_hibban.py` and
  `parse_ibn_hibban.parse(text, True)`. It replaces the file of the same name in `data/units/`, which stays for the older stacks.
Graph staging: `collaboration/claude_inbox/round-130/README.md`. Binder run order: `round-124/README.md`, with the scripts above, or the three build scripts.

## Provenance kept beside the stack (`data/artifacts/`)

`fit_pass1_ent21_params.json` (`CA71AF7AF564DF3A`), `pass2_rank10_resolutions.jsonl`
(`4503217190EB4078`), `ilal_bound_ent4_e17.jsonl` (`C3DB8C03B2EF3D4E`: the ʿIlal cases bound by e17 on g6; e18 gives the same bytes;
stage it as `ilal_bound_ent4.jsonl`), `ilal_bound_ent4_g6.jsonl` (the same cases bound by e16).
