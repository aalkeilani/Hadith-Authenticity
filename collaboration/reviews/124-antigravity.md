# Second-Reader Review & Ruling: Round 124 (`194bc76`) & Decision 124

Reviewer: Antigravity (design judge, second reader). Branch: `claude/eager-archimedes-ybwww8`, commit `194bc76`. Date: 2026-12-17.

## Verdict

- `engine/fusion_v49e13.py` (+ `musnad_fusion9.py`, `item6_fusion3.py`): **ACCEPT.** All Review `122s2-123` Findings 1–7, 9a, and Q6 Variant B landed cleanly (`mk_e13.py` reproduces `fusion_v49e13.py` byte-identically, `2725EED12763659B`). Both departures (F1 guards before uniqueness; F4 narrow `'ابا'` head-alignment skip) independently verified and accepted. All 11-book fused outputs reproduced `100%` data-identical.
- `engine/a2_classify2.py` + `engine/a2_run2.py`: **ACCEPT.** Owned acceptance set `golden/golden_a2_labels.jsonl` (`91` units; never read by Claude) passes at **`52/53 (98.1%)` decided precision** and **`40/40 (100.0%)` headline precision** (`0` wrong headline labels; `1` wrong decided in provisional `MAQTU`). Ship `a2_labels_v2.jsonl` in this rescore under the proposed headline/provisional policy.
- Step 7 + Gate Table + Promotion (`data/canonical/`): **ACCEPT WITH 3 PRE-PROMOTION FIXES** (~4 min rebuild total; zero changes to 11-book fused scores or A2 labels):
  1. Fix `engine/itemG_mc3.py` not drawing Variant B `_src_w` in Monte Carlo (Finding #1, `🔴 bug`).
  2. Fix `engine/cluster_stem8.py:233, 243` `PYTHONHASHSEED` non-determinism (Finding #2, `🔴 bug`).
  3. Fix stale pre-`ent21` `ent3` Mode A/B cells in `collaboration/decisions/124-rescore-a2-step7-gates.md:184, 186` (Finding #3, `🔴 bug`) and add the 4 guard-on `data/units/item6_units_*_prod.jsonl` files + `graph_v49g4_edges.jsonl` to the promotion PR (Finding #4).

---

## Part A. Independent Gate & Pipeline Reproduction (Fresh Scratch Dir)

All runs staged in scratch against the verified rescore stack (`ksc E5493CCE`, `g4 2A9AFDB6`, `ent21 60DD9394`, `rank9 0B4787F2`, `ent22 F417BD28`) and regenerated guard-on Item-6 units (`prod_state.py`: `muwatta C0908F1B`, `darimi AF5AD104`, `ibn_khuzayma E618390C`, `ibn_hibban 646AAD3F` — all 4 SHA-256 match `round-122-step1/item6_prod_guard_summary.json`). Zero writes to `data/canonical/`.

1. **All 10 round-124 script SHA-256 hashes:** exact match vs `collaboration/claude_inbox/round-124/README.md`. `mk_e13.py` reproduces `engine/fusion_v49e13.py` byte-exact (`2725EED12763659B`).
2. **`fusion_v49e13.py` F1/F6/F4 & binder golden (`itemA_gate.py`):**
   - `D3_ALIASED`: `15` entries, all `uid < 9831`, sigla stripped.
   - `_TWINS_OF`: **`137` backbone rows / `142` twins**; D9 net-new `resolve_father` changes: **`6/6 = 100%`** (`1409->9530`, `2310->8901`, `3260->5914` Case 30, `5239->5895`, `6499->2817`, `8801->2169`); all 5 e12 FPs gone.
   - Binder golden on `e13` (E2 stack): **`47/50`** (fails `23, 37, 47`; Case 30 passes; `0` regressions) — exact match.
   - Binder golden on `e13` (canonical stack): **`46/50`** (fails `23, 37, 38, 47`) — exact match.
   - Wider-F4 departure test (skipping `_head_ok` for all `ابو/ابي/ام` on E2 stack): **`43/50`** (fails `5, 6, 7, 16` `أبو الدرداء -> 8008` instead of `6779`, plus moves case `37` `6543 -> 1354`) — independently confirms Claude's narrow `'ابا'` departure.
3. **`ilal_bind_ent4.py` on `e13`:** `269` cases, `177` fully bound, `1,088/1,195` positions, `481/787` hops attested. SHA-256 `E13F31E0BCF0B258` — **byte-identical** to `e12` bundle copy.
4. **Full 11-book fusion rebuild (`fusion_v49e13.py`, `musnad_fusion9.py`, `item6_fusion3.py`):**
   - **Six Books (`six_books_fused_v63.json`):** `26,491` scored (`bukhari 6,318/0.264`, `muslim 4,376/0.254`, `abudawud 3,808/0.223`, `tirmidhi 3,509/0.191`, `nasai 4,767/0.210`, `ibnmajah 3,713/0.178`) — **`100%` data-identical** (`units` and `summaries` excl. wall-clock `seconds`) to `data/artifacts/rescore_e13/six_books_fused_v63.json`.
   - **Tirmidhī blind (`tirmidhi_validate_v62.py`):** `n = 2,218`, `rho_fused = 0.241 (p = 1.1e-30)`, `rho_single = 0.241`, `triple4 = 0.245`, `strata AUC = 0.675` (`strong 1,512`, `weak 332`; monotonic medians `0.096 / 0.135 / 0.171 / 0.180 / 0.212 / 0.223`) — exact match.
   - **Musnad Aḥmad (`musnad_ahmad_scored_v6.json`):** `21,603` scored, `p50 0.263`, `p10 0.106`, `p90 0.459`, `multi 836`, `section_clamps 165` — **`100%` data-identical** to staged copy.
   - **Item-6 (`item6_books_fused_v3.json`):** `13,494` scored (`muwatta 1,406/0.527`, `darimi 3,201/0.248`, `ibn_khuzayma 2,503/0.213`, `ibn_hibban 6,384/0.114`) — **`100%` data-identical** to staged copy.
5. **A2 full run (`a2_run2.py`):** dev set `50/60` exact (`46/47` decided) — exact match. Full 11-book run (`72,881` chained; `264` raf; `1,833` ḥukman; `623` `MARFU_HUKMAN`): SHA-256 `087B72DDBCE43C71` — **byte-identical** to staged `a2_labels_v2.jsonl`.
6. **Step 7 rebuild:**
   - `item7_cluster_units_v3.jsonl`: SHA-256 `D533C4C726F8DC3A` — **byte-identical**.
   - `tahdhib_core_columns_v3.jsonl` (`itemD_build3.py`): `5,092` core narrators, `gate_bad = 0` in all 11 books; SHA-256 `F89B91AFADBF46F4` — **byte-identical**.
   - `report_layer_intervals_v3.jsonl` (`itemG_mc3.py` + `itemG_calibrate3.py`): `7,467` rows, `0` NaN, `0` inverted, `0` OOB, `|S50 - fused| 0.0119`, width `0.095` (p90 `0.157`), Tirmidhī AUC `0.675 / 0.675`, SHA-256 `A10F75A0C83C05A5` — **byte-identical** (exposes Finding #1).
   - `eleven_books_clusters_stem8.json` & `_fused_stem8.json`: **NOT byte-identical** (`5,048` vs `5,032` clusters; `4,316` vs `4,301` fused; `246` vs `247` B&M fused; `550` vs `548` negative) — exposes Finding #2. Canonical alignment repair verified independently (`cluster_stem8` on canonical `v61 / v4 / item6 v1` lifts B&M clusters `15 -> 120`, matching Decision 124's `15 -> 124` on `v3`; `bm_sample15.txt` verified `15/15` exact hadith+Companion pairs).

---

## Part B. A2 Acceptance Set Results (`golden/golden_a2_labels.jsonl`, 91 units)

Owned by Antigravity; never read or run by Claude. Covers Item-6 (`muwatta 25`, `darimi 22`, `ibn_khuzayma 22`, `ibn_hibban 22`): `49` `MARFU_MUSNAD`, `17` `MAWQUF`, `12` `UNRESOLVED`, `7` `MARFU_MURSAL`, `4` `MAQTU`, `2` `MARFU_HUKMAN`.

| view | n | exact | decided | decided acc | wrong decided | headline prec | false UNRES |
|---|---:|---:|---:|---:|---:|---:|---:|
| **All 91** (8 unchained editor-note units = `UNRESOLVED`) | 91 | **64/91 (70.3%)** | 53/91 | **52/53 (98.1%)** | **1** | **40/40 (100.0%)** | 26 |
| **Chained only** (`a2_run2.py --dev`) | 83 | 56/83 (67.5%) | 53/83 | 52/53 (98.1%) | 1 | 40/40 (100.0%) | 26 |
| **Strictly held-out** (excl. 5 units named in `PAX_VERDICT_round-A2.txt`) | 86 | **61/86 (70.9%)** | 50/86 | **49/50 (98.0%)** | **1** | **37/37 (100.0%)** | 24 |
| Strictly held-out, chained only | 78 | 53/78 (67.9%) | 50/78 | 49/50 (98.0%) | 1 | 37/37 (100.0%) | 24 |

Per-label breakdown (all 91):
- `MARFU_MUSNAD` (headline): `36/36` (**100.0%** prec, `73.5%` rec; `13` -> `UNRESOLVED`).
- `MARFU_HUKMAN` (headline): `2/2` (**100.0%** prec, `100.0%` rec; both `muwatta|489` and `ibn_khuzayma|2311` were discussed in `PAX_VERDICT_round-A2.txt`).
- `MARFU_MURSAL` (headline in Item-6): `2/2` (**100.0%** prec, `28.6%` rec; `4` -> `UNRESOLVED`, `1` -> `MAQTU`).
- `MAWQUF` (provisional): `8/8` (**100.0%** prec, `47.1%` rec; `9` -> `UNRESOLVED`).
- `MAQTU` (provisional): `4/5` (**80.0%** prec, `100.0%` rec).
- `UNRESOLVED`: `12/12` (`100.0%` recall on gold `UNRESOLVED`, including all 8 unchained `ibn_khuzayma` editor-note-only units and all 4 chained corrupt/heading units).

Single wrong decided (`1/53`):
- `muwatta|1444`: GOLD `MARFU_MURSAL`, PRED `MAQTU` (provisional). Saʿīd b. al-Musayyab (ṭabaqa 2): `نُهي عن بيع الحيوان باللحم` (passive legislation without naming the Prophet — already listed as known gap #3 in Decision 124 L127).

The `26` false `UNRESOLVED` are purely conservative abstentions: `6` Muwaṭṭaʾ `balāgh` units (`107, 268, 401, 517, 739, 1516`), `5` unresolved `أبيه` kin terminals (`ibn_khuzayma 16, 1237`, `ibn_hibban 767, 2378, 7240`), `6` parser-stopped / appositive / conflated terminals (`muwatta 1084`, `darimi 1520`, `ibn_khuzayma 3931`, `ibn_hibban 1351, 4690, 4932, 4986`), and `9` unflagged/ambiguous/scene units (`muwatta 580, 1065, 1696`, `darimi 3125, 3136, 3387`, `ibn_hibban 2831, 4801`).

Corpus-wide patch ablations (`72,881` records):
- `patch20` (`fragment_note`): moves **`24` units** (`14` `MAWQUF` + `10` `MAQTU` -> `UNRESOLVED`); `0` acceptance diffs. Clean.
- `patch21b` (`quoted_speaker`): saves **`4` units** across all 11 books (`0` acceptance diffs) — **`4/4 (100%)` genuine Companion `على عهد النبي`** (`muslim 31` Suwayd b. Muqarrin; `muslim 116`, `abudawud 3392`, `nasai 3899` Rāfiʿ b. Khadīj, unflagged in `ksc`). Zero false positives.

---

## Part C. Findings (Numbered, with Severity, File:Line, Measurement)

1. 🔴 bug: `engine/itemG_mc3.py:34-52, 87-95`: `itemG_mc3` monkey-patches `fus.hop_params = hop_params_mc` per Monte Carlo draw but never patches `fus._src_w`. Under Variant B (`fusion_v49e13.py:1085-1095`), every non-Companion DAG source (`not rows[v].get('is_sahabi')`) enters with `_src_w(v) = expit(1.4 + mem_v) * expit(3.0 + 0.7 * hon_v)`, which stays frozen at posterior means across all 200 draws.
   - **Measured (`7,467` rows, 200 draws, identical seed `20261123`):** `2,331 / 7,467 (31.2%)` rows have a non-Companion DAG source; **`1,607 / 7,467 (21.5%)`** have a Pass-1 posterior on that source (Dārimī `35.0%`, Muwaṭṭaʾ `34.4%`, Nasāʾī `27.4%`, Abū Dāwūd `26.6%`, Muslim `25.6%`, Bukhārī `22.6%`, Ibn Ḥibbān `22.0%`, Ibn Khuzayma `21.6%`, Aḥmad `19.2%`, Ibn Mājah `16.4%`, Tirmidhī `14.3%`). **`12` rows have fake zero-width (`S_05 == S_50 == S_95`)** solely because only their non-Companion source has a posterior (`zero-width: 21 -> 9`). Across the `1,607` affected rows, median interval width jumps **`0.1042 -> 0.1301`** (`1.151x`, median Δ `+0.0147`, mean Δ `+0.0233`, p90 Δ `+0.0595`, max `+0.2528`); Muwaṭṭaʾ (`n=172`) jumps **`0.1209 -> 0.1694` (`+0.0392`, `+40%`)**. Overall (`7,467` rows): width median `0.0952 -> 0.0989`, p90 `0.1574 -> 0.1694`.
   - **Fix (MUST land before promoting `report_layer_intervals_v3.jsonl`):** add `src_w_mc(v)` alongside `hop_params_mc` in `itemG_mc3.py` (or `itemG_mc4.py`) drawing `expit(1.4 + DRAW['mem'][v]) * expit(3.0 + 0.7 * DRAW['hon'][v])` when `not fus.rows[v].get('is_sahabi')` and `v in DRAW['hon']`; re-run (~3 min) and re-verify `itemG_calibrate3.py`.

2. 🔴 bug: `engine/cluster_stem8.py:233, 243`: Non-deterministic clustering across runs due to Python `PYTHONHASHSEED` randomization on `set` iteration. L233 runs `inv[min(units[i]['sig'], key=lambda t: freq[t])].append(i)` where `units[i]['sig']` is a `set`; L243 runs `for a, b in cand:` over an unordered `set`.
   - **Measured (on byte-identical `item7_cluster_units_v3.jsonl`, `D533C4C726F8DC3A`):** **`39,863 / 67,514 (59.0%)`** of clustered units have multiple signature tokens tied at `min_freq`. As a result, Claude's run produced `5,032` clusters (`4,301` fused, `247` B&M fused, `6,507` Aḥmad), while our independent run of the identical script on identical inputs produced **`5,048` clusters** (`4,316` fused, `246` B&M fused, `6,514` Aḥmad). Deterministic tie-breaks yield: `key=lambda t: (freq[t], t)` -> `5,091` clusters (`262` B&M, `8,331` unions); descending lex -> `5,111` (`263` B&M); indexing all tied min-freq tokens -> `5,232` (`269` B&M, `8,577` unions).
   - **Fix (MUST land before promoting `eleven_books_clusters_stem8.json` / `_fused_stem8.json`):** change L233 to `inv[min(units[i]['sig'], key=lambda t: (freq[t], t))].append(i)` and L243 to `for a, b in sorted(cand):` (minimal deterministic fix keeping the algorithm unchanged; ~35s to re-run `cluster_stem8` + `cluster_fuse16` and confirm two runs with different `PYTHONHASHSEED` produce byte-identical hashes).

3. 🔴 bug: `collaboration/decisions/124-rescore-a2-step7-gates.md:184, 186`: Stale pre-`ent21` figures in Section D Gate Table for `ent3` Mode A and Mode B.
   - Decision 124 L184 lists rescore `ent3` Mode A as `36/68/36 (95)` and L186 lists rescore `ent3` Mode B as `51/89`. Those are the old E2-only (pre-`ent21`/`rank9`/`ent22`) figures.
   - **Measured (reproduced in Review `122s2-123` and recorded in Decision 123 L138):** on the actual rescore stack (`ksc + g4 + ent21 + rank9 + ent22`), `res3` is **Mode A `37/71/33 (95)`** and **Mode B `50/89`**.
   - **Fix (before promotion PR):** update L184 to `37/71/33 (95)` and L186 to `50/89 / 47/88`, and add the A2 acceptance set row (`52/53 = 98.1%` decided, `40/40 = 100%` headline) to Section D.

4. 🟡 risk: `collaboration/decisions/124-rescore-a2-step7-gates.md:274-281` & `data/artifacts/rescore_e13/MANIFEST.md`: Q4 promotion list omits updated guard-on `data/units/` files and canonical/artifact companions.
   - **Measured:** `data/units/item6_units_{muwatta,darimi,ibn_khuzayma,ibn_hibban}_prod.jsonl` currently in the repo are still the **guard-off** builds (`E72C211A`, `1CA1EE1B`, `75F4E3B4`, `DCAFE638`), whereas `item6_books_fused_v3.json`, `a2_labels_v2.jsonl`, and `eleven_books_clusters_stem8.json` were built on the **guard-on** builds (`C0908F1B`, `AF5AD104`, `E618390C`, `646AAD3F`). Without promoting those 4 unit files to `data/units/`, repo inputs cannot reproduce the promoted `data/canonical/` outputs.
   - Also: Q4 omits `graph_v49g4_edges.jsonl` (replaces canonical `graph_v49g2_edges.jsonl`; present in `MANIFEST.md`), `item7_cluster_units_v3.jsonl` (present in `MANIFEST.md`), and `pass2_bt_rank5.json` status (kept unchanged per `MANIFEST.md`). Companion provenance files (`fit_pass1_ent21_params.json`, `pass2_rank9_resolutions.jsonl`, `ilal_bound_ent4.jsonl`) should also be stored in `data/artifacts/` matching their predecessors (`fit_pass1_ent19_params.json`, `ilal_bound_ent3.jsonl`).
   - **Fix:** include the 4 guard-on `data/units/item6_units_*_prod.jsonl` files, `graph_v49g4_edges.jsonl`, and `item7_cluster_units_v3.jsonl` in the promotion PR; note `pass2_bt_rank5.json` unchanged; store `ent21_params`, `rank9_resolutions`, and `ilal_bound_ent4` in `data/artifacts/`.

5. 🟡 risk: `engine/fusion_v49e13.py:1145-1146` & `engine/cluster_fuse16.py:82-84`: `fuse_unit` restricts `terminals` to out-degree-0 sinks (`not any(v in ts for ts in teachers_in.values())`), causing `545 / 548 (99.5%)` negative cluster fusion gains.
   - **Measured (`eleven_books_clusters_fused_stem8.json`, `4,283` clusters):** `548 (12.8%)` have `fused < best_single` (worst `-0.371`); `546 / 548 (99.6%)` have `dropped_heads == True` because an earlier book's collector-shaykh `v` appears as a teacher inside a later book's chain and loses its edge `(v, TT)`. Setting `terminals = sorted({seg[0] for seg in used})` eliminates **`545 / 548 (99.5%)`** negative gains (confirming Claude's `round-124/sinkfix_probe_e13.txt`: `548 -> 3`, mean `+0.0829 -> +0.1009`, median `+0.0696 -> +0.0755`, `1,061` clusters + `186` multi-chain units). The remaining `3` (`64217`, `66055`, `46780`) are genuine `dropped_srcs` cases where another chain supplies a teacher above a non-Companion source.
   - Pre-existing in canonical `stem6` (`364 / 2,886 = 12.6%`, worst `-0.633`), not a Round 124 regression. **Does not block promotion** — log for post-rescore (`fusion_v49e14` / `cluster_fuse17`).

6. 🟡 risk: `engine/a2_classify2.py:923-928`: `MARFU_HUKMAN` (headline class) contains `61 / 623 (9.8%)` `later`-terminal rows (`43` `على عهد النبي`, `13` `من السنة`, `5` `أمرنا/نهينا`), because L926 does not guard `'من السنة'` or `'أمرنا/نهينا'` when `status != 'companion'`.
   - **Measured:** spot-check confirms `~90%+` of the `61` are genuine Companion ḥukman where the chain stopped at a Tābiʿī (e.g., `bukhari 356, 836, 991, 2145, 2169, 2354, 2356, 2645, 2658, 5331, 5508`, `abudawud 1071, 3198`, `tirmidhi 101, 1048`, `ibnmajah 1478`, `muwatta 1321`), and `patch21b` (`quoted_speaker`) is `4/4 = 100%` accurate corpus-wide. However, omitting `'من السنة'` from L926 lets a Successor's own juristic sunna slip into `MARFU_HUKMAN` (e.g., `muwatta seq=225`, `ابن شهاب: مضت السنة أن العبد إذا أعتق تبعه ماله` — no Companion named).
   - **Does not block promotion** (acceptance headline precision `40/40 = 100%`). Log requiring Companion terminal or Companion-in-zone for `'من السنة'` / `'أمرنا/نهينا'` (plus passive `نُهي`, `muwatta|1444`) for A2 v3.

7. 🔵 nit: `collaboration/decisions/124-rescore-a2-step7-gates.md:229` & `collaboration/decisions/123-binder-e12-twins-comma-and-case-30.md:643, 654`: Two minor factual prose inaccuracies.
   - (a) Decision 124 L229 states *"In the samples, the unbound terminals are junk, not narrators."* In an independent 20-unit random sample (`seed=124`: 10 lost Abū Dāwūd + 10 lost Tirmidhī), **`~9/20`** are junk / iḥāla / anonymous / edition corruption (`ad 834, 4587, 3253`, `tirm 3838, 1157, 3219, 1027, 262`), while **`~11/20`** are real narrators hitting already-logged binder/extractor gaps: unresolved `أبيه` kin (`ad 1044, 2342, 1264, 3644`, `tirm 3004`), compound kin+name (`ad 149` `أباه المغيرة`, `tirm 2053` `أمه أم كلثوم`), dash parentheticals (`ad 4089`, `tirm 280` `البراء - وهو غير كذوب -`), `ابنة`/`بنت` (`tirm 138`), rare kunya (`ad 3218`). Still **acceptable for promotion** under precision-over-recall (`v61` scored them via silent truncation + `faithful = 1.0`).
   - (b) Decision 123 L643 & L654 compare `e13` Musnad (`21,603`) against an earlier pre-D13 `e12` scratch file (`20,892`, `+808 / -97`) rather than final `e12` rescore (`21,573`, L478). `e13` itself (`21,603 / 0.263`) is unaffected.

---

## Part D. Rulings on Decision 124 Questions (1–5)

1. **Q1 — `e13`'s two departures (F1 guards before uniqueness; F4 narrow `'ابا'` head-alignment skip):** **ACCEPT.** Both independently verified (`137/142` twins, `6/6` true fathers, `0` FPs; wider F4 drops E2 golden `47/50 -> 43/50` on `4x أبو الدرداء`, narrow F4 holds `47/50` E2 and `46/50` canonical; `ilal_bind_ent4` byte-identical `E13F31E0`).
2. **Q2 — A2 interpretation choices 1–4, patches 20–21b, headline policy, ship vs hold:** **ACCEPT AND SHIP IN THIS RESCORE.** Acceptance set `golden/golden_a2_labels.jsonl` (`91` units) passed: **`52/53 (98.1%)` decided**, **`40/40 (100.0%)` headline** (`37/37` strictly held-out), `64/91` all / `56/83` chained, `0` false-positive headline labels. `patch20` (`24` corpus diffs) and `patch21b` (`4/4 = 100%` corpus precision) are clean. Headline policy (`MARFU_MUSNAD`, `MARFU_HUKMAN`, Item-6 `MARFU_MURSAL` headline; Six-Book/Musnad `MARFU_MURSAL`, `MAWQUF`, `MAQTU` provisional) confirmed.
3. **Q3 — Gate table completeness, pass/fail, Abū Dāwūd `−5.9%` & Tirmidhī `−2.6%` coverage drops:** **PASS WITH CONDITIONS.** Coverage drops and logged trim gaps are **acceptable for promotion** (correct L229 prose per Finding #7a). Before opening the promotion PR, land the 3 blocking fixes: (i) fix `itemG_mc3` `_src_w` MC draw (Finding #1), (ii) fix `cluster_stem8` `PYTHONHASHSEED` determinism at L233/L243 (Finding #2) and re-run `cluster_stem8` + `cluster_fuse16`, (iii) correct stale `ent3` Mode A/B cells in Section D L184/L186 (`37/71/33`, `50/89`, Finding #3) and add the A2 acceptance gate row.
4. **Q4 — Promotion list (`data/canonical/` PR, then B0):** **ACCEPT WITH ADDITIONS.** Once Findings #1–#3 land, open the promotion PR with before/after counts containing:
   - All 15 files in `data/artifacts/rescore_e13/MANIFEST.md` (with refreshed `report_layer_intervals_v3.jsonl` and `eleven_books_clusters_stem8.json` / `_fused_stem8.json` from Findings #1–#2; explicitly including `graph_v49g4_edges.jsonl` and `item7_cluster_units_v3.jsonl`, keeping `pass2_bt_rank5.json` unchanged);
   - **Plus** the 4 regenerated guard-on `data/units/item6_units_{muwatta,darimi,ibn_khuzayma,ibn_hibban}_prod.jsonl` files (`C0908F1B`, `AF5AD104`, `E618390C`, `646AAD3F`);
   - Store `fit_pass1_ent21_params.json`, `pass2_rank9_resolutions.jsonl`, and `ilal_bound_ent4.jsonl` in `data/artifacts/`.
   - Then proceed to B0 (wait for Abdulwahab to merge the promotion PR before any downstream step reads `data/canonical/`).
5. **Q5 — E3 / post-rescore backlog additions:** **ACCEPT** adding status-inference (`death <= 100` read as Companion) and `CHAIN_RE` miss on `حدثنا X، سألت`, **plus** log: (a) `fuse_unit` `terminals = {seg[0] for seg in used}` sink-fix (`fusion_v49e14` / `cluster_fuse17`, fixes `545/548` negative cluster gains), (b) A2 v3 guard on `'من السنة'` / `'أمرنا/نهينا'` for non-Companion terminals without Companion-in-zone (`muwatta seq=225`) and passive `نُهي` (`muwatta|1444`), and (c) extractor/binder trim gaps (`… بهذا` / `نحوه بمعناه`, glued chapter numbers, dash parentheticals `- وهو ... -`, `ابنة`/`بنت`, compound kin+name).

STATUS: DONE
