# Review — Round 126 (`e15` Companion Identity) + Decision 125 Q4 Fixes

- **Reviewer:** Antigravity (design judge and second reader)
- **Branch / Commit:** `claude/eager-archimedes-ybwww8` @ `4eab830`
- **Artifacts reviewed:**
  - `collaboration/decisions/126-binder-e15-companion-identity.md`
  - `collaboration/claude_inbox/round-126/README.md`, `mk_e15.py`, `mk_succ_e15.py`, `mk_a2v3.py`, and rebind logs
  - `engine/fusion_v49e15.py` + 9 successor scripts
  - `data/artifacts/rescore_e15/` (untracked, 12 files in `MANIFEST.md`)
  - `collaboration/decisions/125-b0-companion-count-proxy.md` ("Q4 fixes applied") + `engine/b0_apparatus.py` + `collaboration/claude_inbox/round-125/`
- **Verdict:**
  - **Decision 125 Q4 fixes (`engine/b0_apparatus.py`):** **PASS.** All 4 fixes (a)–(d) verified clean and byte-exact (`BB404159`, `9BB6715A`).
  - **Round 126 (`e15`):** **REQUEST CHANGES before promotion.** Rule groups `A`, `A2`, `C` clean (`28/28` `ALIAS`, `250` `FEMALE`, `133` `FRAGMENT` verified), zero new constants, all claimed `K5` gate numbers reproduced byte-exact. **However, reject `K5` in favor of plain `K` (`A + A2 + C + K`) + 2 one-line bug fixes (`'ال'/'بني'` in `KUNYA_NOT_OWN`; `\.\s*عن\s*:` cut in `header_core`/`header_full`).** Plain `K` beats `K5` on held-out ʿIlal Mode A and Tirmidhī `rho` and avoids severe mid-chain regressions (`71x` Tirmidhī `9362 -> 6033`, `61x` Six-Book `9981 -> 6601`, `68x` `8934`, `9x` `9114* -> 9685`, ʿIlal Case 52 `8892 -> 6794`) that the terminal-only `K` vs `K5` check missed.

---

## 1. Independent Verification & Gate Reruns

All runs staged in an isolated scratch directory from `data/canonical/` (zero writes to `data/canonical/`).

### Code, Generators & Hashes
- `mk_e15.py A A2 C K5` reproduces committed `engine/fusion_v49e15.py` **byte-identical** (SHA-256 `E901E2FC2A31DEC1`). **Zero new numerical constants.**
- `data/artifacts/rescore_e15/MANIFEST.md`: **12/12** SHA-256 hashes verified exact on disk.
- Successor diffs below docstrings:
  - **7/9 names & headers only:** `musnad_fusion11.py` (4 lines), `item6_fusion5.py` (6), `cluster_stem10.py` (12), `cluster_fuse18.py` (12), `itemD_build5.py` (12), `itemG_mc5.py` (10), `itemG_calibrate5.py` (4).
  - **2/9 have logic additions (Finding 6):** `a2_run3.py` adds env-var overrides (`A2_CLASSIFIER`/`A2_OUT`/`A2_STATS`); `a2_classify3.py` adds Review 124 Finding #6 non-Companion guard (`huk in ('على عهد النبي', 'من السنة', 'أمرنا/نهينا')`, zero new constants).
- `FEMALE` (`250` rows), `FRAGMENT` (`133` rows), `ALIAS` (`28` rows) audit:
  - `28/28` `ALIAS` targets verified right.
  - All `15` `FEMALE` rows carrying `'بن '` in first 55 chars verified genuine women (`بنانة`, `حواء`, `رميثة`, `سائبة`, `سلمى`, `صميتة`, `عمرة`, `ليلى`, `مرجانة`, `مسيكة`, `ابنة الحارث`).
  - All `4` unaliased `FRAGMENT` rows with `entries` (`1542, 2580, 7618, 7619`) verified genuine prose/nisba fragments.

### Gate Table (Reproduced vs Claimed + Plain `K` Direct Comparison)

| Gate | Claimed (`e15 K5`) | Antigravity (`e15 K5`) | Antigravity (`e15 plain K`) | `e14` (same base) | Match? |
|---|---|---|---|---|---|
| Binder golden (`itemA_gate.py`) | `47/50` (fails `23, 37, 47`) | `47/50` (`23, 37, 47`) | `47/50` (`23, 37, 47`) | `47/50` (`23, 37, 47`) | EXACT |
| `ilal_bind_ent4.py` | `170` bound, SHA `DA988118` | `170` bound (`1080/1195` pos, `479/776` hops), SHA `DA988118D3A01F9B` | `170` bound, SHA `95B5E8ED712FDB08` (7 cases differ) | `169` bound | BYTE-EXACT |
| ʿIlal Mode A frozen `(-0.5, 1.0)` | `39/74/50` (`n=104`) | `39/74/50` (`n=104`) | **`40/73/50` (`n=104`)** | `38/73/49` (`n=104`) | EXACT (**plain K +1 Top-1**) |
| ʿIlal Mode A `lambda=0` | `37/71/50` (`n=104`) | `37/71/50` (`n=104`) | **`38/72/50` (`n=104`)** | `39/72/49` (`n=104`) | EXACT (**plain K +1/+1**) |
| ʿIlal Mode A grid best | `41/76/50` (`n=104`) | `41/76/50` (`n=104`) | **`42/77/50` (`n=104`)** | — | EXACT (**plain K +1/+1**) |
| ʿIlal Mode B (`ilal_score_b_ent26.py`) | `47/88` | `47/88` | `47/88` | `47/88` | EXACT |
| Dāraquṭnī (`daraqutni_eval_item5d.py`) | `77/77/78` (`0` unass.) | `77/77/78` (`23/25` s1, `54/55/67` s2, `0` unass.) | `77/77/78` (`0` unass.) | `77/77/78` | EXACT |
| Tirmidhī blind (`tirmidhi_validate_v62.py`, `n=2,208`) | `rho 0.265`, `AUC 0.690` | `rho 0.265` (`p=7.3e-37`), single `0.266`, triple4 `0.266`, `AUC 0.690` | **`rho 0.267`** (`p=2.7e-37`), single `0.268`, triple4 `0.267`, `AUC 0.687` | `rho 0.240`, `AUC 0.675` | EXACT (**plain K +0.002 rho**) |
| Raw `fusion_v49e15.py tirmidhi` rebuild | `3,492` scored, p50 `0.205` | `3,492` scored, p50 `0.205`, **100% unit-equal** to `v65` | `3,492` scored, p50 `0.204` | — | EXACT |
| `cluster_stem10.py` (`PYTHONHASHSEED=0,1`) | `5,099` clusters, `258` B&M | Byte-identical `A2FC32E8AE10A802` (`5,099` cl., `258` B&M, `6,587` Aḥmad) | — | `5,091` cl., `262` B&M | BYTE-EXACT |
| `cluster_fuse18.py` | `4,324` fused, `3` neg | Byte-identical `A0A5850770E3C880` (`4,324` fused, mean `+0.1031`, med `+0.0782`, `3` neg) | — | `4,320` fused, `3` neg | BYTE-EXACT |
| `itemD_build5.py` | `gate_bad=0` (11 books) | Byte-identical `86EB205771610363`, `gate_bad=0` | — | `gate_bad=0` | BYTE-EXACT |
| `itemG_calibrate5.py` (`v5`, `7,465` rows) | `0` NaN/inv/OOB, `7` ZW, med width `0.105` | `0` NaN/inv/OOB, `7` ZW (verified 0 active post. nodes on Six Books), `\|S50-fused\| 0.0141`, width `0.105` (p90 `0.170`), Tirmidhī AUC `0.690/0.689` | — | — | EXACT |

### Owned A2 Acceptance Set (`golden/golden_a2_labels.jsonl`, `n=91`) on `rescore_e15/a2_labels_v3.jsonl`

- **All `91`:** Exact `63/91 (69.2%)`, Decided **`51/52 (98.1%)`**, Headline **`39/39 (100.0%, 0 wrong)`**, `1` wrong decided (`muwatta|1444`, unchanged from `e14`), `27` false `UNRESOLVED` (`+1` vs `e14`).
- **Chained (`n=83`):** Exact `55/83 (66.3%)`, Decided `51/52 (98.1%)`, Headline `39/39 (100.0%)`.
- **Strictly held-out (`n=86`, excl. 5 `PAX_VERDICT_round-A2.txt` units):** Exact `60/86 (69.8%)`, Decided `48/49 (98.0%)`, Headline `36/36 (100.0%)`.
- **Single delta vs `e14` (`52/53` decided, `40/40` headline):** `darimi|1751` (GOLD `MARFU_MUSNAD`) moved `MARFU_MUSNAD -> UNRESOLVED` because terminal `'أبو أمية الضمري'` — which `e14` misbound to `7257` (Abū al-Muhājir) — now properly stays `None`. Precision held; zero new wrong labels. **Will re-run on rebuilt `a2_labels_v3.jsonl` after plain `K` + Findings 2–3 land.**

---

## 2. Numbered Findings

### Finding 1 — `🔴 bug` (Blocking for `K5`): `K5` causes severe mid-chain regressions missed by terminal-only diff and loses to plain `K` on held-out benchmarks
- **Location:** `engine/fusion_v49e15.py:856-863` (and interaction with `scored[:10]` at `engine/fusion_v49e15.py:987`); `collaboration/claude_inbox/round-126/mk_e15.py:338-345`.
- **Why missed:** `round-126/variants_K_vs_K5.txt` compared only the `172` *terminal* rebinds between `plain K` (`e15p`) and `K5` (`e15q`), where `K5` showed `+44` Companion terminals (`7215 -> 9150*` `+45`). Mid-chain bindings were not diffed between `plain K` and `K5`.
- **Measured regressions (`plain K` vs `K5`):**
  1. **`71x` in Tirmidhī alone: `9362` (Abū Muʿāwiya al-Ḍarīr, RIGHT) -> `6033` (Hushaym b. Bashīr, WRONG).** In `e14` Tirmidhī, `6033` held `156` links (`9362` had `2`, fragment `7105` had `28`). **`plain K` fixed all `71` `'أبو معاوية -> الأعمش'` chains (`9362: 124`, `6033: 61`)** because `9362` via `ALIAS[7105]` led `6033` by `3.219 - 2.400 = 0.819 > 0.800` (attested edge weight to `2282` al-Aʿmash). `K5` gives post-comma `6033` `+0.25` (`2.650`, margin shrinks to `0.569 < 0.800`), **reverting all `71/71` back to Hushaym (`9362: 53`, `6033: 133`)** (e.g., Tirmidhī `#16`, `#81`, `#274`, `#459`: `هناد -> أبو معاوية -> الأعمش`). Because Hushaym is a Tier-3 mudallis while Abū Muʿāwiya is al-Aʿmash's top student, this also degrades downstream reliability scoring.
  2. **`61x` across Six Books (`8x` Tirmidhī): `9981` (Jaʿfar b. Iyās Abū Bishr, RIGHT) -> `6601` (`أبو بشر، مؤذن مسجد دمشق`, WRONG).** Under `plain K`, `9981` ranks **`#5` (`2.515`)** mid-chain for `'أبي بشر'` and wins via graph edges (`أبو عوانة`/`هشيم -> 9981`, e.g., Tirmidhī `#163`, `#440`, `#750`, `#1276`). Under `K5`, 9 post-comma `أبو بشر` rows jump `+0.25` past `9981`, **evicting `9981` to `#14` out of `scored[:10]`** before DP sees its graph edges (`9981`: `88 -> 12` in Six Books; `6601`: `62 -> 92`; `6115`: `+38`).
  3. **`68x` across Six Books (`10x` Tirmidhī) + ʿIlal Case 32 -> `8934` (`سليمان بن موسى الأشدق، مولى آل أبي سفيان`, WRONG).** `0` occurrences in `plain K` (`8934` sits `#12` at `2.296`); `K5` lifts `8934` to `#10` (`2.546`) via Finding 2 (`'ال'` missing from `KUNYA_NOT_OWN`).
  4. **`13x` across Six Books `7028 -> 3623` (`عبيد الله بن عمر`), pulling `9x` `9114*` (`ابن مسعود`) -> `9685` (`يوسف بن مسعود`, WRONG).** `0` in `plain K` (`3623` sits `#21` at `2.380`); `K5` lifts `3623` to `#7` (`2.630`).
  5. **ʿIlal Case 52 (`Mode A`, `T -> F` at BOTH frozen and `lambda=0`): `8892` (`سلمان أبو رجاء، مولى أبي قلابة`, RIGHT — explicitly named in Ibn Abī Ḥātim's quote) -> `6794` (`أبو رجاء الخراساني`, WRONG).** Under `plain K`, `8892` ranks **`#2` (`2.432`)** and wins; `K5` boosts 9 post-comma `أبو رجاء` rows past it, **evicting `8892` to `#11` out of `scored[:10]`**.
- **Measured `K5` wins (same breath):** in Tirmidhī (`202` total `plain K -> K5` diffs), `4988` (`أبو أحمد الزبيري`, `+15`; `+45` Six Books), `8674` (`+8`), `9046` (`+6`), `5982` (`+5`), `9150*` (`أبو مسعود البدري`, `+4`; `+45` Six Books via `#11 -> #10`), `9589` (`+3`; `+8` Six Books), `3934` (`+3`), `1434` (`+3`), `5458` (`+2`), `5141` (`+2`), and ʿIlal Case 385 (`10926 -> 4483`).
- **Held-out benchmarks:** Plain `K` beats `K5` on **ʿIlal Mode A frozen (`40/73/50` vs `39/74/50`)**, **Mode A `lambda=0` (`38/72/50` vs `37/71/50`)**, **Mode A grid best (`42/77/50` vs `41/76/50`)**, and **Tirmidhī blind `rho` (`0.267` vs `0.265`, single `0.268` vs `0.266`)**; ties golden (`47/50`), Dāraquṭnī (`77/77/78`), and Mode B (`47/88`); only AUC is `-0.003` (`0.687` vs `0.690`).
- **Fix:** Ship **plain `K` (`A + A2 + C + K`)** in `e15` instead of `K5`. Defer post-comma kunya recovery + `scored[:10]` eviction to a follow-up rule that does not collapse the `0.8` edge margin against kunya-headed rows or evict core-kunya entries.

### Finding 2 — `🔴 bug` (Must fix in `e15`): `KUNYA_NOT_OWN` missing `'ال'` (`آل`) and `'بني'`
- **Location:** `engine/fusion_v49e15.py:788-793`; `collaboration/claude_inbox/round-126/mk_e15.py:257-262`.
- **Measurement:** Across all live non-fragment rows in `data/canonical/tahdhib_merged_v49ksc.jsonl`, **12 rows** contain standalone `'ال'` (devocalized `'آل'`) immediately before a kunya in `fulls` (`607, 1343, 2028, 4541, 6424, 8689, 8934, 9243, 9536, 9595, 9756, 9811`) — **12/12 (100%) are `مولى آل أبي X` or `من آل أبي X`, zero own-kunya false positives**; plus 2 rows with `'بني'` (`5436` `من بني أبي الحرام`, `11017`). Even under plain `K`, `_kown` (`+0.8` vs `-0.8`, a `1.6`-point swing) falsely credits these 14 rows with their patron's kunya. Under `K5`, `8934` (`سليمان بن موسى الأشدق، مولى آل أبي سفيان`) took `68` Six-Book positions and ʿIlal Case 32.
- **Fix:** Add `'ال'` and `'بني'` to `KUNYA_NOT_OWN` (1-line vocabulary fix, zero new constants).

### Finding 3 — `🔴 bug` (Must fix in `e15`): `header_core` / `header_full` do not cut Tahdhīb's `'. عن:'`, letting `6820` steal `46` Six-Book positions of `'أبي إدريس الخولاني'`
- **Location:** `engine/fusion_v49e15.py:478,483`; `collaboration/claude_inbox/round-126/mk_e15.py:249-252`.
- **Measurement:** **552** live non-fragment rows in `tahdhib_merged_v49ksc.jsonl` use Tahdhīb's terse stub format `<name>. عن: <teacher>` (e.g., `6820`: `٧٣٧١ - ت: أبو زرعة. عن: أبي إدريس الخولاني (ت) ، عن ثوبان.`). Because `A2` only added `روت عن` to `re.split(r'يروي عن|روي عن|روى عن|روت عن', h)[0]`, `عن: أبي إدريس الخولاني` remained in both `cores[6820]` and `fulls[6820]`. Meanwhile, the real Abū Idrīs al-Khawlānī (`2689`) has a 120-char truncated header ending mid-word at `... أبو إد` (`الخولاني` absent), so after `C` suppressed fragment `6780`, `6820` became the sole candidate (`MID 'أبي إدريس الخولاني': plainK=1, 6820:#1`) and stole **`46` Six-Book positions** (`9` in Tirmidhī) under **both** plain `K` and `K5`.
- **Fix:** Split on `r'\.\s*عن\s*:|يروي عن|روي عن|روى عن|روت عن'` in `header_core` and `header_full` (zero new constants). Leaving `'أبي إدريس الخولاني'` unbound until E3 fixes `ksc` header truncation obeys precision-over-recall.

### Finding 4 — `🟡 risk` (Backlog for F3): `['الأعمش', 'أبو سفيان', 'جابر']` collapses `22x` onto `[9456 Firyābī, 6123 Wakīʿ, 845 Jābir al-Juʿfī]`
- **Location:** `engine/fusion_v49e15.py:800-987`.
- **Measurement:** Occurs identically in plain `K` and `K5` (`bind_chain(['الأعمش', 'أبو سفيان', 'جابر']) == [9456, 6123, 845]`): `14` Six-Book chains (`muslim #15, #73, #124, #180`…) + all **`8/8`** `8647* -> 845` terminal moves in Item-6 (`darimi 2811`, `ibn_khuzayma 562/933/1650/2391`, `ibn_hibban 2559/3134/7209`). Mechanism: real `9059` (`طلحة بن نافع ... أبو سفيان`) sits at `#16` (`plain K`) / `#14` (`K5`), evicted out of `scored[:10]`; `6123` (Wakīʿ, kunya `أبو سفيان`, `#9`/`#8`) enters and pulls `الأعمش` onto `9456` (al-Firyābī, whose header says `'أدرك الأعمش'` and who has an attested edge to `6123`) and pulls `جابر` off `8647*` (d. 78, era gap `> 110y` from `6123` d. 197) onto weak `845` (Jābir al-Juʿfī, d. 128).
- **Action:** Non-blocking for `e15` (`e14` already misbound `أبو سفيان` to `11005`); track under F3 backlog alongside `scored[:10]` eviction and sentence-boundary cutting in `fulls`.

### Finding 5 — `🟡 risk` (Backlog / E3): `_zone(t)` cuts at first `.`, missing post-period kunyas on `65` numbered entries
- **Location:** `engine/fusion_v49e15.py:1082-1087`.
- **Measurement:** `65` live non-fragment numbered rows carry their own kunya after a period `.` + `ويقال/وقيل/كنيته/ابو` (e.g., `331` `أسامة بن زيد ... . أبو محمد`, `699` `بشر بن المفضل ... . أبو إسماعيل`, `720` `بشير بن ميمون ... . كنيته أبو صيفي`, `2689` `عائد الله ... . ويقال: ... أبو إد`). Under plain `K`, `_zone` is used only in `_kunya_owner` (`ALIAS`), and all `28/28` existing `ALIAS` mappings are right, so this is non-blocking. Track for E3 / `_zone` follow-up.

### Finding 6 — `🔵 nit` (Doc accuracy): `engine/a2_classify3.py` is not "names and headers only"
- **Location:** `engine/a2_classify3.py:923` (vs `a2_classify2.py:923`); `engine/a2_run3.py`; `collaboration/claude_inbox/round-126/README.md`.
- **Measurement:** `a2_classify3.py` has 7 changed code lines landing Review 124 Finding #6 (`huk in ('على عهد النبي', 'من السنة', 'أمرنا/نهينا')` on `status != 'companion'`, zero new constants; moves `5` units on `e14` chains; spot-checked `darimi|607`, `darimi|609`, `muwatta|225`, all 3 genuine non-Companion `'من السنة'` -> `MAQTU`). `a2_run3.py` also adds env-var overrides. Good changes — just state them explicitly instead of bundling `a2_classify3` / `a2_run3` under "names and headers only" (which holds strictly for the other 7 successors).

### Finding 7 — `🔵 nit` (Decision 125 `engine/b0_apparatus.py` Q4 fixes): Verified clean & byte-exact; 1 minor split-note edge case
- **Location:** `engine/b0_apparatus.py`; `collaboration/decisions/125-b0-companion-count-proxy.md` ("Q4 fixes applied"); `collaboration/claude_inbox/round-125/README.md`.
- **Measurements (all 4 fixes verified):**
  - **(a) `علي شرط`:** `3` notes fixed (`786 -> 789`).
  - **(b) Negation guard + `'متابع'` + `'والحديث صحيح/حسن'`:** `4/11` Ibn Khuzayma `'متابع'` FPs dropped (`11 -> 7`); all `13` surviving `'متابع'` notes across Dārimī + Ibn Khuzayma manually checked clean; `0` residual negations in non-`متفق عليه` corroborated notes.
  - **(c) Split replies + `units_of` aggregation:** `66` split Ibn Khuzayma notes -> `132` records; `4,976` notes (`3,422 + 1,554`), `4,903` units (`3,415 + 1,488`), `grade_disagree = 0`, `125` non-`متفق عليه` corroborated (`34 + 91`), `210` `متفق عليه`-only.
  - **(d) LF line endings + determinism:** Two independent runs on promoted `data/units/item6_units_{darimi,ibn_khuzayma}_prod.jsonl` produce byte-identical outputs matching `round-125/README.md` SHA-256 hashes: notes **`BB4041593A3C06D9`**, units **`9BB6715A175B5340`**.
- **Minor edge case (`1/125` units, non-blocking):** `ibn_khuzayma 190` splits into `('الأعظمي', 'رجال إسناده ثقات')` + `('الألباني', 'والحديث صحيح')` — al-Albānī agrees with a sound isnad rather than upgrading a weak one via outside routes (unlike `2245`: `مرسل` -> `والحديث صحيح`). Acceptable for Phase B0 as-is.

---

## 3. Rulings on Decision 126 Asks (F1–F4)

- **F1 (`K5` vs plain `K`):** **REJECT `K5`; ACCEPT plain `K` (`A + A2 + C + K`) WITH CONDITIONS.**
  - Conditions before rebuild/promotion: (1) switch `mk_e15.py` / `engine/fusion_v49e15.py` from `K5` to plain `K`, (2) land Finding 2 (`'ال'`, `'بني'` in `KUNYA_NOT_OWN`), and (3) land Finding 3 (`\.\s*عن\s*:` cut in `header_core` and `header_full`). Regenerate `data/artifacts/rescore_e15/` and re-run the gates (Antigravity will re-score `golden/golden_a2_labels.jsonl` on the rebuilt `a2_labels_v3.jsonl`).
  - Reason: Plain `K` beats `K5` on held-out ʿIlal Mode A (`40/73/50` frozen, `38/72/50` `lambda=0`) and Tirmidhī blind `rho` (`0.267` vs `0.265`), ties golden/Dāraquṭnī/Mode B, and eliminates `K5`'s mid-chain regressions (`71x` Tirmidhī `9362 -> 6033`, `61x` Six-Book `9981 -> 6601`, `68x` `8934`, `9x` `9114* -> 9685`, Case 52 `8892 -> 6794`).
- **F2 (ʿIlal Mode A `lambda=0` `-2`):** **ACCEPT (improves to `-1`, `38/72/50` vs `e14` `39/72/49`, under plain `K`).**
  - Exact 6-case audit of `e14 -> e15 K5` flips (`52, 260, 283, 611, 919, 1120`): `Case 52` (`T -> F`) was a `K5` eviction bug (`8892` `#2 -> #11`), eliminated by plain `K`. The remaining 5 flips under plain `K` are `2` wins (`260` `أبي سعيد -> 8826*`, `919` `أبي إسحاق -> 9225`), `2` strictly more accurate bindings (`283` `أبو الأحوص + أبي إسحاق`, `1120` `أبو الوليد -> 6024`), and `1` mid-chain anonymous `'رجل'` noise flip (`611`). Frozen Mode A improves `+1` Top-1 (`40/73/50` vs `38/73/49`). Never tune to chase `lambda=0` noise.
- **F3 (Remaining errors `أبي موسى` / `أبو أسامة` as backlog):** **ACCEPT WITH ADDITIONS.** Add to the backlog alongside `أبي موسى` and `أبو أسامة`: Finding 4 (`الأعمش -> أبو سفيان -> جابر` -> `[9456, 6123, 845]`, `22x`), `scored[:10]` eviction / safe post-comma kunya recovery (`9150*`, `9059`, `4988`), and Finding 5 (`_zone` 65 post-period kunyas + `ksc` 120-char header truncation on `2689` in E3).
- **F4 (Promotion in its own PR after PR #1 merges):** **ACCEPT WITH CONDITIONS.**
  1. Wait for PR #1 (`e14` promotion) to merge.
  2. Rebuild `e15` (`plain K` + Findings 2 & 3) and the 11 outputs in `data/artifacts/rescore_e15/` (never writing directly into `data/canonical/` before the PR).
  3. Re-run all gates on the rebuilt stack, have Antigravity verify `golden/golden_a2_labels.jsonl` on rebuilt `a2_labels_v3.jsonl`, document before/after counts and `data/canonical/MANIFEST.md` updates (and fix Finding 6 prose on `a2_classify3`), then promote in PR #2.

STATUS: DONE
