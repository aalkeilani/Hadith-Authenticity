# Provenance: which script made which stored file

Task C3, 2026-12-24. This page says, for every file in `data/canonical` and
`data/units`, which script in `engine/` writes it, what that script reads, and
whether running the script again gives the stored file back.

Nothing in `data/` or `engine/` was changed. `docs/PIPELINE.md` describes an older
stage of the project (v33–v35) and does not cover these files.

## What to know first

1. **13 of the 14 canonical files have a script that writes them.** The exception is
   `pass2_delta_pair_rank5b.jsonl`, which was put together without one. It can be
   checked: 169 of its 220 records are rank5's, and the other 51 are rank7's.
2. **Do not run `fusion_v49e11.py` in the data folder.** It writes the same file
   name as `fusion_v49e10.py`, `six_books_fused_v61.json`, but gives other results.
   The stored scores come from **e10**: 900 of 900 sampled units match in chains and
   score. With e11, 294 of 900 keep their chains and 406 keep their score. This answers
   a question left open in K9 (`docs/proposals/bukhari/shuba_report.md`), which tried e11.
3. **The stored cluster list is one of many possible results.** `cluster_stem6.py`
   settles ties by Python's set order, which changes on every run. Eight runs gave
   3,664 to 3,695 clusters (stored: 3,666) and 15 to 17 that join Bukhari and Muslim
   (stored: 15). 3,383 clusters appeared in all eight. R9 first saw this; its proposed
   list has no such choice.
4. **The graph has the same weakness, on a small scale.** Two runs of
   `graph_rebuild_g8.py` gave 88,417 and 88,420 edges (stored: 88,405). They lacked 39
   and 48 of the stored edges and had 51 and 63 others.
5. **Refitting the narrators does not give the stored memory values.** See
   [The fit](#the-fit).
6. **The four Item 6 parsers in `engine/` have been edited since the stored units were
   made.** See [The Item 6 units](#the-item-6-units).

## data/canonical

«Inherited» lists files read by another script that the writer loads to borrow its
functions. An input is counted as inherited only if it is read when that script loads,
or by a function the writer calls.

<!-- canonical:start -->
| File | Written by | Reads directly | Inherited from the script it loads |
|---|---|---|---|
| `eleven_books_clusters_fused_stem6.json` | `cluster_fuse14.py` | `eleven_books_clusters_stem6.json`, `item6_books_fused.json`, `musnad_ahmad_scored_v4.json`, `six_books_fused_v61.json` | via `fusion_v49e10.py`: `fit_pass1_ent19_posteriors.json`, `graph_v49g2.jsonl`, `layer3_edges_ent20h.jsonl`, `pass2_delta_pair_rank5b.jsonl`, `tadlis_tiers_e4_flat.json`, `tahdhib_merged_v49ks.jsonl` |
| `eleven_books_clusters_stem6.json` | `cluster_stem6.py` | `item6_books_fused.json`, `item6_units_darimi_prod.jsonl`, `item6_units_ibn_hibban_prod.jsonl`, `item6_units_ibn_khuzayma_prod.jsonl`, `item6_units_muwatta_prod.jsonl`, `musnad_ahmad_scored_v4.json`, `musnad_units.jsonl`, `six_books_fused_v61.json`, `tahdhib_merged_v49ks.jsonl` | via `fusion_v49e9.py`: `abudawud.txt`, `bukhari.txt`, `fit_pass1_ent19_posteriors.json`, `graph_v49f.jsonl`, `ibnmajah.txt`, `layer3_edges_ent19b.jsonl`, `muslim.txt`, `nasai.txt`, `pass2_delta_pair_rank5b.jsonl`, `tadlis_tiers_e4_flat.json`, `tahdhib_merged_v49is.jsonl`, `tirmidhi.txt` |
| `fit_pass1_ent19_posteriors.json` | `fit_pass1_ent19.py` | `tahdhib_merged_v49is.jsonl` |  |
| `graph_v49g2.jsonl` | `graph_rebuild_g8.py` | `asm_c.txt`, `graph_v49f.jsonl`, `item5_pointer_audit_ge10.jsonl`, `musnad_ahmad_scored_v3.json`, `six_books_fused_v60.json`, `spans_c.json`, `tahdhib_merged_v49ks.jsonl` |  |
| `graph_v49g2_edges.jsonl` | `graph_rebuild_g8.py` | `asm_c.txt`, `graph_v49f.jsonl`, `item5_pointer_audit_ge10.jsonl`, `musnad_ahmad_scored_v3.json`, `six_books_fused_v60.json`, `spans_c.json`, `tahdhib_merged_v49ks.jsonl` |  |
| `item6_books_fused.json` | `item6_fusion.py` | `item6_units_darimi_prod.jsonl`, `item6_units_ibn_hibban_prod.jsonl`, `item6_units_ibn_khuzayma_prod.jsonl`, `item6_units_muwatta_prod.jsonl` | via `fusion_v49e10.py`: `fit_pass1_ent19_posteriors.json`, `graph_v49g2.jsonl`, `layer3_edges_ent20h.jsonl`, `pass2_delta_pair_rank5b.jsonl`, `tadlis_tiers_e4_flat.json`, `tahdhib_merged_v49ks.jsonl` |
| `layer3_edges_ent20h.jsonl` | `layer3_build_ent20h.py` | `fit_pass1_ent19_posteriors.json`, `graph_v49g2.jsonl`, `pass2_delta_pair_rank5b.jsonl`, `sama_e4.jsonl`, `tadlis_tiers_e4_flat.json`, `tahdhib_merged_v49ks.jsonl` |  |
| `musnad_ahmad_scored_v4.json` | `musnad_fusion7.py` | `musnad_units.jsonl` | via `fusion_v49e10.py`: `fit_pass1_ent19_posteriors.json`, `graph_v49g2.jsonl`, `layer3_edges_ent20h.jsonl`, `pass2_delta_pair_rank5b.jsonl`, `tadlis_tiers_e4_flat.json`, `tahdhib_merged_v49ks.jsonl` |
| `pass2_bt_rank5.json` | `bt_bind_rank5.py` | `bt_shard_1.jsonl`, `bt_shard_1_results.jsonl`, `bt_shard_2.jsonl`, `bt_shard_2_results.jsonl`, `bt_shard_3.jsonl`, `bt_shard_3_results.jsonl`, `bt_shard_4.jsonl`, `bt_shard_4_results.jsonl`, `bt_shard_5.jsonl`, `bt_shard_5_results.jsonl`, `bt_shard_6.jsonl`, `bt_shard_6_results.jsonl`, `bt_shard_7.jsonl`, `bt_shard_7_results.jsonl`, `bt_shard_8.jsonl`, `bt_shard_8_results.jsonl`, `graph_bleed_suspects2.json`, `graph_e3.jsonl`, `tahdhib_merged_v49e2_clean.jsonl` |  |
| `pass2_delta_pair_rank5b.jsonl` | **no script in `engine/`** | | |
| `report_layer_intervals.jsonl` | `itemG_mc.py` | `item6_books_fused.json`, `musnad_ahmad_scored_v4.json`, `six_books_fused_v61.json`, `tirmidhi_grades.json` | via `fusion_v49e10.py`: `fit_pass1_ent19_posteriors.json`, `graph_v49g2.jsonl`, `layer3_edges_ent20h.jsonl`, `pass2_delta_pair_rank5b.jsonl`, `tadlis_tiers_e4_flat.json`, `tahdhib_merged_v49ks.jsonl` |
| `six_books_fused_v61.json` | `fusion_v49e10.py` | `abudawud.txt`, `bukhari.txt`, `fit_pass1_ent19_posteriors.json`, `graph_v49g2.jsonl`, `ibnmajah.txt`, `layer3_edges_ent20h.jsonl`, `muslim.txt`, `nasai.txt`, `pass2_delta_pair_rank5b.jsonl`, `tadlis_tiers_e4_flat.json`, `tahdhib_merged_v49ks.jsonl`, `tirmidhi.txt` |  |
| `six_books_fused_v61.json` | `fusion_v49e11.py` | `abudawud.txt`, `bukhari.txt`, `fit_pass1_ent19_posteriors.json`, `graph_v49g2.jsonl`, `ibnmajah.txt`, `itemA_stub_audit.json`, `layer3_edges_ent20h.jsonl`, `muslim.txt`, `nasai.txt`, `pass2_delta_pair_rank5b.jsonl`, `tadlis_tiers_e4_flat.json`, `tahdhib_merged_v49ks.jsonl`, `tirmidhi.txt` |  |
| `tahdhib_core_columns.jsonl` | `itemD_build.py` | `item6_books_fused.json`, `musnad_ahmad_scored_v4.json`, `six_books_fused_v61.json` | via `fusion_v49e10.py`: `fit_pass1_ent19_posteriors.json`, `graph_v49g2.jsonl`, `layer3_edges_ent20h.jsonl`, `pass2_delta_pair_rank5b.jsonl`, `tadlis_tiers_e4_flat.json`, `tahdhib_merged_v49ks.jsonl` |
| `tahdhib_merged_v49ks.jsonl` | `tombstone_synth_dups.py` | `dup_audit2.jsonl`, `dup_tombstone_plan.json`, `tahdhib_merged_v49js.jsonl` |  |
<!-- canonical:end -->

`fusion_v49e10.py` is the script to read for `six_books_fused_v61.json`; see point 2.

## data/units

<!-- units:start -->
| File | Written by | Reads directly | Inherited from the script it loads |
|---|---|---|---|
| `item4_units.jsonl` | `cluster_stem2.py` | `musnad_ahmad_scored_v3.json`, `musnad_units.jsonl`, `six_books_fused_v60.json`, `tahdhib_merged_v49js.jsonl` | via `fusion_v49e9.py`: `abudawud.txt`, `bukhari.txt`, `fit_pass1_ent19_posteriors.json`, `graph_v49f.jsonl`, `ibnmajah.txt`, `layer3_edges_ent19b.jsonl`, `muslim.txt`, `nasai.txt`, `pass2_delta_pair_rank5b.jsonl`, `tadlis_tiers_e4_flat.json`, `tahdhib_merged_v49is.jsonl`, `tirmidhi.txt` |
| `item6_cluster_units.jsonl` | `cluster_stem3.py` | `item6_books_fused.json`, `item6_units_darimi_prod.jsonl`, `item6_units_ibn_hibban_prod.jsonl`, `item6_units_ibn_khuzayma_prod.jsonl`, `item6_units_muwatta_prod.jsonl`, `musnad_ahmad_scored_v4.json`, `musnad_units.jsonl`, `six_books_fused_v61.json`, `tahdhib_merged_v49ks.jsonl` | via `fusion_v49e9.py`: `abudawud.txt`, `bukhari.txt`, `fit_pass1_ent19_posteriors.json`, `graph_v49f.jsonl`, `ibnmajah.txt`, `layer3_edges_ent19b.jsonl`, `muslim.txt`, `nasai.txt`, `pass2_delta_pair_rank5b.jsonl`, `tadlis_tiers_e4_flat.json`, `tahdhib_merged_v49is.jsonl`, `tirmidhi.txt` |
| `item6_units_darimi.jsonl` | `ref_parse.py` | `darimi_raw.txt`, `ibn_hibban_raw.txt`, `ibn_khuzayma_raw.txt`, `muwatta_raw.txt` |  |
| `item6_units_darimi_prod.jsonl` | `parse_darimi.py` | `darimi_raw.txt` |  |
| `item6_units_ibn_hibban.jsonl` | `ref_parse.py` | `darimi_raw.txt`, `ibn_hibban_raw.txt`, `ibn_khuzayma_raw.txt`, `muwatta_raw.txt` |  |
| `item6_units_ibn_hibban_prod.jsonl` | `parse_ibn_hibban.py` | `ibn_hibban_raw.txt` |  |
| `item6_units_ibn_khuzayma.jsonl` | `ref_parse.py` | `darimi_raw.txt`, `ibn_hibban_raw.txt`, `ibn_khuzayma_raw.txt`, `muwatta_raw.txt` |  |
| `item6_units_ibn_khuzayma_prod.jsonl` | `parse_ibn_khuzayma.py` | `ibn_khuzayma_raw.txt` |  |
| `item6_units_muwatta.jsonl` | `ref_parse.py` | `darimi_raw.txt`, `ibn_hibban_raw.txt`, `ibn_khuzayma_raw.txt`, `muwatta_raw.txt` |  |
| `item6_units_muwatta_prod.jsonl` | `parse_muwatta.py` | `muwatta_raw.txt` |  |
| `item7_cluster_units.jsonl` | `cluster_stem4.py` | `item6_books_fused.json`, `item6_units_darimi_prod.jsonl`, `item6_units_ibn_hibban_prod.jsonl`, `item6_units_ibn_khuzayma_prod.jsonl`, `item6_units_muwatta_prod.jsonl`, `musnad_ahmad_scored_v4.json`, `musnad_units.jsonl`, `six_books_fused_v61.json`, `tahdhib_merged_v49ks.jsonl` | via `fusion_v49e9.py`: `abudawud.txt`, `bukhari.txt`, `fit_pass1_ent19_posteriors.json`, `graph_v49f.jsonl`, `ibnmajah.txt`, `layer3_edges_ent19b.jsonl`, `muslim.txt`, `nasai.txt`, `pass2_delta_pair_rank5b.jsonl`, `tadlis_tiers_e4_flat.json`, `tahdhib_merged_v49is.jsonl`, `tirmidhi.txt` |
| `item7_cluster_units_v0.jsonl` | `cluster_stem6.py` | `item6_books_fused.json`, `item6_units_darimi_prod.jsonl`, `item6_units_ibn_hibban_prod.jsonl`, `item6_units_ibn_khuzayma_prod.jsonl`, `item6_units_muwatta_prod.jsonl`, `musnad_ahmad_scored_v4.json`, `musnad_units.jsonl`, `six_books_fused_v61.json`, `tahdhib_merged_v49ks.jsonl` | via `fusion_v49e9.py`: `abudawud.txt`, `bukhari.txt`, `fit_pass1_ent19_posteriors.json`, `graph_v49f.jsonl`, `ibnmajah.txt`, `layer3_edges_ent19b.jsonl`, `muslim.txt`, `nasai.txt`, `pass2_delta_pair_rank5b.jsonl`, `tadlis_tiers_e4_flat.json`, `tahdhib_merged_v49is.jsonl`, `tirmidhi.txt` |
| `item7_cluster_units_v1.jsonl` | `cluster_stem5.py` | `item6_books_fused.json`, `item6_units_darimi_prod.jsonl`, `item6_units_ibn_hibban_prod.jsonl`, `item6_units_ibn_khuzayma_prod.jsonl`, `item6_units_muwatta_prod.jsonl`, `musnad_ahmad_scored_v4.json`, `musnad_units.jsonl`, `six_books_fused_v61.json`, `tahdhib_merged_v49ks.jsonl` | via `fusion_v49e9.py`: `abudawud.txt`, `bukhari.txt`, `fit_pass1_ent19_posteriors.json`, `graph_v49f.jsonl`, `ibnmajah.txt`, `layer3_edges_ent19b.jsonl`, `muslim.txt`, `nasai.txt`, `pass2_delta_pair_rank5b.jsonl`, `tadlis_tiers_e4_flat.json`, `tahdhib_merged_v49is.jsonl`, `tirmidhi.txt` |
| `matn_units.jsonl` | `matn_extract.py` | `six_books_clusters.json`, `six_books_fused_v49.json` | via `cluster_matn.py`: `abudawud.txt`, `bukhari.txt`, `fit_pass1_ent8_posteriors.json`, `graph_e3.jsonl`, `ibnmajah.txt`, `layer3_edges_ent7.jsonl`, `muslim.txt`, `nasai.txt`, `pass2_delta_pair_ent6.jsonl`, `tadlis_tiers_e2.json`, `tahdhib_merged_v44e_clean.jsonl`, `tirmidhi.txt` |
| `musnad_units.jsonl` | `musnad_segment.py` | `musnad_ahmad_raw.txt` | via `six_books_fusion10.py`: `fit_pass1_ent14_posteriors.json`, `graph_rank2.jsonl`, `layer3_edges_ent14.jsonl`, `pass2_delta_pair_rank4.jsonl`, `tadlis_tiers_e4_flat.json`, `tahdhib_merged_v49e1_clean.jsonl` |
<!-- units:end -->

`item7_cluster_units.jsonl` and `item7_cluster_units_v1.jsonl` are the same file.

## Does running the script give the stored file?

Each script ran on copies in a scratch folder with the stored inputs, on Windows with
Python 3.12, numpy 2.5.5 and scipy 1.18.1. «Same values» means every number agrees to
within 1e-9.

| Stored file | Script | Result |
|---|---|---|
| `tahdhib_merged_v49ks.jsonl` | `tombstone_synth_dups.py` | identical |
| `layer3_edges_ent20h.jsonl` | `layer3_build_ent20h.py` | identical |
| `pass2_bt_rank5.json` | `bt_bind_rank5.py` | identical |
| `tahdhib_core_columns.jsonl` | `itemD_build.py` | same values |
| `eleven_books_clusters_fused_stem6.json` | `cluster_fuse14.py` | same values |
| `six_books_fused_v61.json` | `fusion_v49e10.py` | sample: 900 of 900 units match |
| `six_books_fused_v61.json` | `fusion_v49e11.py` | **sample: 406 of 900 scores match** |
| `item6_books_fused.json` | `item6_fusion.py` (method) | sample: 526 of 526 units match |
| `musnad_ahmad_scored_v4.json` | `musnad_fusion7.py` (method) | sample: 150 of 150 units match |
| `report_layer_intervals.jsonl` | `itemG_mc.py` | sample: 658 of 658 units match (7,235 stored) |
| `graph_v49g2.jsonl`, `graph_v49g2_edges.jsonl` | `graph_rebuild_g8.py` | **depends on chance, slightly**: 39 to 48 of 88,405 edges missing in two runs |
| `eleven_books_clusters_stem6.json` | `cluster_stem6.py` | **depends on chance**: 3,535 to 3,557 of 3,666 clusters return |
| `fit_pass1_ent19_posteriors.json` | `fit_pass1_ent19.py` | **honesty identical, memory differs** |
| `matn_units.jsonl` | `matn_extract.py` | identical |
| `musnad_units.jsonl` | `musnad_segment.py` | identical |
| `item4_units.jsonl` | `cluster_stem2.py` | identical |
| `item6_cluster_units.jsonl` | `cluster_stem3.py` | identical |
| `item7_cluster_units.jsonl`, `_v0`, `_v1` | `cluster_stem4.py`, `6`, `5` | identical |
| `item6_units_<book>_prod.jsonl` (4 files) | `parse_<book>.py` | identical with the original settings, not with today's |
| `item6_units_darimi.jsonl`, `_muwatta` | `ref_parse.py` | identical |
| `item6_units_ibn_hibban.jsonl`, `_ibn_khuzayma` | `ref_parse.py` | **chains differ** in 2,931 and 2,309 units |

The samples are evenly spaced units, 150 for each book. For Item 6, units with no chain
are left out. The samples call the engine's own functions unit by unit; they do not
rerun the summaries at the top of each file. All results are in
`docs/proposals/provenance_replay.json`.

### The fit

- The stored posteriors are the same file, byte for byte, as
  `data/artifacts/fit_pass1_ent20ovr_posteriors.json`. The two scripts differ only in
  their input, and those inputs differ only in five narrators' death dates, which do
  not change the fit.
- Refitting gives the same honesty values for all 6,529 narrators. The memory mean
  differs for 5,592 of them: by 0.107 at the median and 0.716 at most. The order of
  narrators barely changes (rank correlation 0.987).
- A likely reason is in the model. The fit minimises a sum with the term `K · ln σ`,
  where σ is the spread of the critics' leniency. If every critic's leniency goes to
  zero, σ can shrink for ever and the sum falls without limit. Both fits report σ = 0.
  Where the optimiser stops then depends on its version, not on the data. That the
  version is the cause was not tested.
- The stored values are frozen and every later file uses them, so nothing is wrong
  today. Anyone who refits should first give σ a lower bound or a prior, and should not
  expect to get the stored values back.

### The Item 6 units

- The parsers in `engine/` now have `TERMINAL_GUARD = True` and add a field,
  `an_subject`. The stored units have neither.
- With the guard off, and `split_undashed=True` for Ibn Ḥibbān, all four files come
  back byte for byte once the added field is dropped (17,716 units). The plain command
  cuts Ibn Ḥibbān into 7,301 units instead of 7,699.
- With the guard on, the chains change in 18 units of Dārimī, 38 of Ibn Ḥibbān, 25 of
  Ibn Khuzayma and 29 of the Muwaṭṭaʾ. The stored scores do not include that change.

## Where the chain of scripts stops

Following each input back to its own writer reaches 106 files that no script in
`engine/` writes. Most are source texts or the results of language-model passes, which
no script can remake. These were made or changed by hand, or by a step that was not
kept, and the canonical files depend on them directly:

| File | What it is | Used by |
|---|---|---|
| `pass2_delta_pair_rank5b.jsonl` | rank5 with 51 records replaced from rank7 | Layer 3, all scoring |
| `tahdhib_merged_v49js.jsonl` | the same file as `tahdhib_merged_v49js_overrides_only.jsonl`: v49is with five narrators' dates corrected | the narrator table |
| `dup_tombstone_plan.json` | the 30 duplicate rows to retire | the narrator table |
| `sama_e4.jsonl`, `tadlis_tiers_e4_flat.json` | hearing records and tadlīs tiers | Layer 3, scoring |
| `asm_c.txt`, `spans_c.json` | the joined Tahdhīb text and the start of each entry | the graph |
| `graph_bleed_suspects2.json` | suspect graph rows | Bradley–Terry |

Three inputs further back are not in the repository at all: `asm.txt`,
`round8_critic_proposals.jsonl` and `round8_twin_candidates.tsv`. The scripts that read
them (`apply_sweep_final.py` among them) cannot run from a clone. `apply_sweep_final.py`
writes `tahdhib_merged_v49is.jsonl`, the input of the fit, which is itself stored.

Before the canonical step, many scripts share an output name (for example, seven
versions write `graph_v49g.jsonl`). For those, the name alone does not say which
version made the stored file. `docs/proposals/provenance_map.json` lists them under
`several_writers`.

## For Pax

Suggestions only; none has been applied.

1. Change the output name in `fusion_v49e11.py` before anyone runs it.
2. Sort the set before `min()` in `cluster_stem6.py`, and before the two smallest pools
   are taken in `graph_rebuild_g8.py`, so that both give the same result every time.
3. Give σ a floor or a prior before the next fit.
4. Keep the short script that builds the next `rank…b` file.

## Run it again

```bash
python tools/audits/provenance_map.py --write
python tools/audits/provenance_replay.py --work <scratch> --jobs 3 rows layer3 bt core
python tools/audits/provenance_sample.py --work <scratch> e10 six
python tools/audits/provenance_seeds.py --work <scratch>
```

The first needs only Python and Git. The others need numpy and scipy. The tables above
are written by the first command; `tests/test_provenance.py` fails if they fall behind.

## Not checked

- The scan reads names, not behaviour. 116 file openings in `engine/` have a name
  that cannot be read from the code; they are listed under `unresolved_opens`. Those of
  the scripts named in the two tables were read by hand.
- Only `engine/*.py` was scanned. The subfolders hold 324 older or tidied copies.
- Scoring all eleven books in full was not repeated, only the samples above.
- Scripts further back than the two tables were mapped but not run.
- Why `ref_parse.py` gives other chains for two books was not traced. Those two files
  are the draft versions; the scores use the `_prod` files.
