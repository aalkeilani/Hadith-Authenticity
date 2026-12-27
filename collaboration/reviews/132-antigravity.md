# Review 132 — Decision 128 Section I (Final `graph_v49g6` & Refit Promotion)

**Reviewed:** `claude/eager-archimedes-ybwww8` @ `5021472`  
**Reviewer:** Antigravity (design judge & second reader)  
**Files:** `engine/graph_rebuild_g12.py` (`6EEB65581C8AF155`), `collaboration/decisions/128-g5-graph-v49g6.md` (Section I), `collaboration/claude_inbox/round-132/*`, `data/artifacts/graph_g6/*`

## Summary verdict

| BRIEF item | Result | Verdict |
|---|---|---|
| (1) Byte-exact repro (`g6`, `none == g4`, `rank10`, `ent23`, `MANIFEST`) | All 6 hashes exact (`BD1ACFC1F6EA3DCF`, `A8724B61F814CB1A`, `727817B562CD8FFE`, `A66E45768209825B`) | **PASS** |
| (2) Review-131 fixes + 3 extra points (`F` lineage, `N` bounds, `Q` period) | All 5 fixes + `N` verified landed; `8991→5001` & `3260→5914` present; `5001→3490` & `8417→8324` gone; `V` adds `137→1` (`1/1`) | **PASS** |
| (3) Independent random samples (`n=25` each) + all 32 `F` adds | `Q` new `teachers_only`: **`23/25 (92%)`** person (`21/25` row); `H` adds: **`23/25 (92%)`**; `N` rems: **`25/25 (100%)`**; `clash_open`: **`18/25 (72%)`** good (`5/25` net loss); `F` adds: confirmed **`26/32 (81%)`** (`32/32` agreement) | **PASS** (minor backlog notes) |
| (4) Mode A (`41 → 38 → 37`) case-by-case | **0 of 7** lost cases caused by bad graph edge (`579/600/2009` better binds; `869/1120/1566` unchanged binds; `919` binder degree tie after `4755`'s true `+300` degree surge) | **ACCEPTABLE** (no tuning) |
| (5) Trace `331 → 332` (`16`) & `9722 → 9114` (`15`) | `9722 → 9114`: **100% RIGHT** (Kūfan bare `عبد الله` → Ibn Masʿūd via `C`). `331 → 332`: **100% WRONG** (Companion → al-Laythī; binder degree + missing `tabaqa` on `7029`/`9327`, NOT a bad graph edge) | **MEASURED** (binder backlog) |
| (6) Acceptance goldens on refit (counts only) | Blind A2 acceptance: **`exact 58/83`**, **`decided 54/55 (98.2%)`**, **`headline 39/39 (100%)`** (`+3` wins, `0` regressions vs g4; `0` diffs vs r131). Binder golden: case `30` FIXED (`48/50`; only `23, 47` fail) | **PASS** |
| (7) Rulings Q1–Q3 | **Q1 ACCEPT**; **Q2 ACCEPT** (for promotion PR, standard hygiene); **Q3 ACCEPT** | **READY TO PROMOTE** |

---

## 1. Byte-exact reproduction (scratch stage)

Staged all inputs in isolated scratch (`r132_stage`, `r132_refit`); ran 6 parallel graph builds (`PYTHONHASHSEED=0`: `g6`, `none`, `LnoF`, `LnoH`, `LnoN`, `LnoV`) plus full refit (`fit_pass2_rank9.py`, `layer3_build_ent22.py`, `itemA_gate.py`, `fusion_v49e16.py`, `musnad_fusion12.py`, `item6_fusion6.py`, `a2_run4.py`). Zero tracked files modified; `data/canonical/` untouched.

| Artifact / Build | Claimed / Canonical SHA-256[:16] | Measured SHA-256[:16] | Count | Status |
|---|---|---|---|---|
| `engine/graph_rebuild_g12.py` | `6EEB65581C8AF155` | `6EEB65581C8AF155` | — | exact |
| `g6` (`edges` / `graph` / `diag`) | `BD1ACFC1F6EA3DCF` / `32986B2B1F06A942` / `F4BE3994E7487DC0` | `BD1ACFC1F6EA3DCF` / `32986B2B1F06A942` / `F4BE3994E7487DC0` | 71,904 edges | **byte-exact** |
| `G12_RULES=none` vs canonical `g4` | `A8724B61F814CB1A` / `2A9AFDB6F7782717` | `A8724B61F814CB1A` / `2A9AFDB6F7782717` | 69,030 edges | **byte-exact** |
| `LnoF` / `LnoH` / `LnoN` / `LnoV` | — | `687B864C` / `19884A31` / `AC460D65` / `C2090CA0` | 72,878 / 71,618 / 72,223 / 71,981 | `rc=0` |
| `fit_pass2_rank9.py` (`rank10`) | `727817B562CD8FFE` | `727817B562CD8FFE` | 209 lines | **byte-exact** |
| `layer3_build_ent22.py` (`ent23`) | `A66E45768209825B` | `A66E45768209825B` | — | **byte-exact** |
| Six Books scored / no-terminal chains | `26,221` / `2,815` | `26,221` / `2,815` (`5001→None: 0`, `5914→None: 0`) | — | exact |
| Musnad / Item-6 scored units | — | Ahmad `21,317` (`+192` vs r131); Muwaṭṭaʾ `1,390`, Dārimī `3,174`, Khuz. `2,467`, Ḥibbān `6,357` | — | `rc=0` |

---

## 2. Verification of review-131 fixes & the three I1 extensions

Code diff `cc79781..5021472` on `engine/graph_rebuild_g12.py` verified line by line:
- **F1a (F, `L894-896, L1165-1167`):** `KIN_RE` prefix stripped in `prep()`, open `rest` items blocked from Tier B (`F` adds now `22 reciprocal + 10 kin_resolved`, **`0` Tier B**; fragment magnet hits dropped `13 → 0`).
- **F1b (F, `L933-988, L1046-1051`):** `_walid_names` compares `>= 2` name units + lineage non-clash + owner/son fit; `clash_open` refuses clashing kin lineages post-pick (`5001 → 3490` gone).
- **F2 (V, `L703, L761-762, L1151, L1159, L1169`):** `v_bar` kept in `candidates()` as margin rival, flagged `Cands.v_bad` and rejected at bind time. `V` adds fell `137 → 1` (`2891 → 9327`, reciprocal, **`1/1 = 100%` TRUE**); `V` removals `78`.
- **F3 (H, `L508-510, L1002`):** `WOMEN` blocks all `KIN_RE` (incl. `'جد'`; `8417 → 8324` gone); colonless student form never opens teachers (`7458 → 9824` gone).
- **F4 (Q, `L527-549`):** `Q_TAIL` cuts editorial tails before `P_JUNK` (`8991 → 5001` restored as `kin_resolved`; `188` chains / `147` scored units back). Stripping trailing `.` also produced `980` new `teachers_only` edges (audited below).
- **F5 (K in `kin_bind`, `L1011-1014`):** leading `ابي ` normalized via `prep()` (`3260 → 5914` restored as `kin_resolved`; `38` chains + golden case `30` fixed).
- **Q4 (N, `L266-284, L760, L1062, L1136, L1196, L1201`):** `116` mubhamāt rows (`87` base: `85` in `>= 8150` + `2` stranger-only `< 8150` `429, 507`; `29` synthesis in `>= 11010`: `11010–11020`, `11029–11046`). Checked **all `29/29` synthesis** and **all `2/2` base `< 8150`**: **`31/31 (100%)` pure mubhamāt**, zero real named narrators misclassified.

---

## 3. Independent random precision audits (`bar >= 90%`)

| Set | Population | Sample (`n`, seed) | True / Good | Precision | Assessment |
|---|---|---|---|---|---|
| **Q new `teachers_only`** vs r131 | `980` | `25` (`13201`) | **23/25** person (**21/25** exact row) | **92.0%** person (`84%` row) | **PASS** (Finding 1) |
| **H adds** (final r132) | `732` | `25` (`13202`) | **23/25** (24/25 person) | **92.0%** (`95.6%` pooled w/ Claude `20/20`) | **PASS** |
| **N removals** (`420` `legacy_carry` + `187` other) | `607` | `25` (`13203`: `20` LC + `5` other) | **25/25** genuine mubhamāt | **100.0%** | **PASS** (Finding 2) |
| **`clash_open` refusals** (`KIN_CLASH`) | `339` | `25` (`13204`) | **18/25** good (`7` false; `2/7` rescued by Tier A) | **72.0%** good (**20%** net loss) | **ACCEPTABLE** (Finding 3) |
| **F adds** (full population) | `32` (`22` rec, `10` kin) | **ALL 32** | **26/32** (same `6` wrong) | **81.25%** (`32/32` agreement w/ Claude) | **ACCEPT** (tiny `n=32`) |
| **V adds** (full population) | `1` | **ALL 1** (`2891→9327`) | **1/1** | **100.0%** | **PASS** |

### Finding 1 — `🟢 note` `engine/graph_rebuild_g12.py:524-549`: Extra Q effect (`980` new `teachers_only`) is `23/25 (92%)` by person (`21/25 = 84%` exact row)
- **Measured (`seed=13201`):** `21/25` exact true rows (`7302` Abū Hurayra, `8788` Zayd b. Aslam, `9596` Hishām b. ʿUrwa, `5837` Nāfiʿ, `9696` Yūnus al-Muʾaddib, `2250` al-Shaybānī, `2667` al-Shaʿbī, `9661` Yazīd b. Abī Ḥabīb, etc. — all previously missed only because of a trailing `.`).
- **4 misses:** `Q#14` (`3913→7105`) & `Q#17` (`6211→7105`) bind pre-existing un-tombstoned chunk row `7105` (`أبو معاوية الضرير (ت)، وغيره. ... • ت: أبو العلاء الخفاف...`, `40/980 = 4.1%` overall) instead of `9362` (right person, wrong row); only `2/25` are wrong persons (`Q#20` `1905→4765` `«- ولم يذكر»` `sc=0.71` and `Q#25` `6868→10549` `«قيل فيه غير ذلك»` `sc=0.90`, because `P_JUNK` lacks `'ولم'` and `'قيل'`).
- **Backlog (non-blocking):** add `'ولم'` and `'قيل'` to `P_JUNK` / `Q_TAIL`, and tombstone chunk `7105` → `9362` in E3.

### Finding 2 — `🟢 note` `engine/graph_rebuild_g12.py:266-284`: `N`'s `607` removals (`420` `legacy_carry`) are `25/25 (100%)` genuine mubhamāt; `N`'s `+288` adds free real rows
- **Measured (`seed=13203`):** `20/20` `legacy_carry` + `5/5` non-carry removals have true mubhamāt endpoints (`11011–11046`, `8163`, `8229`, `8261`, `8275`, `8314`); `0` true named pairs lost. Only `29/420` `legacy_carry` removals were e16-attested (`90` hops total), all on mubhamāt duplicates of men who have real backbone rows (`11016` Ṣāliḥ b. Kaysān, `8275` Nāfiʿ, `11014` Abū Saʿīd, etc.).
- **Table-gap caveat (non-blocking):** `8163` (`حميد بن عبد الرحمن بن عوف. عن: نفر...`) is the *only* surviving row for Ḥumayd b. ʿAbd al-Raḥmān b. ʿAwf al-Zuhrī in `v49ksc` (also noted in `golden_terminal_pairs` case 25); that is an E3 missing-row gap, not an `N` bug. Quick `10`-edge spot check of `N`'s `+288` adds (`seed=13205`): `8/10` clearly true (`8768` Zuhayr, `8406` Ṣafiyya, `8788` Zayd b. Aslam, `9103` ʿAbd Allāh b. Shaddād, `505` Usayd freed from mubham rivals).

### Finding 3 — `🟢 note` `engine/graph_rebuild_g12.py:1046-1051`: `clash_open` (`339` refusals) is `18/25 (72%)` good; `2/7` false refusals rescued by Tier A (`5/25 = 20%` net loss)
- **Measured (`seed=13204`):** `18/25` rightly refused wrong namesakes; `7/25` refused true father-son pairs (`C#01` `5127→4285`, `C#04` `9158→1204`, `C#05` `3558→5677` OCR `نصره/نضره`, `C#06` `6263→2970`, `C#07` `4489→9712`, `C#08` `5509→4792`, `C#11` `3357→10467`) — `5/7` from Arabic nasab skipping an intermediate generation (`عبد الله بن [عبيد الله بن] أبي مليكة / أبي رافع`). Checking `G132`: `C#01` and `C#06` were rescued as `reciprocal` via Tier A, leaving `5/25 (20%)` net loss vs `18/25 (72%)` wrong edges prevented (`3.6:1` precision-over-recall ratio).

### Finding 4 — `🟢 note` `collaboration/claude_inbox/round-132/spotread_F_adds_all32.txt`: Confirmed all `32/32` F adds (`26/32 = 81.25%`)
- Independent read agrees **32/32** with Claude: `26` true (including high-value `Hishām→Ibn al-Zubayr`, `Zayd b. Aslam→412`, `Ibn ʿAbbās→9288` & `8457`, `ʿUmar b. ʿAbd al-ʿAzīz→3502`, `Saʿīd b. Abī Burda→6593`, `Ibrāhīm al-Nakhaʿī→3445`, `al-Aswad b. Qays→4654`) and the exact `6` wrong (`3445→8623`, `3882→8710`, `3623→1294`, `2928→6950` reciprocal; `3159→8865`, `8660→456` `to_base_twin` `kin_resolved`). Also checked `H` adds (`23/25 = 92%`; the 2 misses are pre-existing non-H core/stub issues: `H#05` `8491→8480` uncut `روت عن:` header on `8480`, `H#16` `7383→8353` cross-ref chunk `7383`).

---

## 4. Mode A case-by-case audit (`41 → 37` frozen Top-1, BRIEF item 4)

Inspected all `7` lost cases and `3` gained cases against raw ʿIlal quotes (`data/artifacts/ilal_bound_ent4.jsonl`), `logs/modea_diff.txt`, `graph_v49g4` vs `graph_v49g6`, and Layer-3 `ent22` vs `ent23` (`P_link`). **Zero of the 7 losses are caused by a bad graph edge:**

| Case | Blamed | Binding change (`g4 → g6`) | Graph / Layer-3 change | Verdict |
|---|---|---|---|---|
| **579** | `[2]` `يحيى` | `10949` (synth) → `6241` (backbone) | Same wrong Yaḥyā (Ibn Saʿīd vs Ibn Abī Kathīr) | **Better identity bind**; g4 hit was thin-synthesis artifact |
| **600** | `[2]` `يحيى` | `10949` (synth) → `6241` (backbone) | Same as 579 | **Better identity bind**; g4 hit was thin-synthesis artifact |
| **869** | `[0]` `صدقة بن يزيد` | **None** (`[1937, 4345, 3448, 7302]`) | Added **TRUE** father edge `(4345, 3448)` (`kin_resolved`, `P=0.6586` vs unattested `era_gate`) | **True graph edge** moved score; no binding regression |
| **919** | `[0]` `الشاذكوني` | `[1]` `'ابن إدريس'` `9086 → 4755` (`[2]` `'أبيه'` → `None`; dropped from scoring) | `4755` Abū Ḥātim gained `+300` **TRUE** edges (`deg 66 → 366` vs `9086`'s `151`) | **Only binding regression** (left scoring): binder degree-term tie between stub `8122` and `'أبيه'`, NOT a bad graph edge |
| **1120** | `[0]` `أبو الوليد` | **None** (`[6024, 8958, 2298, 9152, 9106]`) | Added **TRUE** reciprocal edge `(8958, 2298)` (`P=0.6586`) | **True graph edge** moved score; no binding regression |
| **1566** | `[0]` `ابن أبي ذئب` | **None** (`[5040, 2499, 4561, 9992]`; `[1]` wrong `2499` on both) | `(5040, 2499)` upgraded `teachers_only → reciprocal` + degree shift | **No binding change**; pre-existing wrong `الزهري → 2499` on both |
| **2009** | `[1]` `أبي فروة` | `[2]` `أبي المبارك`: `9723` (Ibn al-Mubārak!) → **`7183` (`أبو المبارك` majhūl)** | Quote explicitly says `وأبو المبارك مجهول`; `(7183, 9811)` `reciprocal` added | **Major binding win**; model naturally shifts blame to newly-bound *majhūl* `[2]` |

Gained cases: **354** (identical binds, **TRUE** reciprocal `(5080, 5164)` added — win); **1801** (`[3]` `أبي عبيدة` fixed `3130 → 11006` — binding win); **386** (`9225 → 6556` kunya row — mixed).

---

## 5. Traces of `331 → 332` and `9722 → 9114` (BRIEF item 5)

- **`9722 → 9114` (`15` aligned chains; `9` first-chains): 100% CORRECT REBIND (big win).**
  - Every chain is Kūfan `زيد بن وهب عن عبد الله` (`1956`) or `مرة عن عبد الله` (`9487`) — bare `عبد الله` is **Ibn Masʿūd `9114`**, never Abū Mūsā `9722`. Rule `C` cleaned `9114`'s core (`- عبد الله بن مسعود`), adding `reciprocal` edges `(1956, 9114)` and `(9487, 9114)` (`None` in `g4`).
- **`331 → 332` (`16` aligned chains; `15` first-chains): 100% WRONG REBIND (binder backlog, NOT a bad graph edge).**
  - All `15` first-chains are `عاصم الأحول / سليمان التيمي → أبي عثمان [النهدي] → أسامة بن زيد` (13 chains) or `ثابت بن قيس → أبو سعيد المقبري → أسامة بن زيد` (2 chains, Nasāʾī #2357–2358) — all **Usāma b. Zayd the Companion (`331`, `tab=1, d=54`)**, NOT Usāma b. Zayd al-Laythī (`332`, `tab=7, d=153`).
  - **Measured cause:** Neither `7028/7029` nor `9327/2072` has ANY graph edge to `331` or `332` in `g4` or `g6`! On `g4`, `ابي عثمان` bound `7028` (`tabaqa=3`) and `ابو سعيد المقبري` bound `2072` (`tabaqa=3`), so `fusion_v49e16.py` L1066 penalized `tab 3 → 332 (tab 7)` by `-1.0`, protecting `331`. On `g6`, `7029` (`أبو عثمان التبان`, `tabaqa=None`, `deg 3→4`), `2254` (`tabaqa=None`), and `9327` (`كيسان أبو سعيد المقبري`, `tabaqa=None`, `deg 5→8`) replaced them — removing the `tabaqa` guard and letting `332`'s higher degree (`deg4=72 → deg6=108` vs `331`'s `36`) win the binder DP. Log alongside al-Ḥumaydī `2863` and `919` in the binder backlog (next round).

---

## 6. Acceptance goldens on the refit (BRIEF item 6, counts only)

- **Blind A2 acceptance (`golden/golden_a2_labels.jsonl`, kept blind — aggregate counts only):**
  - `e16-on-g4`: `exact 55/83` (of 83 with bound chains; 91 total), `decided 51/52 (98.1%)`, `headline 38/38 (100%)`.
  - `r131`: `exact 58/83`, `decided 54/55 (98.2%)`, `headline 39/39 (100%)`.
  - **`r132`: `exact 58/83`, `decided 54/55 (98.2%)`, `headline 39/39 (100%)`** (`0` diffs vs r131; `+3` UNRESOLVED→correct wins and `0` regressions vs g4).
- **Binder golden (`golden/golden_terminal_pairs.jsonl`):** Case `30` (Abū Bakra `5914`) **FIXED**! Only `23` (`جده`) and `47` (`طريف`) fail (`48/50` when `old` locates pre-guard cases `17, 50`; `46/50` + `2` unlocated on guard-on prod files).

---

## 7. Rulings on Q1–Q3 (`collaboration/decisions/128-g5-graph-v49g6.md` Section I6)

- **Q1 (Accept this rule set as `graph_v49g6`, with F's adds at 26/32 = 81%?):** **ACCEPT AS BUILT.**
  - `F` removes `1,006` wrong edges (`100%` clean) and adds only `32` edges (`0.04%` of the graph), `26` of which are true high-value kin/reciprocal pairs (`Hishām→Ibn al-Zubayr`, `Zayd b. Aslam→412`, `Ibn ʿAbbās→9288/8457`, `ʿUmar b. ʿAbd al-ʿAzīz→3502`, etc.). Dropping all `F` adds would sacrifice `26` true famous pairs to remove `6` wrong edges (`0.008%` of the graph), and tuning further on the entire 32-edge population would overfit. Every larger rule (`S` 96%, `H` 92%, `N` 100%, `V` 1/1, `Q` 92% person) meets the `90%` bar.
- **Q2 (Accept `rank10` and `ent23` for a promotion PR, given Mode A `41 → 37`?):** **ACCEPT FOR PROMOTION PR.**
  - Every lost Mode A case was verified (`0/7` caused by a bad graph edge; `3/7` are binding improvements `579/600/2009`, `3/7` have unchanged bindings with true graph additions `869/1120/1566`, `1/7` is a binder degree tie `919`), while every other gate rises cleanly (Dāraquṭnī `79/78/79`, Mode B `51/88`, binder golden `48/50`, blind A2 acceptance `58/83` / `54/55` / `39/39` headline, Tirmidhī AUC `0.703`, Six Books scored `+167` / no-terminal `-94`, Pass-2 `6013→8664` fix, regression canaries hold).
  - **PR hygiene:** correct Section H4's stale sentence claiming `rank10` == canonical `rank9` (canonical `rank9` is `0B4787F2D0ED3EE6`, `208` lines; `rank10` is `727817B562CD8FFE`, `209` lines), update `data/canonical/MANIFEST.md` with exact SHAs/producing scripts/before-after counts, archive replaced canonical files to `data/artifacts/canonical_pre132/`, and log `331→332`, `919` (`4755` degree tie), `7105` chunk, and `P_JUNK` (`ولم`/`قيل`) in the next-round binder/E3 backlog.
- **Q3 (Is the extra Q effect — `980` new `teachers_only` edges — precise enough on your own sample?):** **ACCEPT.**
  - Independent sample (`n=25`, `seed=13201`) measured **`23/25 (92.0%)`** by person (`21/25 = 84.0%` exact row, with `2` hitting pre-existing chunk `7105` and only `2` sentence leaks `ولم`/`قيل`). Meets the `90%` bar without needing a rebuild.

STATUS: DONE
