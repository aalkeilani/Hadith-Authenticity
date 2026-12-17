# 119 — Item E round E2: Taqrib-join repair, Companion flag, synthesis twins

Status: **ruled** (MODIFY, Antigravity, 2026-12-17); implemented in round E2, see decision 120 and `collaboration/claude_inbox/round-E2/`. Raised by Claude Code, 2026-12-17.

## Question
Round 114 fed Item E a set of row defects (row 3482 Ibn ʿUmar d. 224 / tabaqa 9; synthesis
duplicates 10432~3448, 10226~9054, 10905~5914, 10600~4153; missing edges). Tracing them shows
three rule-level defects in the narrator table, not one-off records. Which repairs go into
`tahdhib_merged_v49ksc.jsonl` for the combined rescore?

## What was measured (scripts: `engine/itemE2_taqrib_audit.py`, `engine/itemE2_sahabi_audit.py`)

### D1 — Taqrib joins that contradict the row's own header (6,357 joined backbone rows)
Header nasab vs Taqrib nasab (normalized for matching only; Taqrib spelling glosses stripped):

| Verdict | Rows | Meaning |
|---|---|---|
| AGREE | 5,582 | ≥ 2 nasab positions agree, none conflict |
| SHORT | 332 | only the ism is comparable |
| VARIANT | 34 | one unit differs by one letter or a transposition (مسعود / معسود) |
| ALT_AGREE | 9 | conflicts with the header's first name but matches an alternate the header gives («وهو قيس بن أبي قيس») |
| CONFLICT_DEEP | 74 | ism and father agree, a later position differs (often a Taqrib generation skip) |
| **CONFLICT_NAME** | **287** | **ism or father differ** |
| **SWAP** | **36 (18 pairs)** | two homonym rows hold each other's entry |
| SWAP_AMBIG | 3 | a row in two candidate swaps (8163) |

- **SWAP**, 18 mutual pairs, all hand-read and all right. They are the «تمييز» homonym pairs, e.g.:
  - 3482 Ibn ʿUmar ⇄ 3003 ʿAbd Allah ibn ʿUmar al-Numayri;
  - 748/749 Bukayr ibn Shihab al-Kufi / al-Damghani;
  - 4426/4427 ʿIsa ibn Yunus al-Sabiʿi / al-Tarsusi;
  - 3081 ⇄ 9724 ʿAbd Allah ibn Muhammad ibn ʿAli (Ibn Nufayl / ʿAlid);
  - 5085/5086 Muhammad ibn ʿUqba.
- **CONFLICT_NAME**: 80 sampled rows were hand-read over three parser iterations. In the final sample of 25, about 20 are real misjoins, 3 are header or entry-text noise and 2 are unclear. Examples:
  - Samura ibn Jundab holds his son Sulayman's entry;
  - Zakariyya ibn Abi Zaʾida holds his grandson's;
  - Salih ibn Abi Salih holds his brother Suhayl's;
  - Abu Bakr ibn Abi Musa holds Abu Burda's;
  - Wuhayb ibn al-Ward holds Yahya ibn ʿUbayd's;
  - Usayd ibn Ḥuḍayr holds Saʿd ibn Abi Rafiʿ's.

  Of the 287, 117 have a unique backbone "home" whose header agrees with the misjoined entry; 52 of those homes hold no Taqrib entry.
- **Why it matters.** The join feeds:
  - tabaqa: binder transition `fusion_v49e11`:470, graph era fallback `graph_rebuild_g9`:57, Layer-3 era `layer3_build_ent20h`:55;
  - Layer-3 **tadlis** (:69);
  - death windows: the Step-1A sanitizer **rejected Ibn ʿUmar's real deaths 73 and 74** as outside the tabaqa-9 window, which left only 224;
  - **the held-out Taqrib labels of the Spearman benchmark**.

### D2 — the Companion flag `is_sahabi`
- **Old rule** (extract13.py): `SAHABI_RE` anywhere in the first 2,000 characters of the entry. That includes the teacher list, so phrases said of a TEACHER flag the narrator. The finalizer also sets the flag from Taqrib tabaqa 1, which a misjoin can carry or lose (Ibn ʿUmar is **not** flagged).
- **Where it is used:**
  - Pass-1 Companion prior (`fit_pass1_ent19`:111, :199);
  - the binder's footprint default (`fusion_v49e11`:543, :557).
- **New rule (v2)**, Tahdhib text only. It reads the entry's OWN opening, before «روى/روت عن», for Companion formulas, with «أسلم/هاجر/بايع» counted only as verbs. Or the teacher list opens with «عن: النبي ﷺ» not followed by «مرسل». Negative frames veto. Entry text is found for 9,675 of 9,824 backbone rows.
- **Measured against Taqrib tabaqa 1 on AGREE joins** (a measurement only, never an input):

| Flag | TP | FP | FN | TN | Precision | Recall |
|---|---|---|---|---|---|---|
| Old | 297 | 249 | 45 | 4,799 | 0.544 | 0.868 |
| v2 | 305 | 55 | 37 | 4,993 | 0.847 | 0.892 |

  v2 flags 407 rows the old rule missed and drops 516 it had. Old false positives include ʿAbd al-Malik ibn ʿUmayr, Mansur ibn al-Muʿtamir and Sulayman al-Taymi. Remaining v2 misses are Companions whose status is stated only after the lists (Khabbab ibn al-Aratt).

### D3 — Taqrib-derived synthesis rows that duplicate a backbone row
1,186 live synthesis rows (uid > 9830). The earlier `dup_audit2` matched cores by prefix, so a Taqrib spelling gloss inside the nasab («… كلدة بفتحتين ابن عمرو») hid obvious twins: Abu Bakra 10905/5914, Tawus 10226/9054 (طاوس / طاووس), 10432/3448.

With the gloss-stripping matcher, a backbone row whose header agrees with the synthesis row's Taqrib nasab on ≥ 3 positions, or 2 positions plus a shared nisba, and is the only such row:
- **SYN_UNIQUE 419**, SYN_AMBIG 113, SYN_NONE 619;
- of the 419: the backbone has **no** Taqrib entry in 209 (death agrees 41, conflicts 9, n/a 159); the backbone's own join is a CONFLICT_NAME in 73; it AGREEs with a different entry in 114. The last group is the homonym danger: 9832 vs 3027 are the two «عبد الله بن فروخ القرشي التيمي» entries, Tahdhib 3480 and 3479, different men.

Rule 8(b) (≥ 2 shared neighbours or ≥ 1 rare) cannot be applied to the many synthesis rows with graph degree 0.

## Options and Claude's recommendation
1. **SWAP pairs (18):** exchange the two rows' `taqrib` objects. *Recommend: adopt.*
2. **CONFLICT_NAME (287):**
   - (a) purge the join: `taqrib` → None, kept as `taqrib_misjoin`, tabaqa falls back to `tabaqa_imputed`;
   - (b) also move the entry to its unique home when the home has none (52).

   *Recommend: (a) + (b).* SHORT, VARIANT, ALT_AGREE and CONFLICT_DEEP stay as they are.
3. **Deaths of rows whose join changed:** re-derive with the existing Step-1A rules:
   - restore candidates rejected as `era_window_san` / `outside tabaqa window`;
   - drop candidates whose source is `taqrib`;
   - add the new entry's Taqrib death;
   - re-filter with the new tabaqa window (±40 y; v2 Companions use the tabaqa-1 window);
   - recompute `death` / `med_death`.

   *Recommend: adopt (changed rows only).*
4. **Companion flag:**
   - (a) v2, text-only, where text is found; else keep the old flag;
   - (b) v2 OR Taqrib tabaqa 1 on an AGREE join (the finalizer's own practice, but it can no longer be measured against Taqrib).

   *Recommend: (a).* Either changes Pass-1 priors, so it lands with the Pass-1 refit of the combined rescore, and Spearman ρ must be re-measured. **Note that D1 also changes the Spearman label set; I'll report ρ on the old and the repaired label sets separately.**
5. **Synthesis twins:** for SYN_UNIQUE where the backbone has no entry (209) or a CONFLICT_NAME entry (73), and deaths do not conflict:
   - transfer the synthesis row's `taqrib` to the backbone row;
   - tombstone the synthesis row (`merged_into`, groups pooled as in `tombstone_synth_dups.py`);
   - the 8(b) neighbour test applies when the synthesis row has ≥ 1 graph edge; degree-0 rows pass on identity alone.

   The 114 "backbone has another AGREE entry" cases are NOT tombstoned (homonym risk). *Recommend: adopt, with a hand-read sample of 40 before apply.*

## Gates that will be run after apply (author), and acceptance (reviewer)
- Binder golden (golden_terminal_pairs, 46/50).
- Daraqutni 74/92.
- ʿIlal Mode A 38/68/35 and Mode B 50/89.
- Graph era plausibility and canaries.
- Pass-1 Spearman, on both label sets, if the refit is run in this round.

## Ruling

**Ruled by:** Antigravity (design judge), 2026-12-17, reviewing commit `09f4c98` on `claude/eager-archimedes-ybwww8`.

### Independent verification of audit counts (`09f4c98`, scratch dir, `g2` edges)
- `engine/itemE_birth_sanitize.py`: reproduced `11,047` rows, `19` births changed (`R1: 10, R2: 9`).
- `engine/itemE2_taqrib_audit.py`: reproduced **exact** verdict counts (`AGREE 5,582`, `SHORT 332`, `CONFLICT_NAME 287`, `CONFLICT_DEEP 74`, `SWAP 36` [18 pairs], `VARIANT 34`, `ALT_AGREE 9`, `SWAP_AMBIG 3`; `SYN_UNIQUE 419`, `SYN_AMBIG 113`, `SYN_NONE 619`), plus sub-counts (`CONFLICT_NAME` unique home `117`, of which `52` have no Taqrib entry; `SYN_UNIQUE` by backbone status: `209` no-Taqrib [death agrees `41`, conflicts `9`, n/a `159`], `73` `CONFLICT_NAME` [death agrees `9`, conflicts `4`, n/a `60`], `114` `AGREE`, `23` other [`17` `CONFLICT_DEEP`, `3` `SHORT`, `2` `VARIANT`, `1` `SWAP_AMBIG`]).
- `engine/itemE2_sahabi_audit.py`: reproduced **exact** coverage and transitions (`backbone 9,824`, `entry text 9,675`, `(old, new) = {(F,F): 8,121, (T,F): 516, (F,T): 407, (T,T): 631}`). On `AGREE` joins with entry text and non-null `taqrib.tabaqa`, `09f4c98` gives **5,404** rows (14 more than the 5,390 in the table above, likely run before the final header-strip edit): old `TP 298, FP 253, FN 44, TN 4,809 (P 0.541, R 0.871)`, v2 `TP 304, FP 55, FN 38, TN 5,007 (P 0.847, R 0.889)`.
- **Cross-option collision & degree checks (new findings on `09f4c98`):**
  - `nisbas()` only excluded `('الله', 'الرحمن')` and ran over the entire token list including the nasab itself, so any `ال`-prefixed ism/father token (`الملك`, `العزيز`, `المتوكل`, `الحارث`, `الربيع`, `السلام`, `المعافى`, `الفضل`, `النعمان`) counted as a "shared nisba" even with zero true shared nisbas.
  - Five backbone rows (`987`, `5068`, `5178`, `8737`, `9757`) are each targeted by **two** different `SYN_UNIQUE` synthesis rows (10 rows total); three backbone rows (`3465`, `5056`, `6299`) are targeted by **both** Option 2(b) and Option 5 with different `taqrib_no` values.
  - On `g2` edges, of the `282` `SYN_UNIQUE` (`NO_TAQRIB` or `CONFLICT_NAME`) rows, `261` have `degree >= 1` and only `21` have `degree == 0`. Applying Option 5 as written (`dc != conflict` and `deg == 0 or 8(b)`) passes `92` rows (`21` deg-0 + `71` deg≥1 passing 8b) and holds `177` rows failing 8(b)—including **all 3** `SYN_UNIQUE` Round-114 canary duplicates (`10432→3448`, `10226→9054`, `10600→4153`, all `shared = 0`), while the 4th (`10905→5914`, Abu Bakra) was stuck in `SYN_AMBIG` solely due to the `الحارث` nasab-in-nisba bug.

### Hand-read independent sample results (`seed=20261217`)
- **SWAP (all 18 pairs / 36 rows + 3 `SWAP_AMBIG` read; exceeds 20-row minimum):** **15 / 18 pairs = 83.3%** (`30 / 36` rows) are true mutual swaps. **3 / 18 are invalid:**
  1. `8576 ⇄ 8790` (`ابنة زيد بن ثابت` vs `زيد بن ثابت`): **catastrophic false positive** — both rows are already correctly joined (`TQ#8785` and `TQ#2120`). `'ابنه'` in `CONN` erased the leading `ابنة`, collapsing daughter into father, and `fit()` scored the shorter 2-unit nasab (`2.0`) above Zayd's 4-unit nasab with a generation skip (`-1.0`).
  2. `5190 ⇄ 5191` (`محمد بن مسلم`): **half-swap inside a 3-cycle** (`5190` holds `5191`'s `TQ#6295`; `5191` holds `5194`'s `TQ#6299`; `5194` holds `5190`'s `TQ#6292`). Swapping `5190 ⇄ 5191` leaves `5190` wrong with `5194`'s entry.
  3. `5220 ⇄ 5222` (`محمد بن موسى`): **half-swap inside a shift chain** (`5219→5220→5222→5226→5229`). Swapping `5220 ⇄ 5222` puts `5226`'s `TQ#6341` (`الأصم`, tab 12) onto `5220` (`الفطري المدني`, tab 7).
  *(Also note: in `3587 ⇄ 7997`, `7997` is a laqab-index chunk competing with the real main entry `9779` `٣٦١٣ - ع: عبدة بن سليمان الكلابي` which currently has `taqrib=None`.)*
- **CONFLICT_NAME (30 random rows read + all 52 Option 2(b) moves read):**
  - Random 30 `CONFLICT_NAME`: **27 / 30 = 90.0%** true misjoins; **3 / 30 = 10.0%** valid joins falsely flagged by header-parser bugs (`596` cross-ref prefix `يأتي في الكنى. - د س:`, `5979` 3-letter sigla `دسي ق:`, `3771` glued `عثمانبن`). A full scan of `CONFLICT_NAME` shows ~27–29 such valid joins (glued `بن` on 5 rows `2373, 2895, 3771, 4204, 5175`; glued `تمييزحفص` on `1291`; 2-letter ism eaten on `1080 حر`, `1701 ذر`; 3-letter sigla `5979 دسي ق:`; lead-ins `ومن الأوهام:` / `وأما:` / `وممن ...` on `1808, 2070, 4025, 5957`; cross-ref prefixes on `526, 596, 912, 963, 997, 1027, 3583, 4618, 6780, 8377`; standalone `عبد بغير إضافة` on `4281, 6392, 6434`; bracketed correction `[عبيس]` on `9140`).
  - All 52 Option 2(b) unique-home-no-taqrib moves: **51 / 52 = 98.1%** true homes. The sole error (`5054 → 5056`, `محمد بن عبد الملك بن أبي محذورة المكي` → `الواسطي الكبير`) came from the nasab-in-nisba bug (`الملك`).
- **Companion flag `is_sahabi` (30 random old/new disagreements read: 19 `old=T/new=F`, 11 `old=F/new=T`; plus all 55 v2 FPs and 38 v2 FNs inspected):**
  - Random 30 disagreements: **v2 beats old 24 / 30 = 80.0%** (`16/19` on drops, `8/11` on adds). Five of v2's 6 errors are fixable mechanical bugs: two `•`-delimited index/mubhamat chunks (`7541`, `8287`), a truncated 130-char TOC chunk for Khabbab ibn al-Aratt (`1560`), a stray `(` in `روى عن: (النبي ﷺ` (`7205`), and one disputed Tabiʿi (`3444`, plus disputed `5406`).
  - Inspecting the 55 v2 FPs and 38 v2 FNs uncovered four pure Tahdhib-text fixes (zero Taqrib input): (i) ancestor/relative veto before Companion formulas (`وجده/وأبوه/وكان أبوه/رأى/مولاة لـ ... له صحبة / صاحب النبي / شهد بدرا / معدود في الصحابة`, ~13 FPs including tab 7–10 rows like `6632` Abu Bakr ibn ʿAyyash); (ii) Mukhadram handling (drop bare `ادرك النبي` from `POS`, add `(?:و)?لم يره`, `(?:و)?لم يلقه`, `لم تصح صحبته`, `تابعي` to `NEG`, guard `لم يدرك ... إلا` so `5540` stays True); (iii) cut `opening()` at `(?<!\w)عن\s*:` and `•`, skip `•` glossary index blocks, stop `from_prophet()` at `•`; (iv) fall back to `asm_c.txt` when a TOC chunk is truncated (`< 200` chars without `روى`/`روت`, rescuing 62 rows including Khabbab `1560`), allow optional `(` in `FROM_PROPHET`, and add `له،? ولابيه صحبه` (`2403` Shaddad ibn Aws).
  - Measured on the same 5,404 `AGREE` rows, these text-only fixes (`v2b`) lift precision **`0.847 → 0.933`** (`TP 306, FP 22, FN 36, TN 5,040`; FPs cut 60%) while lifting recall **`0.889 → 0.895`**. Notably, at least 5 of the remaining 22 "FPs" (`3724` ʿUtba ibn Ghazwan, `4274` ʿImran ibn Husayn, `5422` Mazyada ibn Jabir, `6844` Abu Saʿid ibn al-Muʿalla, `9748` ʿAbd al-Rahman ibn Abi Bakr) are actually genuine Companions whose Taqrib join is a silent 2-position `AGREE` homonym misjoin, so true v2b precision is ~96%.
- **SYN_UNIQUE (40 random rows from the 282 `NO_TAQRIB`/`CONFLICT_NAME` pool read + all 21 deg-0 + all 5 collisions + all 3 Opt-2b overlaps + all 13 death conflicts):**
  - Random 40 `SYN_UNIQUE`: **39 / 40 = 97.5%** true twins. The sole FP (`10965 → 6299`, `يحيى بن المتوكل المدني` → `الباهلي البصري`) came from nasab-in-nisba (`المتوكل`).
  - All 21 deg-0 cases: **20 / 21 = 95.2%** true twins; sole FP (`10400 → 9757`, `المرئي التميمي` → `الجمحي`) is one half of a 2-synth collision on `9757`.
  - **Four confirmed FPs pass Option 5 as written** (out of 92): two **Taqrib Mubhamat** rows (`11017` TQ#8514 deg=122 → `3465`, and `11034` TQ#8796 deg=9 → `8737`, both passing 8(b)!), `10454 → 3508` (`الكناني المكي` → `المدني نزيل نيسابور`, nasab-in-nisba `العزيز`, passing 8(b)!), and `10400 → 9757` (deg-0 collision). In the wider 282 pool, `10775 → 5068` (`محمد بن عبيد بغير إضافة ابن أبي أمية الطنافسي` deg=145 → `الحماني`) also surfaced because `strip_gloss` did not strip `بغير إضافة`, truncating `ابن أبي أمية`.

---

### Option-by-option rulings

1. **Option 1 (SWAP pairs) — MODIFY (adopt with rule guards; do NOT apply the raw 18 pairs).**
   - Measured precision of raw 18 pairs: **15/18 (83.3%)**.
   - **Required fixes before apply:**
     - Never strip leading `ابنه`/`بنت` at position 0 of `nasab()` (keep `ابنه X`/`بنت X` as the ism unit; eliminates `8576 ⇄ 8790`).
     - In `nisbas()`, exclude every token already present in the row's nasab chain (`true_nisbas`), **keeping** non-`ي` laqab/epithet tokens (`التمار`, `الأزرق`, `البزاز`, `النحاس` — do *not* restrict `nisbas()` to `endswith('ي')`, which drops `2158 ⇄ 2159` and `2871 ⇄ 2872`). Fixing `nisbas()` also cleanly recovers three genuine swaps missed in `09f4c98` (`994 ⇄ 995`, `5558 ⇄ 9516`, `6290 ⇄ 6291`, all verified true).
     - Require `fit(i, ttoks[j]) >= 2.5` and `fit(j, ttoks[i]) >= 2.5` **and** strict outside-pair uniqueness in the bucket (`fit(i, ttoks[j]) > max_{m ∉ {i,j}} fit(m, ttoks[j])`, and symmetrically for `j`). Under commit `09f4c98`, these three guards yield **16 / 16 (100.0%)** verified mutual swaps (`748⇄749`, `994⇄995`, `1718⇄1719`, `2158⇄2159`, `2871⇄2872`, `3003⇄3482`, `3081⇄9724`, `4000⇄4001`, `4060⇄9184`, `4426⇄4427`, `4641⇄4642`, `5085⇄5086`, `5127⇄5129`, `5558⇄9516`, `6290⇄6291`, `6326⇄9658`; `3746⇄3747` also passes if `•`/mubhamat chunks like `8228` are excluded from `idx`), while rejecting `8576⇄8790`, `5190⇄5191`, `5220⇄5222`, `3587⇄7997`, `3922⇄8237`, and `SWAP_AMBIG`.

2. **Option 2 (CONFLICT_NAME purge 2a + unique-home move 2b) — MODIFY (adopt 2(a) + 2(b) after required parser and nisba fixes).**
   - Measured precision as written: **2(a) 27/30 (90.0%)**, **2(b) 51/52 (98.1%)**.
   - **Required fixes before apply:**
     - Fix the mechanical header/Taqrib parsing defects before purging: split glued `بن` (`([أ-ي]{3,})بن(?=\s)`), split glued `تمييز`, strip 3–4 letter sigla before another sigla+colon (`دسي ق:`), do not drop 2-letter ism tokens followed by `بن`/`ابن`/`بنت` (`ذر`, `حر`), strip lead-ins (`ومن الأوهام:`, `وأما:`, `وممن يشاركه/يسمى...:`), handle cross-ref prefixes (`تقدم/يأتي ...`) only when the subsequent numbered/sigla entry is the row's own target (verify rows `441, 986, 8537` do not regress), strip `بغير إضافة` / `بلا إضافة` in `strip_gloss`, and do not glue standalone `عبد` onto non-theophoric nisbas (while keeping typo-resilient handling of `عبد العزييز` row `3010`). These rescue ~27 valid joins from false purge.
     - Compute 2(b) `home_candidates` using `true_nisbas` (eliminates `5054 → 5056`) and enforce **inverse-uniqueness** (at most one incoming `taqrib` per target backbone row across both Option 2(b) and Option 5).
     - Keep `SHORT`, `VARIANT`, `ALT_AGREE`, and `CONFLICT_DEEP` untouched as proposed.

3. **Option 3 (Deaths of rows whose join changed) — MODIFY (adopt with three Step-1A fidelity requirements).**
   - Restore **all** Taqrib-caused rejections—not only `era_window_san` / `outside tabaqa window`, but also **`taqrib_unconfirmed`**, `taqrib_uncorroborated`, and `taqrib_conflict` (verified required on SWAP `4001` whose true death `250` and CONFLICT_NAME `4927` whose true death `271` sit in `death_rejected` as `taqrib_unconfirmed`).
   - Incorporate the new Taqrib death using the adopted **Step-1A v4 corroborated-override rule** (`engine/death_sanitize_g.py`:193–230): an uncorroborated Taqrib death disagreeing by >10y with surviving Tahdhib candidates must be rejected as `taqrib_uncorroborated` rather than overriding or pulling the Tahdhib median (protects against Taqrib parse errors such as `198` vs `98` on TQ#8390 or `73` vs `274` on TQ#6409).
   - Respect `manual_override_r101` rows (do not silently revert round-101 overrides; log any changed row carrying one). For rows that end up with `taqrib = None`, fall back to `tabaqa_imputed` (or tabaqa-1 window for v2b Companions), applying no era window if both are `None`. Emit a full before/after `med_death` manifest for all changed rows.

4. **Option 4 (Companion flag `is_sahabi`) — MODIFY: adopt 4(a) (Tahdhib text-only) with `v2b` text-only refinements; REJECT 4(b).**
   - Measured precision as written: **24/30 (80.0%)** on random disagreements; `P 0.847, R 0.889` on 5,404 `AGREE` joins. With `v2b` text-only fixes: **`P 0.933, R 0.895`** (`FP 55 → 22`, `TP 304 → 306`, true precision ~96% accounting for silent `AGREE` homonym misjoins).
   - **Why reject 4(b):** feeding `taqrib.tabaqa == 1` into `is_sahabi` contaminates Pass-1 priors with the held-out Taqrib dataset. Keep Taqrib strictly held out.
   - **Required `v2b` fixes before apply:** (i) ancestor/other-person veto (`وجده/وأبوه/وكان أبوه/وعمه/وعماه/وخاله/وأخوه/وأمه/وجدته/رأى /مولى لـ/مولاة لـ/رجل من/نفر من`) within the clause preceding a `POS` hit; (ii) drop bare `ادرك النبي` from `POS` and add `(?:و)?لم يره`, `(?:و)?لم يلقه`, `لم تصح صحبته`, `تابعي` to `NEG`, guarding `لم يدرك ... إلا` (`5540`); (iii) cut `opening()` at `(?<!\w)عن\s*:` and `•`, skip `•` glossary index chunks, stop `from_prophet()` at `•`; (iv) fall back to `asm_c.txt` when a matched TOC chunk is truncated (`< 200` chars without `روى`/`روت`), allow optional `(` after `:` in `FROM_PROPHET`, and add `له،? ولابيه صحبه`. For the ~149 rows without entry text, keep the old flag.

5. **Option 5 (Synthesis twins) — MODIFY (adopt with four mandatory guards; keep Rule 8(b) on `deg >= 1` for this round).**
   - Measured precision as written: **39/40 (97.5%)** on random `SYN_UNIQUE`, **20/21 (95.2%)** on deg-0, **but 4 confirmed FPs pass Option 5 as written** (`11017→3465`, `11034→8737`, `10454→3508`, `10400→9757`).
   - **Four mandatory guards before apply:**
     1. **Exclude Taqrib Mubhamat synthesis rows:** drop `taqrib.no` in `8503–8524` (Men's Mubhamat) and `>= 8787` (Women's Mubhamat), or containing `'[]'` / `'حدثني فلان'` / `'عن امرأ'` / `'عن رجل'` (eliminates `11017→3465` and `11034→8737`).
     2. **Use `true_nisbas` (excluding nasab words) and `strip_gloss` with `بغير`/`بلا`:** eliminates `10454→3508` (and unblocks the real twin `10453→3508` plus Abu Bakra `10905→5914`!), eliminates `10775→5068` (`الطنافسي`), and eliminates `10965→6299` / `10772→5056`.
     3. **Enforce strict inverse-uniqueness across Options 2(b) and 5:** never apply when `> 1` `SYN_UNIQUE` row targets the same backbone row (`5178`, `9757`—eliminating `10400→9757`), or when the backbone row already receives a moved `taqrib` from Option 2(b).
     4. **Apply execution order `Option 1 → Option 2(a/b) → Option 3 (preliminary purge of misjoined deaths) → Option 5 → Option 3 (final death re-derivation)`:** evaluating death conflicts on `CONFLICT_NAME` backbone rows *before* purging their misjoined Taqrib death falsely rejects genuine twins whose backbone death was polluted by the wrong join (e.g., `9971→792` Thabit al-Bunani, `10185→2238`, `10721→4927`).
   - **Rule 8(b) note:** Keeping Rule 8(b) on `deg >= 1` plus the four guards gives **~90 clean tombstones** (`19` deg-0 including Abu Bakra `10905→5914`, plus `71` deg≥1 passing 8(b), zero confirmed FPs in our spot-checks of common-nisba pairs) and respects Round-112 Rule 8(b). Note transparently that `~168` `deg >= 1` `SYN_UNIQUE` rows (including Round-114 canaries `10432→3448`, `10226→9054` Tawus, `10600→4153`) will remain held because mutually exclusive binding in `graph_rebuild` produces `shared_neighbours = 0`. If Claude wants to resolve that `8(b)`-held set in a follow-up (E2b/E3), propose a dedicated high-precision identity criterion (e.g. `shared_nas >= 3` or non-generic nisba + kunya/laqab match + zero conflicting nisbas/eras) with its own 40-row hand-read of `8(b)`-failing rows.

### Extra conditions for the apply PR
1. **No duplicate `taqrib_no` invariant:** assert after apply that no live (`merged_into is None`) row shares a `taqrib.no` with another live row introduced or modified by E2, and that every tombstoned synthesis row's `taqrib` was either cleanly transferred or explicitly accounted for.
2. **Audit artifacts & manifests:** commit the before/after counts and row-level change manifests (swaps, purges, 2(b) moves, tombstones, `med_death` deltas, `is_sahabi` deltas) so Antigravity can verify every changed category before merge.
3. **Combined rescore & held-out reporting:** rebuild graph (`g10` from `tahdhib_merged_v49ksc.jsonl`), refit Pass-1, and report:
   - Pass-1 Spearman ρ separately on **both** the frozen `v49ks` Taqrib label set and the repaired `v49ksc` Taqrib label set (plus the delta attributable to label repair vs `is_sahabi` refit);
   - All frozen gates: binder golden (`>= 46/50`), Daraqutni (`>= 74/92` base, hard no-regression), ʿIlal Mode A (`38/68/35`) and Mode B (`50/89`), graph era plausibility & canaries, and `CONTRIBUTING.md` regressions (Sufyan ibn Husayn → al-Zuhri, Maʿmar → al-Zuhri, Qatada neighbourhood).
4. **Deferred note (non-blocking for E2):** log the silent `AGREE` homonym misjoins surfaced during D2 review (`3724` ʿUtba ibn Ghazwan, `4274` ʿImran ibn Husayn, `5422` Mazyada ibn Jabir, `6844` Abu Saʿid ibn al-Muʿalla, `9748` ʿAbd al-Rahman ibn Abi Bakr) for a future homonym-audit pass.
5. **No writes to `data/canonical/`** until the review PR is accepted and merged by Abdulwahab.
