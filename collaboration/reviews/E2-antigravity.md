# Antigravity Second-Reader Review — Item E, Round E2 (`6c6923a`)

**Reviewed commit:** `6c6923a440717c77cb4b747a2d489bdbf04d23f6` on `claude/eager-archimedes-ybwww8` (implementing Ruling 119 `c4367fe` and raising Decision 120).
**Reviewer:** Antigravity (design judge / second reader), 2026-12-17.
**Verdict:** **ACCEPT WITH FIXES** (no data blockers; 1 design-record factual error in §R / `GOAL.md` and 4 small code-hygiene/precision fixes to land before merge).

Nothing in `data/canonical/` was modified by the commit. All five scripts (`engine/itemE2_taqrib_audit.py`, `itemE2_sahabi_audit.py`, `itemE2_pointer_audit.py`, `itemE2_apply.py`, `graph_rebuild_g10.py`) are rule-based, stdlib-only (plus numpy in `g10` inherited from `g9`), and cleanly reproducible. Decision 120 has been ruled in `collaboration/decisions/120-itemE2-pointer-rows-and-span-alignment.md` (**G1, P1, D1, E1, M1, R1**).

---

## 1. Independent Reproduction & Determinism

Re-ran the full E2 pipeline in an independent scratch directory starting from `data/canonical/tahdhib_merged_v49ks.jsonl` + `engine/itemE_birth_sanitize.py` + verified E1 `graph_v49g3_edges.jsonl` (SHA-256 `DD8F7B9AF21D4D7EC5A153560FA0B3F06A80A67081202AB6B792AF94D7DB3FE7`), executing `itemE2_taqrib_audit.py`, `itemE2_sahabi_audit.py`, `itemE2_pointer_audit.py`, pre-pass `itemE2_apply.py`, pre-pass `graph_rebuild_g10.py`, final `itemE2_apply.py`, and final `graph_rebuild_g10.py` under both `PYTHONHASHSEED=1` and `PYTHONHASHSEED=12345`:

| Artifact | Independent repro SHA-256 | Matches `g10B` / `round-E2` |
|---|---|---|
| `tahdhib_merged_v49ksc.jsonl` | `7C4DFD54B0E5B86B30B0EC1C539B9DA3B19F9E1FE42388879EED1D51CCA366BD` | Exact (also matches `dq6` & `bg_e2`) |
| `graph_v49g4_edges.jsonl` (seed 1 & 12345) | `A8724B61F814CB1A58857B23AC3CBB2A9376E1CD657AEEB54EA3ED875F6587B2` | Exact & byte-deterministic across seeds |
| `graph_v49g4.jsonl` (seed 1 & 12345) | `2A9AFDB6F7782717881D5C408515FCCC5B4AA84B54E6BAA068F24807A36076A3` | Exact & byte-deterministic across seeds |
| `itemE2_changes.jsonl` | `9457C068488D5F50CB82268856BF520280C377E56EFAF52B569AAFAB2B4644F7` | Exact vs `round-E2/` |
| `itemE2_summary.json` | `3EA43CB7EDBF14848F75AAAEB1C89BA852341BB37F42298D7667A02661A275F9` | Exact vs `round-E2/` |

All audit counts reproduced verbatim:
- Taqrib audit: `AGREE 5,607`, `CONFLICT_NAME 260`, `SHORT 333`, `CONFLICT_DEEP 74`, `VARIANT 34`, `XREF_AGREE 6`, `SWAP 34` (17 pairs), `ALT_AGREE 9`; synthesis `SYN_UNIQUE 404`, `SYN_NONE 671`, `SYN_MUBHAM 33`, `SYN_AMBIG 43`.
- Sahabi v2b audit: `9,659 / 9,824` backbone rows with text, `(old, new) = {(F,F): 8,280, (T,F): 607, (F,T): 235, (T,T): 537}`; on AGREE joins vs Taqrib tabaqa 1: old `TP 300 FP 255 FN 44 TN 4,826 (P 0.541, R 0.872)`, v2b `TP 307 FP 24 FN 37 TN 5,057 (P 0.927, R 0.892)`.
- Pointer audit: `248` rows (`RESOLVED 104`, `BULLET_HOLD 67`, `NONE 51`, `XREF_ENTRY 20`, `AMBIG 6`); `0` verdict/target diffs against `round-E2/itemE2_pointer_audit.jsonl`.
- Graph `g4`: `69,030` edges (`17,261` reciprocal, `19,732` `students_only`, `18,123` `teachers_only`, `9,318` `legacy_carry`, `3,766` `kin_resolved`, `607` `list_resolved`, `222` `surgical_patch`, `1` `identity_bound_e1` = `(9696, 4727)`). Independently verified against `six_books_fused_v60.json` + `musnad_ahmad_scored_v3.json`: `11,363` chain-attested (`0.165`), hop-instance coverage `0.4536`, frequent hops `2,836 / 5,875`, era plausibility `30,554 / 30,636 = 0.997`, canaries `4/4`, Maʿmar (`5613`) → al-Zuhri (`9437`) reciprocal, Sufyan ibn Ḥusayn (`2156`) → al-Zuhri (`9437`) reciprocal, Qatada (`2398`) `109` students / `125` teachers, al-Zuhri `142` students.

---

## 2. Ruling 119 Compliance Audit

| Ruling 119 condition | Status | Verification |
|---|---|---|
| **119-1 (SWAP):** keep leading `ابنه`/`بنت`, non-nasab `nisbas()` keeping non-`ي` laqabs, `fit >= 2.5` both sides, outside-pair bucket uniqueness | **MET** | `17 / 17` swaps verified 100% right; `8576⇄8790`, `5190⇄5191`, `5220⇄5222`, `3587⇄7997` eliminated; `994⇄995`, `5558⇄9516`, `6290⇄6291`, `3746⇄3747` cleanly recovered. |
| **119-2 (CONFLICT_NAME 2a + 2b):** mechanical parser fixes, `true_nisbas`, inverse-uniqueness across 2b & 5, keep SHORT/VARIANT/ALT_AGREE/CONFLICT_DEEP | **MET** (1 small gap) | `260` purged (27 valid joins rescued), `73` homed (`15/15` hand-read right; `5054→5056` eliminated). Small gap: `XREF_AGREE` requires `== 'AGREE'`, falsely purging `4618` (`قعنب التميمي`, `SHORT`). See Should-fix #5. |
| **119-3 (Deaths):** restore `taqrib_unconfirmed` + `era_window_san`, Step-1A v4 corroborated-override, preserve `manual_override_r101`, emit manifest | **MET** (1 hygiene gap) | `4001` (`250`) and `4927` (`271`) cleanly restored; `9719` (`manual_override_r101`) moved from stale `91` to `151` without mutating override records; E2-d catches `4902`. Hygiene gap: `'era_teachers_e2'` missing from `RESTORE` (Should-fix #3). |
| **119-4 (Companion flag):** adopt 4(a) text-only with `v2b` fixes; reject 4(b) | **MET** (1 small gap) | Taqrib never used as input; `v2b` lifts precision `0.541 → 0.927` (`FP 24`) and recall `0.872 → 0.892`; Khabbab `1560`, Abu Murra `7205`, Shaddad `2403` rescued. Small gap: `•`-starting glossary chunks skipped via `continue` instead of set `False`, leaving `7634` and `7835` True (Should-fix #4). |
| **119-5 (Synthesis twins):** exclude Mubhamat, `true_nisbas` + `بغير/بلا` gloss, inverse-uniqueness across 5 & 2b, order `1→2→3(prelim)→5→3(final)`, keep Rule 8(b) on `deg >= 1` | **MET** | `138` twins applied (`20/20` hand-read right); all 4 prior FPs (`11017→3465`, `11034→8737`, `10454→3508`, `10400→9757`) eliminated; `10453→3508` and `10905→5914` cleanly recovered. |
| **Extra conditions:** no duplicate live `taqrib.no` on touched rows, row-level manifests, Spearman on both label sets, frozen gates, no `data/canonical/` edits | **MET** (Mode A & Pass-1 ruled in 120) | Invariant asserted (`0` duplicates on touched rows; `45` untouched pre-existing counted); `0` chained `merged_into`; all manifests committed; Mode A `36/68/36` ruled **M1** and Pass-1 `R1` diagnosis corrected in Decision 120. |

---

## 3. Reviewer Gate Runs (`dq6`, `bg_e2`) & Pass-1 Audit

Executed directly as reviewer in the staged directories (verified via SHA-256 to match our independent `e2_repro` build):

| Gate | Command | E1 | E2 (reproduced) | Status |
|---|---|---|---|---|
| **Daraqutni frozen-92** | `python daraqutni_eval_item5d.py` | `74 / 75 / 76` | **`75 / 75 / 76`** (s1 `23/25`, s2 `52/67`) | **PASS (+1 baseline)** |
| **ʿIlal Mode B** | `ILAL_BOUND=ilal_bound_ent3.jsonl python ilal_score_b_ent26.py` | `50 / 89` (`0.56`) | **`51 / 89`** (`0.57`) | **PASS (+1)** |
| **Binder golden** | `python itemA_gate.py` | `46 / 50` (fails 22, 23, 37, 47) | **`46 / 50`** (fails 23, 30, 37, 47) | **PASS (=)** |
| **ʿIlal Mode A** | `python ilal_score_ent28.py` | `38 / 68 / 35` | **`36 / 68 / 36`** (Top-1 `−2`, Top-2 `=`, Cat `+1`) | **ACCEPTED (120-M1)** |

- **Mode A inspection (`205`, `264`, `1306`, `431`):** Confirmed directly in `dq6/ilal_bound_ent3.jsonl` that all three lost cases ride on gross frozen misbindings (`205`: `أبي هريرة → 6984` mawla; `264`: `ابن أبي ليلى → 4285` ʿImran, `ابن عمر → 9186` ʿUmar; `1306`: `أبي جعفر الرازي → 4982` his son, `حميد → 9773`, `أنس → 3595`). Ruled **M1** in Decision 120.
- **Pass-1 Spearman forensic audit (important catch):**
  - Checked group counts directly: `v49is` (`27,465`), `v49js` (`27,465`, confirming round-101 group moves were reverted in Round 102), `v49js_moved_rejected` (`27,301`), canonical `v49ks` (`27,441`, differing from `v49is` on only 54 rows from the 30 Step-5D synthesis tombstones, with `0` `is_sahabi` changes).
  - Ran `engine/fit_pass1_ent19.py` independently on `v49is`, `v49ks`, and `v49ksc`:
    - `v49is` refit: `frozen 0.707` / `common 0.579` (`mem negMLL 5949.6`, `abar 3.111`, `sigma_beta 0.0`).
    - `v49ks` refit: hit `RuntimeWarning: divide by zero encountered in scalar divide` in `beta**2 / sig_b**2` and stopped in a degenerate optimum (`mem negMLL 6877.4`, `abar 8.50`, `sigma_beta 0.0`, `frozen 0.690` / `common 0.556`).
    - `v49ksc` refit: reproduced Claude's `frozen 0.697` / `common 0.568` (`labels_own` `0.697 / 0.666`, `hon negMLL -12521.6`, `mem negMLL 8310.1`, `abar 3.50`).
    - Diagnostic run with finite box bound `lsb ∈ [-3, 3]` (preventing the unbounded `-K * lsb → +∞` Type-II MLE singularity): `v49ks` gives `0.727 / 0.584` (`labels_own` common `0.688`), `v49ksc` gives **`0.730 / 0.588`** (`labels_own` common **`0.696`**, Validation A overall `0.586 → 0.604`).
  - Therefore, the `0.708 → 0.690` gap is **not** round-101 group moves—it is an unbounded `sigma_beta → 0` optimizer singularity in `fit_pass1_ent19.py`. Ruled **R1** (keep frozen `ent19` posteriors for E2) with a mandatory doc correction and a separate Decision 121 for the Pass-1 hyperprior.

---

## 4. Independent Hand-Read Manifest Samples (`seed=202612172`)

| Manifest | Sample read | Precision | Wrong / notable row IDs |
|---|---|---|---|
| **Pointer tombstones** (`104` RESOLVED) | 20 random (+ all 22 `why='nisba'` checked) | **20 / 20 (100.0%)** (`22/22` on `nisba`) | None wrong. Only `2` pointers held `taqrib` (`6611→1727`, `7015→92`), both misjoined while targets already had true entries. Only `8/104` (deg `10`) have kunya absent from target's stored header (`2629, 6545, 6571, 6582, 6611, 6650, 6704, 6981`). |
| **Synthesis twins** (`138` applied) | 20 random | **20 / 20 (100.0%)** | None wrong. |
| **Home moves** (`73` applied) | 15 random | **15 / 15 (100.0%)** | None wrong (includes newly unblocked chained homes `6364→6418`, `279→8599`, `5988→5990`, `1118→1119`). |
| **Swap pairs** (`17` applied) | **All 17 pairs** (34 rows) | **17 / 17 (100.0%)** | None wrong. |
| **Sahabi flips** (`842` applied) | 20 random | **18 / 20 (90.0%)** | **`3259`** (`٣٧٧٠ - د: عبد الرحمن بن أبي بكر، حجازي`, Tabiʿi): **false `False → True`** (`formula=من الصحابه`) — entry has no `روى عن`, so `opening()` read 400 chars past `روى له أبو داود` into a note about confusion with `9748` (note `3259`/`9748` also hold each other's Taqrib `#3814`/`#3815`). **`2784`** (`٣١٧٧ - تمييز: عبد الله بن بديل بن ورقاء الخزاعي`, Companion): `True → False` FN because brief `تمييز` entry omits `له صحبة`. |

---

## 5. Findings

### Blockers
None.

### Should-fix (before merge)
1. **Fix false Pass-1 diagnosis in docs (`docs/design-record/GOAL.md` line 1715, `collaboration/claude_inbox/round-E2/itemE2_roundE2_report.md` §Gates):** Remove the claim that round-101 group moves are in `v49ks/ksb` and cause the `0.708 → 0.690` gap; record the measured `sigma_beta → 0` Type-II MLE singularity in `fit_pass1_ent19.py` (with `v49ks` `27,441` groups vs `v49is`/`v49js` `27,465`, not `27,301`) and open Decision 121 for a proper Pass-1 hyperprior.
2. **Fix latent `KeyError` and `unmerge()` in `engine/graph_rebuild_g10.py`:**
   - Add `'list_resolved'` and `'identity_bound_e1'` to `prio` in `add_edge()` (line 398).
   - Guard `MERGED` with `is not None` (line 76) and make `unmerge()` follow chains iteratively (line 77). *(Zero change to current `graph_v49g4` edges.)*
3. **Add `'era_teachers_e2'` to `RESTORE` in `engine/itemE2_apply.py` (line 68):** Ensures candidates rejected by E2-d during `deaths_prelim` are reconsidered in `deaths_final` if `twins` or `sahabi` subsequently provides a tabaqa window. *(Zero change to current `v49ksc`.)*
4. **Emit `new = False` instead of `continue` for `•`-starting glossary chunks in `engine/itemE2_sahabi_audit.py` (lines 159–160):** Currently `continue` leaves stale `is_sahabi = True` untouched on **`row=7634`** (`• - العطار: جماعة، منهم...`) and **`row=7835`** (`• - الأعور: جماعة، منهم...`).
5. **Rescue `XREF_AGREE` `SHORT` with shared true nisba in `engine/itemE2_taqrib_audit.py` (line 271):** Requiring `compare(nasab(tail), T)[0] == 'AGREE'` falsely purged **`row=4618`** (`٤٨٨٩ - م د س: قعنب التميمي الكوفي`, valid TQ#5559). Allowing `SHORT` when `nisbas(tail) & nisbas(tt)` is non-empty rescues `4618` while still purging `6780` and `7000`. *(Optionally also add `روي له|روى له` to `CUT` in `itemE2_sahabi_audit.py` to prevent `row=3259`-style post-verdict opening bleed.)*

### Nits (non-blocking)
1. **Stale hashes & docstring numbers:** Update `collaboration/claude_inbox/round-E2/gates_E2.json` line 217 (`D49FE70E...`, `4D728DFC...` → `A8724B61...`, `2A9AFDB6...`), `engine/graph_rebuild_g10.py` line 18 docstring (`69,034 / 11,356 / 2,835 / 17,257` → `69,030 / 11,363 / 2,836 / 17,261`) and duplicate `NUM_AR` (lines 108/122), and the literal tab `\taqrib` in `engine/itemE2_apply.py` line 32.
2. **`SYN_MUBHAM` `'[]'` heuristic (`engine/itemE2_taqrib_audit.py` line 186):** Caught 4 non-Mubhamat multi-entry rows (`9869`, `9940`, `10182`, `10337`) outside `8503–8524` / `>= 8787`; harmless in E2, cleaner to rely on Mubhamat ranges + phrases (`عن امرأ`, `عن رجل`, `حدثني فلان`).
3. **`itemE2_pointer_audit.py` line 126:** `ta.nisbas(xt + ta.norm(lead).split())` does not exclude `lead`'s nasab words; all 22 `why='nisba'` `RESOLVED` pointers verified 100% true, but `ta.nisbas(xt) | ta.nisbas(lt)` is cleaner.
4. **Kunya-alias residual:** Log the 8 `RESOLVED` pointers whose kunya is truncated out of the target's stored header (esp. `6650 → 5914` Abu Bakra, Binder Golden Case 30) plus the newly observed `3259 / 9748` homonym swap for Item A / a future homonym pass.
