# Second-Reader Review: E2 Fixes (`16df7c0`) & Decision 121 (`546f9e3`)

Reviewer: Antigravity (design judge and second reader).
Branch: `claude/eager-archimedes-ybwww8`, head `546f9e3`.
Date: 2026-12-17.

---

## Part I. Addendum Review — Commit `16df7c0` (E2 Should-Fix Items 1–5)

**Verdict: ACCEPT.** All five should-fix items from `collaboration/reviews/E2-antigravity.md` landed cleanly, the two measured deviations from the review sketch are strictly better than the sketch, and every artifact hash and gate reproduced independently.

### 1. Independent Build & Hash Verification

Rebuilt from scratch in a clean scratch directory (`scratch/e2b_repro`) running `engine/itemE2_taqrib_audit.py`, `engine/itemE2_sahabi_audit.py`, `engine/itemE2_pointer_audit.py`, `engine/itemE2_apply.py --edges graph_v49g4pre_edges.jsonl`, and `engine/graph_rebuild_g10.py`:

| Artifact | Verified SHA-256 | Match vs `g10D` / reviewed `7C4DFD54` |
|---|---|---|
| `tahdhib_merged_v49ksc.jsonl` | `E5493CCE6E50253D360A2326DD73A00309EEEADBE2919BCD37ECA85BE0C8C9EE` | Byte-identical to `g10D`; exact 4-row diff vs `7C4DFD54` |
| `graph_v49g4_edges.jsonl` | `A8724B61F814CB1A58857B23AC3CBB2A9376E1CD657AEEB54EA3ED875F6587B2` | Byte-identical to `g10D` and prior `E2` build |
| `graph_v49g4.jsonl` | `2A9AFDB6F7782717881D5C408515FCCC5B4AA84B54E6BAA068F24807A36076A3` | Byte-identical to `g10D` and prior `E2` build |

Exact row-by-row diff between reviewed `7C4DFD54` and fixed `E5493CCE` confirms **exactly 4 rows changed**:

1. **Row 3259** (`٣٧٧٠ - د: عبد الرحمن بن أبي بكر، حجازي`): `is_sahabi: True -> False`, `is_sahabi_v1: False -> None` (Fix 4).
2. **Row 4618** (`القعقاع بن اللجلاج ... ٤٨٨٩ - م د س: قعنب التميمي الكوفي`): `taqrib: None -> #5559 قعنب التميمي الكوفي`, `taqrib_misjoin -> None` (Fix 5).
3. **Row 7634** (`• - العطار: جماعة...`): `is_sahabi: True -> False`, `is_sahabi_v1: None -> True` (Fix 3).
4. **Row 7835** (`• - الأعور: جماعة...`): `is_sahabi: True -> False`, `is_sahabi_v1: None -> True` (Fix 3).

### 2. Code Audit of Fixes 1–5 & Two Measured Deviations

- **Fix 1 (`engine/graph_rebuild_g10.py`):** Confirmed `add_edge` `prio` includes `'list_resolved': 2, 'identity_bound_e1': 2`; `MERGED` uses `is not None`; `unmerge()` follows chains with cycle guard `seen`; duplicate `NUM_AR` removed; docstring counts updated (`69,030 / 11,363 / 0.454 / 2,836 / 17,261`).
- **Fix 2 (`engine/itemE2_apply.py`):** Confirmed `'era_teachers_e2'` added to `RESTORE` and docstring tab typo fixed.
- **Fix 3 (`engine/itemE2_sahabi_audit.py`):** Confirmed `•`-starting chunks now emit `BULLET_CHUNK` (`new=False`) instead of `continue`. Total audit rows rise `9,659 -> 9,667` (`+8` rows: `294, 295, 7634, 7647, 7740, 7793, 7835, 7849`), clearing the exact two `old=True` collective rows (`7634`, `7835`).
- **Fix 4 deviation (`engine/itemE2_sahabi_audit.py` `RAWA_LAHU`):** Restricting the `روى له`/`روي له` cut to shorten only the 400-char fallback window (when `CUT` does not match) is strictly right. Diffing `itemE2_sahabi_audit.jsonl` shows **1** verdict change (`row 3259`: `True -> False`, removing the false `من الصحابة` hit after `روى له أبو داود`) and 25 opening-text-only changes with identical verdicts; `1921`, `2022`, `2531`, and `8346` all stay `False`.
- **Fix 5 deviation (`engine/itemE2_taqrib_audit.py` `XREF_AGREE` `SHORT` + `nisbas()`):** Requiring `>= 2` shared true nisbas on `SHORT` xref tails and skipping tokens immediately after `عبد` is strictly better precision:
  - Rescues `row 4618` (`قعنب التميمي الكوفي` ↔ `#5559`, 2 shared true nisbas: `التميمي`, `الكوفي`).
  - Correctly blocks `row 6780` (`أبو الدهماء العدوي البصري` ↔ `#8086 أبو الدهماء البصري الصغير`, only 1 shared nisba `البصري`) and `row 7000` (`أبو عبد الصمد عبد العزيز بن عبد الصمد العمي البصري` ↔ `#8224 أبو عبد العزيز`, where `العزيز` follows `عبد`).
  - Only other corpus-wide diff in `itemE2_taqrib_audit.jsonl`: `row 10539` (`عروة بن عياض بن عمرو بن عبد القاري`) drops `القاري` from its candidate nisba list (`['القاري'] -> []`), with no verdict change (`SYN_UNIQUE`, `shared = 4`).

### 3. Independent Gate Verification on `E5493CCE` + `g4`

Ran all four gates in fresh scratch directories (`scratch/e2b_dq` with `E5493CCE` staged as both `v49ks` and `v49is`, frozen `layer3_edges_ent20h.jsonl`, and `scratch/e2b_bg`):

- **Daraqutni (`daraqutni_eval_item5d.py`):** `75/75/76` (`23/25` stratum 1, `52–53/67` stratum 2, `0` unassembled).
- **Mode A (`ilal_score_ent28.py` at `-0.5, 1.0`):** `36/68/36` (`fired 67, tier1 3, +8 -2`). (With Layer 3 rebuilt on `E5493CCE` + `g4`, `36/70/36`.)
- **Mode B (`ilal_score_b_ent26.py`, `ILAL_BOUND=ilal_bound_ent3.jsonl`):** `51/89` (`0.57`).
- **Binder golden (`itemA_gate.py`):** `46/50` (`fail 4`: `23, 30, 37, 47`; `unlocated 0`).

E2 is complete and ready for the combined rescore.

---

## Part II. Review of Decision 121 (`546f9e3` & `collaboration/claude_inbox/round-121/`)

**Verdict: ACCEPT RECOMMENDATION (`Z + T1`) WITH TWO FACTUAL CORRECTIONS AND EXPLICIT CASCADE GATES.** (Ruling written into `collaboration/decisions/121-pass1-sigma-beta-hyperprior.md`.)

### 1. Verification of the 188-Fit Grid & Independent Reproduction

- Audited all `188` `cv_result.json` files in `scratchpad/fitcv/runs`. Fold-by-fold CV signs match Decision 121's table exactly (`zero > free` 5/5 on both axes; `fixed1.0 > zero` 5/5 on both axes; `fixed1.5` vs `fixed1.0` 3/5 on `mem`, 5/5 on `hon`).
- **Should-fix / unreported convergence detail:** **40 of 188 runs did not converge**: 39 high-`sigma_beta` runs (`fixed2.0`, `fixed3.0`, `fixed5.0`, nearly every `mem` fit and `ksc_fixed5.0_-1` `hon`) stopped at `maxiter=500` (`STOP: TOTAL NO. OF ITERATIONS REACHED LIMIT`), plus `is_free_2` (`ABNORMAL`). All `zero`, `box`, and `fixed0.05..1.5` runs converged cleanly with `fpe = 0`.
- **Root-cause confirmation on `pen = -K * lsb`:** On `v49ksc`, `K` counts every critic string in the table, including **`19/524` `mem` critics (`21/456` `hon`) with `n_calib == 0`** and **`264/524` `mem` (`219/456` `hon`) with `n_calib == 1`**. In joint MAP, `n_calib == 0` critics contribute `0` to `beta²` while still pulling `-K * lsb -> +inf`, guaranteeing boundary collapse under `box` (`lsb = -3.0` on 100% of runs).
- **Independent reproduction (`scratch/repro_121`):** Re-ran `fit_pass1_ent19_cv.py` (`SB_MODE=zero`, `FOLD=-1`) on `v49ksc`, `v49js`, and `v49js_moved_rejected`:
  - `ksc|zero`: `fpe=0`, `hon abar=1.1498`, `mem abar=1.9481`, frozen Spearman `0.7279` (`n=1391`), common `0.5873` (`n=1625`), `exact_match_claude_posteriors=True`.
  - `js|zero`: `fpe=0`, `hon abar=1.1452`, `mem abar=1.9425`, frozen `0.7270`, common `0.5846`, `spA3=0.6594`, `exact_match=True`.
  - `jsmv|zero`: `fpe=0`, `hon abar=1.1447`, `mem abar=1.9418`, frozen `0.7261`, common `0.5841`, `spA3=0.6592`, `exact_match=True`.
  - Round-101 move neutrality under `zero` is independently verified.

### 2. Attack on the 5-Fold CV Selector & the Selection Argument

We reconstructed exact per-observation held-out log-likelihoods (`ksc` folds `0..4`, `total delta = +1490.2 nats` on `mem`, `+382.7 nats` on `hon` for `fixed1.0 - zero`) and decomposed the gain by narrator training count (`n_train`) and critic book type:

1. **Singleton / thin-evidence inflation (`mem`):**
   - `n_train == 0` (prior-only singletons, `n=2,290`): `+384.2 nats` (**`25.8%`** of total CV gain, `+0.1694 nats/w`).
   - `n_train == 1` (`n=3,067`): `+277.6 nats` (**`18.6%`**, `+0.0918 nats/w`).
   - Together, **`44.4%`** of the `mem` CV gain comes from narrators with `<= 1` training verdict, where `beta_k` predicts the marginal base rate of the cited book rather than relative critic severity.
2. **Symmetric two-sided book selection (`mem` top CV drivers):**
   - `#1` single driver is a ***thiqāt* book**, not a *duʿafaʾ* book: `أحمد بن عبد الله العجلي` (`+297.4 nats`, **`20.0%`** of the entire `mem` CV gain, `beta = +2.776`, `94.7% >= 3`, `mean_other_y = 3.05`), followed by `أبو حاتم` (`+158.6`, `10.6%`), `البخاري` (`+150.7`, `10.1%`, `75.0% <= 1`), `محمد بن سعد` (`+125.2`, `8.4%`, `89.5% >= 3`), `يحيى بن معين` (`+107.2`, `7.2%`), `ابن حبان` (`+86.6`, `5.8%`, `77.0% <= 1`, stripped to *al-Majruhin* in round 26), `ابن المديني` (`+64.4`, `4.3%`, `beta = +2.509`), `أبو الفتح الأزدي` (`+52.3`, `3.5%`), and `أبو جعفر العقيلي` (`+47.8`, `3.2%`).
   - Meanwhile, on `n_train >= 3` general core critics (`n=6,970` `mem`, `n=4,147` `hon`), `fixed1.0` still beats `zero` (`+0.0462 nats/w` `mem`, `+0.0320 nats/w` `hon`), confirming that real severity signal coexists underneath the selection artifact.
3. **Selection vs. within-narrator harshness regression (39 big `mem` critics, `n_calib >= 50`):**
   - Separating `mean_other_y` (mean score of *other* critics on the same narrators, `n_other >= 2` — quotation selection) from `within_diff` (`mean(y_k - mean_other_y)` on the same narrators — true relative harshness):
     - `corr(beta, mean_other_y)`: `r = +0.637`, `rho = +0.648`, `R² = 0.405`.
     - `corr(beta, within_diff)`: `r = +0.821`, `rho = +0.857`, `R² = 0.674`.
     - Joint OLS: `R² = 0.884` (`std coefs: selection +0.693, harshness +1.047`).
   - **Sign-flip counterexamples proving `beta_k` is unidentifiable on the current likelihood:**
     - `ابن عدي` (`beta = -1.317`, `within_diff = +0.162`, `mean_other_y = 1.67`) and `أبو أحمد بن عدي` (`beta = -1.058`, `within_diff = +0.056`, `mean_other_y = 2.21`) are **more lenient** than peer critics on the same narrators, yet get strict penalties near `أبو حاتم` (`-1.379`, balanced pool `mean_other_y = 2.52`, genuine `within_diff = -0.429`, `n=2,027`).
     - `ابن حجر` (`beta = -2.208`, `within_diff = -0.219`, `mean_other_y = 1.56`) gets an extreme strict offset from selective `قلت:` interventions on weak narrators.
     - `أحمد` (`beta = -0.734`, `within_diff = +0.158`, `mean_other_y = 2.09`) flips sign relative to `أحمد بن حنبل` (`-0.097`) and `أبيه` (`+1.957`).
4. **Laplace marginal test for Option D (`v49ksc`):**
   - Diagonal Laplace approximation over `beta_k` (`log L(beta*) - 0.5*sum(beta²)/s² - 0.5*sum_k log(1 + s² H_kk)`) cleanly cancels `-K * lsb` and peaks at **`sigma_beta = 1.50` on `mem`** (`Laplace_logML = -11,179.2`, `eff_df = 273.4 / 524`) and **`2.00` on `hon`** (`+4,694.1`, `eff_df = 141.5 / 456`) — matching 5-fold CV. Option D fixes the numerical funnel only and lands on the same selection-contaminated, alias-split offsets as Option C.

### 3. Two Factual Corrections to Decision 121 (Should-Fix in Doc/Design Record)

1. **`«أبيه»` is Aḥmad ibn Ḥanbal, not Abū Ḥātim.** Decision 121 line 112 describes `«أبيه» +1.96` as *"Ibn Abī Ḥātim's 'my father'"*. Inspecting all `100` `grm_eligible` groups with `critic == "أبيه"` in `v49ksc` shows `99` via `عبد الله بن أحمد بن حنبل`, `7` via `صالح بن أحمد بن حنبل`, `3` via `عبد الله بن أحمد`, `1` via `عبد الله أحمد بن حنبل`, and **`0`** from Ibn Abī Ḥātim. The split is three-way on Imam Aḥmad (`أحمد -0.734` / `أحمد بن حنبل -0.097` / `أبيه +1.957`, `2.69`-logit spread), alongside `العجلي` (`-0.080`) vs `أحمد بن عبد الله العجلي` (`+2.776`, `2.86` logits), `علي بن المديني` (`+0.123`) vs `ابن المديني` (`+2.509`, `2.39` logits), and `الخطيب` (`-0.430`) vs `أبو بكر الخطيب` (`+1.746`, `2.18` logits).
2. **`6100` (Muʿallā) and `5395` were `canon -> zero` convergence movers, not `zero -> sb1` movers.** Because `movers.py` compared `fixed1.0` against unconverged `canon` instead of converged `zero`, Decision 121 lines 106–109 attributed both examples to `sigma_beta = 1.0`. Decomposing `canon -> zero` vs `zero -> sb1`:
   - `5395` (`ثقة`, homonym-polluted `['ثقة', 'كذاب']`): `canon +1.38 -> zero -1.42` (`dz = -3.11 z`), `zero -> sb1 -1.88` (`dz = -0.16 z`). Identical pattern on `5393` (`-2.85` vs `-0.15`), `5353` (`-2.48` vs `-0.26`), and `5418` (`-2.51` vs `-0.17`). Cause: unconverged `canon` had `mem cut[0] = -9.696` (`abar = 3.262`), sending `y = 0` verdicts onto the `0.01` outlier floor when mixed with `y = 4`; converged `zero` restores `cut[0] = -3.677` (`abar = 1.948`).
   - `6100` (Muʿallā, `متهم بالوضع`): `canon -2.93 -> zero -1.37` (`dz = +2.09 z`), `zero -> sb1 -1.67` (`dz = +0.03 z`; Ibn ʿAdī is not even a `grm_eligible` `mem` group on row `5609`).
   - **True `zero -> sb1` movers** actually strengthen the case against `C`: `matruk`/`daif` narrators rise `+0.81` to `+1.12 z` (`يحيى بن عثمان القرشي` `-0.49 -> +0.22`, `4536 عنبسة` `-1.28 -> -0.60`, `2093` `-0.99 -> -0.37`, `1543`, `6111`, `3579`), while `thiqa` narrators relying on al-ʿIjlī/Ibn Saʿd fall `-0.67` to `-0.79 z` into negative scores (`3736` `+0.57 -> -0.42`, `2291` `+0.45 -> -0.48`, `7164` `+0.24 -> -0.64`).
   - Across frozen Taqrib grade buckets, `zero` widens `ثقة - متروك` separation (`1.662 -> 1.785`) and nearly halves `متروك` within-class SD (`0.986 -> 0.576`), whereas `sb1` narrows separation (`1.694`) and inflates within-class SD on every grade.

### 4. Audit of `Z`'s `hon` Axis Shift and Downstream Gate Regressions

- **`hon` axis (`rank corr 0.454` all, `0.771` `n_obs >= 3`):** Driven by `hon abar` converging `5.368 -> 1.150` (`cut [-7.08, -6.02] -> [-4.66, -3.70]`) plus `341` E2 `is_sahabi` flips (`rho = -0.790` on flipped rows). Held-out frozen Taqrib honesty AUC **improves** under `zero`: liar/fabricator (`n_pos=9`) `0.6873 -> 0.7462` (`sb1 0.7016`); fabricator+`matruk` (`n_pos=119`) `0.8765 -> 0.9046` (`sb1 0.8996`).
- **Mode A Category `36 -> 33` (`dq8canon` vs `dq8zero` at `-0.5, 1.0`):** Exact case diff finds 5 flips (`+1` gain, `-4` losses):
  - **4/4 losses are frozen `ilal_bound_ent3` misbindings:** `431` (`شعيب بن أبي حمزة -> row 1398 حمزة بن أبي حمزة`), `666` (`علي بن هاشم -> row 9574 نصر بن علي`), `938` (`سعيد بن أبي الحسن -> row 8869 سعيد بن مسلمة`), `1421` (`معمر -> row 9109 عبد الله بن عبد الرحمن بن معمر`).
  - **1/1 gain is cleanly bound:** `1143` (`اليمان بن عدي الحضرمي -> row 6483 يمان بن عدي الحضرمي`, `لين الحديث`).
- **Mode B `51 -> 50`:** 3 flips (`+1` gain `334` `روح بن أسلم` `ضعيف`, `-2` losses: `1448` misbound hub `الزهري -> row 9056 طلحة بن عبد الله`, and `2085` borderline `وكيع بن الجراح` `1.39 -> 1.68` vs `1.62`).
- **Daraqutni:** Improves `75/75/76 -> 77/77/78` (`+2` stratum-2 local splits).

### 5. Incidental Nit (Out of Scope for 121)

- `engine/layer3_build_ent20h.py` defines `_ROWIDX = {id(r): i for i, r in enumerate(rows)}` at line 10 and then shadows it with `_ROWIDX = {}` at line 65 right before `p_mode(r)` uses `_ROWIDX.get(id(r))`, silently disabling `_E3_TIERS` lookups in Layer 3. Log and fix as a separate tracked item — do not fold silently into the `fit_pass1_ent21.py` PR.
