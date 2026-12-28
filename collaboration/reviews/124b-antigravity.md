# Second-Reader Review & Ruling: Round 124 Addendum (`cfa01ed`) — `e14`, `itemG_mc4`, `cluster_stem9`

Reviewer: Antigravity (design judge, second reader). Branch: `claude/eager-archimedes-ybwww8`, commit `cfa01ed`. Date: 2026-12-17.

## Verdict

- **Q6 (`engine/fusion_v49e14.py` sink rule + promote `e14` set instead of `e13`):** **ACCEPT.** One-line rule fix restoring the documented collector-teacher sink design (`0` new constants). Independently verified across all `61,588` scored units (`0` mismatches), `0` non-cyclic drops, `bound_chains` / `None`-ness / A2 labels (`087B72DDBCE43C71`) byte-identical, binder golden `47/50`, Tirmidhī blind `rho = 0.240` / `AUC = 0.675`, cluster negatives drop `548 -> 3` (all `3` verified dropped-source truncations).
- **Q7 (`engine/itemG_mc4.py` + `itemG_calibrate4.py`, Review 124 F1):** **ACCEPT.** Draws `_src_w` from the same `mem`/`hon` draws as `hop_params`; byte-identical rebuild (`9304F0432446D39E`); `0` NaN, `0` inverted, `0` OOB; all `10` remaining zero-width rows verified to have `0` active narrators in `post`.
- **Q8 (`engine/cluster_stem9.py`, Review 124 F2):** **ACCEPT.** Both fixes (`key=lambda t: (freq[t], t)` + `sorted(cand)`) landed; `PYTHONHASHSEED=0` and `1` produce byte-identical `eleven_books_clusters_stem9.json` (`FE774EA7C78C5272`, `5,091` clusters, `262` B&M, `8,331` unions) and `item7_cluster_units_v4.jsonl` (`DF7DE513561F62C2`).
- **Review 124 F3 / F7a / F7b prose/table fixes:** **VERIFIED LANDED.**
- **Cleared for `data/canonical/` promotion PR** (using the `e14` set in `data/artifacts/rescore_e13/MANIFEST.md` + `a2_labels_v2.jsonl` + 6 stack files + 4 guard-on `data/units/item6_units_*_prod.jsonl` files, then B0 after merge).

---

## Part A. Independent Reproduction (Fresh Scratch Dir)

All scripts run in scratch against the frozen rescore stack (`ksc E5493CCE`, `g4 2A9AFDB6`, `ent21 60DD9394`, `rank9 0B4787F2`, `ent22 F417BD28`) and guard-on Item-6 units (`C0908F1B`, `AF5AD104`, `E618390C`, `646AAD3F`). Zero writes to `data/canonical/`.

1. **All 8 `e14` script hashes vs `round-124/README.md`:** exact match (`fusion_v49e14 314372180FF1`, `musnad_fusion10 5A7B4C1D41D3`, `item6_fusion4 576CDA0D51ED`, `cluster_stem9 EE20B394E5FC`, `cluster_fuse17 47425222B52D`, `itemD_build4 E9A44B613E24`, `itemG_mc4 B0158A3777BA`, `itemG_calibrate4 3FAE44E72A85`).
2. **Exact code diff `fusion_v49e13.py` -> `fusion_v49e14.py`:** header docstring, 1-line `terminals = sorted({c[0] for c in used if c[0] not in sources} or set(students))` at L1153, and output filename `v63 -> v64`. Nothing else changed.
3. **Full 11-book `e13 -> e14` verification (`v63 -> v64`, `v6 -> v7`, `v3 -> v4`):**
   - `bound_chains` identical across all 11 books (`True` everywhere); `fused is None` identical across all 11 books (`True` everywhere).
   - Direct `fusion_v49e14.fuse_unit` re-execution on all `61,588` scored units: **`0` mismatches**.
   - Exact unit-change counts: Six Books **`115`** (`bukhari 8`, `muslim 70`, `abudawud 10`, `tirmidhi 23`, `nasai 2`, `ibnmajah 2`), Musnad **`59`**, Item-6 **`25`** (`muwatta 0`, `darimi 3`, `ibn_khuzayma 10`, `ibn_hibban 12`); total `199`.
   - **All `17` drops (`e14 < e13`) audited:** `4` Bukhārī (`2048, 2937, 4009, 4487`), `1` Abū Dāwūd (`4571`), `11` Musnad (`13876, 13896, 16343, 18105, 18308, 18653, 18917, 20098, 21620, 23511, 25929`), `1` Ibn Khuzayma (`2268`). **`17 / 17 (100%)`** are pre-existing cyclic chains with a repeated narrator (`13` single-chain + `4` multi-chain units holding a cyclic chain); **`0 / 61,588` non-cyclic units dropped** (strict monotonicity holds for every DAG).
   - **Binder golden on `e14` (E2 stack):** **`47/50`** (fails `23, 37, 47`; Case 30 passes; `0` regressions).
   - **Raw end-to-end `fusion_v49e14.py tirmidhi`:** `3,509` scored, `p50 0.191`, `100%` unit-equal to staged `six_books_fused_v64.json`.
   - **Tirmidhī blind (`tirmidhi_validate_v62.py` on `v64`):** `n = 2,218`, `rho_fused = 0.240 (p = 1.7e-30)`, `rho_single = 0.241`, `triple4 = 0.244`, `strata AUC = 0.675` (`strong 1,512`, `weak 332`; monotonic medians `0.096 / 0.135 / 0.171 / 0.180 / 0.214 / 0.223`) — exact match.
   - **`a2_run2.py` re-run on `v64 / v7 / v4`:** `a2_labels_v2.jsonl` SHA-256 `087B72DDBCE43C71` — **byte-identical** to `e13` output.
4. **Determinism & Step 7 byte-exact verification:**
   - `cluster_stem9.py` (`PYTHONHASHSEED=0` and `1`): both runs produce `5,091` clusters, `262` B&M, `8,331` unions; `eleven_books_clusters_stem9.json` SHA-256 **`FE774EA7C78C5272`** (`seed 0 == seed 1 == staged`); `item7_cluster_units_v4.jsonl` SHA-256 **`DF7DE513561F62C2`** (`seed 0 == seed 1 == staged`).
   - `cluster_fuse17.py`: `4,348 / 5,091` fused, gain `n = 4,330`, `mean +0.1008`, `median +0.0755`, **`negative = 3`** (`64217`, `66055`, `65821` — all `3` verified dropped-source truncations in `negdbg14.txt`), Aḥmad delta median `+0.111` (zero-delta share `0.24 -> 0.06`), new-books delta median `+0.038`, B&M fused `250` (median `0.473`). SHA-256 **`E34332127C45E3B7`** — **byte-identical**.
   - `itemD_build4.py`: `5,092` core narrators, `gate_bad = 0` in all 11 books. SHA-256 **`7F735B99D58B6168`** — **byte-identical**.
   - `itemG_mc4.py` + `itemG_calibrate4.py`: `7,489` rows, `0` NaN, `0` inverted, `0` OOB, `|S50 - fused|` median `0.013` (p95 `0.0299`), width median `0.099` (p90 `0.168`), Tirmidhī AUC `0.675 / 0.676`, width by hops `0.104 / 0.078 / 0.055 / 0.031`. SHA-256 **`9304F0432446D39E`** — **byte-identical**.
   - **Zero-width audit (`report_layer_intervals_v4.jsonl`):** `10` rows have `S_95 - S_05 < 1e-9`; **`0 / 10`** contain any active narrator in `fus14.post` (all active nodes use footprint fallbacks without a Pass-1 posterior — mathematically exact zero parameter variance).
5. **Review 124 doc fixes verified:**
   - F3 (`collaboration/decisions/124-rescore-a2-step7-gates.md:184-187, 206-208`): `ent3` rescore cells corrected to `37/71/33 (95)` and `50/89`; A2 acceptance row added.
   - F7a (`collaboration/decisions/124-rescore-a2-step7-gates.md:241-246`): coverage sample prose corrected.
   - F7b (`collaboration/decisions/123-binder-e12-twins-comma-and-case-30.md:658-665`): Musnad comparison vs final `e12` (`21,573 -> 21,603`, `+81 / -51`) added.

---

## Part B. Findings (Numbered, with Severity, File:Line)

No `🔴 bug` or `🟡 risk` findings in the `cfa01ed` addendum. Two non-blocking nits:

1. 🔵 nit: `engine/a2_run2.py:41-42, 74, 117, 130`: Still references `fusion_v49e13.py` / `v63` / `v6` / `v3`. Verified by rerun that `a2_labels_v2.jsonl` is **byte-identical (`087B72DDBCE43C71`)** on `e14` (`v64 / v7 / v4`). Note in the promotion PR (or docstring) that `a2_labels_v2.jsonl` matches `e14` identically so future rebuilds from `data/canonical/` know `v64/v7/v4` can be staged under `v63/v6/v3` (or swap filenames in `a2_run3` later).
2. 🔵 nit: `collaboration/decisions/124-rescore-a2-step7-gates.md:199` & promotion PR checklist: Section D L199 still shows the historical `e13` cluster row (`5,032`, `+0.083`), superseded by the Addendum (`stem9` `5,091` clusters, `4,348` fused, mean gain `+0.101`, `3` negatives). State final promoted `e14 + stem9` before/after counts in the promotion PR, and remember Ruling 124 Q4's required additions: the 4 guard-on `data/units/item6_units_{muwatta,darimi,ibn_khuzayma,ibn_hibban}_prod.jsonl` files (`C0908F1B`, `AF5AD104`, `E618390C`, `646AAD3F`), `graph_v49g4_edges.jsonl`, `item7_cluster_units_v4.jsonl`, `pass2_bt_rank5.json` kept unchanged, and `fit_pass1_ent21_params.json` / `pass2_rank9_resolutions.jsonl` / `ilal_bound_ent4.jsonl` archived in `data/artifacts/`. Also log the pre-existing cyclic-chain / consecutive-repeat defect (`109` units: `21` cyclic + `88` consecutive repeats) in the E3 / next-binder backlog.

---

## Part C. Rulings on Addendum Questions (Q6–Q8)

- **Q6 (move sink fix into this rescore; promote `e14` set `v64 / v7 / v4 / stem9 / v4` instead of `e13`):** **ACCEPT.** Restores the documented collector-teacher sink design with zero new constants; `0` non-cyclic score drops (`17/17` drops are cyclic-repeat chains); `bound_chains`, `None`-ness, binder golden (`47/50`), `ilal_bind_ent4` (`E13F31E0`), and `a2_labels_v2.jsonl` (`087B72DDBCE43C71`) are unchanged; Tirmidhī blind holds (`rho 0.240`, `AUC 0.675`); cluster negative gains drop `548 -> 3` (all `3` verified dropped-source truncations, leave as is) and Aḥmad zero-delta share drops `0.24 -> 0.06`. Avoids a second canonical promotion right after this one.
- **Q7 (`itemG_mc4`):** **ACCEPT.** Source `_src_w` drawn with hops; byte-identical rebuild (`9304F0432446D39E`); `0` NaN, `0` inverted, `0/10` zero-width rows have any active narrator in `post`.
- **Q8 (`cluster_stem9`):** **ACCEPT.** Both `key=lambda t: (freq[t], t)` and `sorted(cand)` landed; `PYTHONHASHSEED=0` and `1` are byte-identical (`FE774EA7C78C5272`, `5,091` clusters, `262` B&M) and `cluster_fuse17` is byte-identical (`E34332127C45E3B7`).

STATUS: DONE
