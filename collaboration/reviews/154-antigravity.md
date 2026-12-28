# Review 154: Decision 138 (Binder e21)

Reviewed: commit `9ac4f6e` on `claude/138-binder-e21` (`BRIEF-154.md`, `collaboration/decisions/138-binder-e21.md`).
Checked read-only: `b154c`, `bench154c`. Scratch written only in `rev154`. Zero tracked files changed; no permission blocked any check.

## Verdict

**MERGE AFTER FIXES** — scope, Rule B design, canonical integrity, and all frozen benchmarks/goldens pass, but **5 surgical reader bugs** (causing 2 avoidable lost scores, 2 avoidable A2 demotions, 4 cross-hadith leaks incl. 1 spurious score + `MARFU_MUSNAD`, 1 fake Companion-to-Companion hop, and 1 wrong-person misbind) and **3 factual record errors** must be fixed and rebuilt before merge.

### Required fixes before merge

1. **Bug: `'وهو'` in `_TRIM_TOK` (`engine/fusion_v49e21.py:537`) destroys `- وهو ... -` terminal glosses — 2 avoidable lost scores, 2 avoidable A2 demotions, 5+ wrong-person misbinds:**
   - `_trim_terminal` cuts at `'وهو'` inside parenthetical identity glosses (`- وهو ابن قيس -`, `- وهو الثقفي -`, `- وهو الانصاري -`, `- وهو ابن سلمه -`, `- وهو ابن عمر -`, `- وهو عبد الله بن زيد -`, `- وهو ابن ابي سليمان -`, `- وهو جابر بن سمره -`), leaving dangling-hyphen stubs that break `_THAT_NAME` and `_other_kin`:
     - **`nasai 96`**: `'ابي حيه - وهو ابن قيس -'` (`6752`) -> `'ابي حيه -'` (`None`, **lost score `0.338 -> None`**).
     - **`nasai 3001`**: `'محمد بن ابي بكر - وهو الثقفي -'` (`4785`) -> `'محمد بن ابي بكر -'` (`None`, **lost score `0.317 -> None`**).
     - **`ahmad 14538`**: `'جابر بن عبد الله - وهو الانصاري -'` (`8647`, Companion) -> `'جابر بن عبد الله -'` (**misbound to `2611` Ṭalḥa b. ʿUbayd Allāh b. Kurayz**, **`MARFU_MUSNAD -> UNRESOLVED`**).
     - **`nasai 3859`**: `'حماد - وهو ابن ابي سليمان -'` (`445`) -> `'حماد -'` (**misbound to `1382`**, **`MAQTU -> UNRESOLVED`**).
     - **`nasai 160`**: `'عمه - وهو عبد الله بن زيد -'` -> `'عمه -'` (**misbound to `8377` Umm Sulaym**, `0.442 -> 0.234`).
     - **`nasai 1443`**: `'موسي - وهو ابن سلمه -'` (`5748`) -> `'موسي -'` (**misbound to `7667`**, `0.175 -> 0.124`).
     - **`nasai 2139`**: `'عبد الله - وهو ابن عمر -'` -> `'عبد الله -'` (**misbound to `2855`**, `0.160 -> 0.078`).
     - **`tirmidhi 2401`**: `'ابي بكر بن سليمان - وهو ابن ابي حثمه -'` truncated (`0.168 -> 0.103`); **`ahmad 20877`**: `'جده - وهو جابر بن سمره -'` -> `'جده -'`.
   - Fix: in `_trim_terminal`, skip `'وهو'` when preceded by `'-'` (`if toks[i] == 'وهو' and toks[i - 1] == '-': continue`). Verified in memory across all 7 books (`19` diffs): fixes all 9 corruptions above, restores `nasai 96` (`6752`, `0.338`), `nasai 3001` (`4785`, `0.317`), `ahmad 14538` (`8647`, `0.327`), `nasai 1443` (`5748`), `nasai 2139` (`3482`), `nasai 3859` (`445`), `tirmidhi 2401` (`0.168`), and keeps all 17 clean `'وهو'` gains (`وهو علي المنبر`, `وهو بحضره العدو`, `وهو يقول`, `وهو بفناء المسجد`, etc.). *(Only trade-off: `ibnmajah 3236` reverts `0.226 -> None`, its e20 state.)*
2. **Bug: Rule B `_second_path` (`engine/fusion_v49e21.py:420-422`) crosses embedded next-hadith boundaries on 4 units:**
   - `_SECOND` checks `m.start() < 400` without guarding against `• [` or `* \d+ -` in `body[:m.start()]`, grafting the next hadith's chains onto:
     - **`ahmad 17970`**: crosses `حديث عبد الرحمن بن ابي قراد * 17971 -` -> **spurious gained score `None -> 0.2053`** and **spurious `UNRESOLVED -> MARFU_MUSNAD`** from hadith 17971's Companion (`3391`).
     - **`ahmad 1147`**: crosses `* 1148 -` -> grafts 3 chains of hadith 1148 (`0.4099 -> 0.4111`).
     - **`ahmad 1284`**: crosses `* 1285 -` -> grafts hadith 1285's chain (`0.0978 -> 0.1081`, inside cluster `33219`).
     - **`bukhari 2253`**: crosses `• [٢٢٥٤ - ٢٢٥٥]` -> grafts hadith 2254–2255's chain.
   - Fix: reject `_GOES_ON` / `_SECOND` matches when `re.search(r'•\s*\[|\*\s*\d+\s*-', m.string[:m.start()])` matches. Verified in memory across all 156 Rule B units: exact 4 diffs, zero side effects.
3. **Bug: `_par_shaykh` + `ASIDE_1` emits `'قرات علي عبد الرحمن'` as a narrator name on `ahmad 10310`:**
   - `_VERB_AT` (`line 355`) and `segs = re.split(...)` (`line 773`) omit `قرات علي|قرئ علي`, so `. وقرات علي عبد الرحمن: مالك` becomes `ح وحدثنا قرات علي عبد الرحمن، عن مالك` -> `'قرات علي عبد الرحمن'` **misbinds to `4428` (ʿUyayna b. ʿAbd al-Raḥmān b. Jawshan)** instead of `3426` (Ibn Mahdī) (`0.319 -> 0.441`).
   - Fix: add `|قرات علي|قرئ علي` to both `_VERB_AT` and the `segs = re.split(...)` lookahead. Verified in memory across all 7 books: exact 1 diff (`ahmad 10310`), cleanly binds `[3426, 9459, 2847, 9128, 7302]`, `fused = 0.4569`, zero side effects.
4. **Bug: Rule D `_aside_said` (`engine/fusion_v49e21.py:731-741`) creates adjacent duplicate `'عبد الله', 'عبد الله'` on `abudawud 996`:**
   - Stripping `- وقال اسرائيل: عن ابي الاحوص والاسود -` inside `عن عبد الله - وقال اسرائيل: ... - عن عبد الله` leaves `عن عبد الله، عن عبد الله` across all 6 routes, **inventing a fake Companion-to-Companion hop `3482` (Ibn ʿUmar) -> `9114` (Ibn Masʿūd)** (`None -> 0.4653`). Sole newly introduced adjacent-dup across all 230 Rule D hits.
   - Fix: when `_aside_said` strips an aside directly before `عن <X>` matching the exact `عن <X>` directly before the aside, collapse the repeated `عن <X>` inside that substitution only (never globally, so real `خالد > خالد` and `يحيى > يحيى` stay intact).
5. **Bug: `_ADDRESSED` `قال له:` (`engine/fusion_v49e21.py:460`) leaks story-hero `معاويه` on `ahmad 15670`:**
   - `عن عبد الرحمن بن شبل الانصاري، ان معاويه قال له: اذا اتيت فسطاطي فقم فاخبر ما سمعت من رسول الله` appends `معاويه` (`9362`) above Companion `10397`, dropping score `0.0302 -> 0.0204` and demoting `MARFU_MUSNAD -> UNRESOLVED`. Sole fault across all 15 `_ADDRESSED` `قال له:` hits (`14/15` are clean wins).
   - Fix: block request-to-narrate lead-ins (`اذا اتيت` or `(?:[^\s:.]{1,20}\s+){0,4}فاخبر`) in the `_ADDRESSED` `له|لها|هم` lookahead.
6. **Doc errors in `collaboration/decisions/138-binder-e21.md` (plus rebuild counts/hashes across `MANIFEST.md`, `README.md`, `docs/BENCHMARKS.md`):**
   - **Line 71 (`The chains are right or better` for all 8 `MARFU_MUSNAD -> UNRESOLVED` flips):** false on `ahmad 14538` (Bug 1, misbound to `2611`) and `ahmad 15670` (Bug 5, story-hero `معاويه`). Both resolve after Fixes 1 & 5.
   - **Line 74 (`seven units that name one man twice side by side: Ahmad 600, 14214, 18300, 24047; Bukhari 2745, 7277; Abu Dawud 3164`):** false on 3 of the 7 (`ahmad 14214` has `'- قال عبد الرحمن'`, `ahmad 18300` and `bukhari 7277` have `'- او'`, not a repeated narrator name); meanwhile `abudawud 996` (Bug 4) *did* newly name one man twice side by side.
   - **Line 69 (`38 scores are lost...`):** `nasai 96` and `nasai 3001` were avoidable Bug 1 regressions (restored by Fix 1); of the 10 zero-chain units, 5 (`ahmad 12992, 12993, 14086, 21053, 26751`) lost scores and 5 (`nasai 1880`, `ahmad 10766, 14134, 15076, 19398`) were already unscored in e20. Also note Mode A `42/75/52` is best-grid (`tau=1.0, lam=0.5`, frozen `39/73/52`), and binder golden `29/1/20` is unremapped `routes_137` (`46/2/2` on `data/units/`, `0` diffs).

*(Non-blocking code notes: (a) 11 of the 24 new `_ASIDES` regexes hit exactly 1 unit each — e.g. `عن ابيه يرد الي مكحول، الي` and `(?<=\sابو معن)` — harmless, keep future additions general; (b) `teachers()` reads all 7 staged texts from CWD and raises `FileNotFoundError` if `_SECOND`/`_GOES_ON` runs outside a fully staged directory, matching the header doc; (c) `muslim 312` fixes Review 150's false terminal `بشر بن الحكم` above `المغيرة`, though `. واللفظ له.` still drops `بشر بن الحكم` from the start of route 3.)*

---

## 1. Code Diff, Determinism, and Rule B Ruling (BRIEF-154 §1) — PASS (pending Fixes 1–5)

- **Scope (`git diff --no-index engine/fusion_v49e20.py engine/fusion_v49e21.py`, `+136/-17`):** strictly inside `extract_all_chains`, its helpers, header docstring, and output filename (`six_books_fused_v71.json`). Binding, scoring, narrator table, graph, fits, and constants are untouched.
- **Duplicate definitions:** AST check finds `0` new duplicate defs (only pre-existing `ISM_ROWS` `defaultdict` -> `dict` freeze at lines 1262/1268).
- **Determinism:** verified `0` repeat diffs and `0` `CR/LF` vs `LF` diffs across 1,800 Six-Books units.
- **Rule B (`teachers()` counting openers in the 7 staged texts): SOUND, NOT A LEAK.**
  - Reads only raw unit openers of the 7 staged books (`bukhari..ibnmajah.txt` + `musnad_units.jsonl`); zero Tahdhib, graph, score, Taqrib, ʿIlal, or golden input.
  - Pool composition: `2,389` openers (`111` single-word, `567` Ahmad-only `>=2`, `60` cross-book-only).
  - **Exhaustive hand-read of all `156/156` changed units where Rule B fires (`146` `_SECOND` + `10` `_GOES_ON`):** **`0/156` interior-narrator false splits** from cross-book or single-word pooling. `152/156` are genuine collector-level second routes or clean ungluings of stub shaykhs. The only `4/156` faults are the next-hadith boundary leaks (`bukhari 2253`, `ahmad 1147, 1284, 17970`, Fix 2).
- **Rule E (`_thing`, exhaustive `59/59`):** `59/59` (`100%`) strip genuine non-person topic/story words, `0` real narrators dropped.
- **Rule A `_ADDRESSED` (`قال له:`, exhaustive `15/15`):** `14/15` right, `1/15` hero leak (`ahmad 15670`, Fix 5).

---

## 2. Blind Hand Samples (BRIEF-154 §2–3)

Fresh reviewer seeds, stratified across all 7 books:

| sample | n | result | notes |
|---|---:|---|---|
| **Changed units** (seed `15481`, `9/8/10/6/12/6/29`) | 80 | **70/80 (87.5%)** strict vs text; **77/80 (96.3%)** delta-right; **73/74 (98.6%)** after Fixes 3–5 excl. 6 pre-existing `:`-only units | **3 new e21 bugs:** `ahmad 15670` (Fix 5), `abudawud 996` (Fix 4), `ahmad 10310` (Fix 3). **6 pre-existing broken e20 chains** entered the changed set only via trailing `:` strip (`muslim 2, 121, 251`, `bukhari 2258`, `ibnmajah 2282`, `abudawud 3885`). `1` partial (`ahmad 3698`: `ابو نعيم` split clean, pre-existing `اسرائيل, اسرائيل` kept). All `_GOES_ON` (`10/10`), Rule F joins, and Rule D asides checked; only `abudawud 996` fails Rule D. |
| **Unchanged multi / `ح`** (seed `15482`, `8×6 + 12`) | 60 | **0/60 harm** | `1` missed comma-split without verb (`ahmad 7207` `، وابن جعفر، حدثنا شعبه`); `~7` pre-existing `ح` head drops (`ibnmajah 1186, 326, 3214` via `قالا:`, `muslim 2, 76`, `abudawud 3692, 3542`). |
| **Unchanged plain** (seed `15482`, `5×6 + 10`) | 40 | **0/40 harm** | `35/40` clean; `5` known pre-existing e20 limits (`bukhari 4979` `هشام بن حكيم يقرا`, `abudawud 1217` `قال: قال ربيعه`, `abudawud 1865`, `tirmidhi 2036`, `ibnmajah 614`). |

---

## 3. Losses, Flips, Low & Large Moves (BRIEF-154 §4)

Re-ran `measure_138.py` in `rev154/meas` (copy of `b154c`, leaving `b154c` untouched): `lost.jsonl` (`38`), `moved.jsonl` (`219`), `low.jsonl` (`6`), `flips.jsonl` all **byte-identical** to `b154c`.

- **All `38/38` lost scores read (`lost.jsonl`):**
  - **2 avoidable new bugs:** `nasai 96` (`0.338 -> None`) and `nasai 3001` (`0.317 -> None`) — both destroyed by `'وهو'` in `_TRIM_TOK` (Fix 1 restores both).
  - **5 zero-chain ungluings:** `ahmad 12992, 12993, 14086, 21053, 26751` (e20's chain was a false glued co-shaykh/hawala triple; e21 unglued it, leaving `<3` mentions before unparsed `؛ قال عفان` / `قال: قال الزهري` / `. وإسحاق`). Honest losses (precision over recall), not avoidable without a larger reader change.
  - **1 matn-hop removal:** `bukhari 4653` dropped bogus `'تبوك'` (`10913`), leaving unbound `'كعب بن مالك - حين تخلف'`.
  - **30 honest terminal/interior extensions:** chain now reaches its real unbound narrator/kin/pair (`جدته`, `رجل`, `امراته`, `من اقراه`, `البراء (وهو غير كذوب)`, `زينب ابنه جحش`, `حرب بن ثابت`, `سلمه بن الاكوع - وكان... -`, etc.).
- **A2 demotions (`flips.jsonl`):** `8` `MARFU_MUSNAD -> UNRESOLVED`, `1` `MARFU_MUSNAD -> MARFU_MURSAL`, `1` `MAQTU -> UNRESOLVED`:
  - **3 bugs:** `ahmad 14538` (Fix 1), `ahmad 15670` (Fix 5), `nasai 3859` (`MAQTU -> UNRESOLVED`, Fix 1).
  - **7 honest/benign:** `ahmad 16354, 16925, 20629, 27463`, `muslim 2`, `nasai 176` (all cleaner chains); `ahmad 19082` (`صالح:` -> `صالح` restored `9002 -> 9437`, whose graph edge shifted terminal `3247` tabaqa 1 -> `2947` tabaqa 3).
- **`low.jsonl` (`6` new `fused < best_single`; net total improves `37 -> 26`):** `bukhari 6286, 6926`, `nasai 501, 3422, 4038, 4620` — all real splits whose unjoined short heads (`الجريري` vs `سعيد الجريري`, `ابي` vs `ابي`, `عبد العزيز` vs `الدراوردي`, `سعيد` vs `ابن ابي عروبه`) remain unjoined by e20's `_join_hawala` (acceptable, non-blocking).
- **`moved.jsonl` (`219`: `152` up, `67` down):** `nasai 4397` (`يحيي > يحيي بن سعيد`) verified genuine (`Qattan -> Ansari`).

---

## 4. Goldens and Frozen Benchmarks (BRIEF-154 §5; Aggregates Only) — ALL PASS

Executed in `rev154/bench_run` (copy of `bench154c`; all `12/12` staged benchmark files match repo SHA-256):

| gate | `e20 / v70 / v11` | `e21 / v71 / v12` | status |
|---|---|---|---|
| **A2 acceptance** (`golden_a2_labels.jsonl`, IH remapped, agg.) | matched `83/91`, exact `63/83`, decided `62/66`, hl `60/60` (`+mursal 62/63`) | **identical (`0` diffs; `0` Item-6 flips)** (unremapped `63/83`, `61/65`, `0` diffs) | PASS |
| **Binder golden** (`golden_terminal_pairs.jsonl`, agg.) | `routes_137` `29/1/20`; `data/units` `46/2/2`; IH-remapped `38/1/11` | **identical (`0` diffs in all 3 modes)** | PASS |
| **ʿIlal binding** (`ilal_bind_ent4.py` on `e21`) | `174/269`, `C3DB8C03B2EF3D4E` | `174/269`, **`C3DB8C03B2EF3D4E`** (byte-exact) | PASS |
| **Dāraquṭnī** (`daraqutni_eval_item5d.py`, gate `>=74/92`) | `79 / 78 / 79` (`0` unass.) | **`79 / 78 / 79`** (`0` unass., identical) | PASS |
| **ʿIlal Mode A** (`ilal_score_ent28.py`, `v71` as `v60`) | frozen `39/73/52`; best `42/75/52` (`n=106`) | **frozen `39/73/52`; best `42/75/52`** (identical, `0` wahm jump) | PASS |
| **ʿIlal Mode B** (`ilal_score_b_ent26.py`) | `51/88 = 0.58` | **`51/88 = 0.58`** (identical) | PASS |
| **Tirmidhī blind** (`tirmidhi_validate_v62.py`) | `n=2,286 \| ρ 0.287 / 0.288 \| AUC 0.709` | `n=2,292 \| ρ 0.284 / 0.285 \| AUC 0.708` *(note: grade 4/5 medians `0.241` vs `0.240`)* | PASS |

---

## 5. Canonical Files, Archive, Build `b154c`, Scripts, and Record (BRIEF-154 §6–7)

- **`data/canonical/MANIFEST.md`:** `17/17` table hashes + `8/8` inline hashes (`25/25`) exact.
- **9 canonical files vs `b154c`:** `9/9` full SHA-256 byte-exact; `14/14` `b154c/*.err` are `0` B; `16/16` staged scripts and `20/20` staged inputs match repo byte-exact.
- **Archive `data/artifacts/canonical_pre154/`:** exact `18/18` partition of `9ac4f6e~1:data/canonical/` (`10` archived incl. old `MANIFEST.md` + `8` kept unchanged, `0` extra).
- **Item-6 byte identity:** `item6_books_fused_v12.json == item6_books_fused_v11.json` (`0100168FF7E75830`).
- **Eight new downstream scripts** (`musnad_fusion16`, `item6_fusion12`, `a2_run12`, `cluster_stem19`, `cluster_fuse27`, `itemD_build14`, `itemG_mc14`, `itemG_calibrate14`): verified pure filename/header bumps (`0` logic edits, headers accurate).
- **Record checks (`138-binder-e21.md`):**
  - Exact reproductions: units-changed table (`1,256` across all 7×6 cells), all 7-book score/median/Companion/negative rows (`49,552 -> 49,835`, `+321 / -38`, `below best single 37 -> 26`), A2 counts (`73,605 -> 73,662`, `MARFU_MUSNAD 51,974 -> 52,374`), clusters `stem19` (`6,797 -> 6,848`, fused `5,854`, neg `5 -> 4`, pairs `24,160 -> 24,502`, B–M `512 -> 521`, `0` lost), Item D (`63,488`, `gate_bad 0`), Item G (`7,551`, `0` NaN/inv/zero-width, med `0.108`, p90 `0.171`), 4 Qaf library units, and all 7 `audit_chains.py` `end` counts (`77->61, 48->44, 57->47, 19->15, 43->32, 22->14, 274->226`).
  - **3 factual record errors found:** see Required Fix #6 above (`line 71` on `ahmad 14538 / 15670`; `line 74` on 3 of the 7 adjacent-dup units + omitting `abudawud 996`; `line 69` on `nasai 96 / 3001` and the 5-scored / 5-unscored split of the 10 zero-chain units).

---

## 6. Next Round Ranking and Ruling on (a) (BRIEF-154 §8)

### Ranking: **(b) first, (a) second** — and fix a major pre-existing posterior-key bug alongside (b)

1. **First: (b) Bukhārī «إسماعيل عن مالك» (`uid 423 -> 463`) + pre-existing `_post_by_key` bug** (`identity over metrics`, `docs/ONBOARDING.md`):
   - **Measured scope:** `127` chains (`122` `اسماعيل -> مالك`, `5` `اسماعيل -> مالك بن انس`) across `123` Bukhārī units bind pos-0 `اسماعيل` to **Ibn ʿUlayya (`423`, d. 193 AH)** — plus `5` more pos-0 Bukhārī chains (`ابن وهب`, `اخي عبد الحميد`) to `423`, and `19` bare pos-0 `اسماعيل` chains to **Ismāʿīl b. ʿAyyāsh (`474`, d. 181 AH)**. Both `423` and `474` died **before al-Bukhārī was born (194 AH)**; all `151` pos-0 Bukhārī chains belong to **Ibn Abī Uways (`463`, d. 226 AH)**.
   - **Measured score impact & major pre-existing bug found:** swapping `423 -> 463` lifts those `123` Bukhārī units by **median `+0.0563`** (`+0.0071 .. +0.0822`) because **`fusion_v49e*.py:1622-1627` keys posteriors on `str(entry) + '|' + header[:20]`**: `uid 423` (Ibn ʿUlayya, `ثقة حافظ`, `entry=''`, no posterior of its own under that key) steals `uid 424`'s (`إسماعيل بن إبراهيم بن مهاجر`, `ضعيف`, **`mem_mean = -0.849`**) posterior! Corpus-wide scan finds **165 rows (>2,200 chains in Six Books + Ahmad)** receiving a **different narrator's posterior** through that 20-char prefix collision (top victims: `uid 423` `780` chains -> `mem=-0.849`; `uid 10338` Ibn Abī Shayba synth `554` chains -> `mem=-0.514`; `uid 10495` `360` chains -> `mem=-0.424`; `uid 10314` `87` chains -> `mem=-1.341`). Fix `_post_by_key` (match on full header / exact row id) together with collector-era binding in the next binder round.
2. **Second: (a) «قال: قال عبد الله» (`~690–706` `UNRESOLVED` units; `1,003` broad hits across 7 books):**
   - High coverage and A2 payoff, but needs a careful story-hero guard because `253/1,003` broad hits already end at a Companion.

### Ruling on how (a) should be read

Hand-read a fresh stratified 40-unit sample (`seed 15483`) across all 7 books (`30` non-Companion terminal, `10` Companion terminal): `28/30` (`93%`) of non-Companion-terminal units name a genuine missing Companion or intermediate narrator (including honest munqaṭiʿ links like `tirmidhi 4180` Ibn Abī Mulayka -> Ṭalḥa and `tirmidhi 2755` al-Ḥasan -> ʿUtba b. Ghazwān, which *should* enter the chain so `P_link` scores the break), whereas `7/10` Companion-terminal hits are witnessed scenes, dialogues, or self-repeats (`bukhari 4588`, `bukhari 1906`, `muslim 221`, `abudawud 3924`, `nasai 4078`, `ibnmajah 2397`, `ibnmajah 3127`; only `bukhari 4460`, `ahmad 291` are real Companion-to-Companion `ابن عباس -> عمر`).

**Read `«قال: قال X»` purely from text (no `is_sahabi`/Tahdhib/graph lookup inside `extract_all_chains`) under five guards:**
1. **Trigger:** only right after a chain's terminal mention (and optional honorific) on `[،.؛]*\s*(?:قال|قالت|قالا|قالوا)\s*[:،]?\s+(?:قال|قالت)\s+<X>`.
2. **Name & non-repeat:** `<X>` passes `_XNAME` / `_is_name` / `_X_NOT` (blocks `رجل`, `يهودي`, `أصحاب`, `ناس`, `رسول الله`, `النبي`) and does NOT match (`_same_man` / `_same_bare`) the current terminal (blocks self-repeats like `muslim 221` `عن أبي بن كعب، قال: قال أبي`).
3. **Scene & dialogue blocks (reuse `_ADDRESSED`):**
   - Block direct vocative `قال X: يا رسول الله / يا نبي الله` unless preceded by 1st-person `قلت / قلنا` (keeps `muslim 52` `قال حذيفة: قلت: يا رسول الله` and `nasai 5377`; blocks `bukhari 4588`, `ibnmajah 2397, 3127`).
   - Block addressee `قال X لـ<someone>` (blocks `abudawud 1561`, `nasai 5163`, `nasai 4078`).
   - Block question-opener `قال X: (من|أين|هل|كيف|ما)...؟` answered by `قال <prev_narrator>` (blocks `bukhari 1906`).
   - Block time/place scene qualifiers (`يوم بدر`, etc.) unless followed by `عن النبي` or a transmission verb.
4. **Continuation:** if `<X>` is followed directly by a transmission verb (`حدثني / أخبرني / سمعت / عن`, e.g. `ahmad 24` `قال: قال ابن شهاب: أخبرني...`), continue chain extraction; otherwise `<X>` terminates the chain.
5. **Adoption gate:** report blind-sample precision separately for (i) units whose prior terminal was non-Companion vs (ii) units whose prior terminal was already a Companion; if slice (ii) leaks `> 5%` scene speakers, tighten scene blocks before merge.

---

## Second look (80fc92f)

Reviewed: commit `80fc92f` on `claude/138-binder-e21` (`git diff 64e13e3 80fc92f`).
Checked read-only: `b154d`, `bench154d`. Scratch written only in `rev154b`. Zero other tracked files changed; no permission blocked any check.

### Verdict

**MERGE** — all five reader fixes and all three factual record errors are resolved cleanly with zero regressions, both beyond-remedy additions (`_PRAISE`, `_KIN_IS`) are sound and verified harm-free across all 7 books, all acceptance goldens and frozen benchmarks pass, all canonical hashes match `b154d` and `MANIFEST.md`, and the Item G diff is completely explained with zero Monte Carlo drift.

### 1. Code Diff and Exhaustive 29-Unit Before/After Audit (`9ac4f6e` vs `80fc92f`)

- **Diff scope (`git diff 64e13e3 80fc92f -- engine/fusion_v49e21.py`, `+19/-11`):** strictly inside `extract_all_chains`, its helpers (`_VERB_AT`, `_NEXT_UNIT`/`_second_path`, `_ADDRESSED`, `_PRAISE`/`_KIN_IS`/`_trim_terminal`, `_aside_said`/`_SAME_AGAIN`, `segs`), and the header docstring. AST check: `0` duplicate function defs. Determinism: `0` repeat diffs and `0` `CR/LF` vs `LF` diffs across 2,100 units (300/book × 7). `'§'` marker appears `0` times in the corpus.
- **All 29/29 changed units across all 7 books read against Arabic text, `e20`, `9ac4f6e`, and `80fc92f` bindings/scores/A2 (`0` score-only diffs outside these 29):**
  1. **Fix 1 (`- وهو` guard in `_trim_terminal`, 8 units):** restores `tirmidhi 2401` (`2573 -> 6615`, `0.1033 -> 0.1682`), `nasai 96` (`None -> 6752`, `None -> 0.3379`), `nasai 1443` (`7667 -> 5748`, `0.1238 -> 0.1751`), `nasai 2139` (`2855 -> 3482`, `0.0785 -> 0.0967`), `nasai 3001` (`None -> 4785`, `None -> 0.3170`), `nasai 3859` (`1382 -> 445`, `0.1991 -> 0.2160`, `UNRESOLVED -> MAQTU`), and `ahmad 14538` (`2611 -> 8647`, `0.2609 -> 0.3271`, `UNRESOLVED -> MARFU_MUSNAD`). Documented trade-off: `ibnmajah 3236` reverts `0.2259 -> None` (its e20 state).
  2. **Fix 2 (`_NEXT_UNIT` stop in `_second_path`, 4 units):** exact 4 boundary leaks removed (`bukhari 2253`, `ahmad 1147, 1284, 17970`), eliminating `ahmad 17970`'s spurious score (`0.2053 -> None`) and spurious `MARFU_MUSNAD -> UNRESOLVED`. Checked all 13 corpus units with `_NEXT_UNIT < 400` and `_SECOND`/`_GOES_ON`: `0` `_GOES_ON` interactions, `0` side effects.
  3. **Fix 3 (`قرات علي|قرئ علي` in `_VERB_AT` & `segs`, 1 unit):** `ahmad 10310` route 2 `'قرات علي عبد الرحمن'` (`4428`) -> `'عبد الرحمن'` (`3426` Ibn Mahdī), `0.4410 -> 0.4569`. Exact 1 diff, `0` side effects.
  4. **Fix 4 (`_SAME_AGAIN` in Rule D `_aside_said`, 1 unit):** `abudawud 996` collapses duplicate `'عبد الله', 'عبد الله'` to single `'عبد الله'` across all 6 routes, removing the fake `3482 -> 9114` hop (`0.4653 -> 0.5412`, sole hit across all 7 books). Verified `a2_labels_v12.jsonl`: A2 flips `MARFU_MUSNAD -> UNRESOLVED` (`conflict`) solely because the raw text prints `عن عبد الله` twice around the aside and `a2_classify3.py` matches the first occurrence; the chain itself is right and `138-binder-e21.md` states this accurately.
  5. **Fix 5 (`_ADDRESSED` request-to-narrate guard, 1 unit):** `ahmad 15670` drops story-hero `'معاويه'` (`9362`) above Companion `10397`, restoring `0.0204 -> 0.0302` and `UNRESOLVED -> MARFU_MUSNAD`. Exact 1 diff, `0` side effects.

### 2. Ruling on Beyond-Remedy Additions (`_PRAISE` and `_KIN_IS`)

- **`_PRAISE` (`12` units changed; `0/12` harm) — SOUND, KEEP:**
  - Directly binds `البراء` (`652`) in 6 Six-Books units where both e20 and `9ac4f6e` failed (`bukhari 697, 820`, `muslim 197, 198`, `abudawud 620`, `tirmidhi 280` — all 6 gain scores and `UNRESOLVED -> MARFU_MUSNAD`, and `muslim 197` leaves `lost.jsonl`).
  - Also turns raw `bind_chain` from `None` to `652`/`7302` on `ahmad 18511, 18657` (`البراء -`) and `ahmad 7834` (`ابا هريره -`) — note that in `musnad_ahmad_scored`, the Musnad section clamp had already rescued those 3 so their scores/labels did not move, whereas raw binding now succeeds without the clamp.
  - Cleans trailing `-` on 3 still-unbound units (`bukhari 4657`, `muslim 140`, `ahmad 18923`) with zero harm.
  - *(Non-blocking note: `_PRAISE` is a narrow 7-stem allowlist where 4 stems hit 1 unit each and `يحدث`/`يقول` hit 0; `عندنا` in `muslim 140` and `ابن اخي` in `ahmad 18923` are identity/kinship glosses rather than praise, though stripping both is harmless because neither binds.)*
- **`_KIN_IS` (`2` units changed; `2/2` wins, `0` harm) — SOUND, KEEP:**
  - Replaces explicit parenthetical kin-identity gloss `^(?:عمه|جده|خاله)\s*-\s*وهو\s+([^-]+?)\s*-?$` with the named narrator: `nasai 160` (`عمه - وهو عبد الله بن زيد -` -> `عبد الله بن زيد`, `8377 -> 9101`, `0.2335 -> 0.4191`, `UNRESOLVED -> MARFU_MUSNAD`) and `ahmad 20877` (`جده - وهو جابر بن سمره -` -> `جابر بن سمره`, `None -> 834`, `None -> 0.1242`, `UNRESOLVED -> MARFU_MUSNAD`). Verified raw `bind_chain` returns `None` on both without `_KIN_IS`.

### 3. Acceptance Goldens and Frozen Benchmarks (Aggregates Only) — ALL PASS

Executed in `rev154b/bench_run` using exact repo `engine/fusion_v49e21.py` and canonical files (staging `ilal_bound.jsonl` alongside `ilal_bound_ent4.jsonl` for Dāraquṭnī):

| gate | `e20 / v70 / v11` | `e21 (80fc92f) / v71 / v12` | status |
|---|---|---|---|
| **A2 acceptance** (`golden_a2_labels.jsonl`, agg.) | IH-remapped: matched `83/91`, exact `63/83`, decided `62/66`, hl `60/60` (`+mursal 62/63`) | **identical (`0` diffs; `0` Item-6 flips)** (unremapped `63/83`, `61/65`, `0` diffs) | PASS |
| **Binder golden** (`golden_terminal_pairs.jsonl`, agg.) | `routes_137` `29/1/20`; `data/units` `46/2/2`; IH-remapped `38/1/11` | **identical (`0` diffs in all 3 modes)** | PASS |
| **ʿIlal binding** (`ilal_bind_ent4.py` on `e21`) | `174/269`, `C3DB8C03B2EF3D4E` | `174/269`, **`C3DB8C03B2EF3D4E`** (byte-exact) | PASS |
| **Dāraquṭnī** (`daraqutni_eval_item5d.py`, gate `>=74/92`) | `79 / 78 / 79` (`0` unass.) | **`79 / 78 / 79`** (`0` unass., identical) | PASS |
| **ʿIlal Mode A** (`ilal_score_ent28.py`, `v71` as `v60`) | frozen `39/73/52`; best `42/75/52` (`n=106`) | **frozen `39/73/52`; best `42/75/52`** (identical) | PASS |
| **ʿIlal Mode B** (`ilal_score_b_ent26.py`) | `51/88 = 0.58` | **`51/88 = 0.58`** (identical) | PASS |
| **Tirmidhī blind** (`tirmidhi_validate_v62.py`) | `n=2,286 \| ρ 0.287 / 0.288 \| AUC 0.709` | **`n=2,292 \| ρ 0.285 / 0.286 \| AUC 0.709`** | PASS |
| **Sufyān → al-Zuhrī Δ** (`pass2_delta_pair_rank10.jsonl`) | `-0.622` (`sd 0.525`) | **`-0.622`** (`sd 0.525`, unchanged) | PASS |

### 4. Hashes, `b154d` Parity, Item G Diff, and Corrected Record Figures — ALL VERIFIED

- **`data/canonical/MANIFEST.md`:** `17/17` table hashes + `8/8` inline hashes (`25/25`) exact.
- **Canonical vs `b154d`:** `9/9` rebuilt canonical files full SHA-256 byte-exact; `item6_books_fused_v12.json == canonical_pre154/item6_books_fused_v11.json` (`0100168FF7E75830`); `14/14` `b154d/*.err` are `0` B; `20/20` staged inputs exact; `b154d/fusion_v49e21.py` differs from repo `engine/fusion_v49e21.py` only by 2 docstring lines (`0` executable code diffs).
- **`report_layer_intervals_v14.jsonl` (`1,336+ / 1,330-` lines; `7,551 -> 7,557`, `+6` rows) — SOUND:**
  - **Zero Monte Carlo draw drift:** all `6,441` identical `(unit, bound_chains)` rows present in both `64e13e3` and `80fc92f` have **bit-exact identical** `mc_mean / S_05 / S_50 / S_95` (`diff_MC = 0`, global `np.random.default_rng(20261123)` draws are independent of the unit sample).
  - **1 real shared-row change:** `tirmidhi 2401` (`key=2358`, `fused 0.1033 -> 0.1682`, `S_50 0.0971 -> 0.1581`) from Fix 1.
  - **Stratified decile resampling (`1,109` old-only, `1,115` new-only):** restricted strictly to the 7 changed books (`bukhari 126`, `muslim 138`, `abudawud 276`, `tirmidhi 24/30`, `nasai 316`, `ibnmajah 29`, `ahmad 200`; **`0` rows changed in all 4 Item-6 books**). Adding/moving scored units shifts sorted decile slice boundaries before `random.Random(112).sample(chunk, 50)`, also changing the remaining ~`214` diff lines via dict insertion order; in Tirmidhi, the resampled 500 overlapped 6 fewer graded units (ungraded `160 -> 166`, graded `2,391 -> 2,391`), explaining `+6` rows.
- **Corrected docs (`collaboration/decisions/138-binder-e21.md`, `docs/BENCHMARKS.md`, `README.md`):** re-ran `measure_138.py` (`lost.jsonl`, `moved.jsonl`, `low.jsonl`, `flips.jsonl` `4/4` byte-identical to `b154d`), the 7×6 changed-units table (`1,246` total, `10` zero-chain units), and `round-151/audit_chains.py` (`61, 44, 47, 15, 32, 14, 227`). Every number in all three docs reproduces to the last digit, and all 3 factual record errors from the first look (A2 demotions incl. `abudawud 996`, 4 vs 7 adjacent-dup units, 35 losses + 5/5 split of the 10 zero-chain units) are corrected.

STATUS: DONE
