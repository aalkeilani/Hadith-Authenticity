# Review 155: Decision 139 (every man his own rating)

Reviewed: commit `a92ab22` on `claude/139-rating-by-uid` (`BRIEF-155.md`, `collaboration/decisions/139-rating-by-uid.md`).
Read-only inputs: `b155b`, `b154d`, `bench155`. Scratch only in `rev155`. Zero tracked files changed; no permission blocked any check.

## Verdict

**MERGE AFTER FIXES (doc-only).** Code, `engine/synth_verdicts.py`, all 13 canonical files, `canonical_pre155/`, all frozen benchmarks, and all acceptance goldens PASS. No code change and no canonical rebuild required.

Fix these 3 factual errors (plus 1 clarifying note) in `collaboration/decisions/139-rating-by-uid.md` (and `README.md`) before merge:

1. **Two `same_man` links are wrong, not one (`139-rating-by-uid.md:39`):** besides `10504 -> 3631` (`uses=0`, already noted), **`10184 -> 2229` (`uses=0`, rated)** links `سليمان ابن أيوب ابن سليمان أبو أيوب صاحب البصري` (d. 235) to `سليمان بن أيوب بن سليمان بن داود بن عبد الله بن حذلم الأسدي، أبو أيوب الدمشقي` (d. 289). Different men; `strong()` passed it because `shared=['جد:سليمان', 'كنيه:ايوب']` had `len(e) == 2` and skipped nisba clash. Zero corpus chains use `10184`.
2. **Zero-rated-chain unit count (`139-rating-by-uid.md:86`):** `"Scored units of that kind fall from 47 to 12"` does not reproduce `47`. Actual across all 11 books: scored units with no rated non-Sahabi narrator move **`13 -> 12`** (`9 -> 8` with no rated narrator at all; `10 -> 9` with zero MC-drawn narrators; `17 -> 12` from Step B to Step C/D). `12` is exact; fix `47`.
3. **Ibn ʿUlayya `423` rating and `165 / 105` scope (`139-rating-by-uid.md:11`):** `+0.862` is Ibn ʿUlayya's Step-A `mem_mean` (pre-B refit on `v49ksc`); canonical `ent22` is **`+0.821`** after the cutpoint shift. `165` (`105` differing) includes `37` tombstoned (`merged_into`) rows; on live rows, `128` read another header and `68` changed value vs Step A.
4. **Clarifications (same doc pass):**
   - `139-rating-by-uid.md:61`: scale-shift cause now measured (see §6: GRM `mem` cutpoints shift down `-0.16..-0.29`, lowering unchanged Tahdhib `mem_mean` by median `-0.054`).
   - `README.md:83`: `599 rows` is `verdicts_withdrawn > 0` (`len(g) < len(old)`), while `603` rows (`67` some + `536` none) changed verdicts in `139-rating-by-uid.md` (4 kept same critic count with changed phrases/obs).

---

## 1. Code Diffs and `uid` Lookup Audit — PASS

Diffed all 15 script pairs (`e21/e22`, `ent21/ent22`, `rank9/rank11`, `layer3 ent22/ent24`, `musnad 16/17`, `item6 12/13`, `a2 12/13`, `stem 19/20`, `fuse 27/28`, `itemD 14/15`, `itemG_mc 14/15`, `itemG_calibrate 14/15`, `daraqutni 5d/5e`, `ilal_score_b 26/27`, `ilal_score 28/29`), plus `synth_verdicts.py` and `frozen_eval_ent22.py`.

- **Lookup by `uid` everywhere:** `fit_pass1_ent22`, `fit_pass2_rank11`, `layer3_build_ent24`, `fusion_v49e22`, `ilal_score_ent29`, `ilal_score_b_ent27`, `daraqutni_eval_item5e`, `frozen_eval_ent22` all index posteriors by `uid`. Zero `[:20]` short-key lookups remain in any live pipeline script (`frozen_eval_ent22.py` keeps `[:20]` only to read legacy `ent21` files, strictly guarded by `n_key == 1`).
- **Scope clean:** `musnad_fusion17`, `item6_fusion13`, `a2_run13`, `cluster_stem20`, `cluster_fuse28`, `itemD_build15`, `itemG_mc15`, `itemG_calibrate15` are pure filename/header bumps. AST check: `0` duplicate defs. Top headers of all 17 new scripts match actual inputs/outputs/behavior.
- **Non-blocking code notes:**
  - `fit_pass1_ent22.py`: 5 recovered rows (`10146, 10181, 10254, 10338, 10507`) keep 1–2 own verdicts AND carry `same_man` to a rated Tahdhib twin (`8819, 2191, 2788, 3537, 3636`). They calibrate as 5 extra narrators (7 groups of >20k; negligible), get overwritten in `merged[i]` by `own[r['same_man']]`, and remain in `own.values()` for `fit_pass1_ent22_validation.json` (`n=3,606` vs `frozen_eval_ent22`'s `3,601`, double-counting `10338`/`3537`). `frozen_eval_ent22.py` cleanly excludes `'rated_as'`. Skip `same_man` rows during calibration in a future refit.
  - `ilal_score_ent29.py` (and `daraqutni_eval_item5e.py`) keeps legacy `footprint_eta` (`students_n <= 1 -> -0.45`), not Rule D (`6` unrated `uid>=9831` rows, `8` hops in Mode A; `0` direct in Daraqutni). Acceptable as frozen-scorer parity.
  - `fusion_v49e22.py`: `ALIAS` adds `+1` student to `graph_students` on 3 recovered rows (`9934: 22->23`, `10254: 13->14`, `10795: 175->176`); none crosses threshold `5` (`0` score impact).
  - `itemD_build15.py`: `CORE` (`uid <= 9830`) moves `5,092 -> 5,081` (short-key cleanup). `gate_bad = 0` on all 11 books.

---

## 2. `engine/synth_verdicts.py` — PASS

- **Rule sound:** strict full own-name + father match, zero ancestor conflict, requires non-city extra evidence (grandfather, kunya, or non-city nisba/byname), nisba check on single non-byname evidence, and rival rejection against all live rows + unlinked Taqrib. Precision-first; absence stays neutral.
- **`--as-before`:** verified `664/664` old groups restored (`2,964 -> 2,964` groups) and **`0` row diffs across all 11,047 rows** vs `tahdhib_merged_v49ksc.jsonl`.
- **No hand-coding / no leak:** zero narrator names, zero narrator uids, zero Taqrib grades read (`9831` is the backbone boundary; `GLOSS`/`CITY` are generic Arabic terms; `PURE` is the 9-phrase workstream-B1 rule from `classb_build.py`).
- **Deterministic:** byte-identical `tahdhib_merged_v49kt.jsonl` (`17AD218DD42B2DD7`) and `synth_verdicts_kept.jsonl` (`1E978D85417C2F9C`) across `PYTHONHASHSEED=0` and `PYTHONHASHSEED=42`, exact match to repo files.
- **Minor rule quirks (non-blocking):** `STOPAT` splits on `:` (`ويقال:`), stripping `أبو حبيب البصري` from `1008` and causing `10017` Ḥabbān b. Hilāl (the script comment's own example) to miss `same_man`; `strong()` skips nisba disagreement when `len(e) > 1` (`10184 -> 2229`); `ليس بـ` negation is not blocked (`10504 -> 3631`).

---

## 3. Verdicts Kept (184) and Blind 80 Refused — PASS

- **All `184/184` kept entries in `data/artifacts/synth_verdicts_kept.jsonl` read against Arabic text:** **`184/184` (`100%`) matched to the right man.** Zero wrong-man matches. Gate passes.
  - Upstream extraction caveat (not a `synth_verdicts.py` matching error): 3 kept Mizan entries are unsplit multi-entry chunks in `mizan_entries.jsonl` whose trailing entries leak verdicts: `10365` (`uses=1`, `mizan 4367` glues `٤٦٧٥`), `10802` (`uses=0`, `mizan 7618` glues 10+ entries, 14 leaked verdicts), `10858` (`uses=0`, `mizan 7927` glues `٨٤٣٥`). Total corpus impact: `1` unit (`10365`). (`10795` `uses=32` `lisan 11826` has a trailing entry with `0` leaked verdicts.) Log Mizan chunking to next round's critics'-books cleanup.
- **Blind 80 refused entries read (fresh seed `15580`; stratified across all 4,521 refused: `30` another_man, `32` weak_only_father, `8` weak_city, `10` rival):**
  - `15/80` (`14` definite + `1` borderline `10760` `أو هو هو`) were actually said of this man:
    - `another_man`: **`0/30` (`0%`)**
    - `weak_only_father`: **`2/32` (`6.3%`)** (`10447` has `same_man=3007`; `10770` cut off by `عن` in `STOPAT`)
    - `weak_city`: **`3/8` (`37.5%`)** (`9985` & `10965` already keep other entries; `10809` uses=0)
    - `rival`: **`10/10` (`100%`)** — **`9/10` already have `same_man`** pointing to their own Tahdhib twin (the very rival that blocked them).
  - **Measured cost of precision (Horvitz-Thompson):** `~246/4,521` (`5.4%`) of all refused entries (`~13.8%` of the `1,784` near-misses) belong to the man; excluding those recovered via `same_man`, true unrecovered verdict loss is only **`~97` entries (`2.1%` of refused)**. Small, honest price for `100%` match precision.

---

## 4. Same Man Links (317, incl. 26 Newest) — PASS (note 2nd zero-use error in record)

- **All `26/26` newest (`16 GAP` + `11 START`, 1 overlap `10042 -> 1097`) read:** **`26/26` (`100%`) right person** (including `10557 -> 3898`, confirmed d. 237 al-Samarqandī vs `3897` al-Marwazī). Caveat on `10580 -> 3990` (`START`, `uses=6`): `3990` is a pre-existing glued 2-entry Tahdhib row (`4131` al-Baṣrī + `4132` al-Miṣṣīṣī), but its 5 critic groups belong to `4132` al-Miṣṣīṣī (`= 10580`).
- **All `317/317` links read:** **`315/317` (`99.4%`) right person; `2/317` wrong, both `uses=0`:**
  1. `10504 -> 3631` (`uses=0`, rated): `ليس بابن عائشة` -> Ibn ʿĀʾisha (in record).
  2. `10184 -> 2229` (`uses=0`, rated): Sulaymān b. Ayyūb `صاحب البصري` (d. 235) -> Sulaymān b. Ayyūb b. Ḥadhlam al-Asadī al-Dimashqī (d. 289) (fix record).

---

## 5. Footprint Rule D — FAIR (NOT A GIFT TO UNKNOWN MEN)

Audited all `650` unrated non-Sahabi recovered rows with no Tahdhib list against held-out Taqrib grades (verification only):

- **`gs >= 5` (`117` rows, `2,198` uses -> `+0.25`):** by uses, **`85.7%` reliable/Sahabi** (`1,531` thiqa/saduq incl. `10164`, `354` Sahabi/tabaqa 1; plus `241` ungraded led by `10120` Rāfiʿ b. Khadīj, `9871` Umm al-Dardāʾ, `10027` Ḥabīb b. Maslama), `2.4%` maqbul (`52`), **`0.82%` weak** (`6` rows, `18` uses), and **`0.09%` majhul/mastur** (`5` rows, `2` uses). Cleaner than Tahdhib unrated `sn >= 5` (`71%` vs `43%` thiqa/saduq/Sahabi among graded). Sole noticeable leak: `10096` (`متروك`, `3` uses, `gs=13` in g6) lifts `tirmidhi 1744` `+0.170`.
- **`gs < 5` (`533` rows, `1,388` uses -> `0.0`):** neutral, not a gift; removes false `-0.45` penalty on men lacking a Tahdhib list (`61.2%` of uses thiqa/saduq/Sahabi, `20.2%` maqbul, `6.4%` majhul/mastur, `1.9%` weak).

---

## 6. Scores, `moved.jsonl` (102), and Scale-Shift Mechanism — PASS

Ran `measure_139.py` and `men_139.py` in `rev155/meas` (copy of `b155b` vs read-only view of `b154d` + `canonical_pre155`):

- `moved.jsonl` (`102`) and `low.jsonl` (`0`) byte-identical to `b155b`. All 11 book medians, up/down counts, `>0.05` (`1,618` up / `9` down), `>0.15` (`102`), below-best-single (`28`), Pass 2 (`209`; Sufyān `-0.622 -> -0.653`; Qatāda `5` pairs max move `0.04`; Maʿmar absent), A2 byte-identity, cluster byte-identity, fused clusters (`5,856`, median `0.390 -> 0.387`, gain `+0.100`, `5` neg), Item D (`gate_bad=0`), and Item G (`7,561`, median width `0.112`, `0` NaN/inverted, `1` zero-width `ibn_hibban 2110`) reproduce exact.
- **All `102/102` `moved.jsonl` read:** `101` up, `1` down (`ahmad 2086`, `-0.161`, `10076` Ḥammād b. Najīḥ al-Rāzī in pre-existing bound chain `[6123, 10076, 9106]`). Primary drivers: `10314` Abū Maʿmar al-Muqʿad (`42`), `423` Ibn ʿUlayya (`32`), `10738` (`7`), `9930` (`4`), `10185` (`3`), `10754` (`3`), `11` single-unit movers (only `tirmidhi 1744` via `10096` is a Rule D false lift).
- **General small fall (`-0.007` median move) measured and confirmed:** removing 2,714 jarḥ-book-biased false verdict groups strengthens the `N(0, 1)`-anchored calibration cohort. Critic slope barely moves (`mem abar 1.948 -> 1.963`, `hon 1.150 -> 1.142`), while all four `mem` GRM cutpoints shift **down** `-0.16` to `-0.29` (`[-3.677, -1.241, -0.164, 1.611] -> [-3.966, -1.426, -0.326, 1.351]`). Across `5,869` unchanged unique-key Tahdhib rows, `mem_mean` drops median `-0.054` (`4,748/5,869` down) and `hon_mean` drops `-0.026` (`4,161/5,659` down), lowering `expit(1.4 + eta_m)` slightly per hop against the fixed `1.4` intercept.

---

## 7. Acceptance Goldens and Frozen Benchmarks (Aggregates Only) — ALL PASS

Executed in `rev155/bench_run` (copy of `bench155`) and `rev155/bench_run_clean` (fixing `bench155`'s stale `tahdhib_merged_v49is.jsonl` = `v49ksc` and `pass2_delta_pair_ent6.jsonl` = `rank10` to canonical `v49kt` + `rank11`; both stagings gave identical numbers):

| gate | Decision 138 | Decision 139 | status |
|---|---|---|---|
| **Pass-1 held-out Taqrib** (`frozen_eval_ent22`, Step A vs `ent22`) | frozen `0.725` (`1,423`); `>=3` `0.687` (`1,880`); all `0.624` (`3,601`); removed-only `0.107` (`268`) | frozen **`0.725`**; `>=3` **`0.688`**; all **`0.626`** | PASS |
| **A2 acceptance** (`golden_a2_labels.jsonl`, agg. only) | `a2_labels_v12` | **`a2_labels_v13` byte-identical (`0` diffs)** (`91/91` matched, `64/91` exact, `61/72` decided) | PASS |
| **Binder golden** (`golden_terminal_pairs.jsonl`, agg. only) | `routes_137` `29/1/20`; `data/units` `46/2/2` | **`routes_137` `29/1/20`; `data/units` `46/2/2`** (`0` diffs) | PASS |
| **ʿIlal binding** (`ilal_bind_ent4` on `e22`) | `174/269`, `C3DB8C03B2EF3D4E` | **`174/269`, `C3DB8C03B2EF3D4E`** (byte-exact) | PASS |
| **Dāraquṭnī** (`daraqutni_eval_item5e`, gate `>=74/92`) | `79 / 78 / 79` (`0` unass.) | **`79 / 78 / 79`** (`0` unass., both stagings) | PASS |
| **ʿIlal Mode A** (`ilal_score_ent29`, `n=106`) | frozen `39/73/52`; best `42/75/52` | **frozen `39/75/52`; best `43/77/52`** (both stagings) | PASS |
| **ʿIlal Mode B** (`ilal_score_b_ent27`) | `51/88 = 0.58` | **`51/88 = 0.58`** (both stagings) | PASS |
| **Tirmidhī blind** (`tirmidhi_validate_v62`, `n=2,292`) | `ρ 0.285 / 0.286`, AUC `0.709` | **`ρ 0.291 / 0.292`, AUC `0.717`** | PASS |

- **Mode A wahm check:** sole best-grid Top-1 flip is `case 1892` (`LINK_BREAK`, non-wahm: `5580` `mem +0.046 -> -0.052` crossing `0` under cutpoint shift); frozen Top-2 net `+2` (`+3` MEMORY `141, 230, 2210`, `-1` MEMORY `520`). Zero suspicious pure-wahm Top-1 jump.

---

## 8. Canonical Files, MANIFEST, `b155b`, and `canonical_pre155/` — ALL PASS

- `data/canonical/MANIFEST.md`: `17/17` table hashes + `9/9` inline hashes (`26/26`) exact.
- `13/13` new canonical files + `3/3` provenance artifacts (`fit_pass1_ent22_params.json`, `pass2_rank11_resolutions.jsonl`, `synth_verdicts_kept.jsonl`) match `b155b` full SHA-256 byte-for-byte. All `17/17` `b155b/*.err` are `0` B; `0` staged-script diffs vs `engine/`.
- `data/artifacts/canonical_pre155/` vs `origin/main` (and `a92ab22~1`): exact `18/18` partition (`14` archived incl. `MANIFEST.md` + `4` kept unchanged: `graph_v49g6.jsonl`, `graph_v49g6_edges.jsonl`, `header_names_v2.jsonl`, `pass2_bt_rank5.json`; `0` mismatch, `0` missing, `0` extra).
- `a2_labels_v12 == v13` and `eleven_books_clusters_stem19 == stem20` byte-exact.

---

## 9. Record Check (`139-rating-by-uid.md`)

All counts, tables, Step-A `frozen_eval_ent22` figures, `253` `same_man` ratings (`4,127` uses), `664` unrated recovered men (`3,619` uses), `132` Bukhari pos-0 `423` chains (`128` units), `113` conflicting-Taqrib targets (`4,555` uses), `10994` (`116` uses), and `ahmad 2086` (`10076`) reproduce exact, except the 3 factual errors + 1 wording nuance listed under **Verdict** above.

---

## 10. Next Round Ranking

Ranked by identity-error volume and active rating corruption (`identity over metrics`):

1. **First — (c) First man of a chain dead before the collector was born:** **`5,110` pos-0 chains** across 11 books have `med_death < collector_birth` (`1,877` Six Books + `1,377` Ahmad + `1,686` post-horizon Ibn Hibban + `170` Muwatta/Darimi/Ibn Khuzayma). Major unambiguous misbinds: `499` Ahmad pos-0 `6241` al-Anṣārī (d. 144 < 164), `405` Ahmad `8880` al-Thawrī (d. 161 < 164), `145` Muslim `3144` father instead of son, `132` Bukhari `423` Ibn ʿUlayya (d. 193 < 194) instead of Ibn Abī Uways `463` — which decision 139 just boosted. Highest direct identity payoff via one clean general collector-era pos-0 binder rule (handling Ahmad's Ziyadat and Ibn Hibban's post-Tahdhib horizon carefully).
2. **Second — (b) Wrong links of critics' books to Tahdhib rows (plus unsplit multi-entry critic chunks):** direct continuation of decision 139 on the backbone (`5,918` rated Tahdhib rows, `289,667` uses; ~5% suspected wrong links in the low-overlap tail, plus unsplit Mizan chunks like `4367/7618/7927` leaking verdicts across consecutive entries). Actively corrupts backbone ratings and GRM calibration.
3. **Third — (a) 113 Tahdhib rows with a namesake's Taqrib record:** clean bounded hygiene (`113` rows, `4,555` uses). Does not touch ratings directly; cleans `era_gate` tabaqa fallbacks, held-out Taqrib eval, and unblocks `same_man` resolution.
4. **Fourth — (d) Men lost in the extraction from the Tahdhib:** lowest urgency now that Rule D removed the `-0.45` penalty on the `664` unrated recovered men (`3,619` uses, with `117` high-use rows already at `+0.25`). Before re-extracting Tahdhib, check how many (like `10017` Ḥabbān b. Hilāl) already sit in Tahdhib and only missed `same_man` due to `STOPAT` splitting on `:`.

STATUS: DONE
