# Review 141 — Promotion of binder `e18` and page order to `data/canonical/` (decisions 130, 131)

**Reviewed:** `claude/promote-e18` @ `3360576` (parent `f182a73`; ancestor `claude/promote-e17` @ `b3c4ef2`)
**Reviewer:** Antigravity
**Brief:** `collaboration/claude_inbox/round-141/BRIEF.md`
**Scratch:** `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev141` (no tracked file changed; no permission blocked any check; stack not rebuilt)

## Verdict

**MERGE `claude/promote-e18` (`3360576`).**

- **Item 1 (canonical bytes):** PASS — `9/9` new canonical files byte-exact vs `SCRATCH/prom18`; `6/9` byte-exact vs `SCRATCH/e19b`, `3/9` fused JSONs have `0` non-timing diffs vs `e19b` (only `.summaries[*].seconds` differs); `8/8` unchanged canonical files byte-exact vs `claude/promote-e17`; `6/6` `data/artifacts/ordered_131/` files byte-exact vs both `prom18` and `e19b`.
- **Item 2 (archive):** PASS — `10/10` files in `data/artifacts/canonical_pre141/` (9 replaced + `MANIFEST.md`) byte-exact vs `claude/promote-e17:data/canonical/*`; exact partition.
- **Item 3 (MANIFEST & `build_e18.py`):** PASS — `21/21` hashes exact, staging table matches `build_e18.py` and scripts, strict `MANIFEST.md` staging smoke test (`fusion_v49e18`, `itemG_calibrate8`, `tirmidhi_validate_v62`) passes cleanly.
- **Item 4 (7 new scripts):** PASS — all `7/7` differ from predecessors only in prepended header and active filenames; `0` logic/constant changes, `0` stale active paths.
- **Item 5 (docs & stale `e17` scan):** PASS WITH 1 MINOR DOC NIT — every figure in `docs/BENCHMARKS.md`, `README.md`, `AGENTS.md`, and decisions `130`/`131` verified exact directly on `data/canonical/`; nothing calls `e17` the adopted stack. Non-blocking nit: `README.md:30-31` under Item A2 still cites `a2_labels_v5.jsonl` (`72,881`, review 135) instead of `a2_labels_v6.jsonl` (`73,136`, review 140).
- **Item 6 (regressions):** PASS — graph, narrator table, Pass-1, Pass-2, and Layer-3 byte-exact unchanged; all `CONTRIBUTING.md` and `docs/BENCHMARKS.md` regression cases verified directly on `data/canonical/`.

---

## 1. Nine New Canonical Files vs `SCRATCH/e19b` & `SCRATCH/prom18` (BRIEF item 1) — PASS

`data/canonical/` holds exactly `17` data files + `MANIFEST.md` (`0` extra, `0` missing, `0` `e17` leftovers). All `8` unchanged canonical files (`tahdhib_merged_v49ksc.jsonl`, `header_names_v2.jsonl`, `graph_v49g6.jsonl`, `graph_v49g6_edges.jsonl`, `fit_pass1_ent21_posteriors.json`, `pass2_delta_pair_rank10.jsonl`, `pass2_bt_rank5.json`, `layer3_edges_ent23.jsonl`) match `claude/promote-e17` (`b3c4ef2`) byte-for-byte.

| Canonical file | Bytes | SHA[:16] | vs `prom18` | vs `e19b` (`e17` name) |
|---|---:|---|---|---|
| `six_books_fused_v68.json` | 5,521,586 | `E583785CEE8EC1CA` | Byte-exact | **0 non-timing diffs** (`.summaries[0..4].seconds` only; `summaries[5].seconds` matched at `128.8`) |
| `musnad_ahmad_scored_v11.json` | 5,277,238 | `2B7DB261FE583988` | Byte-exact | **0 non-timing diffs** (`.summaries[0].seconds` `617.2` vs `601.8` only) |
| `item6_books_fused_v8.json` | 3,350,762 | `55F078AA3662DFEC` | Byte-exact | **0 non-timing diffs** (`.summaries[0..3].seconds` only) |
| `a2_labels_v6.jsonl` | 31,481,393 | `02980D485A93184C` | Byte-exact | **Byte-exact** (`a2_labels_v5.jsonl`) |
| `eleven_books_clusters_stem13.json` | 1,510,052 | `F54EADA517DBB468` | Byte-exact | **Byte-exact** (`eleven_books_clusters_stem12.json`) |
| `item7_cluster_units_v8.jsonl` | 29,261,676 | `29249CE0D877168E` | Byte-exact | **Byte-exact** (`item7_cluster_units_v7.jsonl`) |
| `eleven_books_clusters_fused_stem13.json` | 1,801,938 | `861C12E5098B096C` | Byte-exact | **Byte-exact** (`eleven_books_clusters_fused_stem12.json`) |
| `tahdhib_core_columns_v8.jsonl` | 11,285,568 | `FC0484DB490F826D` | Byte-exact | **Byte-exact** (`tahdhib_core_columns_v7.jsonl`) |
| `report_layer_intervals_v8.jsonl` | 1,770,296 | `FFB6C46772C37F55` | Byte-exact | **Byte-exact** (`report_layer_intervals_v7.jsonl`) |

- **`data/artifacts/ordered_131/` (`6/6` byte-exact vs BOTH `prom18` and `e19b`):** `abudawud.txt` (`44FF113B2578FD5B`), `bukhari.txt` (`52051896553CDFAA`), `ibnmajah.txt` (`85C8D6AE3AF1870C`), `musnad_units.jsonl` (`B3079D650E63600F`), `nasai.txt` (`39D8B80917ED51C8`), `tirmidhi.txt` (`2B1EEB1EFDC67C0B`).
- **`prom18` build hygiene:** all `*.err` logs are `0` bytes; all `16` staged scripts in `prom18` match `engine/*.py` byte-for-byte.

---

## 2. Archive `data/artifacts/canonical_pre141/` vs `claude/promote-e17` (BRIEF item 2) — PASS

Exact partition verified: `claude/promote-e17:data/canonical/` (`18` files) = `8` unchanged in `data/canonical/` + `9` replaced in `canonical_pre141/` + `MANIFEST.md`. Zero extra or missing files. All `10/10` files match `git cat-file blob claude/promote-e17:data/canonical/<file>` byte-for-byte:

- `MANIFEST.md` (`3E404CA6D18C8A00`, `5,265` B)
- `six_books_fused_v67.json` (`62B3676DC06D0C00`), `musnad_ahmad_scored_v10.json` (`3DA03EE4EFE204D3`), `item6_books_fused_v7.json` (`D0D7D266744FE5F6`)
- `a2_labels_v5.jsonl` (`EE176626B94F252E`), `eleven_books_clusters_stem12.json` (`0AF7C854A5DCF037`), `item7_cluster_units_v7.jsonl` (`3F0B3E86DB67397B`), `eleven_books_clusters_fused_stem12.json` (`27C7547208A0365E`), `tahdhib_core_columns_v7.jsonl` (`6D1153947FCDAF53`), `report_layer_intervals_v7.jsonl` (`568DC8EEC781F503`).

---

## 3. `MANIFEST.md` & `round-141/build_e18.py` (BRIEF item 3) — PASS

- **Hashes (`21/21` exact):** all `17` canonical table hashes + `data/artifacts/ordered_131/musnad_units.jsonl` (`B3079D650E63600F`) + `3` provenance hashes (`fit_pass1_ent21_params.json` `CA71AF7AF564DF3A`, `pass2_rank10_resolutions.jsonl` `4503217190EB4078`, `ilal_bound_ent4_e17.jsonl` `C3DB8C03B2EF3D4E`). `.gitattributes` keeps `data/** -text`.
- **Staging alignment (`MANIFEST.md` ↔ `build_e18.py` ↔ script opens):**
  - Canonical copies in `build_e18.py:11-13` match `MANIFEST.md:41-47` verbatim (`tahdhib_merged_v49ksc→v49ks`, `graph_v49g6→v49g2`, `fit_pass1_ent21→ent19`, `pass2_delta_pair_rank10→rank5b`, `layer3_edges_ent23→ent20h`, `header_names_v2` unchanged).
  - Artifact/unit copies in `build_e18.py:14-15` match `MANIFEST.md:52-59` (`tadlis_tiers_e4_flat.json`, `itemA_stub_audit.json`, `tirmidhi_grades.json`, `muslim.txt`, `item6_units_*_prod.jsonl`); `build_e18.py:29-31` regenerates the 5 Six-Books texts and `musnad_units.jsonl` via `page_order.py` + `musnad_segment2.py`.
- **Strict `MANIFEST.md` staging live smoke test (`rev141/stage_manifest`):**
  - `fusion_v49e18.py` loads cleanly (`ISM_ROWS: 1,638`), reads `ordered_131/bukhari.txt` (`u0 = '١'`), binds Bukhārī 1 to `[2863, 8883, 10949, 4732, 3895, 9186]` and Bukhārī 308 to `[8834, 4804, 8788, 9269, 8826]`.
  - `itemG_calibrate8.py` exits `0`: `7,557` rows, `|S50−fused|` med `0.0149`, width med `0.11` (`p90 0.172`), Tirmidhī AUC fused `0.71` (`S_50 0.709`).
  - `tirmidhi_validate_v62.py six_books_fused_v68.json` exits `0`: `n=2,263`, `ρ_fused=0.288`, `ρ_single=0.286`, `AUC=0.71` (`0.710`), strictly monotonic grades `0..5`.
- **Minor nits (non-blocking):**
  - `build_e18.py:18` copies `engine/six_books_fusion10.py` and `engine/musnad_segment.py`, neither of which is imported or run by any stage (`musnad_segment2.py` is standalone stdlib-only). Harmless.
  - `MANIFEST.md:57` says `made by page_order.py ahmad and engine/musnad_segment2.py` without spelling out the raw input path `data/texts/musnad_ahmad_raw.txt` (`build_e18.py:30` has it).

---

## 4. Diff of the Seven New Scripts (BRIEF item 4) — PASS

Line-by-line `unified_diff` against each predecessor confirms **only** the prepended 4-line docstring header and active filenames changed (`0` logic/constant edits, `0` stale active `e17`/`v67`/`v10`/`v7`/`v5`/`stem12` references in code):

- `item6_fusion7.py → item6_fusion8.py`: header + `fusion_v49e17→18`, `item6_books_fused_v7→v8`. (Minor boilerplate nit: header mentions "source texts in page order", though Item-6 texts were not reordered.)
- `a2_run5.py → a2_run6.py`: header + `fusion_v49e17→18`, `musnad_fusion13→14`, `v67→v68`, `v10→v11`, `v7→v8`, `a2_labels_v5→v6`, `a2_stats_v5→v6`.
- `cluster_stem12.py → cluster_stem13.py`: header + `fusion_v49e17→18`, `v67→v68`, `v10→v11`, `v7→v8`, `stem12→stem13`, `item7_cluster_units_v7→v8`.
- `cluster_fuse20.py → cluster_fuse21.py`: header + `fusion_v49e17→18`, `v67→v68`, `v10→v11`, `v7→v8`, `stem12→stem13` (in & out).
- `itemD_build7.py → itemD_build8.py`: header + `fusion_v49e17→18`, `v67→v68`, `v10→v11`, `v7→v8`, `tahdhib_core_columns_v7→v8`, `itemD_stats_v7→v8`.
- `itemG_mc7.py → itemG_mc8.py`: header + `fusion_v49e17→18`, `v67→v68`, `v10→v11`, `v7→v8`, `report_layer_intervals_v7→v8`.
- `itemG_calibrate7.py → itemG_calibrate8.py`: header + `report_layer_intervals_v7→v8`, `tahdhib_core_columns_v7→v8`.

---

## 5. Figures & Stale `e17` Reference Scan (BRIEF item 5) — PASS WITH 1 MINOR DOC NIT

All reported figures verified directly on `data/canonical/` vs `data/artifacts/canonical_pre141/`:

- **Scored corpora:** `61,390 → 62,637` (`+1,247` net = binder `+612/−48` + page order/sections `+895/−212`). Six Books `v68`: Bukhārī `6,304 / 0.285`, Muslim `4,681 / 0.284`, Abū Dāwūd `3,991 / 0.247`, Tirmidhī `3,580 / 0.214`, Nasāʾī `4,820 / 0.225`, Ibn Mājah `3,749 / 0.215`; Musnad `v11`: `22,009 / 0.289` (`501` clamps); Item-6 `v8`: `13,503` (`1,393 / 3,190 / 2,504 / 6,416`, unit-identical to `v7`). All exact.
- **`README.md:63` `"345 sections by their Companion (was 9)"`:** verified by running `musnad_fusion13.resolve_section` on `data/units/musnad_units.jsonl`: exactly `9` resolved sections (`2,331` units), matching Decision 131 L15 (Decision 131 L49's `14` is the *new* resolver on old headings). Exact.
- **Tirmidhī blind:** `n = 2,263`, `ρ_fused = 0.2875 (0.288)`, `AUC = 0.710`. Exact.
- **A2 labels (`73,136`):** `MARFU_MUSNAD 48,848`, `MARFU_HUKMAN 665`, `MARFU_MURSAL 414`, `MAWQUF 1,543`, `MAQTU 1,074`, `UNRESOLVED 20,592`. Exact.
- **Clusters `stem13`:** `5,809` clusters, `4,881` fused, `mean_gain = 0.0996 (+0.100)`, `3` negative gains (`46127, 65920, 47065`), Muttafaq `239` (fused median `0.4924`). Exact.
- **Item D v8 / Item G v8 / known faults:** Item D `5,092` core narrators, `62,637` rows, `gate_bad 0`; Item G `7,557` rows, `0` NaN, `0` inverted, `3` zero-width, med width `0.1097 (0.110)`, p90 `0.1719 (0.172)`; single-chain units scoring above `best_single` = `104`. All exact.
- **`AGENTS.md` and Decisions `130`/`131`:** updated cleanly (`fusion_v49e18.py`, `decisions 126–131`, `six_books_fused_v68.json`, promoted status, Review 138/140 cost fixes present).
- **Repo-wide scan for stale `e17` references:**
  - **Finding (non-blocking minor doc nit):** `README.md:30-31` (under Phase 4 → Item A2) still reads `` `a2_labels_v5.jsonl` labels 72,881 chained units ... (review 135) `` instead of `a2_labels_v6.jsonl` (`73,136` chained units, review 140).
  - Nothing else in the repository calls `e17` the adopted stack. (Earlier commit `5febbea` left `(decision 131, proposed)` in `engine/page_order.py:1` and `engine/musnad_segment2.py:1`, and `page_order.py:21` cites `musnad_segment.py`; out of scope for `3360576`, non-blocking.)

---

## 6. Regression Cases (`CONTRIBUTING.md` & `docs/BENCHMARKS.md`, BRIEF item 6) — PASS

All `8` upstream canonical files (table, headers, graph `g6` + edges, Pass-1 `ent21`, Pass-2 `rank10` + BT `rank5`, Layer-3 `ent23`) are byte-exact unchanged vs `claude/promote-e17`. Directly verified on `data/canonical/`:

1. **Sufyān b. Ḥusayn (`2156`) → al-Zuhrī (`9437`) Δ_mem:** `−0.622` (`sd 0.525`, `n_obs = 2`) in `pass2_delta_pair_rank10.jsonl`; Pass-1 global `mem = +0.508 ± 0.303`, `hon = +0.303 ± 0.848` (`n_obs = 8`, held-out Taqrīb `'ثقة في غير الزهري باتفاقهم'`). Holds.
2. **Qatāda b. Diʿāma (`2398`) neighbourhood:** `131` teachers / `107` students in `graph_v49g6.jsonl` (Hishām al-Dastawāʾī `6022`, Shuʿba `2432`, Saʿīd b. Abī ʿArūba `8861`, Hammām `6041` all present); `pass2_bt_rank5.json` `pi_scoped['2398']` (`87` entries) opens Hishām `+1.186`, Hammām `+0.882`, Saʿīd `+0.875`, Shuʿba `+0.706`. Holds.
3. **Maʿmar b. Rāshid (`5613`) → al-Zuhrī (`9437`):** `0` records in `pass2_delta_pair_rank10.jsonl` (his `−1.05` delta remains on al-Zuhrī's brother `3099`, `عبد الله بن مسلم بن عبيد الله بن عبد الله بن شهاب`). Holds.
4. **Pass-1 held-out Spearman vs Taqrīb:** `fit_pass1_ent21_posteriors.json` (`60DD93941350C435`) unchanged; direct check gives overall `0.602` (`n=3,811`), `n≥3` `0.667` (`n=1,981`), frozen cohort `0.726` (`n=1,427`; `0.728` on `n=1,391` `ent15` intersection from `E2b-121`, above the `0.708` gate); Subset B variance separation intact (`mem_sd` `0.746` vs Subset A `0.590`; `listing_only 0.900` vs `thin_explicit 0.704`). Holds.
5. **ʿIlal, Dāraquṭnī & binder golden:** verified `SCRATCH/dqg6E18b` and `SCRATCH/ilalg6E18b` have `100%` byte-exact input parity with `data/canonical/`, `data/artifacts/ilal_bound_ent4_e17.jsonl` (`C3DB8C03B2EF3D4E`), and `engine/fusion_v49e18.py` (`8F2B62828019A6AF`): Dāraquṭnī `79 / 78 / 79` of `92` (above `74/92` hard gate; `0` unassembled), ʿIlal `174/269` fully bound, Mode A frozen `38 / 73 / 52` of `106`, Mode B `51/88 = 0.58`, binder golden `48/50` (`fail 23, 47`). Holds.

STATUS: DONE
