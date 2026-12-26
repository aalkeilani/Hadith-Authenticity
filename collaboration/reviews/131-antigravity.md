# Review 131 — Decision 128 Section H (Final `graph_v49g6` & Refit)

**Reviewed:** `claude/eager-archimedes-ybwww8` @ `f538fed` (`cc79781` + `BRIEF.md`)  
**Reviewer:** Antigravity (design judge & second reader)  
**Files:** `engine/graph_rebuild_g12.py` (`54F4B3675138C019`), `collaboration/decisions/128-g5-graph-v49g6.md` (Section H), `collaboration/claude_inbox/round-131/*`, `data/artifacts/graph_g6/*`

## Summary verdict

| Item | Result | Verdict |
|---|---|---|
| (1) Byte-exact repro (`g6`, `none == g4`, `rank10`, `ent23`, `MANIFEST`) | All 6 hashes exact; caught H4 doc error on `rank10` vs `rank9` | **PASS** (with Finding 6) |
| (2) Independent random precision samples (`>= 90%` bar) | `S` Tier B **`24/25 (96%)` PASS**; removals of `F/V/H/B/Q` **`90–100%` PASS**; **`F` adds `5/20 (25%)` FAIL**, **`V` adds `2/20 (10%)` FAIL**, **`H` adds `15/20 (75%)` FAIL**, `B` adds `2/11 (18%)`, `Q` kills `23` reciprocals + `8991→5001` | **CHANGES** (Findings 1–4) |
| (3) `W` off check | Our `n=25`: `24/25` (1 list-leak FP); Claude's `n=20`: `16–17/20` (skip-word bug); pooled `89–91%` for `232` one-sided edges, `+0.0005` cov | **CONFIRMED RIGHT CALL** |
| (4) `diff_or_lost` sample (`n=30` of `484`) | `16/30 (53%)` false in `g4`, `5/30 (17%)` moved to dup/alias row, **`9/30 (30%, ~145)` true pairs lost** (`7/9` synthesis-twin ties) | **MEASURED** |
| (5) Trace `5001 -> None` (`188`) & Abū Bakra `5914` (`38`) | `5001` (`147` scored units lost) = **Rule `Q` deleting `8991`'s `- ان كان محفوظا -` father item**; `5914` (`34` scored units lost + golden #30) = **`kin_bind` skipping Rule `K` (`ابي→ابو`) on `3260`'s `'ابيه ابي بكره'`** | **ROOT-CAUSED** (Findings 4–5) |
| (6) Acceptance goldens on refit | Blind A2 acceptance: **`exact 55→58/83`**, **`decided 51/52 → 54/55 (98.2%)`**, **`headline 38/38 → 39/39 (100%)`** (`+3` wins, `0` regressions); binder golden reproduces `3` fails (`23, 30, 47`) | **PASS** (A2 improves) |
| (7) Rulings Q1–Q4 | **Q1** CHANGES; **Q2** HOLD PROMOTION until Q1 fixes; **Q3** REJECT proposed rule (use `K` in `kin_bind` + Q4); **Q4** ACCEPT (include synthesis mubhamāt) | **1 clean rebuild before promotion** |

---

## 1. Byte-exact reproduction (scratch stage)

Staged all g10 inputs in isolated scratch (`r131_stage`, `r131_refit`); ran 9 parallel builds (`PYTHONHASHSEED=0`: `g6`, `none`, `LnoS`, `LnoF`, `LnoV`, `LnoH`, `LnoB`, `LnoQ`, `withW`) plus full refit (`fit_pass2_rank9.py` on `g6` & `g4`, `layer3_build_ent22.py`, `fusion_v49e16.py`, `musnad_fusion12.py`, `item6_fusion6.py`, `a2_run4.py`, `itemA_gate.py`). Zero tracked files modified; `data/canonical/` untouched.

| Build / Artifact | Claimed / Canonical SHA-256[:16] | Measured SHA-256[:16] | Edges / Lines | Status |
|---|---|---|---|---|
| `engine/graph_rebuild_g12.py` | `54F4B3675138C019` | `54F4B3675138C019` | — | exact |
| `g6` rebuild (`edges` / `graph` / `diag`) | `31264E9373D57B11` / `CA01F3F4FE4D14AC` / `A1AB5CA1B8ADAA69` | `31264E9373D57B11` / `CA01F3F4FE4D14AC` / `A1AB5CA1B8ADAA69` | 71,910 | **byte-exact** |
| `G12_RULES=none` vs `data/canonical/graph_v49g4*` | `A8724B61F814CB1A` / `2A9AFDB6F7782717` | `A8724B61F814CB1A` / `2A9AFDB6F7782717` | 69,030 | **byte-exact** |
| `LnoS` / `withW` (vs `loo_x.txt`) | 71,052 / 72,142 | 71,052 / 72,142 | — | exact |
| `LnoF` / `LnoV` / `LnoH` / `LnoB` / `LnoQ` (final W-off base) | — | 72,441 / 71,848 / 71,613 / 72,080 / 73,319 | — | built (`rc=0`) |
| `fit_pass2_rank9.py` on `g6` vs `graph_g6/pass2_delta_pair_rank10.jsonl` | `727817B562CD8FFE` | `727817B562CD8FFE` | 209 lines | **byte-exact** |
| `fit_pass2_rank9.py` on `g4` vs `canonical/pass2_delta_pair_rank9.jsonl` | `0B4787F2D0ED3EE6` | `0B4787F2D0ED3EE6` | 208 lines | **byte-exact** |
| `layer3_build_ent22.py` on `g6` vs `graph_g6/layer3_edges_ent23.jsonl` | `DDC73204F49FDFEF` | `DDC73204F49FDFEF` | 72,180 | **byte-exact** |

---

## 2. Independent random precision audits (`bar >= 90%`)

Every sample below was drawn uniformly with fresh seeds against the exact final build (`g6`, `W` off) and judged against raw Tahdhīb headers and raw extracted list items.

| Rule | Delta vs final `g6` | Sample (`n`, seed) | True / Good | Precision | Bar (`>=90%`) |
|---|---|---|---|---|---|
| **S** (Tier B adds) | `+2,737` (of `+3,813` total) | `25` (`13111`) | **24 / 25** (1 miss: `393→5723`) | **96.0%** | **PASS** |
| **F** (removals) | `-596` (all `kin_resolved`) | `20` (`13122`) | **20 / 20** wrong edges removed | **100.0%** | **PASS** |
| **F** (adds) | `+65` (`37` Tier B, `21` kin, `7` rec) | `20` (`13121`) | **5 / 20** (`15` false) | **25.0%** | **FAIL (Finding 1)** |
| **V** (removals) | `-75` | `20` (`13132`) | **20 / 20** wrong edges removed | **100.0%** | **PASS** |
| **V** (adds) | `+137` (`128` Tier B, `8` rec, `1` kin) | `20` (`13131`) | **2 / 20** (`18` false) | **10.0%** | **FAIL (Finding 2)** |
| **H** (removals) | `-438` (`396` reversed `teachers_only`) | `20` (`13142`) | **20 / 20** wrong edges removed | **100.0%** | **PASS** |
| **H** (adds) | `+735` (`517` Tier B, `208` rec, `9` kin) | `20` (`13141`) | **15 / 20** (`5` false) | **75.0%** | **FAIL (Finding 3)** |
| **B** (removals) | `-181` | `20` (`13152`) | **18 / 20** wrong edges removed | **90.0%** | **PASS** |
| **B** (adds) | `+11` | **ALL 11** | **2 / 11** (`9` false: `4` mubham, `3` junk-header) | **18.2%** | tiny (`n=11`); Q4 cleans `4` |
| **Q** (adds / removals) | `+0` / `-1,409` (`23` reciprocal!) | `20` (`13162`) + **ALL 23 rec** | `19–20/20` random good; **`12+/23` rec & `8991→5001` FALSE removals** | `95%` rand / **severe tail bug** | **CHANGES (Finding 4)** |
| **W** (adds, `withW - g6`) | `+232` (`0` reciprocal) | `25` (`13171`) | **24 / 25** (`1` quote leak `6211→931`); Claude's `16–17/20` | `89–91%` pooled | **W OFF CONFIRMED** |

### Finding 1 — `🔴 bug` `engine/graph_rebuild_g12.py:894-902, 930-962, 1047-1054`: Rule `F` adds are `5/20 (25.0%)` true due to unstripped Tier B fallthrough and 1-word `_walid_names`

- **Measurement:** Random sample (`n=20` of `65`, `seed=13121`): only `5/20` true (`F#03` `5284→9690`, `F#15` `10499→4776` synth, `F#18` `501→4654`, `F#19` `6389→3375`, `F#20` `394→4390` reciprocal); **`15/20` false**. Across all `65` F adds, **`13` (`20%`) directly hit 6 junk/fragment rows (`7485, 7508, 7523, 8575, 11011, 7846`)**.
- **Two root causes:**
  1. **Unstripped `KIN_RE` fallthrough to Tier B (`L1047-1054`):** When `kin_bind` has `rest` (`ابنه X`, `ابن اخيه X`, `عمه X`, `امه X`, `ابيه X`) and `F` returns `None`, L1054 runs `cand_set` on the **unstripped** raw string (`LABEL_RE` only strips labels outside `KIN_RE`). Tokens `ابنه` / `ابن اخيه` literally match junk fragment rows whose headers open with `ابنه ...` (`7485`, `7523`, `8575` `ابنة`) or `ابن أخيه ...` (`7508`) — causing `F#09, 10, 11, 12, 13, 16, 17`! And falling through to one-sided **Tier B** (instead of Tier A reciprocal only, as Review 130 F4 requested) causes `F#01, 02, 05, 07, 08, 14`.
  2. **1-word `_walid_names` (`L894-902`):** `_walid_names(a, b)` matches only the **first word** (`محمد`!) of `b` after `والد` in `a`'s header, creating `F#04` `5001 → 3490` (`محمد بن عبد الله بن عمرو بن العاص` falsely claimed by `3490` `والد محمد بن عبد الله المعروف بالديباج`!).
- **Fix:**
  - **(1a)** When `kin_bind` leaves a `rest` item open, strip the `KIN_RE` prefix (`rest` only, passed through `prep`) and allow fallback to **Tier A reciprocal ONLY** (never Tier B one-sided).
  - **(1b)** In `_walid_names(a, b)`, compare at least **2 name units** of `b` (ism + father; or 1 only when `b`'s core has 1 unit, e.g. `والد قيس`).

### Finding 2 — `🔴 bug` `engine/graph_rebuild_g12.py:729`: Rule `V` adds are `2/20 (10.0%)` true because deleting `v_bar` candidates inside `candidates()` frees garbage runner-up magnets

- **Measurement:** `V` removals (`75`) are **`20/20 (100%)`** genuine reversed-name fixes. `V` adds (`137`: `128` Tier B, `8` rec, `1` kin) drew **`2/20 (10.0%)`** true (`V#14` `5223→3732`, `V#17` `1237→3732`, both reciprocal; **`18/20` false**). Full-corpus check shows **4 bogus magnet rows take `60/137 (43.8%)` of all `V` adds**:
  - `991` `الحارث بن مسكين` (`34` bogus edges stealing `الحارث بن محمد بن أبي أسامة` once `V` deletes reversed `محمد بن الحارث` from `candidates()`!)
  - `3897` `علي بن إسحاق الداركاني` (`12` bogus edges)
  - `5723` `موسى بن إبراهيم` (`8` bogus edges)
  - `6640` `أبو بكر بن النضر` (`6` bogus edges)
  - Also `V#01` (`11039→3399` mubhamāt woman row), `V#08` (`2701→331` brother stealing `أبو سعيد المقبري`), `V#13` (`9709→2197` son stealing father), `V#18` (`1652→9770` brother stealing brother).
- **Fix (1 line):** Do **NOT** `continue` on `v_bar` inside `candidates()` (`L729`). Keep `v_bar` candidates in `out` as margin rivals and record `v_bad` on `Cands` (identical pattern to `s_part` at `L776, L1073`); reject `top in cs.v_bad` at bind time (and in Tier A). Keeps `100%` of `V`'s `75` clean removals and drops all `~128` bogus Tier B adds to `0`.

### Finding 3 — `🟡 risk` `engine/graph_rebuild_g12.py:449-487, 925`: Rule `H` removals are `20/20 (100%)`, but `H` adds drew `15/20 (75.0%)` (pooled `34/40 = 85.0%` with Claude's `19/20`)

- **Measurement:** `H` removals (`438`) are **`20/20 (100%)`** genuine reversed women's edges. On our random sample of `H` adds (`n=20` of `735`, `seed=13141`), **`15/20 (75.0%)`** are true (`2` of the `15` on synthesis duplicates `10340`, `10949`) and **`5/20` false**:
  - `H#02` (`8417→8324`, `kin_resolved`): ʿĀʾisha's teacher `'جد امه بنت وهب الاسديه'` (OCR split of `جدامة بنت وهب`) triggered `KIN_RE` because `L925` exempted `kind != 'جد'` for `WOMEN`, binding `8324` `أمة بنت خالد`.
  - `H#10` (`7458→9824`, `teachers_only`): `7458` `ابن أبي عميرة` (Companion) got student `جبير بن نفير` (`t[0]: 'جبير بن نفير'`) reversed as teacher (`fallback` colonless marker on `عن: النبي ... روى عنه جبير`).
  - `H#12` (`2819→7734`): `7734` `النجراني` spilled into `•` cross-ref stubs and bound `2819` on single token `'النجراني'`.
  - `H#14` (`785→8437`): Fāṭima bint Qays `s[1]: 'مولاها تميم ابو سلمه'` bound `785` `تميم بن سلمة السلمي` (wrong Tamīm).
  - `H#20` (`3768→8418`): `8418` `s[10]: 'ابو قدامه عثمان بن محمد بن عبيد الله بن...'` bound `3768` `عثمان بن عبيد` (wrong ʿUthmān).
- **Fix:** Remove the `kind != 'جد'` exception at `L925` (or require bare `جد` in `KIN_RE` not to fire on `WOMEN` when followed by `امه` / feminine name — `جده`/`جدها` is handled by `HER_RE`), and check `7458`'s colonless fallback path (`L475-487`).

### Finding 4 — `🔴 bug` `engine/graph_rebuild_g12.py:521-524`: Rule `Q` drops real narrator items carrying trailing qualifications/sentences — **root cause of `5001 -> None` (`188` chains / `147` scored units) and `12+/23` removed reciprocal edges**

- **Trace of `5001 -> None` (BRIEF item 5):**
  - Directly measured on `r131_refit/six_books_fused_v66.json` vs `rescore_e16/six_books_fused_v66.json`: `176` first chains (`abudawud` 56, `ibnmajah` 55, `nasai` 35, `tirmidhi` 30; `188` across all aligned chains). **`176/176 (100%)` have `prev = 8991` (Shuʿayb b. Muḥammad)** and **`174/176` are `4196 → 8991 → 5001` (`عمرو بن شعيب عن أبيه عن جده`)**; **`147` Six-Book units drop from scored to unscored (`True → False`)**!
  - Exact assembly text (`asm_n`, row `8991`):
    `روي عن: عباده بن الصامت (ر) ، وعبد الله بن عباس، وعبد الله بن عمر بن الخطاب، وجده عبد الله بن عمرو بن العاص (ر ٤) ، وابيه محمد بن عبد الله بن عمرو بن العاص (د ت س) - ان كان محفوظا - ومعاويه بن ابي سفيان (ق) .`
  - `LnoQ` keeps `8991`'s teacher `'ابيه محمد بن عبد الله بن عمرو بن العاص'` (`LnoQ` has `(8991, 5001) = kin_resolved`); **`g6` deletes the item because `P_JUNK` (`'ان'`, `'كان'`) runs BEFORE `[:9]` truncation and drops the entire item**, breaking `resolve_father(8991)` in `fusion_v49e16.py`!
- **Broader collateral damage (all `23` reciprocal edges removed by `Q` inspected):** At least `12/23` are real narrator items with a trailing qualification or end-of-list biographical sentence (since `P` is off):
  - `- ان كان محفوظا -` / `ان كان محفوظا`: `169→331`, `9276→1336` (and `8991→5001`)
  - `- وقيل: لم يسمع منه -`: `1156→9106`, `1829→8790`
  - `وهو اخر من روي عنه`: `3578→1548`, `9366→9503`
  - `<name> . ذكره ابن حبان / محمد بن سعد`: `3323→2203`, `5655→5781`, `6016→4015`, `8490→3600`, `9680→6249`
- **Fix:** In `parse_list` (`L518-524`), **before** checking `P_JUNK`, strip trailing editorial/qualification tails:
  `re.split(r'\s*[-–]\s*(?:ان كان|وقيل|قيل|لم )|\s+ان كان محفوظا|\s+وهو اخر من روي|\s*\.\s*(?:و?ذكره|مات|توفي|روي له|كان|ثقه)', raw, 1)[0]`.
  Pure sentence items (`«ذكره ابن حبان في كتاب الثقات .»`, `«لا باس به»`, `«ثقه»`, `«غيره.»`) remain 100% dropped (`0` `P`-style fragment adds), while `8991→5001` (`188` chains / `147` units!) and the `12+` real reciprocal edges return cleanly.

### Finding 5 — `🔴 bug` `engine/graph_rebuild_g12.py:930-938`: `kin_bind` never applies Rule `K` (`ابي → ابو`) to `rest` — **root cause of Abū Bakra `5914 -> None` (`38` chains / `34` scored units / golden #30) and `176` missed `ابي X` kin items**

- **Trace of Abū Bakra `5914 -> None` (BRIEF item 5):**
  - Measured on `r131_refit/six_books_fused_v66.json` vs `rescore_e16`: `37` first chains (`bukhari` 12, `tirmidhi` 8, `muslim` 7, `abudawud` 4, `ibnmajah` 4, `nasai` 2; `38` aligned); **`37/37` have `prev = 3260` (`عبد الرحمن بن أبي بكرة`)**; **`34` Six-Book units drop from scored to unscored**, plus binder golden case 30 fails (`got: None, gold: 5914`).
  - **Root cause:** `3260`'s OWN teacher list explicitly has **`t[1] = 'ابيه ابي بكره'`**, and `5914` has tombstoned alias `6650` (`'ابو بكره الثقفي...'`). Directly measured:
    - `candidates('ابي بكره', 3260, 'teacher')` → `[(524, 1.52), (729, 1.52), ...]` (**`5914` absent!**)
    - `candidates('ابو بكره', 3260, 'teacher')` → **`[(5914, 2.14)]` (UNIQUE #1 HIT!)**
  - `kin_bind` (`L931`) passes raw `rest` (`'ابي بكره'`) directly to `candidates()` without Rule `K`'s leading `ابي → ابو` conversion (or `KUNYA_RE` `hname`). Measured across `raw_lists`: **`176` kin items** have `rest` opening with `'ابي '` (e.g. `222` `'ابيه ابي موسي عبد الله بن قيس'`, `765` `'ابيه ابي الدرداء'`, `3260` `'ابيه ابي بكره'`).
  - **Why Claude's proposed Q3 fails:** On `5914`'s student item `'ابنه عبد الرحمن ابن ابي بكره'`, `candidates()` returns **`10387` (`2.70`), `11037` (`2.70`), `3260` (`2.32`, `d=None`)**. `3260` is **not even tied** with `10387`, and `11037` (`عبد الرحمن ابن أبي بكرة الثقفي عن أمه اسمها هولة ويقال هالة مقبولة`) is a **mubhamāt/woman entry**, not a twin of `3260`!
- **Fix:** Inside `kin_bind` (`L930-938`), when `K` is in `RULES`, normalize leading `'ابي '` → `'ابو '` (and extract `hname` via `KUNYA_RE`) on `rest` before calling `candidates()` and extracting `head`. This binds **`3260 → 5914` directly on `3260`'s own row**, fixing all `38` chains + golden case 30 without touching `10387` or weakening twin keys!

### Finding 6 — `🟡 doc/provenance` `collaboration/decisions/128-g5-graph-v49g6.md:361-362`: Section H4 falsely claims `rank10` is byte-identical to canonical `rank9`

- **Measured:** Running unchanged `engine/fit_pass2_rank9.py`:
  - On canonical `g4`: `0B4787F2D0ED3EE6` (`208` lines) == `data/canonical/pass2_delta_pair_rank9.jsonl`.
  - On `g6`: `727817B562CD8FFE` (`209` lines) == `data/artifacts/graph_g6/pass2_delta_pair_rank10.jsonl`.
- **Actual diff (`rank10` is an IMPROVEMENT over `rank9`!):** `fit_pass2_rank9.py` uses `graph_v49g4.jsonl` for the `+3` teacher bonus. On `g6`, `6013 Hishām b. Ḥassān`'s pair delta moved from wrong `9094` (`عبد الله بن حسن`) to **`8664` al-Ḥasan al-Baṣrī (`mem = -0.898`)**, and **`4210 ʿAmr b. ʿUbayd → 8664` (`mem = -0.074`)** was added (`0` value diffs on the other 207 pairs). Update Section H4 prose accordingly.

---

## 3. Check `W` off (BRIEF item 3) & `diff_or_lost` sample (BRIEF item 4)

- **`W` off (`withW - g6 = +232` edges, `0` reciprocal, `+0.0005` e16 coverage): CONFIRMED RIGHT CALL.**
  - Our independent sample (`n=25`, `seed=13171`) drew `24/25 (96%)` (1 historical FP `6211→931` from an editorial isnād quote inside `931`'s span); Claude's sample (`n=20`, `seed=14102`, `spotread_W_v.txt`) genuinely exposed `3` skip-word matcher errors + `1` unsettled (`16–17/20 = 80–85%`: `4952` beating exact-prefix `4955`, `194` beating `227`, `2951`). Pooled precision `40–41/45 (89–91%)` sits right on the ragged edge for negligible gain (`0.0005` cov, `0` reciprocal). Not redrawing/retuning after failing the pre-registered `90%` bar is proper evidence discipline.
- **`diff_or_lost` independent random sample (`n=30` of `484` edges / `1,897` hops, `seed=13104`):**
  - **`16 / 30 (53.3%)` FALSE in `g4` (good removals):** `#02, 05, 06, 09, 12, 13, 14, 15, 16, 19, 20, 22, 26, 27, 28, 29` (includes `9225→2573` 76 hops, reversed `2767→3980`, wrong namesakes corrected to real rows like `1167→495` → `8664→495`, `2432→1276` → `2432→1263`, `3100→5072` → `3152→5072`).
  - **`5 / 30 (16.7%)` TRUE in `g4`, still present in `g6` on another row of the same man** (missed by `remclass2`'s strict 2-token rule): `#01` (`7306→5169` rec), `#03` (`7092→3718`), `#08` (`3192→9127`), `#23` (`10356→9115` rec), `#25` (`3017→10320`).
  - **`9 / 30 (30.0%, Wilson 95% CI 17–48%, ~145 edges extrapolated)` TRUE pairs genuinely lost** (no edge between any rows of the two men in `g6`):
    - **`7 / 9 (78%)` are synthesis-twin ties (`C` clean cores + `W` off):** `#04` & `#07` Sharīk (`8983/10207`), `#10` Ziyād b. Khaythama (`1890/10135`), `#11` Muḥammad b. Saʿd (`10710`), `#17` & `#18` Dāwūd b. Abī Hind (`8728/10119`), `#30` ʿAlī b. Zayd b. Judʿān (`9162/10569`).
    - **`2 / 9` other:** `#21` (`3908→9092`, `المدني`/`المديني` + 66-yr gap), `#24` (`9645→2365`, doubtful hearing noted in `2365`'s own header).
  - Takeaway: the bulk of true `diff_or_lost` losses (`~100–115` edges) are synthesis-twin ties that belong to the deferred E3 identity merge, not to re-enabling `W`.

---

## 4. Acceptance goldens on the refit (BRIEF item 6)

- **Blind A2 acceptance set (`golden/golden_a2_labels.jsonl`, counts only — unit IDs/labels kept blind):**
  - `e16-on-g4` (`data/artifacts/rescore_e16/a2_labels_v4.jsonl`): `exact 55/83` (of 83 with bound chains; 91 total), `decided 51/52 (98.1%)`, `headline 38/38 (100%)`.
  - **`e16-on-g6` (`r131_refit`): `exact 58/83` (`+3`), `decided 54/55 (98.2%)` (`+3`, `0` regressions), `headline 39/39 (100%)` (`+1`, `0` regressions).** Every changed case moved from `UNRESOLVED` to the exact gold label.
- **Binder golden (`golden/golden_terminal_pairs.jsonl`):** Reproduces the exact `3` failures of `binder_golden_dev.log` (`23` `جده`, `30` Abū Bakra `5914`, `47` `طريف`; `47/50` when `old` locates pre-guard cases `17, 50`, `45/50` + `2` unlocated on guard-on prod files).

---

## 5. Rulings on Q1–Q4 (`collaboration/decisions/128-g5-graph-v49g6.md` Section H)

- **Q1 (Accept the final rule set, with W off, as `graph_v49g6`?):** **CHANGES.**
  - **Accept as built:** `T, C, J, E, L, K, A, M, S` (`24/25 = 96%`), `B` (`18/20` rems), and **`W` off**.
  - **Fix before locking `graph_v49g6`:** land Findings 1–5 (all small, purely structural, zero magic constants):
    1. `F`: strip `KIN_RE` prefix on open `rest` items and restrict fallback to **Tier A reciprocal only** (never Tier B); require `>= 2` name units in `_walid_names` (Finding 1).
    2. `V`: move `v_bar` out of `candidates()` filtering into bind-time `Cands.v_bad` rejection (Finding 2).
    3. `Q`: strip trailing editorial/qualification tails (`- ان كان محفوظا -`, `- وقيل: لم ... -`, `وهو اخر من روي عنه`, `. و?ذكره ...`) before checking `P_JUNK` (Finding 4 — restores `8991→5001` / `188` chains + `12+` reciprocals).
    4. `kin_bind` + `K`: apply leading `ابي → ابو` (and `KUNYA_RE` `hname`) to `rest` in `kin_bind` (Finding 5 — restores `3260→5914` Abū Bakra / `38` chains + `176` `ابي X` kin items).
    5. `H`: close the `kind != 'جد'` OCR leak (`L925`) and check `7458`'s colonless fallback (Finding 3).
  - Verify `G12_RULES=none` still matches `g4` (`A8724B61F814CB1A`), re-check `F`/`V`/`H` adds (`>= 90%`), and confirm `8991→5001` and `3260→5914` present.
- **Q2 (Accept the refit `rank10 / ent23` for a promotion PR now, or fix first?):** **HOLD PROMOTION — APPLY Q1 FIXES FIRST, THEN RE-RUN REFIT.**
  - `181` Six-Book units lost scoring (`147` from `5001→None`, `34` from `5914→None`), golden case `30` broke, and `F`/`V` adds inject `~170` low-precision Tier B edges (`25%` / `10%`). One quick rebuild + refit clears all of those while preserving the genuine wins (Dāraquṭnī `78/77/78`, Mode B `50/88`, Tirmidhī AUC `0.702`, blind A2 acceptance `58/83` / `39/39` headline, `rank10` `6013→8664` fix). Also correct Section H4's `rank10` vs `rank9` note (Finding 6).
- **Q3 (Proposed Abū Bakra fix: two-unit son kin tie → take base row?):** **REJECT PROPOSED RULE; USE FINDING 5 (`K` IN `kin_bind`) + Q4 INSTEAD.**
  - Measured proof: on `5914`'s student item, `3260` (`2.32`) is not even tied with `[10387 (2.70), 11037 (2.70)]`, and `11037` is a mubhamāt/woman row (`عن أمه اسمها هولة`). Applying Rule `K` (`ابي → ابو`) to `rest` inside `kin_bind` binds **`3260 → 5914` directly on `3260`'s own row** (`candidates('ابو بكره')` uniquely returns `5914`) and generalizes to `176` `ابي X` kin items.
- **Q4 (Bar mubhamāt rows from binding a named item?):** **ACCEPT — INCLUDE SYNTHESIS MUBHAMĀT ROWS (`> 9830`) TOO.**
  - Measured: `mubham.py` identifies `93` base rows (`429..8316`) holding `214` edges in `g6` (`158` teacher, `56` student), AND misses `~25–32` synthesis mubhamāt/anonymous-woman rows (`> 9830`, e.g. `11011–11047`, including `11037` and `11039` which directly caused Abū Bakra and `V#01`). Bar both base mubhamāt (`mubham.py` pattern) and synthesis mubhamāt (`عن <ANON>` excluding `ابن`, or `لم يسم` / `اسمها ... مقبولة`); okay to include directly in the Q1 rebuild (also eliminates `4/9` of `B`'s false adds) or right after.

STATUS: DONE
