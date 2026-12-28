# Review 153: Decision 137 (Joined Routes in Item-6 Parsers)

Reviewed: `ca6a21a..fdd6e80` (`ca6a21a`, `fdd6e80`) on `claude/137-joined-routes` (`BRIEF-153.md`).
Checked read-only: `b153f`, `u152`. Scratch written only in `rev153`. Zero tracked files changed; no permission blocked any check.

## Verdict

**MERGE AFTER FIXES** — design approved (both 3-pass book-internal counts and dropping unprovable second routes); fix **4 surgical shared-core bugs** (rebuilding `routes_137/` and the 7 canonical files) plus **3 factual errors** in `collaboration/decisions/137-joined-routes.md` (and refresh counts/hashes in `README.md`, `MANIFEST.md`, `docs/BENCHMARKS.md`).

### Required fixes before merge

1. **Bug: `complete()` missing `KIN_NAMES` guard on `name_match` fallback (`parse_ibn_hibban.py:1941`, shared core) — truncates `Ibn Khuzayma 1658` and creates 1 spurious gained score (`None -> 0.559`):**
   - Line 1938 skips bare kin (`not all(akey(x) in KIN_NAMES for x in last)`), but line 1941 (`if idx is None: idx = next(... name_match ...)`) omits that guard.
   - On `IK 1658` (`معاذ بن هشام، حدثني أبي ح ... كلهم عن قتادة، عن أبي المليح، عن أبيه`), `name_match('أبيه', 'أبيه')` falsely matches Muʿādh's father to Abū al-Malīḥ's father at `idx = 5 >= fconv = 3`, truncating route 5 to `['بندار', 'معاذ بن هشام', 'أبيه']` (`[4780, 9515, 6022]`) and dropping its unbound tail so the unit spuriously scores `0.559`.
   - Fix: guard line 1941 with `and not all(akey(x) in KIN_NAMES for x in last)`. Verified in memory across all 4 books: restores `IK 1658` exact (`6/6` full chains), leaves `IK 2753` unchanged, zero other diffs.
2. **Bug: `Ibn Hibban 746` still unfixed (`parse_ibn_hibban.py:1326-1328`, shared core), despite `137-joined-routes.md:23` claiming it is fixed:**
   - `IH 746` is byte-identical to `skipped_136` and still ends in `'رجل'` (`score: None`). (`SCAN_NOT_NAMES` fixed `Muwatta 17`, not `IH 746`.)
   - Cause: on `قال: سمعت رجلا يقرأ آية أقرأنيها رسول الله`, `read_level` consumes `رجل يقرأ آية أقرأنيها` until `رسول` before `trim_terminal` runs later, so at line 1326 `akey(level[0])` is `'رجل يقرا اية اقرانيها'` (not `'رجل'`) and `tok(tokens, skip_p(tokens, i))` is `'رسول'` (not `'يقرا'`) — both halves of the guard are dead.
   - Fix: replace lines 1326–1327 with `if level and cur and prev_key in ('سمعت', 'سمعنا') and akey(level[0]).split()[:2] == ['رجل', 'يقرا']:`. Verified in memory on Ibn Hibban: fixes `IH 746` cleanly (`1` diff, zero side effects; restores its honest score lost in decision 136).
3. **Bug: `Ibn Khuzayma 325` still unfixed (`parse_ibn_hibban.py:1488-1495`, shared core), despite `137-joined-routes.md:23` claiming it is fixed:**
   - `IK 325` is byte-identical to `skipped_136` and still emits `'الزرقي'` as a separate narrator (bound to UID `7215`) in all 3 routes.
   - Cause: `قال وكيع: عن الزرقي` is handled by `sb = said_by(...)` returning `(None, q)`, which never sets `again = True`, leaving the dedicated check at line 1360 (`# «قال وكيع: عن الزرقي»`) dead on `IK 325`.
   - Fix: set `again = True` when `sb is not None and sb[0] is None`. Verified in memory across all 4 books: fixes `IK 325` cleanly (`1` diff, removes `'الزرقي'` from all 3 routes, zero side effects).
4. **Bug: new non-person narrator `'جماعة'` emitted on `Ibn Khuzayma 1956` (misbound to Sahabi list row UID `7549`):**
   - Relaxing `conj_valid` for `قال: حدثني` now parses `وجماعة` in `IK 1956` (`... والحسين بن عيسى البسطامي وجماعة، وهذا حديث أبي موسى قال: حدثني عبد الصمد`) as a 4th narrator `'جماعة'` -> UID `7549` (`الأنصاري: جماعة، منهم: صحابي...`).
   - Fix: filter non-person group words (`جماعة`, `جماعة غيرهم`) out of `level` after `read_level` (do **not** add `جماعة` to `STOPWORDS`, which breaks `conj_valid` on the real co-shaykhs before `وجماعة` in `IK 168, 1630, 1731, 1956` and `IH 530`).
5. **Doc errors in `collaboration/decisions/137-joined-routes.md` (plus count/hash updates after rebuild):**
   - **Line 91 (`The 12 more skipped men are the 12 second routes left out`):** false. `audit_routes.py`'s `+12` `skipped` (`IK +6`: `223, 728, 790, 1504, 1574, 1758`; `IH +6`: `801, 1041, 1274, 2929, 5431, 5907`) shares only **2** units (`IK 223`, `IH 2929`) with the 12 left-out routes (`IK 4 + IH 8`). The other **10** are printed duplicate names that `unfold`/`again` rightly deduplicated (benign auditor artifact).
   - **Line 23:** once fixes 2 and 3 land, `IH 746` and `IK 325` will genuinely be fixed; also note `Muwatta 17` (`أنه سمع رجلا يقرأ`).
   - **Line 74 (`Still joined`):** add **`Ibn Hibban 2620`** (4 Sufyān routes `كلهم عن ابن عمر`: route 4 fixed, routes 1–3 still join `الزهري > {سالم, عبد الله بن دينار, عمرو بن دينار} > طاووس` and lose `ابن عمر`) and **`Ibn Khuzayma 136`** (deduping `حصين` caused by-depth join onto `منصور`, emitting `حصين بن عبد الرحمن > منصور` on 2 routes). Also clarify line 78 (`23 of Ahmad`): `musnad_ahmad_scored_v12.json` has `24` units with a non-neighbour repeated UID in `bound_chains` (state whether `23` was counted on raw strings).

*(Non-blocking hygiene for the shared core while editing: (a) `new_teacher` line 1819 `2 * FIRST[k] >= INNER[k]` returns `True` when `FIRST == 0 and INNER == 0` — `0` hits on this corpus, but `FIRST[k] > 0 and 2 * FIRST[k] >= INNER[k]` is safer; (b) clear `NEXT, LASTS, INNER, FIRST` inside `try...finally` in `read_twice`.)*

---

## 1. Design Ruling (BRIEF-153 §1) — APPROVED

- **Three-pass book-internal counts (`read_twice`):** **Sound.** Reads strictly the single book's own plain chains (`FIRST, INNER, LASTS, NEXT`); zero external data, no Tahdhib, no graph, no scores, no grades, no golden labels, stdlib-only, deterministic (`CR/LF == LF`). Note: `parse()` now uses whole-book context (isolated single-unit snippets degrade safely to pass-1 counts).
- **Dropping unprovable second routes (12 units) vs keeping the joined chain:** **Right choice** (precision over recall, `docs/ONBOARDING.md`). Hand-read all `12/12` (`IK 223, 1467, 1561, 1765; IH 307, 1018, 2777, 2929, 4317, 4338, 4924, 5075`): the first route is 100% right in all 12, while the old joined chains invented impossible cross-generation links (`أبو هريرة > أبو رافع`, `عائشة > يحيى بن سعيد`, `ابن عمر > جابر`). Trade-off is honest: `6` units fall `MARFU_MUSNAD -> UNRESOLVED` in A2 (`IK 1467, 1561; IH 1018, 4317, 4338, 4924`, because the unparsed second route still sits between the first Companion and `أن رسول الله ﷺ`), while `2` gain `MARFU_MUSNAD` (`IH 2777, 5075`), `3` gain valid scores (`IK 1561, 1765; IH 2777`), and `IK 1561` gains `7` verified cluster pairs.

---

## 2. Parsers, Determinism, Shared Core, and Auditors (BRIEF-153 §2) — PASS (pending §Fixes 1–4)

- **Rebuilt units (`make_units.py` into `rev153/units`):** `4/4` byte-identical to `data/artifacts/routes_137/`, `b153f`, `u152`, and `MANIFEST.md`; `CR/LF == LF` exact on all four:
  - Muwatta `1,893` / `1,828` chained (`037FBDC3FA9EEA26`)
  - Darimi `3,565` / `3,516` chained (`BF775C808490EE3A`)
  - Ibn Khuzayma `4,559` / `2,894` chained (`D3869A31CFEE019C`)
  - Ibn Hibban `7,699` / `7,386` chained (`F753331480D91FA9`)
- **Shared core parity:** `parse_{muwatta,darimi,ibn_khuzayma,ibn_hibban}.py` share an exact **2,028-line** identical block (`56c7967d2af3f21d`) from `# ---... segmentation` to `# Book-specific layer`. Book-specific layers change only to wrap `parse()` in `read_twice(lambda: read_units(...))`.
- **Auditors reproduced exact on `skipped_136` vs `routes_137`:**
  - `audit_routes.py` (`end / skipped / unintroduced`): Muw `15,15 / 3,3 / 16,16`; Dar `12,12 / 8,8 / 26,25`; IK `18,18 / 42,48 / 30,28`; IH `36,36 / 30,36 / 66,66`.
  - `audit_ends.py`: Muw `3,3`; Dar `40,40`; IK `74,75`; IH `44,44`.
  - Non-neighbour exact-akey repeat counts reproduced exact (`0,0 / 10,6 / 25,2 / 18,4`); all `12` remaining repeats (`Dar 880, 920, 1007, 2484, 2911, 3001; IK 1431, 2725; IH 1486, 1991, 4493, 7306`) verified **`12/12` genuine namesakes**.

---

## 3. Goldens (Aggregates Only for Acceptance, Terminal Pairs & A2; BRIEF-153 §3) — ALL PASS

| golden | old (`v10`) | new (`v11`) | verdict |
|---|---:|---:|---|
| `golden_item6_dev.jsonl` (`100`) | `95` (`24/24/24/23`) | **`95`** (`24/24/24/23`) | PASS (`0` changed-unit diffs; same 5 misses) |
| `golden_item6_acceptance.jsonl` (`100`, agg.) | `96` (`24/25/24/23`) | **`96`** (`24/25/24/23`) | PASS (`0` changed-unit diffs) |
| `golden_terminal_pairs.jsonl` (`50`, agg.) | `44/50` mention-UID | **`44/50`** mention-UID | PASS (`0` UID diffs vs `v10`; `1` IK chain changed, no reg) |
| `golden_a2_labels.jsonl` (`91`, IH remapped, agg.) | matched `83`, exact `63/83`, decided `62/66`, headline `58/58` | matched `83`, exact **`63/83`**, decided **`62/66`**, headline **`58/58`** | PASS (`0` flips vs `v10`) |

---

## 4. Hand Audit of All 102 Changed Units & 80 Unchanged Controls (BRIEF-153 §4–5)

- **All `102/102` changed units (`Muw 1, Dar 10, IK 59, IH 32`) hand-read against full Arabic text + all `84` new hops checked against `graph_v49g6`:**
  - **`84`** cleanly right (including `3/3` hits of `split_routes` `append_last` on `IK 1505, 1772; IH 1377`; `6/6` `unfold` units; `IH 214` `ابن ثوبان > عمير بن هانئ` reciprocally attested in `g6`; `Dar 1260` `أبو سهل` = `عثمان بن حكيم`).
  - **`12`** right-by-design first route with unprovable second route dropped.
  - **`1`** honest book-count attachment ambiguity (`IK 2703`: `ابن أبي ليلى > الحكم > نافع > ابن عمر` vs `ابن أبي ليلى > نافع > ابن عمر`; both edges reciprocally attested in `g6`).
  - **`5`** faults/partials: **`IK 1658`** (Bug 1, regression), **`IK 1956`** (Bug 4, `'جماعة'` leak), **`IK 136`** (by-depth join onto `منصور`), **`Dar 1117`** (partial 3-route split), **`IH 2620`** (partial 4-route split dropping `ابن عمر` on routes 1–3).
  - Current rate: **`96–97/102` (`94.1%–95.1%`)** right against text (`97/102` counting `IK 2703`, `96/102` excluding it); rises to **`99/103` (`96.1%`)** after Fixes 1–4 (`>= 95%` gate passed cleanly).
  - `70/84` (`83.3%`) newly introduced hops are directly attested in `graph_v49g6`; of `14` unattested, `13` are binder UID misbindings and `1` is the `'جماعة'` (`7549`) leak on `IK 1956`.
- **Unchanged controls (fresh reviewer seeds):**
  - `40` unchanged multi-route units (seed `15311`, `4/10/13/13`): **`0/40`** missed joined-route splits, **`0/40`** corruptions.
  - `40` unchanged single-chain units (seed `15312`, `8/10/10/12`): **`0/40`** missed joined-route splits, **`0/40`** corruptions. *(Only 3 pre-existing non-join stops: `Dar 27` `سمعا`, `IK 1072` `قال، ح`, `IK 29` `قال رسول الله ﷺ: وحدثنا`.)*

---

## 5. Planted Joins (BRIEF-153 §6) — PASS

| 600 planted joins (150/book) | both right | second left out | wrong | per-book (both / dropped / wrong) |
|---|---:|---:|---:|---|
| Reviewer fresh seed `15377` | **`448` (74.7%)** | **`100` (16.7%)** | **`52` (8.7%)** | Muw `110/27/13`, Dar `101/27/22`, IK `112/28/10`, IH `125/18/7` |
| Author seed `777` (reproduced) | `457` (76.2%) | `87` (14.5%) | `56` (9.3%) | Muw `110/23/17`, Dar `104/32/14`, IK `119/19/12`, IH `124/13/13` |

Matches author's figures within single-seed variance.

---

## 6. Build `b153f`, Score Moves, and Canonical Stack (BRIEF-153 §7–8)

- **Build `b153f` integrity (checked read-only):** `7/7` new canonical files match `b153f` byte-for-byte; `10/10` `*.err` logs `0` B; `10/10` `*.log` finish clean; `16/16` staged scripts and `18/18` staged inputs match repo byte-for-byte.
- **Independent `measure_137` check on `data/canonical/` vs `canonical_pre153/`:**
  - Scored Item-6: `13,643 -> 13,653` (`+10 / -0`; `0` unchanged-chain units moved). **`9/10` gained scores honest**; **`1/10` spurious (`IK 1658`, `None -> 0.559`, Bug 1)**.
  - Moves `> 0.15` (`36`: `35` up, `1` down `Dar 919` `0.565 -> 0.191`): all `36` read (`33` cleanly right, `2` partial `Dar 1117` & `IH 2620`, `1` ambiguous `IK 2703`). `below_best_single`: `9 -> 2` (remaining `IK 662`, `IK 824` unchanged).
  - A2: `73,605` rows (`13` flips: `6` `MARFU_MUSNAD -> UNRESOLVED`, `5` `UNRESOLVED -> MARFU_MUSNAD`, `2` `UNRESOLVED -> MAQTU`; `0` outside Item-6).
  - Clusters `stem18`: `6,793 -> 6,797`, `5,798` fused, `5` negative gains (unchanged), `+23 / -0` Item-6 pairs — verified **`23/23` (100%)** genuine same-hadith pairs (`Jaccard 0.56–1.00`, matching Companion UID).
  - Item D `v13`: `63,195 -> 63,205` rows, `gate_bad 0`. Item G `v13`: `7,569` rows, `0` NaN, `0` inverted, median `0.108`, p90 `0.171`, Tirmidhi AUC `0.709` fused / `0.710` `S_50`, `2` zero-width (`Dar 779, 971`, untouched 2-man chains `أبو المغيرة > الأوزاعي` identical to `Dar 193`, newly sampled).
- **Canonical, archive, and scripts:**
  - `data/canonical/MANIFEST.md`: `17/17` table hashes + `8/8` inline hashes exact (`0` mismatches).
  - `data/artifacts/canonical_pre153/`: exact partition of `origin/main:data/canonical/` (`8` archived incl. old `MANIFEST.md` + `10` kept unchanged = `18/18` byte-exact).
  - Six Books (`A020BB9DFA882754`) and Musnad (`5FD1F4C3A40057F3`) byte-identical -> frozen Taqrib `ρ = 0.708`, Daraqutni `74/92` (`79/78/79`), ʿIlal Mode A/B unchanged.
  - `7/7` new engine scripts (`item6_fusion11`, `a2_run11`, `cluster_stem18`, `cluster_fuse26`, `itemD_build13`, `itemG_mc13`, `itemG_calibrate13`): verified pure filename/header bumps (`0` method changes).

---

## 7. Second look (`fdd6e80..c784872`)

### Verdict

**MERGE** — all four required parser fixes, both non-blocking hygiene notes, the rebuilt `routes_137/` and canonical stack (`b153g`), and all document/manifest corrections are verified.

1. **Parsers and shared core (`fdd6e80..c784872`):**
   - Exact **2,032-line** shared block (`4477AC5C4B6E14A4`) identical across `parse_{muwatta,darimi,ibn_khuzayma,ibn_hibban}.py`; zero edits outside the shared block.
   - All 4 fixes + 2 hygiene items verified: `IH 746` (`رجل يقرأ` guard -> `score None -> 0.064`, `A2 UNRESOLVED -> MARFU_MUSNAD`), `IK 325` (`again = True` when `sb[0]` is `None` -> `'الزرقي'` / `UID 7215` removed from all 3 routes, `score 0.216 -> 0.404`), `IK 1658` (`akey(a) not in KIN_NAMES` in `complete()` -> reverted to exact 6 full chains of decision 136, spurious `0.559` score removed), `new_teacher` (`FIRST[akey(nm)] > 0`), and `read_twice` (`try...finally` verified on forced exception to clear `NEXT, LASTS, INNER, FIRST`).
   - **Group-word filter (`جماعة`) judgment on `IK 168, 1630, 1731` and `IH 530` (plus `IK 1956`): 5/5 clean wins.** In all five units `وَجَمَاعَةٌ` / `وَجَمَاعَةٌ غَيْرَهُمْ` is an unnamed collective beside named co-shaykhs; all named co-shaykhs stay intact, one unbound route drops (`IK 168`), and four phantom `UID 7549` (Sahabi list row) misbindings vanish (`IK 1630, 1731, 1956; IH 530`). *(Non-blocking notes: `akey(x).split()[:1] != ['جماعة']` would guard against an empty string if `finish_name` ever returned `''` inside a multi-name level, though none occur on this corpus; pre-existing definite `الجماعة` in `IK 150` -> `UID 945` is unchanged from decision 136.)*
2. **Units (`make_units.py` vs `routes_137/` vs first build):**
   - `round-151/make_units.py` into `rev153b/units` matches `data/artifacts/routes_137/` byte-for-byte (`CR/LF == LF` on all four): Muwatta `037FBDC3FA9EEA26`, Darimi `BF775C808490EE3A`, Ibn Khuzayma `9E8E8EDFE77BDFC6`, Ibn Hibban `35874320B2BA8889`.
   - Exactly **8 units** differ in `chains` from `fdd6e80` (`IK 168, 325, 1630, 1658, 1731, 1956`; `IH 530, 746`; `0` in Muwatta/Darimi). One extra JSONL line (`IK 2753`, `seq=4097`) adds only the `by_depth` note while keeping identical `chains`, bindings, score (`0.550`), and A2 label (benign). Against `skipped_136`: `107` units change (`102 - 1 + 6`).
3. **Goldens (aggregates only for acceptance, terminal pairs, A2) — ALL PASS:**
   - `golden_item6_dev.jsonl`: `95/100` (`24/24/24/23`), `0` diffs vs `v10`/`fdd6e80`.
   - `golden_item6_acceptance.jsonl` (agg.): **`96/100`** (`24/25/24/23`), `0` diffs vs `v10`/`fdd6e80`.
   - `golden_terminal_pairs.jsonl` (agg.): **`44/50`**, `0` UID diffs vs `v10`/`fdd6e80`, `0` chain diffs vs `fdd6e80`.
   - `golden_a2_labels.jsonl` (IH remapped, agg.): matched `83`, exact **`63/83`**, decided **`62/66`**, headline **`58/58`**, `0` flips vs `v10`/`fdd6e80`.
4. **Canonical stack vs `b153g` and `MANIFEST.md`:**
   - All `7/7` rebuilt canonical files in `data/canonical/` are byte-identical (full SHA-256) to `b153g`; `10/10` `*.err` logs are `0` B, `10/10` `*.log` finish clean, and all `16/16` staged scripts + `22/22` staged inputs match the repo byte-for-byte.
   - `data/canonical/MANIFEST.md`: **`25/25`** hashes exact (`17/17` table + `8/8` inline, `0` mismatches).
5. **Docs (`collaboration/decisions/137-joined-routes.md`, `README.md`, `docs/BENCHMARKS.md`):**
   - Every table, count, score move, A2 flip (`14`: `6` up to `MARFU_MUSNAD`, `2` to `MAQTU`, `6` down to `UNRESOLVED`), cluster count (`6,797`, `5,798` fused, `+23/0` Item-6 pairs), Item D (`63,205`, `gate_bad 0`), Item G (`7,569`, median `0.108`, p90 `0.171`, `2` zero-width `Dar 779, 971`, exact 3 Darimi units at `0.3926`), planted joins (`seed 777` re-run: `457 / 87 / 56`), Six Books + Musnad bound repeat counts (`7/0/1/2/2/1/24`), and auditor counts (`audit_routes.py` `+13` skipped = `2` dropped routes + `11` deduplicated-name false alarms; `audit_ends.py` `3/40/75/44`) independently reproduced exact. *(Minor non-blocking wording nit: `137-joined-routes.md:76` says "(below)" where the label counts appear above in `## Scores`.)*

STATUS: DONE
