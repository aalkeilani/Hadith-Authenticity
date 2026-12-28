# Review 144 — Design Ruling on Decision 133 (Muslim's Records)

Reviewed: `collaboration/decisions/133-muslim-records.md` on `claude/133-muslim-records` (`56e079a`)
Judge: Antigravity
Brief: `collaboration/claude_inbox/round-144/BRIEF.md`
Staged inputs: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\r133` (read-only)
Scratch: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev144` (zero tracked files changed; no permission blocked any check)

## Summary of Rulings

1. **Option:** **C** (attach by true serial, in `(vol, page)` order, per-record chain extraction — not text concatenation), with `(B) باب` serial fix and `<= 20`-page same-volume locality cap. Reject A and B.
2. **Serial vs Companion:** Serial names one hadith-topic, not strictly one Companion (`69/1,354 = 5.1%` multi-unit serials span `>= 2` Companions). **Do not** add a hard Companion-equality filter (`0/16` `DIFF_COMP` attachments are foreign hadiths; `10/16` are same narration, `6/16` are Muslim's own cross-Companion *shawahid*).
3. **«بهذا الإسناد»:** **Complete at the shared shaykh** (surface-level splice before binding, mirroring `_join_hawala`), and **leave out** any attached non-Companion chain that cannot join a non-terminal node of the target unit. **Never** leave as-is (`482` fake-source chains, median inflation `+0.274`) and **never** pass uncompleted cut chains into `fuse_unit` (`fused < best_single` blows up `6 -> 268`).
4. **Unitless serials:** **Wait** (no new units in Decision 133). After fixing the `(B) باب` regex bug, `167` shrinks to **`62`** records (`50` serials, only **`34`** with a chain, `+29` scored). Keep the unit inventory fixed here.
5. **Pre-adoption measurements & code-review checks:** Defined in Sections 4–5 below.

---

## 1. Count Verification & Defects in `133-muslim-records.md` (BRIEF item 1)

### 1.1 Exact reproduction of Claude's scripts

Ran `collaboration/claude_inbox/round-144/muslim_glue.py` and `muslim_records.py` in staged `rev144/stage`:
- `muslim_records.py`: reproduces every count in Decision 133 exact (`7,495` records; `5,748` units; `(S) -` `734/335`, `N-م` `39/517`, `other` `5/24`, `no serial` `92` + `1` before first unit = `93`; `778` same, `876` other, `709` have unit elsewhere, `167` none, `587` with chain).
- `muslim_glue.py`: reproduces exact (`5,752` `load_units` units; `270` units change chains when cut to own record, `982 -> 321` chains; unit `162` `U[5703]` `v4 p1942` holds `11` chains, `9` foreign to Anas / Ibn Umar / Abu Hurayra, `2` own to Jabir).

### 1.2 Critical measurement defect: `SER` reads `(B) باب` chapter numbers as serials

`muslim_records.py`'s `SER` (`(?m)^\s*...\(([٠-٩]+)\)`) matches the first parenthesized number on any line, so a chapter heading `(B) باب ...` above `N - (S) حدثنا ...` masks the unit's real serial `(S)`. This corrupts **`692` records**:
- **`669` of `5,748` units** got their bab number `B` instead of hadith serial `S` (e.g. `idx 1899` `(١٧) باب ... / ٦٤ - (٨٧٩)` read as `ser=17`; `idx 389` `(٨٠) باب ... / ٢٩٦ - (١٨٠)` read as `ser=80`).
- **`21` standalone `(B) باب` headings** were misclassified as `serial only` instead of `none`.
- **`2` `(B) باب` + typo-unit records** (`idx 3059` `٤٣٩ - (١٣٥١) حدثنني`, `idx 5367` `٢٤ - (٢٢٨٨) قال مسلم:`) were misclassified as `serial only` with their bab numbers (`80`, `8`) instead of `other with serial` (`1351`, `2288`).

Corrected counts (reading serial only from the hadith line, skipping `(B) باب` / `كتاب` / `بسم الله`):

| metric | Decision 133 (buggy `SER`) | Fixed `SER` (raw order) | Fixed `SER` (`(vol, page)` order) |
|---|---:|---:|---:|
| distinct unit serials | 2,708 | **2,966** | **2,966** |
| `(S) -` same / other | 734 / 335 | **885 / 161** | **911 / 135** |
| `N - م` same / other | 39 / 517 | **39 / 517** | **237 / 319** |
| `other with serial` same / other | 5 / 24 | **8 / 23** | **6 / 25** |
| `no serial` (after first unit / total) | 92 / 93 | **113 / 114** | **113 / 114** |
| total same / other serial | 778 / 876 | **932 / 701** | **1,154 / 479** |
| other-serial: unit elsewhere / **no unit** | 709 / **167** | **639 / 62** | **417 / 62** |
| other-serial with chain of its own | 587 | **473** | **311** |

### 1.3 Three other structural facts missed by Decision 133

1. **`muslim.txt` is heavily scrambled out of page order.** `319` volume jumps (`[1,2,1,2,...]`), `178` backward intra-volume page steps, and **all `556/556` `N-م` records sit dumped at `idx 6610..7494`** at the end of the file, thousands of records from their same-page units. Page order changes no text inside a record, but it decides which unit sits before a record: Option C's target differs on **`40`** records between raw and `(vol, page)` order (`(vol, page)` strictly closer in page distance `26` vs `4`, `10` ties).
2. **Reconciliation of `5,748` vs `5,752` units (`+4`):** `3` records hold two `UN` matches inside one page mark (`idx 301` `213/214`, `idx 1484` `13/14`, `idx 4681` `14/15`). The 4th (`idx 6599`, `٥١٠ - ٠ (١٣٩٦)`) matches `UN` in `load_units` only because `load_units` runs `re.sub(r'\(\d+\)', ' ', txt)` — in Python 3, `\d` matches Arabic-Indic `[٠-٩]`, **erasing every `(S)` serial before `UN` runs**.
3. **Unmeasured split of the `270` changed units (per-record replay: `268`):** `153` same-serial only, `97` other-serial only, `14` mixed, `4` no-serial only. Removed chains: `340` same-serial (`289` direct + `51` cross-record), `314` other-serial (`264` + `50`), `6` no-serial.
4. **Minor edge records in `none` and `unit`:** `6` real hadiths in `none` have slashed dual serials or typo (`١٠٦/ ١٠٧ - (٧٣٠)`, `٦١ - (١٤٨٨/ ١٤٨٦)`, `٢٥ - (١٦٩٧/ ١٦٩٨)`, `٦٩ - (٢٩١٤/ ٢٩١٣)`, `٦٩ - م - (٢٩١٤/ ٢٩١٣)`, `١٠٧ - (٢٩٣٤/ ٢٩٣٥)`, plus `٤_ (٢٢٧٩)`); `4` `unit` records have broken/missing serials (`٠٤١٢)`, `(٧٨٨٩`, `٠١٢٥٦)`, `idx 6842` `٩٤ -`).

---

## 2. Manual Audit of 30 Same-Serial + 30 Other-Serial Records (BRIEF item 2)

Sampled with independent seed `14407` from `same` (`778`) and `other` (`876`) in `rev144/out_sample60.txt`; read all `60/60` records against both glued unit and Option C target.

- **30 same-serial (`28` `serial only`, `2` `N-م`):** **`30/30` belong to the same hadith as their unit** (`29/30` same Companion; `1/30` `#28 (1045)` same hadith on Umar's stipend via Umar/`السائب بن يزيد` instead of Ibn Umar/`سالم`). **`12/30`** (`#02, #04, #05, #08, #09, #12, #15, #21, #23, #26, #29, #30`) carry `بهذا الإسناد` / `بإسناده`; on `6` of them (`#04, #05, #08, #21, #26, #30`) `extract_all_chains` dropped the shared shaykh right before `، بهذا الإسناد` and turned the narrator before him into a fake source.
- **30 other-serial (`23` `N-م`, `7` `serial only`):**
  - Raw gluing was **wrong on `29/30`** (`#17 (879)` was actually same-serial directly behind `٦٤ - (٨٧٩)`, misclassified only by Claude's `(B) باب` bug).
  - Buggy `SER` failed on **`3/30`**: `#11 (80)` (`v1 p87`, Abu Sa'id & Abu Hurayra on *naqs al-iman*) falsely attached to bab `(٨٠)` on `٢٩٦ - (١٨٠)` (`v1 p163`, *Ru'yat Allah*); `#17 (879)` lost its unit `٦٤ - (٨٧٩)` (bab `(١٧)`); `#28 (432)` missed `١٢٢ - (٤٣٢)` (bab `(٢٨)`) and hit `١٢٣ - (٤٣٢)`.
  - **Fixed serial decides rightly on `30/30`:**
    - **`27/30`** match their exact right target unit on the same/adjacent page (`23` scrambled `N-م` records including `4` `٢ م` repeat-markers `#04 (1749)`, `#05 (1751)`, `#07 (1710)`, `#22 (2012)` handled cleanly by fallback; `#14 (588)`; `#15 (255)` -> `٤٧ - (٢٥٥)` since `٤٦ - (٢٥٥)` has typo `حدثا`; `#17 (879)` -> `٦٤ - (٨٧٩)`; `#28 (432)` -> `١٢٢ - (٤٣٢)`).
    - **`3/30`** genuinely have no unit for their serial, and **not merging them into the preceding unit is right in all 3**: `#11 (80)` standalone Abu Sa'id/Abu Hurayra *shahid* after `١٣٢ - (٧٩)` Ibn Umar; `#30 (2823)` standalone Abu Hurayra *shahid* after `١ - (٢٨٢٢)` Anas; `#25 (1957)` `بهذا الإسناد` follow-up to `٥٨ م - (١٩٥٧)` (Ibn Abbas, `idx 6874` same `p1549`, dumped in tail), not `٥٨ - (١٩٥٦)` (Anas).
- **Corpus-wide outlier check (outside the 60):** across all `1,571` attachable records (fixed serials, `(vol, page)` order), only **`4`** targets lie `> 10` pages away: **`2`** are edition serial misprints (`(٢٤٢٩)` at `v4 p1940` = transposed digits for `2492`, `d=54`; `(٢٦١٩)` at `v4 p2110`, `d=87`; both chainless), **`1`** (`(١٦٩)` at `v4 p2245`) sits `2` pages before `١٠٠ - (١٦٩)` (`v4 p2247`) so "before" jumped to `v1 p156`, and **`1`** (`٢٠ - م - (٢١٢٧)` at `v4 p1711`) is a cross-volume repeat of `v3 p1680`. A same-volume `<= 20`-page locality cap catches all four.

**Verdict on serials:** Fixed serial + `(vol, page)` locality decides rightly (`60/60` in sample, `0` far misprints with `<= 20`-page cap).

---

## 3. Rulings on the Five Open Points (BRIEF item 3)

### Point 1 — A, B, or C?
**RULING: C (with fixed serials, `(vol, page)` order, locality cap, and per-record extraction).**

| prototype (fixed `SER`, Muslim only) | chained units | scored | p50 | p90 | multi-chain | `fused < best_single` |
|---|---:|---:|---:|---:|---:|---:|
| Baseline (`v68`, raw glued) | 5,542 | 4,681 | 0.2838 | 0.5053 | 960 | — |
| **A** (cut to own record) | 5,523 | 4,639 | 0.2791 | 0.4697 | 737 | 6 |
| **B** (every non-`none` serial rec = unit) | 6,608 | 5,578 | 0.2845 | 0.4984 | 1,017 | — |
| **C0** (raw attach, no ihala guard) | 5,551 | 4,757 | 0.3019 | 0.5700 | 1,523 | — |
| **C** leave-out ihala (no fake-src) | 5,533 | 4,694 | 0.2881 | — | 1,137 | 20 |
| **C** uncompleted cut chains in DAG | 5,533 | 4,695 | 0.3008 | — | 1,504 | **268** |
| **C** completed at shared shaykh (adopted) | 5,533 | 4,695 | **0.3010** | 0.5156 | **1,502** | **11** |

- **Why not A:** drops `694` complete Companion routes + `463` completable `بهذا الإسناد` routes (`multi 960 -> 737`, `-42` scored).
- **Why not B:** explodes Muslim by `+1,085` chained units (`+939` scored), scores cut `بهذا الإسناد` stubs standalone, and breaks `cluster_stem` ihala inheritance.
- **Why C:** purges all `314` foreign glued chains while keeping Muslim's own corroboration (`+765` multi-chain units over A, `+56` scored over A, honest `p50 0.3010` without C0's `p90 0.5700` fake-source bloat).
- **Required rules for C:**
  1. Never read a serial from `(B) باب` / `كتاب` / `بسم الله`, and do not run `\d` paren-stripping before extracting serials.
  2. Order records stably by `(vol, page)`. Pick nearest same-serial unit before within the same volume and `<= 20` pages, else nearest after within `<= 20` pages; refuse if none. For `N - م`, restrict to matching `N` in the same volume when one exists (`457/556` match within `<= 2` pages, `4` within `4–8` pages, `0` false `N` collisions; `85` `٢ م` repeat-markers fall back cleanly).
  3. **Extract chains per record** and attach the bound/completed chains to the target unit — **never concatenate record texts into `body`**. Concatenation fails to reach ~80% of attached chains (`extract_all_chains` stops at `_TERM` / `_GAP_CAP = 100` unless `ح` appears) and contaminates `cluster_stem` (`matn_of_v2`) and `a2_run` (`text`). Keep the unit's own record as `body`.

### Point 2 — Does a serial name one hadith or span Companions? Require same Companion?
**RULING: A serial names one hadith-topic (can span Companions), but DO NOT require Companion equality on attachment.**

- **Measurement:** Among `1,354` multi-unit serials (fixed `SER`), `69` (`5.1%`) have `>= 2` bound Companions (`1,100` have `1`, `185` have `0`). Among `1,571` Option-C attachments (`416` with bound flagged Companion on both sides), **`400/416 (96.2%)`** match exact; **`16/416 (3.8%)`** differ.
- **Full audit of all `16/16` `DIFF_COMP` attachments:**
  - `0/16` foreign hadiths.
  - `6/16` same Companion split by a pre-existing binder/extractor quirk (`1229, 1628, 1751, 2040, 2264, 2775`).
  - `4/16` Companion-narrating-from-Companion variants of the same chain (`927` Ibn Umar/Umar, `2480×2` Anas/Umm Sulaym, `2511` Anas/Abu Usayd).
  - `6/16` genuine cross-Companion *shawahid* Muslim placed under that hadith (`1036` Mu'awiya/Abu Umama, `1092` A'isha/Ibn Umar, `1691×2` Jabir/Abu Hurayra, `2242` Abu Hurayra/Ibn Umar, `2286` Abu Sa'id/Abu Hurayra).
- **Reason:** A hard Companion filter removes `0` foreign hadiths while discarding `10` same-narration routes and `6` Muslim-grouped *shawahid* (single Muslim records already pool two Companions via `ح`). Keep the unit's own first chain first so `cluster_stem`'s `companion_of` stays anchored to the unit's own Companion.

### Point 3 — «بهذا الإسناد»: leave out, complete, or leave as now?
**RULING: Complete at the shared shaykh (surface-level before binding) and leave out any attached non-Companion chain that fails to anchor. NEVER leave as-is.**

- **Why leaving as-is fails:** `CHAIN_RE` does not stop on `، بهذا الإسناد` / `بإسناده`, so it **drops the shared shaykh** and stops one narrator early (`SAME #04, #05, #08, #21, #26, #30`). In `fuse_unit`, that narrator is absent from the target DAG and becomes a **fake source** bypassing the entire upper isnad: **`482` `FAKE_NEW_SOURCE` chains** (`320` ihala + `162` non-ihala) inflate `391` units by **mean `+0.260` / median `+0.259`** (`268` ihala units: **mean `+0.279` / median `+0.274`**, `111` by `> +0.30`, worst `0.037 -> 0.626` on `ser=1007`).
- **Why uncompleted cut chains in DAG also fail:** even when the shared shaykh IS captured and sits inside the target DAG, passing an uncompleted `[A, B, X]` chain into `fuse_unit` makes `singles` score `[A, B, X]` standalone with `_src_w(X)` -> **`fused < best_single` jumps `6 -> 268` (`261` by `> 0.01`)**, and pollutes A2 `terminals` and `cluster_fuse`.
- **Why completing at the shared shaykh wins:**
  - Scope ihala head-capture strictly to Muslim's attached records (do not touch global `CHAIN_RE` for other books): terminate a chain at `بهذا الإسناد` / `بإسناده` / `في هذا الإسناد` / `بالاسنادين` / `بإسناد <name>` (keeping `len >= 2` heads).
  - **Splice at surface level before binding** (using `_same_name` onto a non-terminal narrator of a target unit chain, mirroring `_join_hawala`), then bind the completed chain and refuse any cycle (repeated uid). Text-level splicing before binding also fixes terminal-position misbinds like `ser=81, 108` (where cut-terminal `الأعمش` bound stub `2296` instead of backbone `2250`!).
  - Even on a conservative post-bind uid splice, completion recovers **`+463`** genuine corroborating chains (`353` `len >= 3` + `110` `len == 2`, true-splice mean delta `+0.109` vs fake-source `+0.279`), drops `fused < best_single` from **`268 -> 11`** (A: `6`), and creates **`0` fake sources**.
  - **Guard on all attached chains (ihala or non-ihala):** an attached chain enters the target unit ONLY if (a) it is completed onto a non-terminal node of a target chain (full chain to target's terminal, cycle-free), OR (b) it ends on a flagged Companion (`is_sahabi`). Unanchored non-Companion attached chains (`306` non-ihala + unanchored ihala) stay out.

### Point 4 — Open units for the 167 without a unit, or wait?
**RULING: Wait. Do not open new units in Decision 133.**

- **Measurement:** Fixing `(B) باب` cuts `167` to **`62` records (`50` serials)**, of which only **`34`** extract a chain (**`+29`** scored units, `4,744 -> 4,773`, `p50` flat at `0.2974`). Breakdown of the `62`: `27` standalone `serial only` chains, `12` chainless matn continuations (`(٣٠٠٧)..(٣٠١٤)`, `(٩٢٩)`), `11` typo-missed `N - (S)` units (`other with serial`), `3` unitless ihala, `9` other (`N-م` whose `N` unit had a typo/misprint like `(٣٤٠٩)` for `2309`).
- **Reason:** Every downstream artifact (`six_books_fused`, `a2_labels`, `cluster_stem`, `cluster_fuse`, `itemD`, `itemG`) keys Muslim by `pos`. Opening `34`–`62` units mixes two distinct tasks (sub-record attachment vs `UN` typo/standalone-shahid recovery) for `+0.6%` scored units. Keep Decision 133 strictly on existing units; revisit typo-missed `N - (S)` and standalone `(S)` units in a separate small decision if desired.

### Point 5 — What to measure before adoption (besides Tirmidhi, clusters, A2)?
No golden gate reads Muslim (`0/9` files in `golden/*.jsonl`). Before adoption, measure and report:
1. **7,495-record conservation table:** exact counts of `unit`, `attached (complete)`, `attached (ihala completed)`, `attached (no usable chain / unanchored dropped)`, `unattached (bab/intro/none)`, `unattached (unitless 62)`, `refused (> 20p / cross-vol)`, summing to `7,495`. Report corrected `(B) باب`-fixed counts in Decision 133.
2. **Muslim chain & score delta vs `v68` and vs Cut A:** `chained`, `scored`, `multi_chain`, `p10/p50/p90`, `gained / lost / up / down / |Δ| > 0.1 / > 0.3 / > 0.5`; audit **every lost score** (confirm foreign-glued or bab-only before) and top `15` rises & falls, plus unit `162` (`11 -> 2` chains).
3. **OP3 completion & DAG sanity:** counts of completed `len >= 3` and `len == 2` ihala chains, refused unanchored non-Companion chains, refused cycles, **`0` fake new sources**, **`fused < best_single`** count on Muslim (must match cut-A baseline `~6–11`), and **`negative cluster gains`** (`<= 3`).
4. **Muttafaq (`bukhari` + `muslim`) & intra-Muslim cluster audit:** Muttafaq count (`256` total / `239` fused in `stem14`), fused median (`0.494`), every gained/lost Muttafaq cluster audited by hand (cutting glued tails changes `matn_of_v2` on affected Muslim units).
5. **Muslim A2 6×6 transition matrix:** full before/after shifts across `5,542` Muslim rows (`MARFU_MUSNAD 3,864`, `UNRESOLVED 1,532`, `MARFU_HUKMAN 72`, `MAWQUF 50`, `MAQTU 15`, `MARFU_MURSAL 9`) + hand audit of `20` shifted Muslim rows.
6. **Item D (`gate_bad == 0` on Muslim's `~4,695` rows) & Item G (`0` NaN, `0` inverted, width median/p90 on Muslim's `500` rows).**
7. **Zero-diff parity on the other 10 books:** Bukhari, Abu Dawud, Tirmidhi, Nasa'i, Ibn Majah, Musnad, Muwatta, Darimi, Ibn Khuzayma, Ibn Hibban must have `0` chain/score/A2/Item-D diffs; Tirmidhi blind (`ρ 0.288`, `AUC 0.710`), Daraqutni (`79/92`), ʿIlal (`38/73/52`, `51/88`), binder golden (`48/50`), A2 acceptance (`59/83`, `57/58`) unchanged.
8. **Claude's hand-read samples (own seed):** `30` attached complete routes, `30` completed `بهذا الإسناد` splices, `20` units that lost chains/scores, all refused far targets.

---

## 4. Bounded Checks Required in Code Review (BRIEF item 4)

1. **Determinism & hygiene:** CR/LF vs LF vs raw bytes produce byte-exact Muslim units/chains/scores; stdlib-only record parser/attacher; `muslim.txt` untouched; `(B) باب` / `كتاب` / `مقدمة` never produce a serial; `\d` paren-strip never strips `[٠-٩]` before serial extraction.
2. **Partition & locality invariants:** `7,495` records conserve exact; each non-unit record attaches to `<= 1` unit; `0` cross-volume or `> 20`-page attachments; `N - م` same-`N` check has `0` far-page collisions.
3. **Completion & DAG invariants (OP3):** `0` attached chains enter `fuse_unit` with a non-Companion terminal absent from target; every completed `بهذا الإسناد` chain is cycle-free and ends on target's terminal; Muslim `fused < best_single` stays at baseline (`<= 11`); global `CHAIN_RE` / `_join_hawala` unchanged for non-Muslim books.
4. **Non-Muslim zero-regression parity:** `0` diffs on the other `5` Six Books (`six_books_fused`), Musnad, and all `4` Item-6 books (`a2_labels`, `itemD`); all frozen benchmarks (Tirmidhi, Daraqutni, ʿIlal, binder golden, A2 acceptance) unchanged.
5. **Downstream alignment (`a2_run`, `cluster_stem`, `cluster_fuse`, `itemD`, `itemG`):** `a2_run` and `cluster_stem` replay the exact Muslim loader/attacher (`len`, `num`, `n_chains` asserted) and feed the unit's **own clean record `body`** (not concatenated attached records) to `matn_of_v2` and A2 text checks.
6. **Reviewer independent hand-read samples (own seeds):** `25` attached complete routes, `25` completed `بهذا الإسناد` splices, `20` lost/lowered Muslim units (or all lost scores if `<= 50`), all `DIFF_COMP` attachments, all refused far targets, `15` shifted Muslim A2 labels, and all gained/lost Muttafaq clusters.
7. **Staged build & artifact integrity:** `0` non-empty stderr logs, `Item D gate_bad == 0`, `Item G` `0` NaN / `0` inverted, `cluster_fuse` negative gains `<= 3`, and updated Decision 133 numbers verified exact.

STATUS: DONE
