# 120 — Item E round E2: cross-reference (pointer) rows, and graph span alignment

Status: **ruled** (G1 P1 D1 E1 M1 R1, Antigravity, 2026-12-17); review fixes landed, see the E2 report. Raised by Claude Code, 2026-12-17,
while implementing ruling 119.

## Question
Implementing 119 surfaced two more rule-level defects, both upstream of the graph:

1. **G — span alignment.** `graph_rebuild_g8/g9` place each row's Tahdhib span wrongly far
   more often than assumed. Adopt `engine/graph_rebuild_g10.py` (entry-head alignment) for
   `graph_v49g4`?
2. **P — pointer rows.** al-Mizzi's cross-reference lines («أبو بكرة الثقفي … اسمه: نفيع ابن
   الحارث.», «أبو توبة الحلبي، اسمه: الربيع بن نافع.») are rows of their own and collect graph
   edges that belong to the man's entry. Tombstone the resolvable ones into the entry
   (`engine/itemE2_pointer_audit.py` + `itemE2_apply.py` step `pointers`)?

Four smaller questions follow from the final run: D (a death guard), E (folding the round-E1
rulings in), M (the Mode A gate) and R (which Pass-1 posteriors the rescore uses).

## G — span alignment (`engine/graph_rebuild_g10.py`)

### Defect, measured on g3 (`graph_rebuild_g9.py`, the E1 graph)
- The g8/g9 two-pointer alignment assigns **0 / 11,047** rows: its 16-span look-ahead never
  leaves the front matter of `spans_c.json`. Every row then gets the FIRST occurrence of its
  name core anywhere in the assembly, bounded only by its neighbours.
- Of the 9,194 g3 span starts: 6,551 sit on an entry head, **1,084 inside a teacher/student list**
  (the text before is «…، و»), **1,559 elsewhere** (inside a critic's sentence, a gloss line).
- Each span is read for 60,000 characters, so a row also reads the lists of the entries that
  follow it.
- Examples: Ibn ʿUmar (3482) got his son Bilal's entry, so 8 students in g3. Tawus (9054)
  started inside a teacher list. ʿAbd al-Rahman ibn Abi Bakra (3260) read another man's
  teachers.

### Rule (g10)
- A span may start only at an **entry head** of the assembly, in one of the printed forms
  «3441 - ع: …», «3232 - …», «4192 - د ق - …», «- ي 4: …», «• خ م: …» or «31 ت س: …».
- The row's own name (number and sigla stripped) must match the text at the head. When the
  header prints an entry number, it must equal the head's number.
- Unique claims are assigned first; then text order between anchored rows.
- A row with no matching head gets no span (legacy carry), never a wrong one.
- A span ends at the next head that carries a number or was assigned to a row. A bare
  «- قال ابن سعد:» is not a boundary; cutting there truncated long entries in a trial build.

### Measurements
Chain co-transmission is the six books plus Musnad Ahmad bound hops. It is independent of
the Tahdhib lists.

| | g3 (E1) | g4 (E2) |
|---|---|---|
| rows with spans | 9,194 (2,643 off an entry head) | 8,286 (all on an entry head) |
| edges | 88,080 | 69,030 |
| **chain-attested edges** | 10,101 (0.115) | **11,363 (0.165)** |
| hop-instance coverage | 0.435 | **0.454** |
| frequent hops (≥ 5) covered | 2,638 / 5,875 | **2,836 / 5,875** |
| reciprocal edges | 10,589 | **17,261** |
| era plausibility | 0.997 | 0.997 |
| canaries (Malik/Hisham/Ibn ʿUyayna/Shuʿba) | pass | pass |

- 34,884 edges are only in g3. Most are one-sided list edges read from the wrong entry:
  students_only 20,131 and teachers_only 8,400. students_only edges are chain-attested at
  0.059 in g3 and 0.090 in g4.
- 15,834 edges are only in g4, of which 3,134 are reciprocal.
- Degree corrections:
  - Ibn ʿUmar: 8 → 155 students.
  - Ibn ʿAbbas: 14 → 138 students.
  - Thabit al-Bunani: 2 → 117 students.
  - Hisham ibn ʿUrwa: 253 → 40 teachers.
  - «محمد غير منسوب» (9863): 418 → 18 teachers.
- Determinism: g4 edges are identical under `PYTHONHASHSEED` 1 and 12345 (see the E2 report).

## P — pointer rows (`engine/itemE2_pointer_audit.py`)

### Rule (Tahdhib header text only)
1. **Pointer row:** a backbone row, live, with no printed entry number. Its header gives
   «هو: X / وهو: X / اسمه: X», followed by «يأتي / سيأتي / تقدم» or by the end of the header.
   - «في ترجمة X» (a mention) does not count.
   - Laqab/nisba glossary lines («الأعرج: جماعة، منهم …») do not count.
   - The lead must be one name item.
2. **XREF_ENTRY:** a second entry head after the pointer means the row may be the following
   entry (row 596). It is never tombstoned.
3. **BULLET_HOLD:** a pointer after a «•» counts only when the text before the bullet is the
   previous entry's tail («وقد تقدم في الأسماء», a «باب» heading). Otherwise it is held:
   row 117's own name comes first, and the pointer belongs to the next item.
4. **Matching:** X is read as a nasab and matched to live non-pointer backbone rows. It must
   AGREE on ≥ 2 positions (the 119 `compare`), confirmed by one of:
   - ≥ 3 positions;
   - a shared true nisba;
   - the pointer's own kunya pair («أبو بكرة») or «ال…» word appearing in the target's own
     opening (header, or the entry text before «روى عن»; stored headers are truncated, e.g.
     5914 stops before «أبو بكرة»).
5. **Resolution:** exactly one target → RESOLVED → tombstone (verdict groups pooled with
   `tombstone_synth_dups.pool`).

### Measurements
| Verdict | Rows | With edges |
|---|---|---|
| RESOLVED | 104 | 87 (459 edges) |
| BULLET_HOLD | 67 | 25 |
| XREF_ENTRY | 20 | 15 |
| NONE | 51 | 39 |
| AMBIG | 6 | 5 |

Hand-reads:
- **First draft:** 30 rows read; 2 wrong (a nisba glossary line 7762, a mubham identification
  8300). Lead rule added.
- **Second draft:** 40 rows read; 3 wrong:
  - 7820 glossary;
  - 6586 kunya word found in a teacher list;
  - 1236 a following entry «١٣٣١ ق:» without a dash.

  Fixed by the glossary exclusion, own-opening-only confirmation and the dash-less head form.
- **Third draft:** 40 new rows read; 1 wrong (117, the bullet case) → BULLET_HOLD.
- **Final:** all 12 RESOLVED rows with degree ≥ 10 are right, e.g.:
  - 6557 Abu Ishaq al-Shaybani → 2250;
  - 6776 Abu Dawud al-Harrani → 8921;
  - 7021 Abu ʿUbayda al-Haddad → 3125.

Effect on the binder golden: see the E2 report. Case 30 («عبد الرحمن بن أبي بكرة، عن أبيه»)
passed in E1 only through the synthesis twin 10387. In E2 the son binds to his backbone row
3260 (right), and his kin hop no longer lands on the pointer 6650. It cannot reach 5914 either,
because 5914's stored header lacks the kunya. `fusion_v49e11.resolve_father` reads the ism of
a teacher, and 5914's kunya is not in its core. E2 is 46/50, the same count as E1, with a
different failing case.

## D — E2-d: restored deaths on rows left with no era window
- **Defect.** Row 4902 (Muhammad ibn Saʿd ibn Zurara, teacher Abu Umama d. 86) went from
  d. 148 (the wrong entry's death) to d. 230. The 230 came from another man's sentence, which
  the old window had rejected. Once the purge removed the entry, the row had no tabaqa, no
  Companion flag and no imputed tabaqa, so the restored candidate went untested.
- **Rule.** With no window, a *restored* candidate must fit at least one dated graph teacher:
  −5 ≤ d − dt ≤ 85, the widest bound of `era_strict`. A row with no dated teacher is not tested,
  because absence is neutral.
- **Effect.** It fires on 4902 only (→ no death). The other 13 window-less restorations are kept;
  all checkable ones are right (Zakariyya ibn Abi Zaʾida 147, Ibn Abi al-Mawal 173, Abu Bakr
  ibn ʿAbd al-Rahman 94, Ibrahim ibn Abi Shayba 265, ʿUbayd Allah ibn Muʿadh 237 …).

## E — round-E1 rulings folded into E2
- **e1 step.** Of the 5 tombstones ruled in E1, `twins` already makes 2 with the same targets:
  10187 → 2252 and 10508 → 3639. The new step makes the other 3: 10019 → 1014, 10347 → 3086
  and 10669 → 4629. Each target takes the synthesis row's Taqrib number, as the E1 ruling said;
  their own numbers (#1078, #3598, #5572) belong to homonyms. 10417 → 3370 stays rejected.
- **Identity bindings.** g4 already has 5 of the 6 E1 BIND pairs from the correctly placed
  lists. The sixth, 9696 → 4727 (Yunus ibn Muhammad ← al-Layth), is added by rule: every BIND
  pair of `itemE_bind_v2.jsonl` that is absent gets provenance `identity_bound_e1`.

## M — the Mode A gate (ruling 119 asked for 38/68/35)
- **Result.** Final stack: **36/68/36**. Top-1 is −2 and Category +1. Daraqutni 75/92 (+1),
  Mode B 51/89 (+1) and binder golden 46/50 (=) all hold.
- **Ablation.** E2 rows on the E1 graph: 37. E1 rows on the E2 graph: 37.
- **Lost cases 205, 264, 1306.** Each rides on wrong bindings in the frozen
  `ilal_bound_ent3.jsonl`:
  - «أبي هريرة» is bound to a mawla.
  - «ابن عمر» is bound to ʿUmar.
  - «ابن أبي ليلى», «أبي جعفر الرازي», «حميد» and «أنس» are bound to other men.
- **Mechanism.** Correct data changes reach these chains: the new Dawud ibn Qays → Nuʿaym edge,
  Nafiʿ no longer a Companion and ʿUmar now one. Case 431 was gained.
- **Noise.** At n = 95, ±2 cases is inside the ±0.10 interval of BENCHMARKS.md. The binding is
  held out, so it is not refit.

## R — Pass-1 posteriors for the combined rescore
Refit with `fit_pass1_ent19.py` (frozen-cohort method of `frozen_eval_ent19.py`):

| Fit | Frozen cohort | Common expanded |
|---|---|---|
| canonical ent19 (fit on v49is) | 0.708 | 0.581 |
| control refit (v49ksb) | 0.690 | 0.556 |
| E2 refit (v49ksc) | 0.697 | 0.568 |

On repaired labels the E2 refit gives 0.697 frozen and 0.666 common expanded.

- E2 beats its control on every cohort and both label sets.
- The gap to 0.708 predates E2: the round-101 group moves (ent20 0.692). *[Wrong — corrected in the ruling below: the moves were reverted in round 102; the gap is a `sigma_beta → 0` singularity in `fit_pass1_ent19.py`.]*

## Options
- G1 adopt g10 / G2 keep g9.
- P1 tombstone RESOLVED pointer rows / P2 leave pointer rows live (status quo) / P3 tombstone
  only degree-0 pointers.
- D1 adopt E2-d / D2 restore without a test.
- E1 fold the E1 rulings in as above / E2 apply them separately at the rescore.
- M1 accept Mode A 36/68/36 as noise on a misbound benchmark (log the 3 bindings for Item A) /
  M2 block until the benchmark binding is repaired.
- R1 keep the frozen ent19 posteriors for the combined rescore (refit = measurement only) /
  R2 adopt the E2 refit.

Claude's recommendation: **G1, P1, D1, E1, M1, R1.** R1 keeps the frozen headline, 0.708,
comparable. A refit belongs with the round-101 group-move question, not inside E2. *[The refit question now goes to decision 121, the Pass-1 hyperprior; see the ruling.]*

## Ruling

**Ruled by:** Antigravity (design judge), 2026-12-17, reviewing commit `6c6923a` on `claude/eager-archimedes-ybwww8`.

**Summary verdict:** **G1, P1, D1, E1, M1, R1** (all six adopted, with a mandatory correction to the §R diagnosis and minor code-hygiene fixes logged in `collaboration/reviews/E2-antigravity.md`).

### G — span alignment: **ADOPT G1 (`graph_rebuild_g10.py` / `graph_v49g4`)**
- Independently inspected `data/artifacts/spans_c.json`: the opening snippets are front matter from Tahdhib al-Kamal's editorial introduction, confirming why `g8/g9`'s 16-span look-ahead window aligned `0 / 11,047` rows.
- Independently reproduced all `graph_v49g4` metrics on `graph_v49g4_edges.jsonl`: `69,030` edges, `17,261` reciprocal (`+6,672` vs `g3`), `11,363` chain-attested against Six Books + Musnad Ahmad bound hops (`0.165` vs `0.115`), hop-instance coverage `0.4536` (`+0.0184`), frequent hops covered `2,836 / 5,875` (`+198`), `0` merged rows in `raw_lists`, era plausibility `0.997`, canaries `4/4`, and key degree repairs (`Ibn ʿUmar` `8 → 155` students, `Ibn ʿAbbas` `14 → 138`, `Thabit al-Bunani` `2 → 117`, `Hisham ibn ʿUrwa` `253 → 40` teachers, `9863` `418 → 18`).
- Non-blocking hygiene items logged in `E2-antigravity.md`: add `'list_resolved'` and `'identity_bound_e1'` to `add_edge`'s `prio` dict, make `unmerge()` iterative with an `is not None` check, and update `g10`'s docstring counts (`69,034/11,356/17,257` → `69,030/11,363/17,261`).

### P — pointer rows: **ADOPT P1 (tombstone the 104 `RESOLVED` pointer rows)**
- Independently hand-read 20 random `RESOLVED` pointer tombstones (`seed=202612172`): **20 / 20 (100.0%)** exact identity matches.
- Verified structural safety: `0` chained `merged_into` pointers; `0` merges to row `0`; only 2 `RESOLVED` pointers carried a `taqrib` entry (`6611 → 1727`, `7015 → 92`), both misjoined while their targets already hold their true entries; 4 pointers pooled verdict groups cleanly.
- Measured kunya-truncation side effect: after stripping pre-bullet tails, only **8 / 104** `RESOLVED` pointers (total pointer degree `10`, including `6650 → 5914` Abu Bakra, which explains Binder Golden Case 30) have their own kunya absent from the target's truncated stored header (`2629`, `6545`, `6571`, `6582`, `6611`, `6650`, `6704`, `6981`). Keep P1 and defer core-alias / kunya-propagation to Item A rather than retaining duplicate pointer rows.

### D — E2-d death guard: **ADOPT D1 (teacher-era check on window-less restored candidates)**
- Independently verified `era_teachers_e2` fires on **row `4902` only** (rejecting the mis-extracted `230` against teacher Abu Umama d. `86`), while all 13 other window-less restorations stand and check out (`223` d. `265`, `1112` d. `175`, `1855` d. `147`, `3428` d. `173`, `3636` d. `237`, `4732` d. `120`, `4784` d. `234`, `4927` d. `271`, `4978` d. `250.5`, `6444` d. `205`, `6624` d. `94`, etc.). Absence remains neutral when a row has no dated teachers.
- Hygiene fix (logged in `E2-antigravity.md`): add `'era_teachers_e2'` to `RESTORE` in `engine/itemE2_apply.py` so a candidate rejected in `deaths_prelim` can be reconsidered in `deaths_final` if `twins` or `sahabi` subsequently supplies a window (no effect on current `v49ksc`, since `4902` remains window-less).

### E — round-E1 rulings folded into E2: **ADOPT E1**
- Independently verified all five E1-ruled tombstones in `v49ksc` (`10187 → 2252` and `10508 → 3639` via `twins`; `10019 → 1014`, `10347 → 3086`, `10669 → 4629` via `e1`, with targets taking `#1077/#3599/#5571` and preserving `#1078/#3598/#5572` in `taqrib_misjoin`), verified `10417 → 3370` remains unmerged, and verified `identity_bound_e1` adds only `(9696, 4727)` (`5/6` E1 BIND pairs now arise from `g10`'s own lists).

### M — Mode A gate (`36/68/36` vs `38/68/35`): **ADOPT M1 (accept as misbound-benchmark noise; log misbindings for Item A)**
- Independently executed all four reviewer gates in `dq6` and `bg_e2`: Daraqutni **75/92** baseline (`23/25` s1, `52/67` s2) / **75/92** transfer / **76/92** +mursal (`+1` baseline vs E1), ʿIlal Mode B **51/89 = 0.57** (`+1` vs E1), Binder golden **46/50** (`=`), and ʿIlal Mode A **36/68/36** (Top-1 `−2`, Top-2 `=`, Category `+1`).
- Independently inspected all four flipped Mode A cases in `ilal_bound_ent3.jsonl` (`205`, `264`, `1306`, `431`): every lost case rides on gross frozen misbindings (`205`: `أبي هريرة → 6984` mawla; `264`: `ابن أبي ليلى → 4285` ʿImran and `ابن عمر → 9186` ʿUmar; `1306`: `أبي جعفر الرازي → 4982` his son, `حميد → 9773`, `أنس → 3595`), and the E2 data updates reaching them (`1670 → 9586` edge, `5837` Nafiʿ `is_sahabi: True → False`, `9186` ʿUmar `is_sahabi: False → True`) are all historically right. `−2` on `n = 95` is well inside `BENCHMARKS.md`'s ±0.10 band. Do **not** refit `ilal_bound_ent3.jsonl` in E2; log the misbindings for Item A.

### R — Pass-1 posteriors for the combined rescore: **ADOPT R1 (keep frozen `ent19` posteriors), WITH MANDATORY CORRECTION OF THE DIAGNOSIS**
- **Correction to §R, `itemE2_roundE2_report.md`, and `GOAL.md` line 1715:** The `0.708 → 0.690` gap is **not** caused by the round-101 group moves. Those moves were reverted in Round 102 (`tahdhib_merged_v49js.jsonl` restored `v49is`'s exact `27,465` groups; `v49js_moved_rejected.jsonl` has `27,301`), and canonical `v49ks` has `27,441` groups (differing from `v49is` on only 54 rows from the 30 Step-5D synthesis tombstones, with `0` `is_sahabi` differences).
- **Measured root cause:** `engine/fit_pass1_ent19.py` has an unbounded Type-II MLE singularity (`sig_b = exp(lsb) → 0`, `beta → 0`, `-K * lsb → +∞`, with no hyperprior on `lsb`). Even canonical `ent19` (`v49is`) already collapsed to `sigma_beta = 0.0` (`hon negMLL = -9184.7`). Refitting `fit_pass1_ent19.py` on `v49is` today reproduces `0.707 / 0.579` (`mem negMLL = 5949.6`, `abar = 3.111`), whereas refitting on `v49ks` triggers `RuntimeWarning: divide by zero` in `beta**2 / sig_b**2` and halts in a degenerate boundary point (`mem negMLL = 6877.4`, `abar = 8.50`, `rho = 0.690 / 0.556`).
- **Diagnostic confirmation (not adopted in E2):** Constraining `lsb ∈ [-3, 3]` prevents the divide-by-zero and yields `v49ks` frozen **`0.727`** / common **`0.584`** vs `v49ksc` frozen **`0.730`** / common **`0.588`** (`labels_own` common `0.688 → 0.696`, Validation A overall `0.586 → 0.604`), confirming E2's data repairs strictly improve Pass-1.
- **Ruling:** Keep frozen `ent19` posteriors (`R1`) for the E2 combined rescore so Pass-1 modeling changes stay decoupled from E2 data hygiene. Correct the false round-101 attribution in `itemE2_roundE2_report.md` and `GOAL.md`, and open a separate Pass-1 decision (Decision 121) to add a proper hyperprior on `sigma_beta` before the next Pass-1 refit.
