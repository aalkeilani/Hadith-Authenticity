# Second-Reader Review: Round 124c Promotion (`0d26d2e`, `30b56fb`)

Reviewer: Antigravity (design judge, second reader). Branch: `claude/eager-archimedes-ybwww8`, head `30b56fb`. Date: 2026-12-17.

## Verdict

**ACCEPT FOR MERGE (PR #1).** Commits `0d26d2e` (`.gitattributes`) and `30b56fb` (rescore `e14` stack promotion to `data/canonical/`, guard-on `data/units/`, provenance in `data/artifacts/`, `canonical_pre124/` archive, doc updates) satisfy every condition of Rulings `124` and `124b`. Zero `🔴 bug` or `🟡 risk` findings.

---

## Independent Verification

1. **`.gitattributes` (`0d26d2e`) & script/parser determinism:**
   - `.gitattributes`: `* text=auto eol=lf`, `data/** -text`, `library/Hadith_Library_Catalog.csv -text`.
   - All **`18/18`** round-124 scripts (10 `e13` + 8 `e14`) match their recorded SHA-256 hashes in `collaboration/claude_inbox/round-124/README.md` byte-for-byte after checkout.
   - All **`4/4`** Item-6 parsers (`parse_muwatta.py`, `parse_darimi.py`, `parse_ibn_khuzayma.py`, `parse_ibn_hibban.py(split_undashed=True)`) produce identical unit lists on LF vs CRLF input (`1,893 / 3,565 / 4,559 / 7,699` units), and `prod_state.py` reproduces all 4 promoted `data/units/item6_units_*_prod.jsonl` files byte-for-byte.
2. **`data/canonical/` inventory & hashes (`16/16` exact match):**
   - Present: `16` data files + `MANIFEST.md` (`17` files total; `0` extra, `0` missing).
   - Every SHA-256 matches `data/canonical/MANIFEST.md` and Rulings `124` / `124b`:
     - Stack (`6` + unchanged `pass2_bt_rank5`): `tahdhib_merged_v49ksc.jsonl` (`E5493CCE6E50253D`), `graph_v49g4.jsonl` (`2A9AFDB6F7782717`), `graph_v49g4_edges.jsonl` (`A8724B61F814CB1A`), `fit_pass1_ent21_posteriors.json` (`60DD93941350C435`), `pass2_delta_pair_rank9.jsonl` (`0B4787F2D0ED3EE6`), `pass2_bt_rank5.json` (`803494F5EFC3782F`), `layer3_edges_ent22.jsonl` (`F417BD28650879D7`).
     - `e14` outputs (`8`) + A2 (`1`): `six_books_fused_v64.json` (`992ABE3B527725A8`), `musnad_ahmad_scored_v7.json` (`9DD407F5CC0F11CE`), `item6_books_fused_v4.json` (`D34F5AFB2AF79CF2`), `a2_labels_v2.jsonl` (`087B72DDBCE43C71`), `eleven_books_clusters_stem9.json` (`FE774EA7C78C5272`), `item7_cluster_units_v4.jsonl` (`DF7DE513561F62C2`), `eleven_books_clusters_fused_stem9.json` (`E34332127C45E3B7`), `tahdhib_core_columns_v4.jsonl` (`7F735B99D58B6168`), `report_layer_intervals_v4.jsonl` (`9304F0432446D39E`).
3. **`data/units/` & `data/artifacts/` companions (`7/7` exact match + `13/13` archived):**
   - Guard-on `data/units/item6_units_*_prod.jsonl`: `muwatta` (`C0908F1B388BADB3`), `darimi` (`AF5AD10432099253`), `ibn_khuzayma` (`E618390CA4ECF937`), `ibn_hibban` (`646AAD3F6CB4FA0B`) — all 4 match.
   - Provenance in `data/artifacts/`: `fit_pass1_ent21_params.json` (`CA71AF7AF564DF3A`), `pass2_rank9_resolutions.jsonl` (`C93013A604AB15DA`), `ilal_bound_ent4.jsonl` (`E13F31E0BCF0B258`) — all 3 match.
   - Archive `data/artifacts/canonical_pre124/`: all `13` replaced canonical files moved cleanly via `git mv` (`README.md` accurate).
   - All companion inputs named in `data/canonical/MANIFEST.md` (`data/artifacts/{bukhari,muslim,abudawud,tirmidhi,nasai,ibnmajah}.txt`, `tadlis_tiers_e4_flat.json`, `itemA_stub_audit.json`, `tirmidhi_grades.json`) verified present.
4. **Before / after counts (`decision 124` section `Promotion`, `README.md`, `AGENTS.md`, `docs/BENCHMARKS.md`):**
   - Independently recounted directly from `data/artifacts/canonical_pre124/` and `data/canonical/`:
     - Narrator rows `11,047 -> 11,047`; graph rows `11,047 -> 11,047`; graph edges `88,405 -> 69,030`; Pass-1 `6,529 -> 6,458`; Pass-2 pairs `220 -> 208`; `pass2_bt_rank5` `4` entries; Layer-3 `88,697 -> 69,305`.
     - Scored units: Six Books `25,477 -> 26,491` (`bukhari 5,834/0.358 -> 6,318/0.264`, `muslim 3,649/0.542 -> 4,376/0.255`, `abudawud 4,045/0.273 -> 3,808/0.223`, `tirmidhi 3,603/0.268 -> 3,509/0.191`, `nasai 4,588/0.259 -> 4,767/0.210`, `ibnmajah 3,758/0.250 -> 3,713/0.178`); Musnad `21,999/0.360 -> 21,603/0.263`; Item-6 `13,366 -> 13,494` (`muwatta 1,403/0.348 -> 1,406/0.527`, `darimi 3,196/0.248 -> 3,201/0.248`, `ibn_khuzayma 2,455/0.205 -> 2,503/0.213`, `ibn_hibban 6,312/0.110 -> 6,384/0.114`); grand total `60,842 -> 61,588`.
     - Clusters `3,666 -> 5,091`; fused `2,898 -> 4,348`; Item D `60,842 -> 61,588`; Item G `7,235 -> 7,489`; `item7_cluster_units_v4` `76,145`; `a2_labels_v2` `72,881`; `data/units/` `1,893 / 3,565 / 4,559 / 7,699`.
   - Every count in `decision 124`, `README.md`, `AGENTS.md`, and `docs/BENCHMARKS.md` matches.
5. **Canonical staging rebuild test (from `data/canonical/MANIFEST.md` staging map):**
   - Staged `tahdhib_merged_v49ksc.jsonl -> tahdhib_merged_v49ks.jsonl`, `graph_v49g4.jsonl -> graph_v49g2.jsonl`, `fit_pass1_ent21_posteriors.json -> fit_pass1_ent19_posteriors.json`, `pass2_delta_pair_rank9.jsonl -> pass2_delta_pair_rank5b.jsonl`, `layer3_edges_ent22.jsonl -> layer3_edges_ent20h.jsonl`, plus `data/artifacts/{tadlis_tiers_e4_flat.json, itemA_stub_audit.json, ibnmajah.txt}` into a clean scratch directory.
   - Ran `python engine/fusion_v49e14.py ibnmajah` (`154.2s`, `rc=0`, `3,713` scored, `p50 0.178`).
   - Result: `units['ibnmajah']` and `summaries` (excl. `seconds`) are **`100%` identical** to `data/canonical/six_books_fused_v64.json`.

---

## Findings

No `🔴 bug` or `🟡 risk` findings. Two non-blocking nits:

1. 🔵 nit: `README.md:82-96`: Bottom sections ("How work is verified", "Working copies") still describe the old Pax/Gemini workflow and "Pax's machine" (pre-existing; out of promotion scope, clean up in a doc pass later).
2. 🔵 nit: Untracked local scratch directory `data/artifacts/rescore_e13/` remains on disk from the pre-promotion staging step (untracked, does not enter the PR; safe to delete once PR #1 merges).

STATUS: DONE
