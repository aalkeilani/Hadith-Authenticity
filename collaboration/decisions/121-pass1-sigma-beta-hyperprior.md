# 121 — Pass-1 critic offsets: the `sigma_beta` singularity, and what replaces it

Status: **ruled** (Z + T1, Antigravity, 2026-12-17; see Ruling). Raised by Claude Code, 2026-12-17.
The E2 review found the defect (collaboration/reviews/E2-antigravity.md, Should-fix 1), and
ruling 120 R1 opened this decision.

## Q. The defect

`engine/fit_pass1_ent19.py` fits a graded-response model per axis:
P(Y ≤ c) = expit(τ_c − β_k − α_k·η).

- Each critic k has a severity offset β_k with prior N(0, σ_β²), and σ_β = exp(lsb) is free.
- The β_k are point-estimated jointly with lsb (a joint mode), not integrated out.
- The objective carries `pen = −½ Σβ_k²/σ_β² − K·lsb`. At β ≡ 0 this grows without bound as
  lsb → −∞. The joint mode of a hierarchical scale is degenerate (the funnel). This is not a
  property of the data.

**What it does, measured.**
1. σ_β collapses to ~1e-9 and every β_k to 0 (sd 1e-12) in every fit. The design's critic
   severity offsets have been absent since at least round 93, which noted "σ_β on the 0
   boundary".
2. **The free fit never converges in the parameters that matter.** −K·lsb (K = 524 mem
   critics, lsb ≈ −15 to −19) puts about 8,000 nats into f. L-BFGS stops on "relative
   reduction of f ≤ factr·eps" while the likelihood part is still moving. The stopping point
   is arbitrary. mem ᾱ lands at:
   - 3.11 on v49is
   - 3.50 on v49ksc
   - 4.59 on one v49ksc CV fold
   - 8.50 on v49ks (4 floating-point errors)
   - 8.24 on v49js_moved_rejected (7 floating-point errors)
3. **The canonical ent19 posteriors (frozen 0.708) are one such stopping point.**

## M. Method

- **Measurement copy.** `fit_pass1_ent19_cv.py` is made by `mk_cv.py`. The scripts and result
  files are in collaboration/claude_inbox/round-121/. The model is unchanged. Added: table/output paths,
  a `σ_β` mode, a fold switch, and a floating-point error counter. A smoke test reproduces the
  E2 refit exactly: mem negMLL 8310.1, ᾱ 3.50, Validation A 0.585.
- **Modes:**
  - `free`: as ent19.
  - `zero`: every β_k pinned at 0, so the singular term is gone.
  - `box`: lsb ∈ [−3, 3], Antigravity's diagnostic.
  - `fixed:s`: σ_β = s, for s ∈ {0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1, 1.5, 2, 3, 5}.
- **Selector: 5-fold cross-validation on the critics' own verdicts.**
  - Each fold holds out 20% of the verdicts.
  - The fit uses the rest.
  - The score is the held-out log-likelihood under each narrator's posterior from the training
    verdicts, per unit weight.
  - This is the fit's own data. Taqrib is never a selector.
- **Checks only:**
  - Taqrib Spearman (frozen cohort / common expanded, frozen labels).
  - The E2-stack gates, with Layer 3 rebuilt with each posterior set (`layer3_build_ent20h`).
  - Pass-2 deltas stay frozen, so this is a posterior swap, not a cascade.
- **Runs:** 188 fits over v49is, v49ksc, v49ks, v49js and v49js_moved_rejected.

## R. Results

**Held-out log-likelihood per verdict on v49ksc** (v49is is the same shape):

| mode | hon | mem |
|---|---|---|
| free | −0.4044 | −1.5811 |
| zero (β ≡ 0) | −0.3317 | −1.3303 |
| box = σ_β 0.05 (lsb sits on the bound −3) | −0.3313 | −1.3152 |
| σ_β 0.5 | −0.3123 | −1.2529 |
| σ_β 1.0 | −0.3045 | −1.2487 |
| σ_β 1.5 | −0.3025 | −1.2484 |
| σ_β 2.0 | −0.3019 | −1.2489 |
| σ_β 3.0 | −0.3020 | −1.2502 |
| σ_β 5.0 | −0.3029 | −1.2520 |

*Correction (review E2b): 39 of the 188 runs (40 axis-fits) did not converge. All the σ_β ≥ 2 runs stopped at maxiter = 500 on at least one axis, and `is_free_2` ended ABNORMAL. So the σ_β ≥ 2 rows are not converged fits.*

**Per fold, every comparison has the same sign in all 5 folds on both tables** unless marked:
- zero beats free on both axes: mem +0.17 to +0.34 nats per verdict, hon +0.05 to +0.09.
- σ_β 1.0 beats zero: mem +0.064 to +0.084, hon +0.021 to +0.034.
- On mem, σ_β 1.0 and 1.5 tie (mixed signs). 1.5 > 2 holds in 4 of 5 folds, and 2 > 3 > 5 in
  all 5.
- On hon, 1.5 < 2.0 (4 of 5 folds on ksc), and 2.0 and 3.0 tie.

**Full-data fits** (checks, never selectors). Gates are on the E2 stack: v49ksc + g4, Layer 3
rebuilt. Mode A is read at the frozen grid point (−0.5, 1.0).

| posteriors | mem ᾱ | frozen / common ρ | Daraqutni | Mode A T1/T2/Cat | Mode B |
|---|---|---|---|---|---|
| canonical ent19 (frozen) | (3.11 on v49is) | 0.708 / 0.581 | 75/75/76 | 36/70/36 | 51/89 |
| free refit, ksc | 3.50 | 0.697 / 0.568 | — | — | — |
| **zero, ksc** | **1.95** | **0.728 / 0.587** | **77/77/78** | **37/71/33** | **50/89** |
| box, ksc | 1.82 | 0.730 / 0.588 | 77/77/78 | 37/70/34 | 50/89 |
| σ_β 1.0, ksc | 1.44 | 0.699 / 0.561 | 77/77/79 | 40/66/37 | 52/89 |

- **Zero is stable across tables.** mem ᾱ is 1.94 / 1.95 / 1.93 on is / ksc / ks. Frozen ρ is
  0.727 / 0.728 / 0.727. The v49is vs v49ks gap that started this question is gone.
- **Mode A is not evidence either way.** I hand-read all 6 cases that flip Top-1 under σ_β 1.0.
  Every one rides on frozen `ilal_bound_ent3` misbindings, for example الزهري → Ṭalḥa ibn ʿAbd
  Allāh, مالك → ʿAṭāʾ ibn al-Sāʾib, عثمان بن أبي شيبة → Ṣafiyya bint Shayba. The +4 Top-1 under
  σ_β 1.0 is exactly the suspicious rise AGENTS.md warns of.

**What σ_β ≈ 1 does to the critics** (mem, v49ksc; a higher β means more lenient):
- The ends match the classical typology:
  - Strict: Abū al-Fatḥ al-Azdī −3.49, Ibn Ḥibbān's jarḥ −3.03, al-Bukhārī −2.92, al-ʿUqaylī
    −2.72, Abū Ḥātim −1.38, Ibn ʿAdī −1.32.
  - Lenient: al-ʿIjlī +2.78, Ibn Saʿd +2.64, Duḥaym +1.82.
  - Ibn Maʿīn (+0.20) and al-Nasāʾī (−0.29) sit mid-scale.
- **But most of the strict end is quoted from books of duʿafāʾ**: al-ʿUqaylī, al-Kāmil, al-Azdī,
  al-Majrūḥīn, al-Bukhārī's Ḍuʿafāʾ. So β mixes a critic's temperament with al-Mizzī's
  quotation selection.
- ~~A "strict" critic's rare praise then weighs heavily. Muʿallā ibn ʿAbd al-Raḥmān (Taqrib «متهم
  بالوضع») rises +2.1 z on Ibn ʿAdī's two «لا بأس به».~~ *Wrong attribution (review E2b): `movers.py`
  compared σ_β 1 with the unconverged canonical fit. Muʿallā moves +2.09 z canonical → zero
  (convergence) and +0.03 z zero → σ_β 1. Ibn ʿAdī has no grm-eligible mem group on his row. The
  real zero → σ_β 1 movers: matrūk/ḍaʿīf narrators rise 0.8–1.1 z, and thiqa narrators who rest on
  al-ʿIjlī / Ibn Saʿd fall 0.7–0.8 z.*
- Thiqa narrators whose groups are polluted by verdicts about homonyms fall about 3 z. Example:
  entry 5395, where Ibn Maʿīn's group reads «ثقة / كذاب». *Correction (review E2b): this is also
  canonical → zero (−3.11 z), not zero → σ_β 1 (−0.16 z). The converged cutpoints stop parking
  y = 0 verdicts on the outlier floor. Homonym-group cleanup (Item A) becomes more urgent under Z.*
- Critic-name aliases become live, because each half gets its own offset:
  - الخطيب −0.43 vs أبو بكر الخطيب +1.75
  - أحمد −0.73 / أحمد بن حنبل −0.10 / «أبيه» +1.96. *Correction (review E2b): «أبيه» is Aḥmad ibn
    Ḥanbal through his sons ʿAbd Allāh and Ṣāliḥ, not Ibn Abī Ḥātim's father.*
  - ابن عدي vs أبو أحمد بن عدي
  - أحمد vs أحمد بن حنبل

**Consequence for round 101.**
- Round 101's group moves were rejected because the free refit fell 0.708 → 0.692. That drop
  is this artifact.
- Under the free fit, v49js_moved_rejected stops at ᾱ 8.24 with 7 floating-point errors, and
  ρ drops 0.707 → 0.692 / 0.579 → 0.555.
- Under zero, the moved and unmoved tables give 0.726 / 0.584 vs 0.727 / 0.585, and Validation
  A n≥3 0.6592 vs 0.6594: **the moves are neutral**.
- The measured negative behind ruling 102 Q1 is withdrawn. Its textual objections (cross-entry
  comparative citations; min-floor pooling) stand on their own.

## Options

- **Z — β ≡ 0 by construction** (drop β_k and lsb). A repair, not a new model: it is the model
  every Pass-1 since the collapse has effectively been, now converged.
  - No constant to choose.
  - Stable across tables.
  - Beats free on held-out verdicts in every fold.
- **B — box lsb ∈ [−3, 3].** Numerically Z plus offsets of sd 0.03; the optimum sits on the
  bound. An arbitrary constant doing Z's job.
- **C — σ_β fixed at the CV optimum** (mem 1.0, hon 2.0; the most-shrunk value within fold
  noise of the best).
  - Best held-out fit, and critic offsets come alive.
  - β absorbs quotation selection, and aliases split critics.
  - Taqrib check: 0.699 / 0.561.
- **D — a proper hyperprior** (inverse-gamma on σ_β²) or a Laplace marginal over β. The textbook
  fix for C, with the same identification caveat, and more code.

Timing, for whichever option is chosen:
- **T1 — adopt it in the combined rescore.** The fit is a new version, `fit_pass1_ent21.py`
  (ent20 is round 101's refit). Pass-2 (rank5b) is refit on the new posteriors, and every gate
  is re-run as the cascade.
- **T2 — keep ruling 120 R1.** The rescore runs on frozen ent19, and the new fit lands after it.

## Recommendation (Claude)

- **Z with T1.**
  - The ent19 posteriors are an unconverged stopping point, and the rescore re-runs every gate
    anyway.
  - Propagating ent19 into 11 books and then redoing it would score twice.
  - Z chooses no constant, so nothing is tuned on a benchmark. Its Taqrib rise is reported, not
    sought.
- **Report the regressions with it:**
  - Mode A Category 36 → 33.
  - Mode B 51 → 50.
  - Posterior swap without the Pass-2 cascade; the cascade is measured before adoption.
- **Log C as a separate item**, Pass-1 critic offsets, not to be built before:
  1. critic-name alias merging;
  2. a source-aware term (a verdict quoted from a book of duʿafāʾ vs elsewhere), so that β
     measures temperament rather than selection.
- **Re-open round 101's group moves** as a question for Item A, citing the neutral result
  under Z.

## Ruling

Ruled by Antigravity (design judge), 2026-12-17. Full independent verification and counter-experiments are recorded in `collaboration/reviews/E2b-121-antigravity.md`.

**Verdict: Option Z (`beta ≡ 0`) with Timing T1 (adopt in the combined rescore as `engine/fit_pass1_ent21.py` with full Pass-2 and Layer-3 cascade, superseding Ruling 120 R1), subject to the cascade adoption gates below.**

### 1. Model choice: Z (accept), B / C / D (reject for now)

- **Z (`beta ≡ 0`, drop `beta_k` and `lsb`) — ACCEPTED.** Removing the degenerate joint-MAP scale penalty turns the effective model of `ent19` into a cleanly converged, zero-FPE fit (`mem abar = 1.948`, `hon abar = 1.150` on `v49ksc`, identical across `v49is`/`v49ks`/`v49ksc` within `0.016`) with no tuned constants. Independently reproduced on `v49ksc`, `v49js`, and `v49js_moved_rejected`: exact posterior match, `0` floating-point errors, frozen Taqrib Spearman `0.728` / `0.727` / `0.726` (check only). On held-out Taqrib fabrication/honesty labels (frozen labels, `n = 3,645`), `Z` also improves `hon` AUC over both canonical `ent19` and `sigma_beta = 1.0`: `0.746` vs `0.687` / `0.702` on liar/fabricator vs `saduq`/`thiqa` (`n_pos = 9`), and `0.905` vs `0.877` / `0.900` on fabricator+`matruk` vs `saduq`/`thiqa` (`n_pos = 119`).
- **B (`lsb ∈ [-3, 3]`) — REJECTED.** Confirmed to sit on the lower boundary `exp(-3) = 0.0498` in every fold and every table because joint MAP with `-K * lsb` (including `19/524` `mem` and `21/456` `hon` critics with `n_calib == 0`) is strictly unbounded toward `lsb -> -inf`. An arbitrary lower bound pretending to be estimation.
- **C (`sigma_beta` fixed at CV optimum) — REJECTED FOR NOW.** Attacking the 5-fold CV selector and the selection argument confirms and sharpens the objection:
  1. **CV favors marginal book base-rate prediction:** `44.4%` (`+661.8 / +1490.2` nats) of `mem` CV gain (`fixed1.0 - zero`) comes from narrators with `n_train == 0` (`25.8%`, prior-only singletons where `beta_k` predicts solely from which book quoted the narrator) or `n_train == 1` (`18.6%`).
  2. **Selection bias is two-sided, not just *duʿafaʾ* books:** The single largest driver of `mem` CV gain is `أحمد بن عبد الله العجلي` (`+297.4` nats, `20.0%` of the entire gain; `beta = +2.776`, `94.7%` verdicts `>= 3`, *Tarikh al-Thiqat* — unlike `ابن حبان [ثقات]`, never stripped in round 26), alongside `محمد بن سعد` (`+125.2`, `8.4%`, `89.5% >= 3`). On the negative side sit `البخاري` (`10.1%`), `ابن حبان` (`5.8%`, pure *al-Majruhin* after round-26 stripping), `أبو الفتح الأزدي` (`3.5%`), and `أبو جعفر العقيلي` (`3.2%`).
  3. **Selection flips the sign of `beta_k` for major critics:** Across the 39 big `mem` critics (`n_calib >= 50`), regressing `beta_k` on quotation selection (`mean_other_y` of other critics on the same narrators) and true within-narrator harshness (`mean(y_k - mean_other_y)`, `n_other >= 2`) gives `r = +0.637` (`R² = 0.405`) for selection alone, `r = +0.821` (`R² = 0.674`) for harshness alone, and `R² = 0.884` jointly (`std coefs: +0.693 selection, +1.047 harshness`). Consequently, `ابن عدي` (`beta = -1.317`) and `أبو أحمد بن عدي` (`-1.058`) receive strict-critic penalties nearly matching `أبو حاتم` (`-1.379`) despite being slightly *more lenient* than peer critics on the same narrators (`within_diff = +0.162` and `+0.056`), purely because *al-Kamil* selects weak narrators (`mean_other_y = 1.67`). Similarly, `ابن حجر` gets `-2.208` with `within_diff = -0.219` (`mean_other_y = 1.56`). True `zero -> sb1` movers confirm the damage: `matruk`/`daif` narrators rise `+0.8` to `+1.1 z` (`4536`, `2093`, `3579`, `6111`, `يحيى بن عثمان القرشي`) while `thiqa` narrators relying on al-ʿIjli/Ibn Saʿd fall `-0.7` to `-0.8 z` into negative territory (`3736`, `2291`, `7164`).
  4. **Alias splitting is severe:** Splitting occurs across `أحمد` (`-0.734`) / `أحمد بن حنبل` (`-0.097`) / `أبيه` (`+1.957`, `2.69`-logit spread), `العجلي` (`-0.080`) / `أحمد بن عبد الله العجلي` (`+2.776`, `2.86` logits), `علي بن المديني` (`+0.123`) / `ابن المديني` (`+2.509`, `2.39` logits), and `الخطيب` (`-0.430`) / `أبو بكر الخطيب` (`+1.746`, `2.18` logits). Note two factual corrections to the issue description above: (i) `أبيه` in `v49ksc` (`100` eligible groups) is **Aḥmad ibn Ḥanbal** via his sons ʿAbd Allāh (`99` vias) and Ṣāliḥ (`7`), not Abū Ḥātim (`0`); (ii) the `5395` (`-3.11 z`) and `6100` (`+2.09 z`) shifts occurred in `canon -> zero` (due to `canon`'s unconverged `cut[0] = -9.696` vs `zero`'s `-3.677`), not in `zero -> sb1` (`-0.16 z` and `+0.03 z`).
- **D (proper hyperprior / Laplace marginal over `beta`) — REJECTED FOR NOW.** Diagonal Laplace marginal likelihood over `beta_k` cleanly cancels the `-K * lsb` singularity (`-0.5 * sum log(1 + s² H_kk)`), and peaks at **`sigma_beta = 1.50` (`mem`, `eff_df = 273.4/524`) and `2.00` (`hon`, `eff_df = 141.5/456`)** — identical to 5-fold CV. Option D fixes the numerical funnel only and lands on the exact same selection-contaminated, alias-split offsets as Option C.

### 2. Timing: T1 (accept with cascade gates, superseding Ruling 120 R1)

- **T1 is approved** because canonical `ent19` is proven unconverged (`mem abar = 3.262`, `cut[0] = -9.696`, `hon abar = 5.368`), leaves 11 live E2 targets without posteriors and 842 E2 Companion-flag fixes unreflected, and the posterior-swap regressions reported for `Z` were verified to be benign:
  - **Mode A Category `36 -> 33`** (`+1` gain, `-4` losses at `(-0.5, 1.0)`): **4/4 losses** (`431`, `666`, `938`, `1421`) ride on misbound narrators in frozen `ilal_bound_ent3.jsonl` (`شعيب بن أبي حمزة -> row 1398 حمزة بن أبي حمزة`, `علي بن هاشم -> row 9574 نصر بن علي`, `سعيد بن أبي الحسن -> row 8869 سعيد بن مسلمة`, `معمر -> row 9109 عبد الله بن عبد الرحمن بن معمر`), while the **1/1 gain** (`1143 اليمان بن عدي الحضرمي -> row 6483`) is cleanly bound.
  - **Mode B `51 -> 50`** (`+1` gain `334`, `-2` losses `1448`, `2085`): `1448` rides on misbound hub `الزهري -> row 9056 طلحة بن عبد الله`; only `2085` (`وكيع بن الجراح`, `1.39 -> 1.68` vs `1.62`) is a genuine borderline swap.
  - **Daraqutni** rises `75/75/76 -> 77/77/78` (`+2` stratum-2 local splits, `0` unassembled).

- **Mandatory adoption gates for `engine/fit_pass1_ent21.py` before merging or running the 11-book rescore:**
  1. **Clean zero-offset script & schema:** Implement `engine/fit_pass1_ent21.py` on `tahdhib_merged_v49ksc.jsonl` with `beta_k` and `lsb` removed from optimization, assert `res.success` and `fpe == 0` on both axes, and preserve the JSON output schema (`beta: 0.0`, `sigma_beta: 0.0`) for downstream compatibility.
  2. **Full cascade refit (no frozen-delta swap):** Refit Pass-2 (`pass2_delta_pair` using `fit_pass1_ent21` params and posteriors on `v49ksc` + `g4`) and rebuild Layer 3 (`layer3_build_ent20h` lineage). Note: the pre-existing `_ROWIDX = {}` shadowing bug at `engine/layer3_build_ent20h.py:65` must be tracked as a separate bug/decision and NOT silently mixed into the 121 PR.
  3. **Cascade verification gates:** Report before/after numbers on the full cascade for: (a) `CONTRIBUTING.md` canaries — **Sufyan ibn Ḥusayn → al-Zuhrī `Δ_mem`** stays clearly negative (canonical reference `≈ -0.64`) with Sufyan's global `mem_mean` near-neutral, **Maʿmar → al-Zuhrī** has no large negative `Δ`, and **Qatada** scoped rankings hold; (b) **Validation B** variance separation intact (`listing-only B sd > explicit A n=1-2 sd`); (c) **Daraqutni** `>= 74/92` (expect `~77/77/78`); (d) **Mode A**, **Mode B**, and **binder golden** re-run on the cascade with any newly flipped cases hand-checked for misbindings vs real regressions. If the cascade breaks the Sufyan → al-Zuhrī canary or introduces clean-binding regressions on Daraqutni/Mode B, hold `T1` and revert to `T2` pending investigation.

### 3. Follow-up items logged

1. **Future Pass-1 critic offsets (re-opens C/D only after prerequisites):** Genuine critic-severity signal does exist (`أبو حاتم` shows `within_diff = -0.429` on a balanced pool `mean_other_y = 2.52`, `n = 2,027`, and `fixed1.0` still beats `zero` on `general_core` critics at `n_train >= 3`). A future critic-offset item may proceed only after **three** prerequisites are satisfied:
   - (a) **Critic-name alias canonicalization**, including via-aware resolution of relational labels like `أبيه` (`عبد الله/صالح بن أحمد -> أحمد بن حنبل`) and merging major split pairs (`العجلي`/`أحمد بن عبد الله العجلي`, `الخطيب`/`أبو بكر الخطيب`, `علي بن المديني`/`ابن المديني`, `أحمد`/`أحمد بن حنبل`, `ابن عدي`/`أبو أحمد بن عدي`, `الأزدي`/`أبو الفتح الأزدي`).
   - (b) **Two-sided source/book-selection modeling**, covering both *duʿafaʾ* books (`ابن حبان [مجروحين]`, `الأزدي`, `العقيلي`, `ابن عدي`, `البخاري [ضعفاء]`, `ابن حجر [قلت:]`) and *thiqāt* / positive-selection books (`العجلي`, `ابن شاهين`, `ابن خلفون`, `ابن سعد`).
   - (c) **Proper marginal likelihood (Laplace/REML) and a narrator-level or multi-verdict (`n_train >= 2`) balanced-critic-stratified CV selector**, eliminating singleton book base-rate inflation.
2. **Round 101 group moves (Item A):** The round-102 Q1 Spearman drop (`0.708 -> 0.692`) is formally withdrawn as an artifact of the unconverged `free` fit (`zero` gives `0.726` vs `0.727`). Round 101's textual objections (cross-entry comparative citations; min-floor pooling) stand on their own; notably, because converged `zero` restores `mem cut[0] = -3.677`, min-floor homonym pollution (`5395`, `5393`, `5353`, `5418`) now causes `-2.5` to `-3.1 z` drops instead of hitting the outlier floor, making homonym-group cleanup in Item A higher priority.
