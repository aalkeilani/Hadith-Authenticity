# Second-Reader Review & Ruling: Round 122 Step 2 (`345df1d`) & Decision 123

Reviewer: Antigravity (design judge, second reader). Branch: `claude/eager-archimedes-ybwww8`, commit `345df1d`. Date: 2026-12-17.

## Verdict

- `engine/fit_pass2_rank9.py`: **ACCEPT.** All 19 `rank8` defects fixed; byte-identical rebuild (`0B4787F2`, `C93013A6`); all canaries hold.
- `engine/layer3_build_ent22.py`: **ACCEPT.** D1(b) clean, boolean `taqrib.tadlis` fallback dropped, `sama_pos` unmerge fixed (`245/245`); byte-identical rebuild (`F417BD28`).
- `engine/ilal_bind_ent4.py`: **ACCEPT.** Byte-identical `ilal_bound_ent4.jsonl` (`E13F31E0`); `84%` vs `11%` precision; re-run only if D3/D9/D13 fixes touch any ʿIlal chain.
- `engine/fusion_v49e12.py` (+ `musnad_fusion8.py`, `item6_fusion2.py`): **ACCEPT WITH CONDITIONS.** D8/D10/D6 sound, but 4 concrete bugs in D9, D11, D12, D13 (Findings #1–#4) and Q6(b) `bottleneck` parity (Finding #7) must land before the 11-book rescore.

---

## Part A. Independent Gate Reproduction (Fresh Scratch Dir)

Full stack rebuilt from canonical `tahdhib_merged_v49ks.jsonl` via `itemE_birth_sanitize` -> `g9` -> E2 audits -> pre-pass `itemE2_apply` -> `g10` (`g4pre`) -> final `itemE2_apply` -> `g10` -> `fit_pass1_ent21` -> `fit_pass2_rank9` -> `layer3_build_ent22`. Zero writes to `data/canonical/`.

1. **Stack hashes (all 7 byte-exact vs `report.md` / inbox):**
   - `tahdhib_merged_v49ksc.jsonl`: `E5493CCE6E50253D` (match)
   - `graph_v49g4.jsonl`: `2A9AFDB6F7782717` (match)
   - `fit_pass1_ent21_posteriors.json`: `60DD93941350C435` (match)
   - `fit_pass1_ent21_params.json`: `CA71AF7AF564DF3A` (match)
   - `pass2_delta_pair_rank9.jsonl`: `0B4787F2D0ED3EE6` (match & byte-equal to inbox)
   - `pass2_rank9_resolutions.jsonl`: `C93013A604AB15DA` (match & byte-equal to inbox)
   - `layer3_edges_ent22.jsonl`: `F417BD28650879D7` (`69,301` edges, `sama_pos_clamp=245`, `sama_neg_clamp=127`, `P_link mean=0.854`, match)
2. **`fit_pass2_rank9.py` gate & canaries:** `81 hon / 127 mem` pairs (`23/43` skipped), `0` numeric scope ids, `0` bullet/chunk, `0` unanchored, `0` non-`g4` era anachronisms, `2` synthesis (`2575 -> 10962`, verified no backbone row exists), `27/0` on `6241/10949`. Sufyān `2156 -> 9437` `Δ_mem = -0.622 ± 0.525 (n=2)`; Maʿmar `5613 -> 3099` `-1.05` (no Maʿmar -> `9437`); Qatāda table (`+0.079` down to `-0.936`) intact; audited non-`g4` `name_match` rows (`6204`, `9825`, `2926`, `9437`, etc.) clean.
3. **Binder golden (`itemA_gate.py`, `fusion_v49e12.py` staged as `fusion_v49e11.py`):**
   - E2 stack (`ksc + g4 + ent19`): **`47/50`** (`fail 3`: `23, 37, 47`; `unlocated 0`) — exact match.
   - Canonical stack (`ks + g2 + ent19`): **`46/50`** (`fail 4`: `23, 37, 38, 47`; `unlocated 0`) — exact match.
4. **`ilal_bind_ent4.py` on rescore stage:** `269` cases, `177` fully bound, `1,088/1,195` positions, `481/787` hops attested. SHA-256 `E13F31E0BCF0B25875153650B9A8F1E1C3993D827A685BBEF24C2BA94D2017D6` — **byte-equal** to bundle copy.
5. **Daraqutni / Mode A (frozen `-0.5, 1.0` & grid) / Mode B (`gates123.py` 4 quadrants):**
   - `can3`: Daraq `74/75/76`, Mode A frozen `38/68/35 (95)`, Mode B `50/89` — exact match.
   - `can4`: Daraq `74/75/76`, Mode A frozen `38/73/50 (106)` (grid `40/77/50`), Mode B `50/88` — exact match.
   - `res3`: Daraq `77/77/78`, Mode A frozen `37/71/33 (95)` (grid `38/67/33`), Mode B `50/89` — exact match.
   - `res4`: Daraq `77/77/78`, Mode A frozen `38/75/49 (106)` (grid `43/77/49`), Mode B `47/88` — exact match.
6. **Six Books on rescore stack (`fusion_v49e12.py` = Row `R`, and `mk_srcF.py` = Row `R + B`) + held-out `tirmidhi_validate_v62.py`:**
   - Row `R`: Bukhārī `6,305 / 0.273`, Muslim `4,146 / 0.271`, Abū Dāwūd `3,800 / 0.240`, Tirmidhī `3,516 / 0.200`, Nasāʾī `4,754 / 0.225`, Ibn Mājah `3,709 / 0.186`; total `26,230`, `Comp-term 0.682`, `<=2only 0`, `9437 = 3,285`, `2499 = 1` — exact match to `d6_table_final.txt` Row `R`. Tirmidhī check: `n = 2,225`, `rho_fused = 0.230 (p = 5.3e-28)`, `rho_single = 0.231`, `triple4 = 0.233`, `strata AUC = 0.672` (monotonic medians `0.096 -> 0.141 -> 0.177 -> 0.188 -> 0.219 -> 0.230`) — exact match.
   - Row `R + B`: Bukhārī `6,305 / 0.263`, Muslim `4,146 / 0.256`, Abū Dāwūd `3,800 / 0.222`, Tirmidhī `3,516 / 0.190`, Nasāʾī `4,754 / 0.210`, Ibn Mājah `3,709 / 0.177` — exact match. Tirmidhī check: `n = 2,225`, `rho_fused = 0.235`, `triple4 = 0.239`, `strata AUC = 0.674` — exact match.

---

## Part B & C. Findings (Numbered, with Severity, File:Line, Measurement)

1. 🔴 bug: `engine/fusion_v49e12.py:474-510`: D9 `_TWINS_OF` checks `len(_n) >= 3` only on synthesis `_v` (L485), not on backbone `_u` (L478), has no death-conflict guard, no 1-to-many collision check, and no father era guard in `resolve_father` (L505-508). **Measured (`ksc + g4`):** `15/231` twin pairs have `|du - dv| > 15y` (e.g., `3922 d=93 <-> 10565 d=319`, `226y` apart). Exhaustive scan of all `10,765` live rows shows D9 changes `resolve_father(u)` on `10` rows: **`5` right, `5` wrong (`50%` precision)** — FPs `482 (d=248) -> 9495` (Medinan Tābiʿī), `1403 -> 2788`, `2751 -> 4489` (two distinct synthesis rows `10242/10243` collide onto bare 2-name `2751`), `3606 -> 8865`, `3767 (d=184) -> 3264 (d=165)` (colliding `10530/10531`). **Fix (measured):** require `|du - dv| <= 15` when both dated, require `len(nu) >= 3` OR (`nu[1].startswith('ابو ')` and `>= 1` shared non-name distinguishing token in `full_toks`), and enforce `15 <= du - dt <= 60` on the resolved father. Measured result: `_TWINS_OF` tightens `207/231 -> 137/142`, FPs drop `5 -> 0`, net-new `resolve_father` hits become **`6/6 (100%)`** (`1409->9530`, `2310->8901`, `3260->5914` Case 30, `5239->5895`, `6499->2817`, `8801->2169`); E2 golden stays `47/50`.

2. 🔴 bug: `engine/fusion_v49e12.py:149-151, 272, 286-292, 328`: Four D11 regex holes wipe out valid full-length Six-Book chains (especially Ṣaḥīḥ Muslim):
   - (a) `_PRE` (L149-151) cannot cross Muslim's signature `جميعا/كلاهما/كلهم عن X. قال <shaykh>: حدثنا`, so `_TERM` breaks on `.` at mention #2 (`len == 2`), then D12 `len >= 3` (L328) drops the unit. **Measured:** `263` Muslim units match; **`221` wiped out (`CHAINS == []`)** (e.g., Muslim `#29, #45, #65, #142`), accounting for **`166 / 211 (78.7%)`** of Muslim's `C0 -> R` `no_chain` losses.
   - (b) L272 `r'\sح\s+(?=و?(?:قال[:\s]*)?(?:حدثنا|...))'` puts `و?` before `(?:قال[:\s]*)?` and lacks optional `.` after `ح`. **Measured:** **`90` unsplit `ح قال[:]? و<verb>`** (`87` Muslim, `3` Bukhārī, e.g., Bukhārī `32` wiped out, Muslim `#939, #969, #1041`) and `3` unsplit `ح.` (`1` Muslim wipeout `#394 num=11`).
   - (c) `_PRE` (L150-151) uses `[:\s،؛]*` without `.`, breaking `قال.` / `قالا.` / `يحدث.` before a verb. **Measured:** `16` `قال. <verb>` hits (`5` wiped out: Tirmidhī `2232, 3238, 3330, 3705`, Muslim `290`) plus `muslim #1156 num=280` (`سمعت ابي يحدث. قال: حدثني الجريري...` truncated at `ابي`).
   - **Fix:** update L272 to `\sح\.?\s+(?=(?:قال[:\s]*)?و?(?:حدثنا|...))`; allow `.` in `_PRE` after `قال/.../_YVB`; handle `. قال <1-3 word shaykh>[:\s،]+<verb>` after `_ALL` (split as ḥawāla or continue). Check `_YVB` (L146) for `يحدثني|يخبرني|يخبره` (`60` occurrences in first 500c, mostly matn — verify before adding).

3. 🔴 bug: `engine/fusion_v49e12.py:249, 255-256, 322-323`: Two bugs in D12 `_join_hawala` `joined_by_marker` (`516` joins):
   - (a) **Stale pre-join `_tail` (L249):** `tails` reads pre-join `segc[j][2]` instead of post-join `out[j]`. When segment `j` had `جميعا/كلهم عن X` and was itself a head joined by name to segment `j+1`, earlier heads still receive only the 1-node `[X]`. **Measured:** **`72 / 516`** marker joins attach a stale 1-node mid-chain tail (`muslim 81` `اسماعيل بن ابي خالد`, `muslim 271` `الاعمش`, `muslim 67` `عاصم`, `muslim 111` `هشام بن عروه`, `muslim 130` `ابن جريج`) while `out[j]` holds the full Companion chain — resurrecting the non-Companion DAG source (`faithful = 1`) bug D12 targets.
   - (b) **Matn / cross-subunit `_ALL_RE` leak (L322-323):** `_ALL_RE.search(seg)` scans all `1,200` chars of `seg` and takes every mention with `s > _mk.start()`. **Measured:** **`34 / 516`** marker joins jump `> 120` chars past `بهذا الإسناد` / matn into matn words (`muslim 93` `['البول في الماء الراكد']`, `muslim 28` `['اذناي']`, `muslim 14` `['كل ذي ناب من السبع']`) or into a separate follow-up sub-unit (`muslim 15, 36, 57, 427, 102`), gluing Muslim's own shaykh onto an earlier Successor (backward-in-time hop). Also `185 / 516` marker tails have `len == 1` (`muslim 279` reverses student `عبد الله بن نمير` above teacher `مالك بن مغول`).
   - **Fix:** compute `tails` from post-join `out[j]` (from the marker mention onward); accept `_mk` only within the contiguous isnad span (gap `<= 80` chars, not after `بهذا الاسناد` / `بمثله` / `نحوه`); drop `len == 1` unextended marker tails.

4. 🔴 bug: `engine/fusion_v49e12.py:587, 659, 681, 697, 699, 715`: D13 `_acc_fold` is applied to `toks` (L593) and `raw` (L628) only, leaving `ANON_TERMINAL` (L587), `_mtoks` (L659), `_mt2` (L681), L697 kunya guard (`'ابا'` missing), `_rawm` (L699), and `_ordered` (L715) unfolded. **Measured on rescore stack (`ksc + g4`, all Six Books):** `1,538` mentions have `first_tok_diff` (`71` `later_tok_diff`), causing **`262` position binding diffs** when fixed: `17x "انسا"` currently binds `9459` (Mālik b. Anas) -> fixed to `574` (Anas b. Mālik); `12x "نافعا"` binds `11003`/`3463` (ʿAbd al-Razzāq) -> `5837` (Nāfiʿ), cascading `13x` onto `ابن عمر`/`عبد الله بن عمر` -> `3482`; `7x "جندبا"` `574 -> 7636`; `3x "سعدا"` `9717 -> 8826`; `3x "زيدا"` `574 -> 8788`; `3x "مطرفا"` `5198 -> 5520`; `3x "ابا سلمه"` `1376 -> 6869`; `3x "ابا قتاده"` `8450 -> 7146`. Also **L587 `ANON_TERMINAL` bypass:** `abudawud 3441` terminal `'اعرابيا'` skips `ANON_TERMINAL`, folds to `'اعرابي'`, and binds `7945` (`سرق`). E2 golden unchanged (`47/50`). **Fix:** apply `_acc_fold` uniformly at L587, L659, L681, L697, L699, L715; guard kunya `_head_ok` (skip `_head_ok` when `raw[0] in ('ابو','ابي','ام')`, since `_kown` already scores kunyas at L629-651) so `11x "ابا سعيد الخدري"` stays on `8826` instead of shifting to unflagged list-chunk `7286`.

5. 🟡 risk: `engine/fusion_v49e12.py:280-296`: Non-adjacent `CHAIN_RE` matches fabricate false direct hops across skipped narrators, matn, and Shamela notes. **Measured across Six Books:** **`636` hops jump `> 60` chars** (`bukhari 99, muslim 168, abudawud 119, tirmidhi 116, nasai 75, ibnmajah 59`), e.g., `bukhari 7397` (`الزهري -> ابنه الحارث`, skipping 3 narrators), `bukhari 215`, `bukhari 34/57/59/61/68/76/101/108/114`. Also `21` extracted mentions still carry `صلي الله عليه وسلم` (`نبي الله صلي الله عليه وسلم`, `ابا القاسم صلي الله عليه وسلم`, `محمدا صلي الله عليه وسلم`) because L283 filters only `'رسول', 'النبي', 'باب', 'كتاب'`. **Fix:** break loop when `mentions` is non-empty and `m.start() - _end > 100` (check exact cap on sample); add `'صلي الله عليه وسلم'` / `'نبي الله'` to L283 filter.

6. 🟡 risk: `engine/fusion_v49e12.py:334-335, 339`: D3 `_PTR_ALIAS` does not restrict `_i < 9831`, leaking `3` tombstoned synthesis rows (`10226 -> 9054`, `10998 -> 6621`, `10999 -> 6624`) whose Taqrib prose contains `يقال/قيل اسمه` into `fulls`/`tok2ent` (up to 120-char prose strings like `بفتح المهمله وسكون الموحده ... قيل`). Also `1819 -> 1072` retains leading sigla `'رم د س ق:'` because `CD` (L339) omits `'ر'`. **Fix:** add `and _i < 9831` at L335 (matching `itemE2_pointer_audit.py` rule 1 `uid <= 9830`) and strip leading `_SIGLA` (or add `ر` to `CD` in D3).

7. 🟡 risk: `collaboration/claude_inbox/round-122-step2/mk_srcF.py:26-27` & `engine/fusion_v49e12.py:1092-1101`: Two Q6 Variant B edge cases:
   - (a) `mk_srcF.py` patches DP fallback (`12`-space indent, L1064) but leaves bottleneck DP (`8`-space indent, L1093) at `faithful[v] = 1.0`, and L1100 excludes `v in sources` from `bottleneck` candidates — a weak non-Companion terminal charged `_src_w(v)` can never report as bottleneck.
   - (b) In `R + B`, **`309` scored Six-Book units** end on an unflagged `Taqrib tabaqa == 1` Companion (`is_sahabi == False`: `1076 حذيفة بن اليمان` `111x`, `10120 رافع بن خديج` `54x`, `10251 عبد الله بن أبي أوفى` `45x`, `10278` `18x`, `10335` `17x`, `10528` `12x`), taking median `-0.072` penalty because `itemE2_sahabi_audit.py` audited backbone `0..9823` only.
   - **Fix:** when folding Q6(b) into `fusion_v49e12` / `e13`, also set L1093 to `_src_w(v)` and include `not rows[v].get('is_sahabi')` sources in L1100 `cand`; log synthesis-row text-only Companion audit for E3 (never read Taqrib as input).

8. 🔵 nit: `collaboration/decisions/123-binder-e12-twins-comma-and-case-30.md:141-142, 446-447, 491`: Three factual corrections to Decision 123 prose (all independently measured):
   - **L446-447 (Q7 Muslim inner gap):** states Muslim's `276` `C0 -> R` inner-gap losses are *"mostly a kin reference after the collector's shaykh («حدثنا ابن نمير، حدثنا أبي»)"*. **Measured exact breakdown (`276` units):** **`169 (61.2%)` are Muslim editorial parenthetical glosses `(يعني ...)` / `(وهو ...)`**, while only **`78 (28.3%)`** are `pure_kin` (`33` other unbound, `13` joint mention, `1` ornate bracket).
   - **L141-142 (Q4 Mode B `ent4` `-3`):** states *"The hub and challenger are unchanged except 540's challenger (8183 -> 8880)"*. **Measured:** in **`case 348`** (`hub=8788`), `rival_ids` also changed (`3303 -> 2135`, `W_peers 3.618 -> 1.959`) inside `ilal_score_b_ent26.py`'s internal rival binder (both wrong for `'عبد الرحمن بن أبي سعيد'`).
   - **L491 (Item-6 preview):** states *"Stack: median change -0.003 to +0.006"* while L485–486 shows Muwaṭṭaʾ jumping **`0.454 -> 0.532` (`+0.078`)**. **Measured (`muwatta`, canonical e12 vs rescore e12):** `SAME` chains (`n = 973`) move `0.526 -> 0.536` (`med Δ = +0.004`), while **`DIFF` chains (`n = 401`) jump `0.284 -> 0.532` (`med Δ = +0.159`)** because `g4 / ent22` restored `9459 (Mālik) -> 5837 (Nāfiʿ)` (`260` chains, missing in `g2 / ent20h`!) and `9459 -> 8788 (Zayd b. Aslam)` (`81` chains).

9. 🔵 nit: `engine/fusion_v49e12.py:118-119, 559-565`: (a) `load_units` strips ASCII `(\d+)` but not Muslim ornate page brackets `⦗...⦘` (`805` in first 500c; `91` polluted mentions, e.g., `موسي ⦗٤٣⦘ بن طلحه`). (b) `_acc_fold` strips a few non-name leaked tokens (`احدهما -> احدهم` `8x`, `وابا -> واب` `6x`, `منها -> منه` `3x`, `خالتها -> خالته` `2x`, `كاتبا -> كاتب` `2x`; `~21 / 1,626` occurrences, non-blocking).

### Verification of D6 & Q6 Core Claims (Part C)

- **Muslim `<=2`-node head-chain artifact in canonical `v61` (`C0`):** **CONFIRMED.** In `v61`, `2,353` scored units (`1,233` in Muslim, `p50 = 0.682`) rely only on `<=2`-node chains; `1,328 / 3,649 (36.4%)` of scored Muslim units have any `<=2`-node chain (`p50 = 0.692`; `131` multi-chain units with a `<=2` head have `p50 = 0.800`) vs `2,321` units with all chains `>=3` (`p50 = 0.419`).
- **Companion-hop charge in `R`:** **CONFIRMED.** Across `17,050` single-chain Companion-terminal units in `R`, the added Successor -> Companion hop factor `p * F * TH` has `p25 = 0.590`, **`median = 0.683`**, `p75 = 0.772`, producing exact score drop `fused - fused/m`: **`median = -0.097` (`mean = -0.105`)**.
- **Q6 chain-source inversion in `fuse_unit`:** **CONFIRMED.** Verified L1002 (`surv = 1.0`), L1038 (`edges[(SS, v)] = 1.0`), L1064 (`faithful[v] = 1.0`). In `v61` (`ks` flags): `all-early 8,895 (0.310)` vs `any-late 8,766 (0.365)`. In `R` (`ksc` flags): `all-early 20,199 (0.230)` vs `any-late 2,095 (0.415)` (`R + B`: `0.226` vs `0.350`, held-out Tirmidhī `0.230/0.672 -> 0.235/0.674`).

---

## Part D. Rulings on Decision 123 Questions (1–9)

1. **Q1 — D9 in e12 (option a) vs amend gate 1 to `>= 46/50` (option b):** **ACCEPT WITH CONDITIONS (Option a).** Keep gate 1 at `>= 47/50` (Case 30 restored, `0` regressions). Land D9 **only after applying Finding #1** (`|du - dv| <= 15` on `_TWINS_OF`, `len(nu) >= 3` OR kunya patronymic with `>= 1` shared non-name distinguishing token in `full_toks`, and `15 <= du - dt <= 60` on the resolved father; lifts precision `5/10 -> 6/6 = 100%`) and **Finding #6** on D3 (`_i < 9831`, strip leading sigla).

2. **Q2 — D10 (Arabic comma in full-header tokens) in e12 before rescore:** **ACCEPT.** Pure matching bug fix, zero fitted constants, large precision win (`9437` `1,151 -> 2,450` canonical / `3,285` rescore; `2499` `1,001 -> 236` / `1`; ʿIlal `ent4` sample precision `74% -> 84%`).

3. **Q3 — Keep D8 terminal trim, given hand check:** **ACCEPT.** Recovers `+4,049` scored units (`20,893 -> 24,942` canonical); audited errors are binder scoring limits (`7286`, `8147`, bare `عبد الله`), not trim errors. Keep D8 alongside D11.

4. **Q4 — Accept `ent4` for rescore ʿIlal gate, and Mode B `-3` as stack effect:** **ACCEPT.** Byte-equal `ilal_bound_ent4.jsonl` (`E13F31E0`) and all 4 `gates123.py` quadrants reproduced. `ent4` lifts precision `11% -> 84%` (`13/25` vs `0/25` full chains) and Mode A Category `35 -> 50` / `33 -> 49`. Mode B `50/88 -> 47/88` verified as stack + internal rival-binder effects (note Finding #8 correction on `case 348`: rival `3303 -> 2135`). Report `ent3` alongside `ent4` per Ruling 122 Q2. Re-run `ilal_bind_ent4.py` after Findings #1/#4/#6 land and verify no regressions.

5. **Q5 — Log `g11` / E3-t and twin merging for E3:** **ACCEPT.** `g11` adds only `+46` chain-attested edges (`+0.0007` hop coverage), misses Case 30, and breaks the `g4` freeze. Keep `tahdhib_merged_v49ksc` (`E5493CCE`) and `graph_v49g4` (`2A9AFDB6`) frozen for this rescore; log E3-t, twin merging, synthesis-row text-only Companion audit, and kin-father edges for E3.

6. **Q6 — D11 + D12 + D13 in e12 before 11-book run; D6 decomposition sufficient?**
   - **D6 decomposition:** **ACCEPT as sufficient** (ruling 122 Q4 satisfied; Muslim `<=2` artifact and `-0.097` Companion-hop charge independently verified).
   - **D11 + D12 + D13:** **ACCEPT WITH CONDITIONS.** Adopt into `e12` (or `e13`) before the 11-book run **only after fixing Findings #2, #3, #4** (Muslim `221` `جميعا/كلاهما... قال X:` wipeouts + `90` `ح قال و` + `3` `ح.` + `16` `قال.`/`يحدث.`; D12 `72` stale pre-join `_tail` + `34` matn/sub-unit `_ALL_RE` leaks; D13 `262` partial-fold diffs + `ANON_TERMINAL` bypass). Strongly recommend also landing Finding #5 (non-adjacent hop gap cap + `صلي الله عليه وسلم` filter) and `⦗...⦘` strip (Finding #9a) in the same pass. Re-verify binder golden (`>= 47/50`), `ilal_bind_ent4`, and Six Books row `R` before launching all 11 books.

7. **Q7 — Q6 chain-source rule (`a`, `b`, `c`, or `d`):** **ACCEPT WITH CONDITIONS — Option `(b) + (d)`.** Adopt Variant B (`_src_w(v) = F_v * TH_v` for non-`is_sahabi` sources, zero new constants) into the rescore binder **with Finding #7a fixed** (also patch bottleneck DP L1093 to `_src_w(v)` and allow non-Companion sources in L1100 `cand`), alongside A2's companion-terminal column `(d)`. Log mursal-hop factor `(c)` and synthesis-row Companion audit (Finding #7b) for post-rescore.

8. **Q8 — Q7 coverage: accept Abū Dāwūd `−6.1%` & Tirmidhī `−2.4%` drops vs truncation rule:** **ACCEPT Option (a) (no truncation rule).** Precision-over-recall holds; an unbound terminal must not score as an intact truncated chain. Log kin-father edges for E3 and compound-terminal / article-mismatch / Muslim `(يعني/وهو ...)` gloss stripping (Finding #8: `169 / 276 = 61.2%` of Muslim inner-gap losses) for the next binder. *(Fixing Finding #2 will also recover ~166 lost Muslim units and ~4 lost Tirmidhī units immediately.)*

9. **Q9 — Musnad and Item-6: accept Muwaṭṭaʾ root repair as cause of median rise?** **ACCEPT WITH CLARIFICATION.** Both stages of Muwaṭṭaʾ's rise (`0.348 -> 0.454 -> 0.532`) are verified repairs: `e10 -> e12` canonical (`0.348 -> 0.454`) fixes collector root `مالك` (`6241/574 -> 9459`); canonical `e12` -> rescore `e12` (`0.454 -> 0.532`) is `g4 / ent22` restoring `9459 (Mālik) -> 5837 (Nāfiʿ)` (`260` chains) and `9459 -> 8788 (Zayd b. Aslam)` (`81` chains), lifting `401` `DIFF` chains `+0.159` while `973` `SAME` chains move `+0.004`. Correct Decision 123 L491 accordingly.

STATUS: DONE
