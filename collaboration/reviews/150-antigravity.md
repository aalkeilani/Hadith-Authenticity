# Review 150: Decision 135 (Binder e20, Skipped Narrators)

Reviewed: commit `b8041e2` (`718f8a8..b8041e2`) on `claude/135-skipped-narrators` (`collaboration/claude_inbox/round-150/BRIEF.md`, Ruling 148 §5)
Build checked (read-only): `b150`, `bench150`
Scratch: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev150` (zero tracked files changed; no permission blocked any check)

## Verdict

**FIX (doc-only; code and all 8 canonical files PASS — no code edit or stack rebuild required).**

Every code, benchmark, golden, hero-block, blind-sample, hash, archive, and rebuild gate from Ruling 148 §5 passes. Rules H and M may stay. Fix the **4 factual doc errors** below in `collaboration/decisions/135-skipped-narrators.md` and `docs/BENCHMARKS.md` before merge (no rebuild needed):

1. **Four units lost all chains, not two** (`135-skipped-narrators.md:106`, `docs/BENCHMARKS.md:335`): contradicts line 105 ("4 because no chain is left"). Exact set: `muslim 42` (`unit=4138`), `ibnmajah 1234` (`unit=1226`), **`ahmad 7266` (`k=7130`)**, **`ahmad 13014` (`k=12760`)** (`a2_labels_v8 -> v9` loses these same 4 rows; `losses.py`'s `GONE` missed Ahmad because `musnad_ahmad_scored` keeps empty-chain rows).
2. **`muslim 312` (`unit=316`) and `cluster 7339` (`muslim 316 + 317`) do not have clean chains** (`135-skipped-narrators.md:110-111`): "All nine new cases were read; the chains are right" and "Two new negative clusters ... the chains are right" are false on `unit=316`. Its chain #4 still carries pre-existing `e19` false terminal `بشر بن الحكم` (`8050`, Muslim's own shaykh) above Companion `المغيرة بن شعبة` (`9530`, across `يرفعه إلى رسول الله ... قال: وحدثني بشر بن الحكم`). Extending chains 1–3 to `9530` turns that pre-existing fault into negative gain on both `unit=316` (`-0.1474`) and `cluster 7339` (`-0.1177`). Also note `2` old cases dropped (`units 2888, 3220`: `10 - 2 + 9 = 17`) and `units 3733 / 5666` retain unparsed `(قال أبو بكر: عن أبي سنان...)` (`unit 5666` `0.525 -> 0.0022`).
3. **Only three of four Item-6 `MARFU_MUSNAD` demotions came from Decision 134 headings** (`135-skipped-narrators.md:108`): `darimi seq=498`, `ibn_khuzayma seq=524`, `ibn_khuzayma seq=4439` changed bodies under Decision 134. The fourth, **`darimi seq=1876` (`num=1879`)**, has byte-identical `body` and `chains` vs `data/units/` and flipped `MARFU_MUSNAD -> UNRESOLVED` (`«عن سوده» follows the parsed terminal`) because `e20` pushed Companion Sawda into `a2_run9`'s corpus-derived `companion_names` (a real fix, not headings).
4. **Clarify `E20_BYFORM=0` conflates Rule H and Rule J** (`135-skipped-narrators.md:54-69, 85`): `fusion_v49e20.py:649` gates `_WORDING` (Rule J) under `if by_form:`. Thus `E20_BYFORM=0` disables both Rule H (`3,301` units) and Rule J (`268` Muslim units; `184` J-only; total `3,485`). Label the `+ H = e20` column and the `3,485`-unit sample as **Rule H + J**, not H alone. Also fix Rule M count: **`43` units** (`42` distinct `(book, num)` pairs; `muslim 101` appears twice at `idx=1284, 3166`).

*(Non-blocking tooling notes for `round-150/`: `draw_samples.py`, `losses.py`, `shortened.py` import missing `class_counts_units`; fix `audit_chains.py` before Wave 3 — see §4.)*

---

## 1. Reader Diff (`fusion_v49e19 -> e20`, `musnad_fusion14 -> 15`, Downstream) — PASS

- **Scope clean:** `fusion_v49e20.py` changes only `extract_all_chains` and its helpers (`+import itertools`, output `v70.json`); `bind_chain`, `rows`, graph, Pass-1/2, Layer-3, `muslim_attach`, and all constants are untouched. `musnad_fusion15.py` and all 6 downstream scripts (`a2_run9`, `cluster_stem16`, `cluster_fuse24`, `itemD_build11`, `itemG_mc11`, `itemG_calibrate11`) are pure filename/header bumps (`0` logic changes).
- **Defect elimination (Six Books + Ahmad):**
  - Substring drops (`باب`/`كتاب`/`النبي`): `594` `e19` misses -> `582` matched directly (`586/593` real = `98.8%`; `4` `من/في كتابه` recovered cleanly with suffix stripped; `1` `bukhari 5342` non-name; `1` `ibnmajah 1234` lost chain; `6` hawala/second-route residuals).
  - Two-letter drops (`زر`/`ذر`): `150 -> 1` (`149/150` = `99.3%`; sole residual `ahmad 21193` had `[]` in both `e19` and `e20`).
  - `_X_KIN` accepted (`12/12` right), Rule F `سمع` lookahead (`5/5` right), Ibn Ubayy filter (`1/1` right, `tirmidhi 3601`).
- **Ruling on Rules H, M, L (beyond Ruling 148's list):**
  - **Rule M (`_ASIDES`): MAY STAY.** Exhaustive hand-read of all `43/43` changed units: `42/43` clean, `1` harmless anonymous rewrite (`ahmad 23489` `من شهد خطبه`), `0` story heroes, `0` route joins.
  - **Rule L (`_WE_HEARD`/`_THEY_SAY`/`_HE_HEARD`): MAY STAY.** Exhaustive hand-read of all `26/26` changed units: `26/26` (`100%`) right (`nasai 5615` even removes a matn hop `نبيذ الجر؟` -> `طاوسا`).
  - **Rule H (`_hole`): MAY STAY.** Fires on `3,301` units (`3,617` hits; fixes `1,405` lost ends and `696` skipped narrators) at a corpus-wide garbage floor `< 0.5%`. Exhaustive scan of all `288` unbound hits, all `208` `_X_NOT` hits, and all `316` distinct bound single-word hits finds only ~12 real faults across `59,457` units (all logged to `e21` backlog below).
- **Edge-case faults found across corpus (log to `e21` backlog; ~22 units / `0.04%` of corpus):**
  - Rule H matn/bound leaks: `bukhari 6345` (`حدث الناس` -> `الناس` bound `1523`), `ahmad 27140` (`سمعت اهل الجاهليه` -> `اهل` bound `6971`), `ahmad 4364, 21152` (`سمعت رجلا قرا/يقرا` -> `رجلا` bound `1030`; comma after `يقرا،` bypassed `\s`), plus unbound `nasai 5722` (`شراب`), `ibnmajah 570` (`التيمم`), `ahmad 24358` (`الطاعون`), `ahmad 24957` (`يتيم`), `ibnmajah 2957` (`الركن اليماني`), `nasai 4770` (`بمثله`), `abudawud 2541` (`يرد الي`), `ahmad 23078` (`الرسول الذي`).
  - Rule H route-join: `ahmad 16212` (`عن جابر، نحو حديث زبيد هذا عن ابي سعيد` -> `جابر < ابي سعيد`; `_REMARK_END` has `نحوه` but lacks `نحو`).
  - Rule F misses: `ahmad 7644` (`حسان`, Ruling 148's own example — `_ADDRESSED` `[^:]` stops at colon before `أنشدك`), `ahmad 23661` (`أبا جهل` in `قال حين التقى القوم`).
  - Rule B/K side-effects: `5` units (`bukhari 4979, 6942, 7546`, `muslim 271`, `nasai 938`) absorb matn `هشام بن حكيم يقرا سوره الفرقان في حياه` after `سمعت` once dual `حدثاه/أخبراه` extends past Urwa; `2` units (`tirmidhi 2665`, `ahmad 3627`) read `نفسه والاخر`; `bukhari 5311` `_NMA` merges `ابن شهاب كتب اليه: ان عبيد الله بن عبد الله` (`6985`).
  - Rule C: `nasai 4680` (`ابن جريج ولقد`, `لقد` missing from `_NOTNAME`), `abudawud 1573` (`جرير ابن حازم وسمي اخر`, still binds right to `8651`).
  - Rule J/H fallback order: `muslim 42` (`unit=4138`) loses all chains because `_WORDING` runs before `_b0` is saved, so `by_form=False` fallback cannot undo `_WORDING`.

---

## 2. Blind Hand Samples (Fresh Seed `15077`) — PASS

Full pools across all 7 books (no 9,000-unit Ahmad cap):

| sample (seed `15077`) | n | right | gate | faults / notes |
|---|---:|---:|---|---|
| **Wave 1** (pure: `WAVE2=0, BY_FORM=0`, `>=5`/book) | 50 | **49/50 (98%)** | `>=47/50`, `0` matn | `0` matn hops. `1` minor fault: `abudawud 1573` (`جرير ابن حازم وسمي اخر`, binds right to `8651`). (`abudawud 3136` route-join pre-existed in `e19`.) |
| **Wave 2** (Rule F: `25` plain, `15` comp, `10` asked) | 50 | **47/50 (94%)** *(48 w/ borderline)* | `>=46/50`, `<=2` heroes | `2` clear heroes: `ahmad 7644` (`حسان`, colon bug in `_ADDRESSED`), `ahmad 23661` (`ابا جهل`). `1` borderline: `ahmad 15745` (Umar's legal question answered by al-Dahhak). |
| **Rule H** (`E20_BYFORM=0` vs default) | 30 | **27/30 (90%)** | review | `0` matn hops/heroes. `1` route-join (`ahmad 16212` `جابر < ابي سعيد`), `1` truncated name (`nasai 2649`, binds right `8914`), `1` skipped bracket `[عن عروه]` (`nasai 1791`, gained `الزهري`). `1/30` (`muslim 9`) was Rule J. |
| **Residual `end`** (`audit_chains` on `e20`) | 30 | `15` real misses / `15` abstains | diagnostic | `~270` real misses remain across `539` (incl. `أنبأني` missing from `_VB`, `E17`/`E30`, and `حدثتها`, `E19`). |
| **Residual `skipped`** (`audit_chains` on `e20`) | 30 | `24` 2nd routes, `4` skips, `1` matn (`e19`), `1` wording | diagnostic | Matches Decision 135's split (`nasai 1959` collapses two Yahyas as in `e19`; `ahmad 1309` `سبعه` pre-existed in `e19`). |

---

## 3. Heroes & Mandatory Blocks (All 7 Books) — PASS

- **Named `ask_visit` / `action` heroes** (`172` two-word proper-name tail matches, well above `50`): **`0/172` (`0%`) appended**. (Broad single-word regex had `1/464`: `bukhari 5311` `ابن شهاب`, a real transmitter merged by `_NMA`, not a hero.)
- **«بلغني» / passive lead-in** (`12` cases): **`0/12` appended**.
- **Third-person «قال: يا رسول الله» / «يا نبي الله»** (`115` cases): **`0` story-hero leaks** (`3` regex hits — `bukhari 5097`, `nasai 3215, 3375` — are 1st-person Companion narrators `قال: قلت: يا رسول الله`).
- **Addressee «قال لـ...»** (`124` cases): **`0` leaks** (sole hit `ahmad 22018` is verb `لست`, not preposition `لـ`).
- **Lead «قال: أن X قال»** (`16` cases): **`0/16` appended**.

---

## 4. Auditor (`round-150/audit_chains.py`) — HONEST ON CORE 7-BOOK GATES, 4 BLIND SPOTS

- **Reproduces exact 7-book ablation counts:** `e19` `3,081 / 2,641 / 103`, `W1` `2,676 / 1,870 / 80`, `W1+F` `1,944 / 1,880 / 82`, `e20` `539 / 1,184 / 77` (`end / skipped / unlocated`).
- **Planted-error gates PASS:**
  - `seed=14807` (`n=200`): `199` inside removed, `196` end removed, `200` (`199` exact) inside swapped, `200` (`199` exact) end swapped.
  - **Fresh `seed=15099` (`n=200`):** **`200/200` (100%)** inside removed (gate `>=95%`), **`194/200` (97%)** end removed (`>=85%`; `5/6` misses are `جده`/`رجل` in `NOBODY`), **`199/200` (99.5%, 198 exact)** inside swapped (`>=98%`), **`198/200` (99%)** end swapped (`>=98%`).
  - **Wave-2 `end removed` (`n=200`):** **`199/200` (99.5%)** caught.
- **Four real blind spots (fix before Wave 3):**
  1. **Broken on Item-6 (`14,002 / 15,622 = 89.6%` `unlocated`):** `names(c)` never calls `F.norm(n)`, while `toks(t)` does (`أبو != ابو`, `يحيى != يحيي`, `عائشة != عائشه`).
  2. **Blind to first-narrator removal:** `1/200` (`0.5%`) caught (`audit()` never inspects `T[:at[0][0]]`).
  3. **Blind to same-hadith matn/hero appends:** `27/188` (`14.4%`) caught; returns `[]` (clean) on both known `e20` errors (`nasai 5722` `شراب`, `nasai 936` `هشام بن حكيم`). (End swap with same-hadith matn word fares better: `182/188`.)
  4. **Skips all `949` hawala units and all `1,573` Muslim attached records (`714` changed under `e20`):** direct `audit()` catches only `20/101` (`19.8%`) of planted route-joins on hawala units.

---

## 5. Frozen Benchmarks & Blind A2 Acceptance — ALL PASS

| gate | `e19 / v69 / v8` | `e20 / v70 / v9` | status |
|---|---|---|---|
| Binder golden (`golden_terminal_pairs.jsonl`, `e10`-located, orig units) | `46/50` + `2` pre-guard unloc (`fail 23, 47`) | identical (`0/50` diffs; post-134/132 remapped `41/50`, `0` diffs) | PASS |
| ʿIlal binding (`ilal_bind_ent4.py` on `e20`) | `174/269`, `C3DB8C03B2EF3D4E` | `174/269`, `C3DB8C03B2EF3D4E` (byte-exact) | PASS |
| Dāraquṭnī (`daraqutni_eval_item5d.py`, gate `>=74/92`) | `79 / 78 / 79` (`0` unass.) | `79 / 78 / 79` (`0` unass., identical) | PASS |
| ʿIlal Mode A (`ilal_score_ent28.py`, `peer_tab=v70`) | frozen `39/73/52` (`40/9`); best `42/75/52` (`23/7`) | frozen `39/73/52` (`39/8`); best `42/75/52` (`22/6`); `0` wahm jump | PASS |
| ʿIlal Mode B (`ilal_score_b_ent26.py`) | `51/88 = 0.58` | `51/88 = 0.58` (identical) | PASS |
| Tirmidhī blind (`tirmidhi_validate_v62.py`) | `n=2,263 \| ρ 0.288 / 0.286 \| AUC 0.710` | `n=2,286 \| ρ 0.287 / 0.288 \| AUC 0.709` (strictly monotonic `0..5`) | PASS |
| **Blind A2 acceptance** (`golden_a2_labels.jsonl`, IH remapped, agg. only) | `matched 83/91 \| exact 59/83 \| decided 57/58 \| headline 42/42 (+mursal 44/44)` | **identical (`0` diffs, `0` regressions)** (unremapped `58/83`, `55/56`, `0` diffs) | PASS |

---

## 6. Losses, Muslim Negatives, and Clusters — VERIFIED (with Doc Fixes #1–#3)

- **All `58/58` `MARFU_MUSNAD` demotions read:**
  - `36` honest stops where `e19` had jumped over a skipped man, remark, ihala, Tirmidhi commentary, or next hadith (`abudawud 2261`, `ahmad 2326, 4911`, `nasai 648`, `tirmidhi 119, 1106, 1232, 2103`).
  - `18` newly read real narrators (`7` unbound terminals incl. `النواس بن سمعان الانصاري`, `ابيا`, `نعمان بن بشير بن سعد`, `خالد بن الوليد - الذي يقال له`; `11` interior/terminal changes incl. `جده`, `ابيه`, `شيخ`, `ميمونه`, `يعلي`, `ابا بكر`).
  - `3` Decision 134 heading fixes (`darimi 498`, `ik 524, 4439`) + `1` `e20` Sawda `companion_names` fix (`darimi 1876`, Doc Fix #3).
  - Plus `2` `MARFU_MUSNAD` rows disappeared (`muslim 4138`, `ibnmajah 1226`, alongside `2` `UNRESOLVED` Ahmad rows).
- **Lost scores (`422` total = `373` newly read unbound, `45` read-before unbound, `4` no chain; `75/373` unsplit pairs):**
  - Fresh blind `30`-unit sample (`seed=15088`): **`29/30` (`96.7%`) honest** (`رجل`, `زيد بن حباب`, kin, unsplit pairs, restored `زيد بن الحباب` exposing unbound `حسين بن واقد`). Sole minor bug: `nasai 4680` (`ابن جريج ولقد`, also unbound at terminal).
  - Full-corpus scan caught `5` lost scores on `هشام بن حكيم يقرا سوره الفرقان في حياه` and `2` on `نفسه والاخر` (logged to `e21` backlog).
- **Muslim `fused < best_single` (`10 -> 17`: dropped `[2888, 3220]`, added `9` `[316, 362, 1699, 1723, 3733, 4519, 4595, 5404, 5666]`):** `8/9` are genuine multi-chain length asymmetries (`3733` and `5666` also leave chain 1 in unparsed `(قال ابو بكر: عن ابي سنان...)`, dropping `5666` to `0.0022`); **`unit=316` (`muslim 312`)** has pre-existing false terminal `بشر بن الحكم` above `المغيره` (Doc Fix #2).
- **Negative clusters (`5 -> 5`):** `3` pre-existing kept (`46410, 55821, 66203`), `2` old resolved (`24438, 47062`), `2` new: `cluster 21782` (`muslim 4519 + tirmidhi 4039`, `-0.1151`, clean Aisha restoration vs attached `قالت عائشه` early stop) and `cluster 7339` (`muslim 316 + 317`, `-0.1177`, driven by `unit=316`'s pre-existing `بشر بن الحكم` fault — Doc Fix #2).
- **Lost Bukhari–Muslim pairs (`12/12` read):** all `12` are real matches (`5` asymmetric Companion recovery incl. `B1674/M153`, `B4383/M382`; `7` rarest-token DF shifts with identical terminals).

---

## 7. Canonical Files, Archive, Docs, and Rebuild — PASS (except Doc Fixes #1–#4)

- **`data/canonical/MANIFEST.md`:** `17/17` table hashes + `4/4` inline hashes (`21/21`) exact.
- **`data/canonical/` vs `b150`:** `8/8` new canonical files byte-exact; `10/10` `b150/*.err` are `0` B; `15/15` staged engine scripts and `18/18` staged data inputs match repo byte-exact.
- **Archive `data/artifacts/canonical_pre150/`:** exact partition against `718f8a8:data/canonical/` (`9/9` archive + `9/9` kept unchanged = `18/18` byte-exact).
- **Independent rebuild (`run_book('tirmidhi')` in `rev150/work`):** summary (excl. `seconds`) and all `4,221` unit records **exact equal** to `data/canonical/six_books_fused_v70.json` (`3,641` scored, `p50=0.2132`).
- **Numbers verified exact on canonical files:** all 7-book score table rows (`62,723 -> 63,089`, `+788 / -422`, medians, Companion shares, negatives), A2 totals (`73,135 -> 73,603`; `51,218 / 708 / 424 / 1,613 / 1,074 / 18,566`), clusters (`6,094 -> 6,269`; `5,300` fused; mean gain `+0.101`; B–M `366 -> 396`; Muttafaq `368` fused, med `0.506`; pairs `469 -> 509`, `+52 / -12`; neg `5 -> 5`), Item D (`63,089`, `gate_bad 0`), Item G (`7,569`, `0` NaN, `0` inv, `1` zero-width, med width `0.107`, p90 `0.170`). Zero stale `e19`/`v69`/`v11`/`v8`/`stem15` references in `AGENTS.md`, `README.md`, `MANIFEST.md`.

---

## 8. "Known, and Left for Later" — NONE BLOCK MERGE

None of the five listed items (`~300` remaining early ends, `زيد بن حباب` without article, unsplit pairs, `Nasai 3170`, `Nasai 5722` `شراب`) must be fixed before merge. Defer all five — together with the ~22 corpus edge cases from §1 (`bukhari 6345`/`ahmad 27140`/`4364`/`21152`, `ahmad 16212` `نحو`, `ahmad 7644` `[^:]`, `ahmad 23661` `ابا جهل`, `5` `هشام بن حكيم يقرا`, `muslim 42` `_WORDING` before `_b0`, `muslim 316` `بشر بن الحكم`) — to `e21` backlog after Wave 3.

---

## Follow-up

Reviewed: commit `588666e` (`git diff b8041e2 HEAD`: `collaboration/decisions/135-skipped-narrators.md`, `docs/BENCHMARKS.md`, `collaboration/claude_inbox/round-150/class_counts_units.py`; zero engine or canonical data changes) against the four Verdict items above.

**Final Verdict: MERGE**

All four doc fixes are resolved, and the extra additions check out:

1. **Four units lost all chains, not two:** Fixed in `collaboration/decisions/135-skipped-narrators.md:112` (lists `Muslim 42 (unit 4138)`, `Ibn Majah 1234 (unit 1226)`, `Ahmad 7266`, `Ahmad 13014`, noting `losses.py` misses Musnad empty rows) and `docs/BENCHMARKS.md:335` (`four units have no chain any more`).
2. **`muslim 312` (`unit=316`) and `cluster 7339` (`muslim 316 + 317`):** Fixed in `135-skipped-narrators.md:116-119`. Records `2` dropped old cases (`units 2888, 3220`) and `9` new (`8` right, noting unparsed `(قال أبو بكر: عن أبي سنان)` in `units 3733, 5666` with `unit 5666` `0.525 -> 0.002`; ninth `unit 316 / Muslim 312` carries pre-existing `e19` false terminal `Bishr b. al-Hakam` above `al-Mughira`), and attributes negative cluster `Muslim 316 + 317` to that false end.
3. **Item-6 `MARFU_MUSNAD` demotions:** Fixed in `135-skipped-narrators.md:114-115`. Splits the four unchanged-chain Item-6 units into three Decision 134 heading removals (`Darimi seq 498`, `Ibn Khuzayma seq 524, 4439`) and `Darimi seq 1876` (same text/chain; `a2_run9`'s corpus-derived Companions list now holds Sawda).
4. **`E20_BYFORM=0` conflates Rule H and Rule J; Rule M count:** Fixed in `135-skipped-narrators.md:61-63, 78, 95-96`. Labels the ablation column and `3,485`-unit sample as Rules H and J (`3,301` via H, `184` via J alone), states `E20_BYFORM=0` switches both off together, and updates Rule M count to `43`.
5. **Other additions in `588666e`:** `## Review 150: the reviewer's own checks` (`135-skipped-narrators.md:123-131`) matches Review 150's fresh blind sample (`15077`), hero/A2/golden results, `e21` backlog, and `audit_chains.py` pre-Wave-3 fixes. `collaboration/claude_inbox/round-150/class_counts_units.py` parses cleanly and resolves the missing helper import noted above. `Status` updated to `adopted`.

STATUS: DONE
