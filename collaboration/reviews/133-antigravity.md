# Review 133 — Promotion of binder `e16` on graph `g6` to `data/canonical/`

**Branch / commit:** `claude/promote-e16-g6` @ `ff4acdc` (1 commit stacked on `claude/eager-archimedes-ybwww8` @ `ac5552c`, PR #1).
**Scope:** `collaboration/claude_inbox/round-133/BRIEF.md` items 1–4 (bytes, completeness & staging table, section K + `docs/BENCHMARKS.md` claims, ruling on one promotion instead of two).
**Overall verdict:** **ACCEPT** for merge after PR #1. Every canonical byte, archive byte, provenance byte, and gate reproduces cleanly. Four minor doc/staging nits below (non-blocking for data bytes; quick doc polish recommended before or right after merge).

---

## 1. Bytes (BRIEF item 1) — PASS

### 1a. `data/canonical/` vs `data/canonical/MANIFEST.md` (16/16 exact)
Zero orphans, zero missing files (`set(MANIFEST) == set(disk) - {'MANIFEST.md'}`). `.gitattributes` keeps `data/** -text`; git index EOL matches working tree on all 17 tracked files.

| File | Bytes | Lines | MANIFEST / Disk SHA[:16] | Independent reproduction |
|---|---:|---:|---|---|
| `tahdhib_merged_v49ksc.jsonl` | 22,050,559 | 11,047 | `E5493CCE6E50253D` OK | Unchanged vs `ac5552c` |
| `graph_v49g6.jsonl` | 1,341,566 | 11,047 | `32986B2B1F06A942` OK | **Byte-exact** (R132 `graph_rebuild_g12.py`) |
| `graph_v49g6_edges.jsonl` | 4,285,329 | 71,904 | `BD1ACFC1F6EA3DCF` OK | **Byte-exact** (R132 `graph_rebuild_g12.py`) |
| `fit_pass1_ent21_posteriors.json` | 2,623,106 | 83,416 | `60DD93941350C435` OK | Unchanged vs `ac5552c` |
| `pass2_delta_pair_rank10.jsonl` | 74,728 | 209 | `727817B562CD8FFE` OK | **Byte-exact** (R132 `fit_pass2_rank9.py`) |
| `pass2_bt_rank5.json` | 87,892 | 4,900 | `803494F5EFC3782F` OK | Unchanged vs `ac5552c` |
| `layer3_edges_ent23.jsonl` | 7,556,545 | 72,172 | `A66E45768209825B` OK | **Byte-exact** (R132 `layer3_build_ent22.py`) |
| `six_books_fused_v66.json` | 5,446,440 | 1 | `85E55C48B84F8C35` OK | **0 non-timing diffs** vs R132 (`BA43079BF029AEE4`; only `.summaries[*].seconds` differs) |
| `musnad_ahmad_scored_v9.json` | 5,210,259 | 1 | `9FD2B6F4B2E72307` OK | **0 non-timing diffs** vs R132 (`ABA332996DE66F14`; only `.summaries[0].seconds` differs) |
| `item6_books_fused_v6.json` | 3,339,342 | 1 | `BFA50DAB2E641358` OK | **0 non-timing diffs** vs R132 (`AC79AEBD9CE1C272`; only `.summaries[*].seconds` differs) |
| `a2_labels_v4.jsonl` | 31,414,845 | 72,881 | `F83DC61DCB3B6B48` OK | **Byte-exact** (R133 `a2_run4.py`) |
| `eleven_books_clusters_stem11.json` | 1,326,362 | 1 | `98A97CC7E3268969` OK | **Byte-exact** (R133 `cluster_stem11.py`, `PYTHONHASHSEED=0`) |
| `item7_cluster_units_v6.jsonl` | 29,827,805 | 76,145 | `868D44237F7E08EC` OK | **Byte-exact** (R133 `cluster_stem11.py`) |
| `eleven_books_clusters_fused_stem11.json` | 1,597,552 | 1 | `55685F7788D93798` OK | **Byte-exact** (R133 `cluster_fuse19.py`) |
| `tahdhib_core_columns_v6.jsonl` | 10,976,804 | 60,926 | `EB7975676D237FF8` OK | **Byte-exact** (R133 `itemD_build6.py`) |
| `report_layer_intervals_v6.jsonl` | 1,751,992 | 7,479 | `1CD87F688F9793F2` OK | **Byte-exact** (R133 `itemG_mc6.py`) |

### 1b. Provenance in `data/artifacts/` (3/3 exact)
- `fit_pass1_ent21_params.json`: `CA71AF7AF564DF3A` OK (`120,574` B).
- `pass2_rank10_resolutions.jsonl`: `4503217190EB4078` OK (`36,449` B; **byte-exact** vs R132 `fit_pass2_rank9.py`).
- `ilal_bound_ent4_g6.jsonl`: `1A35D80152962844` OK (`121,474` B; **byte-exact** vs R133 `ilal_bind_ent4.py` rerun: `269` cases, `168` fully bound, `535/772` hops attested).

### 1c. `data/artifacts/canonical_pre132/` vs parent `ac5552c:data/canonical/` (17/17 exact)
All `13` replaced canonical files + `MANIFEST.md` (`9688B394D83D455E`) moved by `git mv` to `data/artifacts/canonical_pre132/` with exact byte/SHA equality against `git show ac5552c:data/canonical/<file>`. The `3` unchanged files (`tahdhib_merged_v49ksc.jsonl`, `fit_pass1_ent21_posteriors.json`, `pass2_bt_rank5.json`) remain byte-identical in `data/canonical/`.

---

## 2. Completeness & Staging Table (BRIEF item 2) — PASS WITH 1 MINOR DOC FIX

- **Completeness:** Every one of the `13` promoted canonical files + `2` new provenance files was reproduced directly from `g6` (`32986B2B1F06A942`) with the exact script named in `MANIFEST.md` (table above). Header scan confirms zero `g4`/`ent22`/`rank9`/`v64`/`e14`/`stem9` leftovers in `data/canonical/`. Notice also none of the promoted outputs match the stale `g4`-built copies in untracked `data/artifacts/rescore_e16/` (e.g. `a2_labels_v4` canon `F83DC61DCB3B6B48` vs `rescore_e16` `4BE38296A6040C4B`).
- **Binder strict staging test (`scratch/r133_verify/j1a_binder/`):** Populated **exclusively** from `data/canonical/MANIFEST.md:39-51` + `engine/fusion_v49e16.py`. Ran `python -X utf8 fusion_v49e16.py ibnmajah`: exited `0` (`275.9s`), produced `4,296` units (`3,680` scored, `p50=0.217`), **100% value-equal** (`exact_equal=True`) to `data/canonical/six_books_fused_v66.json['units']['ibnmajah']`.
- **All gates re-run directly on `data/canonical/` + `data/artifacts/ilal_bound_ent4_g6.jsonl`:**
  - Binder golden (`itemA_gate.py`): `46/50` + `2` unlocated pre-guard (`17, 50`) = **`48/50`** (case `30` passes; only `23`, `47` fail).
  - Dāraquṭnī (`daraqutni_eval_item5d.py`): **`79 / 78 / 79` of `92`** (S1 `24/25`, S2 `55/67`; floor `74`).
  - ʿIlal Mode A (`ilal_score_ent28.py`, `ILAL_BOUND=ilal_bound_ent4.jsonl`): **`102` cases; frozen `(-0.5, 1.0)` = `37 / 71 / 49`; λ=0 = `37 / 68 / 49`; grid best `(1.0, 0.5)` = `41 / 73 / 49`**.
  - ʿIlal Mode B (`ilal_score_b_ent26.py`): **`51/88 = 0.58`**.
  - A2 dev (`a2_run4.py --dev`): **`50/60` exact, `46/47` decided**.
  - Blind A2 acceptance (`golden/golden_a2_labels.jsonl`, aggregate counts only): **`58/83` exact, `54/55` decided (98.2%), `39/39` `MARFU_MUSNAD + MARFU_HUKMAN` (`41/41` incl. `MARFU_MURSAL`)**.
  - Tirmidhī blind (`tirmidhi_validate_v62.py`): **`n=2,210`, `ρ_fused=0.285` (`p=1.4e-42`), `ρ_single=0.286`, `triple=4 ρ=0.282`, `AUC=0.703` (`1,508` strong / `328` weak)**.
  - Item D (`itemD_build6.py`): `5,092` core narrators, `gate_bad = 0` across all 11 books.
  - Item G (`itemG_calibrate6.py`): `7,479` rows, `0` NaN, `0` inverted, `6` zero-width (was `10` in v4), `|S50 − fused|` median `0.015` / p95 `0.0309`, width median `0.109` / p90 `0.173`, Tirmidhī AUC fused `0.703` / `S_50` `0.702`, weak `S_95 <` strong `S_05` median `125/328`.
  - Pass-2 regression canaries (`pass2_delta_pair_rank10.jsonl`): Sufyān b. Ḥusayn (`2156`) → al-Zuhrī (`9437`) `Δ_mem = −0.622` (`sd = 0.525`); no Maʿmar → al-Zuhrī record; Qatāda unchanged (diff vs `rank9` is solely `6013 → 8664` moved and `4210 → 8664` added).

### Finding 1 — 🟡 minor: `MANIFEST.md` staging table misses two inputs for `fit_pass2_rank9.py` / `layer3_build_ent22.py`
- **Where:** `data/canonical/MANIFEST.md:41, 48-51`
- **Reproduction:** Staging strictly from `MANIFEST.md` fails on:
  1. `fit_pass2_rank9.py` → `FileNotFoundError: 'tahdhib_merged_v49ksc.jsonl'` (`MANIFEST.md:41` maps `v49ksc → v49ks` unconditionally, omitting `"for the binder; same name for fit_pass2_rank9.py and layer3_build_ent22.py"`, unlike L42–44).
  2. `layer3_build_ent22.py` (even with `v49ksc` restored) → `FileNotFoundError: 'sama_e4.jsonl'` (`layer3_build_ent22.py:52` opens `sama_e4.jsonl`, absent from `"Other inputs, from the repo"` L48–51).
  3. Also unlisted under L48–51: `fit_pass1_ent21_params.json` (only in Provenance L56, needed by `fit_pass2_rank9.py`), `engine/stemmer.py` (imported by `cluster_stem11.py`), `engine/tirmidhi_validate_v62.py` (imported by `itemG_calibrate6.py`).
- **Fix:** Qualify L41 (`"tahdhib_merged_v49ks.jsonl for the binder / clusters; same name for fit_pass2_rank9.py and layer3_build_ent22.py"`) and add `sama_e4.jsonl` (and `fit_pass1_ent21_params.json` for Pass-2) to L49.

---

## 3. Section K & `docs/BENCHMARKS.md` Claims (BRIEF item 3)

Every single count, median, hash, and gate number in Decision 128 Section K (`569–600`) and `docs/BENCHMARKS.md` (`259–271`) verified exact against the canonical files (including Six Books `496` lost / `226` gained, all 11 book medians to 3 decimals, A2 label totals `72,881` and all 6 class counts, clusters `5,127 / 4,332 / mean gain +0.1006 / 2 neg`, Item D `60,926`, Item G `7,479 / 0.109 / 0.173`).

### Deep checks asked by BRIEF item 3

1. **Tirmidhī blind (`0.240 → 0.285`, AUC `0.675 → 0.703`, `n = 2,218 → 2,210`):**
   - Decomposition across the two steps: `e14/g4` `0.2403` (`AUC 0.6751`, `n=2,218`) → `e16/g4` `0.2725` (`AUC 0.6928`, `n=2,186`) → `e16/g6` **`0.2851` (`AUC 0.7029`, `n=2,210`)**.
   - **Not compositional:** On the common `n = 2,183` cohort (`35` lost, `27` gained), `ρ` rises `0.2405 → 0.2817` (`+0.0412` real; only `+0.0036` compositional) and AUC rises `0.6737 → 0.7014`. Lost vs gained grade distributions are balanced (lost `{1:8, 2:9, 3:6, 4:8, 5:4}`, gained `{1:4, 2:9, 3:4, 4:8, 5:2}`).
   - Per-grade medians stay strictly monotonic `0..5`: `0.096 / 0.148 / 0.188 / 0.203 / 0.245 / 0.248` (was `0.096 / 0.135 / 0.171 / 0.180 / 0.214 / 0.223`).
   - Reminder (Decision 127 C): higher attestation raises scores on linked chains, so `ρ` is a consistency check, not a standalone identity proof; identity rests on the audited samples (Reviews 126–132).

2. **Coverage loss (`61,588 → 60,926`, `−662` / `−1.075%`):**
   - Step decomposition (11 books): `e14/g4 (61,588)` → `e16/g4 (60,527)`: **`−1,061` net (`−1,142 / +81`)**; `e16/g4` → `e16/g6 (60,926)`: **`+399` net (`−98 / +497`)**. Overall `e14/g4 → e16/g6`: **`−1,208` lost, `+546` gained (`−662` net)**.
   - Every single book falls net vs `e14/g4` (`bukhari −85, muslim −45, abudawud −51, tirmidhi −25, nasai −31, ibnmajah −33, ahmad −286, muwatta −16, darimi −27, ibn_khuzayma −36, ibn_hibban −27`), and every single book rises vs `e16/g4` (`+4` to `+121`).
   - **Position decomposition of the `1,208` lost units** (see Finding 2 below): `545 (45.1%)` terminal-only `None`, **`623 (51.6%)` internal-hop-only `None`**, `40 (3.3%)` both. Six Books (`496` lost): `204 (41.1%)` terminal-only, **`272 (54.8%)` internal-hop-only**, `20 (4.0%)` both.

3. **Item G interval widening (`0.099 → 0.109`, `+10.4%`) — measured cause:**
   - On `2,968` matched keys, absolute width rose `0.0967 → 0.1063` alongside fused medians (`0.1987 → 0.2198`), while **relative width `(S_95 − S_05) / fused` stayed flat (`0.4564 → 0.4560`)**. On matched keys with `|Δfused| < 0.005` (`n = 1,417`), median width is identical (`0.1132 → 0.1132`). Widening is multiplicative scale from higher chain scores, not higher parameter uncertainty.

### Finding 2 — 🟡 minor: Section K misattributes coverage loss to "unbound terminals" and omits plain-K real-narrator loss
- **Where:** `collaboration/decisions/128-g5-graph-v49g6.md:602-603`
- **Problem:** L602 states `"e15 and e16 leave a terminal unbound where the evidence does not name one man"`. Measured across all `1,208` lost units, **`51.6%` (`623/1,208`; Six Books `272/496 = 54.8%`) lost an INTERNAL hop only**, not a terminal. Most of the drop is genuine junk removal (`7286` fragment on `أبيه`, `7603` stub on `عمه`, `8324`/`9437` on `أمه`, `7508` on `أخيه`), **but a non-trivial slice is a real-narrator cost of plain K**: e.g. `68` lost units (`42` Six Books, `26` Musnad/Item-6) where `أبو/أبي إدريس الخولاني` lost pointer `6780 → None` because his backbone header puts his kunya after the first comma (already on the safe post-comma kunya backlog, Decision 126 G3).
- **Fix:** Reword L602 to `"leave a hop or terminal unbound (52% internal-hop only, 45% terminal-only, 3% both — mainly fragment/relational cleanup plus plain-K post-comma kunya losses such as Abū Idrīs 6780)"`.

### Finding 3 — 🟢 nit: `docs/BENCHMARKS.md` A2 headline comparison is apples-to-oranges; minor cost/context omissions
- **Where:** `docs/BENCHMARKS.md:254, 265, 267, 269, 270-271`
- **Problems:**
  1. **A2 headline mismatch (L254 vs L269):** L254 (`e14/g4`) prints `headline 40/40` under Decision 124's policy (`MARFU_MUSNAD + MARFU_HUKMAN + Item-6 MARFU_MURSAL`), while L269 (`e16/g6`) prints `headline 39/39` (`MARFU_MUSNAD + MARFU_HUKMAN` only, from Review 132). Side-by-side this reads as `−1` recall; apples-to-apples on `data/canonical/a2_labels_v4.jsonl`, `MARFU_MUSNAD + MARFU_HUKMAN + MARFU_MURSAL` is **`41/41`** (`+1` vs `40/40`), and `MARFU_MUSNAD + MARFU_HUKMAN` is **`39/39`** (`+1` vs `38/38`). (Aggregate counts only; set stays blind.)
  2. **Mode A audit scope (L267):** `"37/71/49 of 102 (was 38/75/49 of 106) ... review 132 found no bad graph edge behind it."` Clarify that Review 132 audited the `7` losses of the `g4 → g6` step (`41/103 → 37/102`); of the `4` cases leaving scoring since `e14/g4`, `3` (`447, 616, 2096`) dropped wrong `e14` binds (`7257, 7286, 7603`) and `1` (`919`) is the `g6` degree tie.
  3. **Omitted parallel stats vs L255–257:** L270–271 drops Muttafaq clusters (`245`, fused p50 `0.487`; was `250`, `0.473`), Item D core narrators (`5,092`), Item G NaN/zero-width (`0` NaN, `6` zero-width vs `10`), and omits a one-line pointer to the carried wrong rebinds (`16` chains `331 → 332`; Bukhārī 1 `2573`).
  4. **Tirmidhī caveat (L265):** Add one phrase noting `ρ` is not an identity measure (Decision 127 C) and `n = 2,183` common-cohort `ρ` is `0.241 → 0.282`.

### Finding 4 — 🟢 nit: Two stale sentences left in `README.md` and Decision 128 Section H4
- **Where:** `README.md:66-67` and `collaboration/decisions/128-g5-graph-v49g6.md:382`
- **Problems:**
  1. `README.md:66-67` still says `"On the rescore stack: Pass-1 ρ 0.728 (ent21), Daraqutni 77/92."` directly under L56's `Daraqutni 79/92` (`e16/g6`). (Also `README.md:58-59` still says B0 runs once PR #1 merges, though Decision 125 paused B0 in round 128b/129; pre-existing.)
  2. `collaboration/decisions/128-g5-graph-v49g6.md:382` still reads `"Pass-2 is unchanged, so the Qatāda neighbourhood is too"`, contradicting L362–364 right above it (fixed in round 132 to record `rank10` `209` rows ≠ `rank9` `208`). Qatāda and Maʿmar really are unchanged; only `6013` and `4210` moved.
- **Fix:** Update `README.md:67` (`79/92` on `e16/g6`) and `128-g5-graph-v49g6.md:382` (`"Only 6013 and 4210 changed in Pass-2, so the Qatāda neighbourhood is unchanged..."`).

---

## 4. Ruling: One Promotion Instead of Two (BRIEF item 4)

**RULING: ACCEPT single promotion (`e15 + e16 + g6` together on `claude/promote-e16-g6`, stacked on PR #1).**

Reasons:
1. **No attribution lost:** The intermediate `e16-on-g4` state was fully measured, reviewed, and logged in Decision 127 E, Decision 128 H4/I4, and Reviews 127/131/132. Every headline figure is cleanly decomposed into `e14/g4 → e16/g4 → e16/g6` (scored units `61,588 → 60,527 → 60,926`; Tirmidhī `0.240 → 0.272 → 0.285`; Dāraquṭnī `77 → 77 → 79`; Mode A `38/106 → 41/103 → 37/102`; Mode B `47/88 → 48/88 → 51/88`; blind A2 exact `56/83 → 55/83 → 58/83`).
2. **Avoids dead canonical bloat:** Promoting `e16-on-g4` first would commit ~100 MB of canonical outputs carrying the known `g4`-gap regressions (`8647→840`, `3482→2573/2835`) only to archive and replace them immediately with `g6`.
3. **Clean archive lineage:** `canonical_pre124` (r110) → `canonical_pre132` (PR #1, `e14/g4`) → `data/canonical` (`e16/g6`) keeps every frozen snapshot a real milestone.
4. **Condition:** Merge PR #1 first (branch is stacked cleanly on `ac5552c`). Findings 1–4 are doc/staging-table polish only and do not block canonical data validity; fix them in a small follow-up commit on this branch before merge if convenient.

STATUS: DONE
