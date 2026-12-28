# Review 145: Decision 133 (Muslim's records)

Reviewed: `claude/133-muslim-records` @ `8c0d45c` (binder commit `6424f9a`)
Measure: Ruling 144 (`collaboration/reviews/144-antigravity.md`)
Build checked: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\b133` (read-only)
Scratch: `C:\Users\aalke\AppData\Local\Temp\claude\s\276866716673\scratchpad\rev145` (zero tracked files changed; no permission blocked any check)

## Verdict

**REVISE.**

Core architecture works well: `7,495` records conserve exact, zero cross-volume or `>20`-page leaks, `25/25` sampled `whole` routes and `25/25` sampled `ihala joined` splices hit right target, `19/19` lost scores and `20/20` lowered units are honest, `25/25` sampled gained Bukhari–Muslim pairs are real matches, and all acceptance goldens and frozen benchmarks hold exact.

Three bounded fixes required before promotion (3 code lines + rebuild via `build_e19_133.py` + Decision 133 doc corrections):

1. **Block 8 fake Companion sources in `engine/fusion_v49e19.py` (violates Ruling 144 §4.3 `0` fake sources):**
   - **6 cut `بهذا الإسناد` chains (`refers=True`, `joined=None`) fall through to `elif whole:`** when a non-Companion shared shaykh misbinds to a Companion homonym:
     - `u1266` (`N 79`): `ابي قتاده -> 7147` (`0.331 -> 0.658`, inflation **`+0.328`**)
     - `u4448` (`N 131`): `الزهري -> 9506` (`0.075 -> 0.276`, inflation **`+0.201`**)
     - `u3721` (`N 25`): `الزهري -> 9506` (`0.302 -> 0.419`, inflation **`+0.116`**)
     - `u3091` (`N 14`): `الزهري -> 9506` (`0.421 -> 0.517`, inflation **`+0.097`**)
     - `u1408` (`N 232`): `ابن شهاب -> 2591` (`0.435 -> 0.469`, inflation **`+0.035`**)
     - `u5658` (`N 22`): `الزهري -> 9506` (`fused=None`)
     - Only 1 of 7 `refers=True, joined=None, whole=True` chains is genuine (`u5194` `ابي هريره -> 7302`, already in `own_terms`).
     - **Fix:** in `attached_chains`, change `elif whole:` to `elif whole and (not refers or bound[-1] in own_terms):` (where `own_terms = {b[-1] for b in own_bound if b and b[-1] is not None}`). Kills `6/6` fake sources, keeps `u5194`.
   - **2 `2a` chains on `u3981` (`N 53`, `0.716 -> 0.898`, inflation `+0.181`):** `_join_hawala(route=True)` attaches `عبد الوارث < ايوب` and `محمد بن اسحاق المسيبي < انس < موسي بن عقبه` to one-name marker `اسامه` (`كلهم عن اسامه. جماعتهم عن نافع، عن ابن عمر`), then `اسامه` (al-Laythi) misbinds to Companion `331` and enters as `whole`. Across the entire corpus, **`6/6` (100%)** of `whole` chains created by `2a` are fake Companion sources (`u3091, u3721, u4448, u5658, u3981×2`).
     - **Fix:** chains built via a one-name marker tail (`route=True` in `_join_hawala`) must enter only through `complete()`, never `elif whole:`. Kills all `6/6` fake `whole` chains while keeping all `184` true joined chains (`173` `ihala joined` + `11` `joined`).

2. **Refuse bare kin terms as splice anchors in `engine/muslim_attach.py:complete()`:**
   - `_same_name('ابيه', 'ابيه')` matches (`_FOLD_P` lacks kin terms). On `u1005` (`N 82`, hit in sample `J04`), complete chain `... < ابن المغيره < ابيه` (al-Mughira, unbound terminal) splices onto `own`'s interior `ابيه` (Sulayman al-Taymi), making a 10-link doubled loop (`محمد بن عبد الاعلي < المعتمر < ابيه < بكر < الحسن < ابن المغيره < ابيه < بكر بن عبد الله < ابن المغيره < ابيه`; slips past `len(set(ids)) < len(ids)` because `بكر`/`ابن المغيره`/`ابيه` bind to distinct rows or `None`; `score Δ = 0.0`). Sole case corpus-wide (`1/835` joined chains).
   - **Fix:** refuse `complete()` when `chain[-1].strip()` is a bare kin term (same set as `_THAT_KIN` in `fusion_v49e19.py`).

3. **Fix six inaccurate claims in `collaboration/decisions/133-muslim-records.md`** (listed in Section 6 below).

---

## 1. Bounded Checks of Ruling 144 §4 (BRIEF item 1)

### 1.1 Hygiene & determinism (`muslim_attach.py`, `fusion_v49e19.py`) — PASS
- `engine/muslim_attach.py`: stdlib-only (`collections`, `re`, `unicodedata`). `_devoc` matches `e18.devoc` exact.
- `data/artifacts/muslim.txt` untouched (`6,903,057` B; `0` CRLF, `11,270` bare CR, `23,452` LF). `units_and_routes` gives identical units, routes, and stats on raw bytes, LF, CRLF, and bare CR.
- `0` `(B) باب` / `كتاب` / `مقدمة` headings produce a serial. Serials read before `\d` paren-strip.
- `5,752` units match `e18.load_units('muslim')` in count and all printed numbers; `0/5,752` own texts fail to prefix `e18`'s text. `4` units lack a serial due to raw export typos (`1532` `٠٤١٢)`, `3382` `(٧٨٨٩`, `5387` `٠١٢٥٦)`, `5649` no serial); `0` units lost a slashed serial.
- Minor non-blocking idiom note: `muslim_attach.py` uses `str(r.vol)` and `r.page or -1`; safe on `muslim.txt` (`vols = {1:1880, 2:1850, 3:1846, 4:1919}`, `0` `None`/`0` pages).

### 1.2 Partition & locality invariants — PASS
- Conservation exact: `7,495` records = `5,749` with unit + `1,155` same + `418` other + `62` no unit + `3` far + `108` no serial.
- Each non-unit record attaches to `<= 1` unit (`max = 1`).
- `0` cross-volume attachments; `0` attachments `> 20` pages; `0` `N - م` filter-order collisions (same-`N` before vs after `<= 20p` cap produces identical targets on every repeat record).

### 1.3 Completion & DAG invariants (OP3) — FAIL (Defects 1 & 2)
- `1,575` attached chains entered (`740` `whole`, `751` `ihala joined`, `84` `joined`); refused: `453` no anchor + `281` no anchor (ihala) = `734`, `37` end bound elsewhere, `2` one man twice, `1` `بلغنا`, `22` already in unit, `30` attached records without a chain.
- `0` attached chains end on a non-Companion absent from `own_ids`; `0` end on an interior non-terminal `own_id`; `0` repeated uids inside any attached chain.
- Muslim `fused < best_single`: `10` (baseline `<= 11`; `v68` `14`, Cut A `6`).
- Global `CHAIN_RE` and `_join_hawala(route=False)` unchanged for all non-Muslim books (`route` defaults `False`).
- **Fails:** `8` fake Companion sources (Defect 1: `u1266, u1408, u3091, u3721, u4448, u5658, u3981×2`) and `1` kin-term loop (Defect 2: `u1005`).

### 1.4 Non-Muslim parity & downstream alignment (`fused_units` + 6 new scripts) — PASS
- `fused_units` passes assertions (`len`, `num`, `n_own`, `n_chains`) on all 6 books (`bukhari 6,984`, `muslim 5,539`, `abudawud 5,037`, `tirmidhi 4,154`, `nasai 5,617`, `ibnmajah 4,304`).
- Code diffs of `a2_run8`, `cluster_stem15`, `cluster_fuse23`, `itemD_build10`, `itemG_mc10`, `itemG_calibrate10` against predecessors: clean input/output version bumps + `fused_units` adoption in `a2_run8` and `cluster_stem15`; method unchanged; clean own-record `body` fed to `matn_of_v2` and A2.
- Non-Muslim parity on `b133`:
  - Other 5 Six Books (`six_books_fused_v69.json` vs `v68`): exact-equal row by row.
  - Item D (`tahdhib_core_columns_v10.jsonl` vs `v9`): `57,990` non-Muslim rows byte-exact; `gate_bad = 0` on all 11 books (`4,733` Muslim rows, total `62,723`).
  - A2 (`a2_labels_v8.jsonl` vs `v7`): `0` label diffs across `67,596` non-Muslim rows. `5` non-Muslim `UNRESOLVED` rows (`abudawud 1600`, `nasai 3477`, `ahmad 25820, 26375, 26725`) change in `evidence.reasons` only, because added Muslim `فاطمة -> أسماء` chains pushed `فاطمة` (Tabi'iyya Fatima bint al-Mundhir) below 50% Companion share in corpus-derived `companion_names` (`1,061` names, `75` kunyas) — an integrity gain, zero label shift.
  - Item G (`report_layer_intervals_v10.jsonl` vs `v9`): `7,557` rows, `0` NaN, `0` inverted, `1` zero-width, median width `0.1096`, p90 `0.1717` (Muslim `500` rows: median `0.1206`, p90 `0.1813`). Shared non-Muslim keys: `0` numeric diffs. RNG draw-order shifts `28/500` Abu Dawud rows **and `3/2,557` Tirmidhi rows** (all other 8 non-Muslim books `0/500` shifted).
  - Clusters (`stem15` vs `stem14`): `301` strictly non-Muslim `stem14` clusters change (`262` absorbed into Muslim-containing clusters; `39` lost / `13` gained non-Muslim clusters from `freq[t]` rarest-word tie changes).

### 1.5 Build `b133` integrity — PASS
- `38/38` staged canonical, artifact, unit, and engine script files match repo SHA-256 byte-exact (`0` mismatches).
- `9/9` `*.err` logs are `0` bytes.

---

## 2. Three Beyond-Ruling Additions (BRIEF item 2)

| item | measured scope on `8c0d45c` | audit result | ruling |
|---|---|---|---|
| **2a.** `_join_hawala(route=True)` one-name marker tail | `204` records / `203` units raw; **`+190` entered chains** across `136` units (`173` `ihala joined`, `11` `joined`, `6` `whole`; `114` scored units change, `0` score losses) | `25/25` random changed units (seed `14521`) right; **but `6/6` `whole` chains are fake Companion sources** (`u3091, u3721, u4448, u5658, u3981×2`) + `1` nested-marker wrong hop (`u2720` `شعبة < سفيان`, `fused=None`). Other nested-marker faults (`u4125, u5537, u3845, u2938, u3187`) are pre-existing (`diff2a=False`). | **CHANGE:** keep for `complete()` (`ihala joined`/`joined`), **never** allow one-name-tail chains to enter as `whole` (Defect 1). |
| **2b.** Pass over marker right after Muslim's shaykhs (`<2` mentions before) when later marker follows | `6` segments / `6` records / `6` units (`u599, u972, u3705, u3753, u4529, u4740`) | **All `6/6` read: `6/6` (100%) right**, `0` false fires. Stops bogus hops (`ابن عيينة < وكيع`, `هشام بن عروة < وكيع`, `أبو الأحوص < جرير`, `سعيد بن أبي عروبة < شعبة`, `ابن إدريس < غندر`, `يزيد بن زريع < عبد الرزاق`). | **KEEP.** |
| **2c.** Slashed serials `(S1/S2)` + `بلغنا` refusal (`_REACHED`) | `5` non-unit slashed records + `1` typo `٤_ (٢٢٧٩)`; `1` chain refused by `_REACHED` (`0` other chains in `بلغن` records) | **All `6/6` serials read: `6/6` right** (`u5551`, `u5308×2` adding 3 clean routes, `u5342`, `u4304`; `1` unitless `(١٦٩٧/ ١٦٩٨)` refused). **`1/1` `بلغنا` right** (`u2827` `p1138`, stops false splice across al-Zuhri's `بلغنا`). Also `_MID_REF` (`بهذا الحديث عن`): `1/1` right (`u3837`). | **KEEP BOTH.** |

---

## 3. Independent Hand Reading (BRIEF item 3; Ruling 144 §4.6)

Own seeds (`14501–14506`, `14521`) and exhaustive sets (`rev145/sample_*.txt`, `out_beyond.txt`, `out_bugs_audit.txt`):

- **`25` attached `whole` routes (seed `14501`, pool `740`):** **`25/25` right target**, **`24/25` right chain**. Sole error: `W03` (`u4125` `N 28`), `ايوب < ابن جريج < نافع < ابن عمر` — pre-existing `_join_hawala` inner-marker bug (`diff2a=False`).
- **`25` completed `ihala joined` splices (seed `14502`, pool `751`):** **`25/25` right target and splice point**, **`23/25` exact head chain**. Two pre-existing head-extractor quirks: `I07` (`u4040`, omitted `ح` merges two routes into `عبد العزيز < ابن أبي فديك < هشام`), `I16` (`u972`, `شبابة بن سوار` dropped before `شعبة`).
- **`15` non-ihala `joined` splices (seed `14506`, pool `84`):** **`14/15` right**, **`1/15` Defect 2** (`J04` `u1005` kin-term loop on `ابيه`, sole case corpus-wide).
- **All `19/19` lost scores (`v68 -> v69`):** **`19/19` honest losses** (`0` lost vs Cut A). All `19` had `fused=None` on their own record (unbound kin/joint/typo or parenthetical own text) and previously scored only via glued foreign hadiths (`L14–L19`), uncompleted cut ihala fake sources (`L03, L06, L08, L10, L11, L13`), or glued follow-ups (`L01, L02, L04, L05, L07, L09, L12`).
- **`20` lowered Muslim units (seed `14503`, pool `138`):** **`20/20` honest drops** (removed glued foreign chains or fake-source cut chains; e.g. `u5704` `15->1` `0.949->0.351`, `u5720` `14->2` `0.934->0.223`, `u5689` `14->2` `0.961->0.554`). Also verified unit `162` (`k=5703`): `11 -> 2` chains (`0.964 -> 0.281`); unit `N 12` (`k=5696`): `18 -> 1` (`0.994 -> 0.148`).
- **All `32/32` `DIFF_COMP` entered chains (`18` units):** **`0/32` foreign hadiths**. Split: `12` genuine cross-Companion *shawahid*, `9` Companion-from-Companion same narration, `6` pre-existing binder mismatches, and **`5` Defect 1 fake Companion sources** (`DC01` `u1408`, `DC06` `u3091`, `DC17–18` `u3981`, `DC31` `u5658`).
- **All `3/3` refused `far` targets:** **`3/3` right** (`idx 6940` cross-volume `v4 p1711` vs `v3 p1680`; `idx 7171` misprint `2429` for `2492`, `d=54`; `idx 7362` misprint `2619`, `d=87`).
- **`15` shifted Muslim A2 labels (seed `14504`, pool `80`) + all `23` `MARFU_MUSNAD -> UNRESOLVED`:**
  - `9/9` sampled `UNRESOLVED -> MARFU_MUSNAD` right (attached route gives Companion).
  - `1/15` (`u1667` `N 52`) shifts `MARFU_MUSNAD -> MAWQUF`: own text has typo `أنا أبا هريرة`, attached route ends `أبي هريرة` which matches the late matn phrase `حديث أبي هريرة` after Ibn Umar's comment (minor pre-existing multi-chain zone quirk; only `2` units shift `MARFU_MUSNAD -> MAWQUF`).
  - All `23` `MARFU_MUSNAD -> UNRESOLVED`: `19` honest drops after cutting glued text, `1` genuinely truncated in `muslim.txt` (`u189` ends at `قال:`), `3` pre-existing `a2_classify3.py:891` `كما قال` bug (`u1022, u3197, u4844`).
- **All `10/10` lost Bukhari–Muslim pairs:** **`10/10` real matches.** Cause split:
  - **4/10 pure rarest-word frequency shifts (`sig_M` unchanged):** `B196/M542` (`J=0.600`, `خفين 2->1`), `B841/M425` & `B6681/M425` (`J=0.545/0.500`, `زهير` rarest), `B5304/M4276` (`J=0.688`, `بهذا` rarest).
  - **6/10 changed Muslim signatures after cutting glued text (NOT pure word-frequency shifts):** `B630/M958` (`J 0.643->0.214`, lost glued route), `B831/M1487` (`0.444->0.333`, lost glued route), `B1418/M1733` (`0.611->0.444`, lost glued bab heading), `B1842/M1917` (`0.769->0.316`, lost glued route + `تواصل؟`), `B2065/M2922` (`0.538->0.217`, re-sliced own matn), `B5516/M151` (`0.682->0.429`, lost glued route matching Bukhari).
- **`25` gained Bukhari–Muslim pairs (seed `14505`, pool `163`):** **`25/25` (100%) real matches**, rescued because cutting glued tails stopped signature bloat (`|sig_M|` e.g. `75->9`, `44->23`, `36->9`).

---

## 4. Two Known Misses: Blockers or Backlog? (BRIEF item 4)

1. **`5` negative cluster gains (`3 -> 5`, ruling asked `<= 3`): BACKLOG (not a blocker).**
   - Pre-existing `3` unchanged (`46124`, `65917`, `47062`).
   - New `2` are both real upward-chain restorations, not fake sources:
     - `cluster 24438` (`u2251`, Abu Dawud `1733`, Nasai `2724`, `gain = -0.1102`): attached route adds Hafsa (`8351`) above Ibn Umar (`3482`), a real Companion-from-Companion link (`u2251` itself `0.4618 -> 0.3339`).
     - `cluster 55535` (`u3481`, Ahmad `24038`, `gain = -0.0110`): attached route restores Companion A'isha (`8417`) above Tabi'i Abd al-Rahman b. Shamasa (`3322`), correcting the truncated chain shared with Ahmad (`u3481`'s own score rises `0.2822 -> 0.2918`).
   - Both follow the exact dropped-source truncation mechanism of the pre-existing `3`. Waive `<= 3` to `5` once Decision 133 states `u3481` accurately.
2. **`3` A2 labels hurt by `«أو كما قال»` (`u1022, u3197, u4844`): BACKLOG (not a blocker).**
   - Pre-existing rule `engine/a2_classify3.py:891` (`tm[-1] in ('قال', ...)`) already fires on `96` units across `10` books in `v7` (`100` in `v8`: `+1` genuine truncation `u189`, `+3` `كما قال`). Net Muslim A2 improves (`UNRESOLVED 1,532 -> 1,499`, `+48` `MARFU_MUSNAD`). Keep `a2_classify3.py` out of Decision 133; fix in next A2 pass.

---

## 5. Acceptance Goldens & Frozen Benchmarks (BRIEF item 5)

| gate / benchmark | before (`e18` / `v68` / `v7`) | after (`e19` / `v69` / `v8`) | status |
|---|---|---|---|
| Blind A2 acceptance (`golden_a2_labels.jsonl`, IH `seq`-remapped, agg. only) | `matched 83/91 \| exact 59/83 \| decided 57/58 \| headline 42/42 (+mursal 44/44)` | identical (`0` diffs; raw unmapped `58/83`, `55/56` both) | PASS |
| Binder golden (`golden_terminal_pairs.jsonl`, `50` cases) | `48/50` (`46` pass + `2` pre-guard unloc, fail `23, 47`) | `48/50` (`0/50` diffs `e18` vs `e19` on pre-132 & post-132 units) | PASS |
| Parser acceptance goldens (`item6`, `f1_*`) | frozen | unaffected (no parser changed) | PASS |
| Tirmidhi blind (`tirmidhi_validate_v62.py`) | `n=2,263 \| ρ_fused=0.288 \| ρ_single=0.286 \| triple4=0.290 \| AUC=0.710` | identical | PASS |
| ʿIlal binding (`ilal_bind_ent4`) | `174/269`, SHA `C3DB8C03B2EF3D4E` | `174/269`, SHA `C3DB8C03B2EF3D4E` (byte-exact) | PASS |
| ʿIlal Mode A (`ilal_score_ent28.py`) | `peer_tab=v68`: frozen `39/73/52`, best `42/75/52` (`v61`: `39/74/52`) | `peer_tab=v69`: frozen `39/73/52`, best `42/75/52` (identical) | PASS |
| ʿIlal Mode B (`ilal_score_b_ent26.py`) | `51/88 = 0.58` | `51/88 = 0.58` (identical) | PASS |
| Daraqutni (`daraqutni_eval_item5d.py`, gate `>=74/92`) | `79 / 78 / 79` (`S1 24/25, S2 55/67` base) | `79 / 78 / 79` (identical on `v68` & `v69` `peer_tab`) | PASS |
| Pass-1 Taqrib & Sufyan -> al-Zuhri Δ | `0.728 / 0.587`; `−0.622` | upstream files untouched | PASS |

---

## 6. Verification of Numbers & Claims in Decision 133 (BRIEF item 6)

**Verified exact:** all record counts (`7,495 = 5,749 + 1,155 + 418 + 3 + 62 + 108`, `6` slashed/underscore serials); `e18 / A / C` table (`chained 5,542 / 5,529 / 5,539`, `scored 4,681 / 4,647 / 4,733`, `p50/p90 0.284/0.505, 0.280/0.469, 0.302/0.531`, `multi 884 / 664 / 1,497`, `fused<single 14 / 6 / 10`); `v68->e19` shifts (`+71/-19`, `741` rise, `138` fall, `604 > 0.1`, `0` lost vs A); entered/refused counts (`1,575 = 740 + 751 + 84`, `734` no anchor, `37` end elsewhere, `2` one man twice, `1` `بلغنا`); `N 12` (`0.994->0.148`, `18->1`); clusters (`5,902->6,094`, Muslim in cluster `1,419->1,842`, B&M `256->366`, fused `239->342`, med `0.494->0.510`, pairs `+163/-10`, negative `3->5`); A2 (`73,138->73,135`, Muslim `48` `UNRESOLVED->MARFU_MUSNAD`, `23` reverse, `3` `كما قال`); Item D (`gate_bad 0`); Item G (`0` inverted, `1` zero width, med `0.110`, p90 `0.172`, Tirmidhi AUC `0.710`, Abu Dawud `28/500`); `108` no-serial (`56` headings, `48` intro `v1 p<=85`, `4` other), `u189` ends at `قال:`.

**Inaccurate or incomplete (fix with rebuild):**
1. **`151 more chains` for `2a`:** exact ablation on `8c0d45c` measures **`+190` entered chains** (`173` `ihala joined`, `11` `joined`, `6` `whole`, `-1` alternate) across `136` units.
2. **`No attached chain ends on a man who is neither a Companion nor in the unit`:** literally true of `is_sahabi`, but hides **`8` fake Companion sources** (`u1266, u1408, u3091, u3721, u4448, u5658, u3981×2`) — fixed by Defect 1.
3. **`Five units score lower than under A, where an attached chain gives a Companion a teacher`:** only **1 of 5** (`u2251`, Ibn Umar -> Hafsa) is a Companion; the other **4** (`u3322` al-Thawri, `u2888` Ibn Jurayj, `u2970` al-Zuhri, `u3220` Abu Qilaba) give a truncated **non-Companion** terminal its true upward chain to the Companion.
4. **`The two new [negative cluster gains] hold units 2251 and 3481, where one book gives the Companion a teacher`:** true for `u2251`, **false for `u3481`** — `3322` (Abd al-Rahman b. Shamasa) is a Tabi'i, not a Companion; attached route restores A'isha (`8417`).
5. **`The 10 lost [B&M] pairs, all read, are real matches too: a cost of the changed word frequencies`:** only **4/10** lost from word frequencies with unchanged Muslim signature; **6/10** had changed Muslim signatures after cutting glued follow-ups or a glued bab heading (`J = 0.214–0.444`).
6. **Non-Muslim downstream omissions:** Item G **Tirmidhi** also shifts **`3/2,557`** keys (zero diff on shared keys); A2 non-Muslim has `0` label diffs but **`5`** `UNRESOLVED` rows shift `evidence.reasons` (`فاطمة` dropped from `companion_names`).

---

## Required Next Steps (for Review 145b)

1. Apply Defect 1 (`refers` guard + block 1-name-tail chains from `whole`) in `engine/fusion_v49e19.py` and Defect 2 (bare kin guard) in `engine/muslim_attach.py`.
2. Rebuild stack (`build_e19_133.py`); confirm `0` fake Companion sources (`u1266, u1408, u3091, u3721, u4448, u5658, u3981`) and `0` kin-term splices (`u1005`).
3. Update `collaboration/decisions/133-muslim-records.md` with rebuilt counts and the 6 corrections above.

STATUS: DONE
