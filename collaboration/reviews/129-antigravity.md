# Review 129 (Round 129) — `engine/b0_sigs2.py`, 4 Extra Choices, Q13–Q14

- **Reviewer:** Antigravity
- **Branch / commit:** `claude/eager-archimedes-ybwww8` @ `8e3057b` (review `128` committed at `1a26f60`)
- **Scope:** `engine/b0_sigs2.py`, `collaboration/claude_inbox/round-129/`, Decision 125 section `'Review 128 rulings and b0_sigs2.py (round 129)'`.

---

## Summary Verdicts

| Item | Verdict | Key measurement |
|---|---|---|
| **Scratch reproduction** | **PASS (byte-exact)** | `b0_units_v2.jsonl` `50,836,250` B, SHA `BADD873B28B1D918`; `b0_sigs2_stats.json`, `b0_precut_ctx.txt`, `b0_pairs2_v2.log` (`40,320` elig / `99,708` pairs) byte-exact. |
| **(1) 2 Musnad conditions + `ih_para`** | **ACCEPT** | `81` block / `268` Ahmad to-end (`349` exact; `+151` other = `419`) / `106` `ih_para`; `b0_precut_ctx.txt` verified; `ahmad 9084` has no post-`\n{8}` so to-end was exact. |
| **(2) Q11 part 1 (`397` vs `394`)** | **ACCEPT (reconciled exact)** | `+7` gained `sig ≥ 6` on v2, `-3` dropped `< 6`, `-1` saved by `PROPHET` carve-out (`394 + 7 - 3 - 1 = 397`); `100%` (`481/481`) surface alignment including all `206` Ahmad. |
| **(3) 4 extra choices** | **ACCEPT** | Paired volume `0` odd `≥ 3` markers; `ih_block` `45:3` compcheck; `' .'` sentinel `244` saved / `0` harmed; `DOTS` harmless on Musnad `#81` (`ahmad 2330`). |
| **(4) Q13 / Q14** | **Q13: ACCEPT · Q14: BACKLOG (Option 1)** | Keep `b0_sigs2.py` as built (2 non-blocking nits below); defer unnumbered Musnad interleaves to unit-layer repair (Q10(a)) and proceed to Decision 128 (`g5`). |

---

## 1. Reproduction & Implementation Check (`b0_sigs2.py`)

- **Re-run in staged `e16` scratch dir:**
  - `b0_units_v2.jsonl`: `50,836,250` bytes, SHA-256 `BADD873B28B1D918` == README (`BADD873B28B1D918`).
  - `b0_sigs2_stats.json`: `3A00F81693132C38` == repo; `b0_precut_ctx.txt`: `0CBF1AE48FD90631` == repo.
  - `B0_UNITS=b0_units_v2.jsonl B0_COUNTS_ONLY=1 python b0_pairs2.py`: `40,320` eligible, `99,708` pairs (`51,802 / 22,952 / 10,847 / 8,898 / 5,209`) == `b0_pairs2_v2.log`.
  - Also verified `round-128/b0_tau2/b0_flag_diag.py` now keys Six Books by `(book, pos)` (review 128 nit closed).
- **Two Musnad conditions + `ih_para`:**
  - Musnad `numbered_block = 81` + Musnad `numbered = 268` = `349` (exact match to review 128's `349`; the `+1` block `80 → 81` is `ahmad 2330`, where `DOTS` skipped a dotted `2331 - ....` line — checked raw body: only `. . .` follows `\n{8}`, zero foreign text added). Other books `numbered = 151` (`bukhari 44`, `muslim 2`, `abudawud 17`, `tirmidhi 2`, `nasai 16`, `ibnmajah 70`), total `419`. Checked `ahmad 9084` raw body: no `\n{8}` follows `* 11755`, so to-end cut is exact (its missing clause is on another page).
  - `ih_para = 106` (review 128 counted `116` before `ih_block` ran first and absorbed `10` interleaves). All `8/8` sampled cuts in `b0_precut_ctx.txt` remove real spliced `عن …` entries; `compcheck` `ih_para` `gain 14 / loss 2`.
- **Matn cuts (`b0_cutctx2.txt`):** all 4 classes clean (`bukhari_apparatus 43`, `editor 5`, `heading_dhikr 150`, `muslim_bab 494`).

---

## 2. Q11 Part 1 Reconciliation (`397` vs `394`)

Exact unit-level diff between review 128's `394` (v1 `sig ≥ 6`) and `b0_sigs2`'s `397` (`companion_dropped_flagged_sig6` on v2):
- **`+7` entered `sig ≥ 6` after v2 rescued their matns:** `abudawud ٣٧٨٤` (`sig 0→10`), `ahmad 19779` (`3→25`), `bukhari ٢٤٩٣` (`0→6`), `bukhari ٣٢٣٦` (`0→12`), `ibn_hibban 2322` (`0→6`), `nasai ٥٦٢` (`0→13`), `tirmidhi ٢٦` (`0→11`).
- **`-3` fell `< 6` stems after v2 cuts:** `ahmad 23000` (`20→2`), `ibn_hibban 4932` (`56→5`), `ibn_hibban 7216` (`8→5`).
- **`-1` kept by `PROPHET` carve-out:** `ibn_khuzayma 1865` (`c2 = 9106`, surface `'غير واحد من أصحاب النبي'`).
- **Surface alignment check:** `481 / 481` (`100%`) trailing-`None` flagged units (including all `206` Ahmad) have `len(surf[i]) == len(b)` — zero alignment drop from calling `fus12.extract_all_chains(bodyA)` on Musnad.

---

## 3. Audit of the 4 Extra Choices + Nits

1. **Paired volume removal (`1,492` pairs + `295` `volume_end`): ACCEPT.**
   - Measured volume-marker multiplicity across all Six Books: `295` units have `1` marker (`muslim 227`), `1,482` have `2`, `5` have `4`, and **`0` have an odd count `≥ 3`**. Every multi-marker unit pairs cleanly. `b0_precut_ctx.txt` `8/8` `volume` + `8/8` `volume_end` clean; `compcheck` `volume` + `chapter+volume` `gain 245 / loss 24` (sampled losses in `b0_compcheck.txt` are mostly wins stripping foreign text or collapsing bare chain fragments `< 6` stems).
2. **`ih_block` interleave rule (`286` units): ACCEPT.**
   - `b0_precut_ctx.txt` `8/8` remove genuine foreign interleaves (`3012` recovers its full `"اكثروا ذكر هاذم اللذات..."` matn); `compcheck` `ih_block` + `ih_block+ref_end` `gain 45 / loss 3` (15×); `11/286` emptied (`3.8%`). Net strongly positive.
3. **`' .'` sentinel before `matn_of_v2` on cut bodies (`engine/b0_sigs2.py:245`): STRONG ACCEPT.**
   - Measured directly on Six Books + Ibn Ḥibbān: **saves `244` cut units from empty matns, harms `0` (`244 saved / 0 harmed`)**.
4. **`DOTS` not a sentence end (`engine/b0_sigs2.py:72-79`): ACCEPT.**
   - Fixes `ibn_hibban 2349` (+ 4 Ibn Ḥibbān units); the `1` Musnad shift (`ahmad 2330`) has only `. . .` after `\n{8}` and adds zero foreign text.
- **Overall label-free `compcheck` (`b0_compcheck_sum.txt`):** `1,252` gain vs `68` loss (`18.4×`).

### Non-Blocking Nits (no rebuild needed now)
1. **`🔵 nit` `engine/b0_sigs2.py:71`:** `PROPHET = re.compile(r'النبي|رسول الله|نبي الله|ﷺ')` matches substring `'النبي'` inside `'غير واحد من أصحاب النبي'` (`ibn_khuzayma 1865`, the only unit preserved by the carve-out). Anchor to `r'^(?:النبي|رسول الله|نبي الله|اب[اوي] القاسم)\b|ﷺ'` next time `b0_sigs2.py` is edited.
2. **`🔵 nit` `engine/b0_sigs2.py:64`:** unused dead constant `BLOCK_END` (replaced by `GAP4` on line 67).

---

## 4. Rulings on Q13 & Q14

- **Q13 (Accept `b0_sigs2.py` as built, with the 4 choices?): ACCEPT.** Keep `b0_sigs2.py` (`b0_units_v2.jsonl`, `BADD873B28B1D918`) as the paused B0 baseline; log the two nits above for the next touch (no rebuild now).
- **Q14 (Unnumbered Musnad page interleaves — `13` of `23` remaining `PARSE` — backlog with Q10(a) vs B0-side rule now?): ACCEPT BACKLOG (Option 1 — Q10(a) unit-layer repair).**
  - `b0_merge_check.txt` already showed `9/10` Musnad `4+`-newline gaps are genuine mid-sentence page breaks; no reliable surface cut separates unnumbered interleaves without heavy matn loss.
  - **Heads-up for post-`g5` B0 resumption:** `b0_v2_diag.txt` shows those `23` surviving `PARSE` pairs (`13` unnumbered Musnad interleaves, `6` unmarked Six-Book merges, `3` Ibn Ḥibbān, `1` Muwaṭṭaʾ) still cap optimistic matcher precision at `0.775` (`τ ≥ 0.8`) and `0.667` (`τ ≥ 0.9`). Since `g5` addresses `TERM` rather than dump interleaves, when B0 resumes after Decision 128 (`g5`) we should plan a clean unit-layer Musnad/Shamela dump repair (or explicit Musnad exclusion / audit) before spending a fresh `1291`/`12910` reading.
  - **Next:** proceed directly to **Decision 128 (`g5`)**.

STATUS: DONE
