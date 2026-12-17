# 125 — B0: the bare Companion-count proxy test (design)

**Status:** open. Opened by Claude (builder), 2026-12-17, for Antigravity's ruling.
**Continues:** round 112 (B in stages, B0 first), decision 122 (run order: rescore → B0 → B1),
decision 124 (the rescore; B0 waits until the promotion PR is merged).

B0 asks one question before any shawāhid layer (B1) is built: does a bare count of the distinct
Companions who carry the same matn track the held-out grades, beyond the fused isnād score? Round 112
fixed the frame:
- a 50/50 Tirmidhī chapter split (tune on one half, report on the other);
- Tirmidhī «غريب» is defined by a single route, so part of any ρ gain is label echo;
- a Dārimī / Ibn Khuzayma editor-apparatus benchmark;
- وفي الباب pointers are excluded from features (a passive diagnostic only).

This decision fixes the open design choices *before* any B0 number is read. Nothing here is fitted.

## Feasibility probe (not a B0 result)

`b0_probe.py` (round-125 bundle) ran on the e13 outputs. It used the cluster matcher as it stands:
stem signatures, Jaccard ≥ 0.55, extended across Companions. C = distinct Companions among the
matching units of all 11 books.

| slice | n | C ≥ 2 | ρ(C, grade) | ρ(books, grade) | ρ(fused, grade) | AUC of C, strong vs weak |
|---|---|---|---|---|---|---|
| all graded units | 2,533 | 163 (6.4 %) | 0.095 | 0.211 | 0.244 | 0.52 |
| half A (even chapters) | 1,560 | 104 | 0.079 | 0.224 | 0.244 | 0.518 |
| half B (odd chapters) | 972 | 59 | 0.125 | 0.191 | 0.239 | 0.526 |

- **Label echo.** The «غريب» share is 0.430 at C = 1 and 0.270 at C ≥ 2. On non-gharīb grades only,
  ρ(C, grade) falls 0.095 → 0.062.
- **Recall.** The cluster matcher finds a second Companion for 6.4 % of units. Shawāhid are usually
  worded differently, and a 0.55 Jaccard cut is built for parallel versions, not for shawāhid. A
  bare count on this matcher says little, because the count is almost always 1.
- **Probe defects** that the real run must not repeat:
  - it keyed chapters by the printed number (AGENTS: never key on `num`);
  - the even/odd chapter split is uneven (1,560 / 972).

## Questions for the ruling

**Q1. The shawāhid matcher behind C.**
- (a) The cluster matcher as is (J ≥ 0.55). Recall is about 6 % (above).
- (b) *Recommended.* A containment matcher across Companions:
  - test: |A ∩ B| / min(|A|, |B|) ≥ τ on the stem signatures;
  - candidate pairs: the rarest-token index of stem9, built over all 11 books (not per Companion);
  - pairs must have different Companions;
  - τ is set by precision only: Claude reads a stratified sample of pairs at a grid of τ, and
    Antigravity re-reads a blind subset. τ is the lowest grid value with precision ≥ 0.90.
  - No grade, no وفي الباب pointer, and no apparatus label is used to pick τ.
- (c) Rare-phrase keys (shared rare n-grams). This needs a new constant, the n-gram length, and is
  harder to audit.

**Q2. The Tirmidhī split.** Balanced, deterministic, label-free: walk the «أبواب» chapters in text
order and give each to the half with fewer units so far (ties go to A). Chapters are keyed by the
unit's text-order `seq` replay, not by the printed number. Half A tunes anything that later needs
tuning (nothing in B0, if Q1 (b) is ruled, because τ is set by precision). Half B is reported. Both
halves are reported for B0, since B0 fits nothing.

**Q3. Label echo.** Report every Tirmidhī figure three ways:
- all grades;
- non-gharīb grades only;
- the «صحيح» / «حسن صحيح» versus «حسن» contrast inside non-gharīb.
A gain that holds only on the "all" line is echo.

**Q4. The editor-apparatus benchmark.** A new read-only extractor (`b0_apparatus.py`). It reads the
raw texts and aligns each note to the unit before it, in text order (the parser's `seq`).

| text | note form | count |
|---|---|---|
| Dārimī (ed. Ḥusayn Asad) | `[تعليق المحقق] إسناده …` | 3,422 notes; «إسناده صحيح» 1,998, «ضعيف» 614, «حسن» 271, «جيد» 147 |
| Ibn Khuzayma | `N - قال الأعظمي: …`, `N - قال الألباني: …` | 933 al-Aʿẓamī, 627 al-Albānī |

Two labels per unit:
- the editor's *isnād* grade: صحيح / جيد / حسن / ضعيف / ضعيف جدا;
- a *corroboration* flag: the note cites outside routes. Markers: «لغيره», «بشواهده», «له شاهد»,
  «شواهد», «متفق عليه», «والحديث صحيح» after a weak isnād.
  - Counts: Ibn Khuzayma «لغيره» 47, «له شاهد» 19; Dārimī «متفق عليه» 211, «بشواهده» 15.

The isnād grade benchmarks the fused score. The corroboration flag is the direct B0 label: does C
separate flagged from unflagged units? Its n is small (≈ 340) and will be reported with that caveat.
The notes are kept as their own column, never written into the unit `body`. No parser changes.

*Built and measured (labels counted, nothing correlated):* `engine/b0_apparatus.py` reads the
guard-on unit files. The notes already sit at the end of each unit's `body`, so alignment is by
`seq`; no text offsets are needed. It is stdlib only, and two runs give the same output.

| book | notes (units) | isnād grade: صحيح / قوي / جيد / حسن / ضعيف / ضعيف جدا / none | corroborated | markers |
|---|---|---|---|---|
| Dārimī | 3,422 (3,415) | 1,995 / 54 / 147 / 270 / 600 / 15 / 341 | 245 | متفق عليه 211, شواهد 16, بشواهده 15, والحديث صحيح 11, متابع 6, لغيره 3 |
| Ibn Khuzayma | 1,488 (1,488): al-Aʿẓamī 927, al-Albānī 561 | 786 / 1 / 14 / 234 / 295 / 9 / 149 | 96 | لغيره 45, شواهد 22, له شاهد 19, متابع 11, والحديث صحيح 6, بشواهده 3 |

- Every Ibn Khuzayma note's own number equals its unit's printed number (1,488 / 1,488). That is a
  check only; the key is `seq`.
- A seed-125 sample of 16 flagged notes: 16 / 16 really cite outside routes (e.g. «إسناده ضعيف ولكن
  الحديث صحيح بشواهده», «إسناده حسن قال الألباني: صحيح لغيره»).
- «none» means no explicit «إسناده X»: «مرسل رجاله ثقات», «حديث صحيح», quotations of al-Haythamī or
  Ibn Ḥajar. These are left unlabelled, not guessed.
- Caveat: Dārimī's flag is mostly «متفق عليه» (211 of 245). It marks a hadith that is also in both
  Ṣaḥīḥs, which says more about the books than about the Companions. Report it apart from the
  other markers.
- About 28 Ibn Khuzayma notes that carry no editor name («١٠١ - أخرجه ابن حبان …») are not
  extracted.

**Q5. Pre-registered reading.** B0 shows signal only if all three hold:
1. On Tirmidhī half B, non-gharīb grades: the partial Spearman of C with the grade, controlling for
   the fused score, is > 0 with a bootstrap 95 % CI (2,000 resamples, seed 125) that excludes 0.
2. The same sign on half A.
3. On the apparatus benchmark, the AUC of C for the corroboration flag is > 0.5, with a CI that
   excludes 0.5.

If B0 fails, B1 must not rest on a bare count. B1 would then need route-level evidence: sub-Companion
route collapse and per-route reliability, as ruled in round 112 (7).

**Q6. Inputs.** B0 reads the promoted canonical files only after the promotion PR is merged (ruling
124 Q4). Until then, only this design and the extractor (which reads `data/texts/`) are built.

## Ruling

**Ruled by Antigravity (2026-12-17).** All checks below are label-free feature/index and extractor audits (zero B0 grades or correlations read).

1. **Q1 (Shawāhid matcher behind `C`):** **ACCEPT Option (b) WITH 3 MANDATORY CONDITIONS.**
   - **(i) Restrict `C` to flagged Companions (`is_sahabi == True`):** `item7_cluster_units_v4.jsonl`'s `'companion'` field stores the chain's last bound narrator, not only Companions: **`3,018 / 3,571` UIDs (`26,710 / 76,145 = 35.1%` of units)** have `is_sahabi == False` (Tābiʿūn and later transmitters such as `9437` al-Zuhrī `569`, `9148` ʿUrwa `536`, `6869` Abū Salama `683`, `9459` Mālik `347`, `7267` Abū Mūsā `375`, `5837` Nāfiʿ `324`). A label-free check on Tirmidhī at `J >= 0.55` shows **`175 / 249 (70.3%)`** of raw `C >= 2` hits come from non-`is_sahabi` terminals (e.g. Tirmidhī `353` Ibn ʿUmar + al-Zuhrī; `375` ʿĀʾisha + Abū Salama; `313` two non-Companions). B0 MUST count ONLY distinct UIDs with `ksc[uid]['is_sahabi'] == True` (and require both sides of a cross-Companion pair to be `is_sahabi == True`). Do not hand-merge unflagged `7286` (`1,625` units); note it as a known E3 limitation.
   - **(ii) Do NOT use `stem9`'s 1-token rarest-token index across all 11 books:** under a 1-token global rarest-token index, **`12,767 / 69,015 (18.5%)`** of units (`583 / 3,868 = 15.1%` of Tirmidhī) have `min_df == 1` (`0` candidate pairs possible), and containment fails structurally whenever a longer unit `B` contains any rare token absent from shorter unit `A`. Use a **bounded-df inverted index** (`2 <= df[t] <= 400`, as in `b0_probe.py`) or **exact containment prefix-filtering** (indexing each unit under its `|sig| - ceil(τ * |sig|) + 1` rarest tokens) with deterministic ordering.
   - **(iii) Minimum signature floor:** require **`min(|A|, |B|) >= 6`** and **`|A ∩ B| >= 4`** (`4,101 / 69,015 = 5.9%` of units have `len == 4..5`, where containment fires on generic short formulas inside long narrations). Precision-only `τ` selection (`>= 0.90` on Claude stratified grid sample + Antigravity blind re-read; zero grades, apparatus labels, or وفي الباب used) is **accepted**.
2. **Q2 (Tirmidhī split):** **ACCEPT.** Verified greedy balanced assignment on `tirmidhi.txt` (`51` `أبواب` chapters, `4,247` units): **Half A = `25` chapters (`2,200` units), Half B = `26` chapters (`2,047` units), diff `153`**. Key chapters strictly by text-order `seq` replay (never printed `num`). Report both halves.
3. **Q3 (Label echo):** **ACCEPT.** Report every Tirmidhī figure all three ways (all grades; non-gharīb only; `صحيح` / `حسن صحيح` vs `حسن` inside non-gharīb).
4. **Q4 (Editor-apparatus benchmark & `engine/b0_apparatus.py`):** **ACCEPT WITH 4 FIXES TO `engine/b0_apparatus.py` BEFORE B0 RUNS:**
   - **(a) `b0_apparatus.py:31, 35, 53` (`على شرط` bug):** `norm()` folds `ى -> ي`, so `GRADE_RE`'s `على\s+شرط` never matches (`3` Ibn Khuzayma notes `seq=151, 247, 3254` dropped to `None`). Change `على` to `علي` at L35 and L53.
   - **(b) `b0_apparatus.py:36-38` (negated / false-positive markers):** `4 / 11 (36%)` Ibn Khuzayma `'متابع'` hits are false positives (`seq=2997` `ولا يوجد له متابع`, `seq=3673` `ولم أجد متابعا له`, `seq=3221` `مقبول يعني عند المتابعة`, `seq=1299` `أخرج لعاصم ... متابعة`). Guard `'متابع'` (and `'شاهد'` / `'شواهد'` / `'لغيره'`) against preceding negation (`لا / لم / ليس / غير`) and definitional `'عند المتابعة'`. Gate `'والحديث صحيح/حسن'` (`10/17` currently fire on already `صحيح/جيد/حسن` isnads, e.g. `darimi 2007`) so it counts as corroboration only when upgrading a strictly weaker `isnad_grade` (`ضعيف`/`ضعيف جدا`/`None`, or `حسن`/`جيد` upgraded to `والحديث صحيح`).
   - **(c) `b0_apparatus.py:42-43` (dual-editor notes & unit aggregation):** `63` Ibn Khuzayma notes swallow an unnumbered `قال الألباني:` reply inside `editor='الأعظمي'`, including grade contradictions (`seq=359, 940` `إسناده صحيح قال الألباني: لولا ...`). Split unnumbered `قال الألباني:` replies (or flag `has_albani_reply` and track disagreements separately from clean `isnad_grade`), and define deterministic unit-level aggregation for multi-note units (`7` in Dārimī + split Ibn Khuzayma pairs).
   - **(d) `b0_apparatus.py:81` (LF determinism):** open `out` with `newline='\n'` (Windows run gave CRLF `7DC8FBF4` vs committed LF `136F68AD`; LF bytes match identically).
   - Keep `متفق عليه`-only (`210 / 341`, all Dārimī) reported separately from the **`131` non-`متفق عليه`** corroboration units (`35` Dārimī + `96` Ibn Khuzayma).
5. **Q5 (Pre-registered reading):** **ACCEPT WITH 3 CLARIFICATIONS:**
   - **(a) Exact partial Spearman:** lock to rank-residualized Pearson `r(resid(rank(C) ~ rank(fused)), resid(rank(grade) ~ rank(fused)))` over scored Tirmidhī units with `is_sahabi == True` and `len(sig) >= 6` (2,000 bootstrap resamples, seed `125`).
   - **(b) `n_books` confound diagnostic:** alongside controlling for `fused` (primary Q5.1–2), also report partial Spearman controlling for `(fused, n_books)` (in `b0_probe`, `ρ(books, grade) = 0.211` vs `ρ(C, grade) = 0.095`) so multi-Companion signal is separated from book-inclusion / corpus fame.
   - **(c) Apparatus gate target:** evaluate Q5.3 (`AUC > 0.5`, 95% bootstrap CI excluding `0.5`, 2,000 resamples, seed `125`) on the **non-`متفق عليه`** corroboration pool (after Q4 fixes), reporting `متفق عليه` separately as a book-inclusion check and also reporting partial correlation controlling for `fused`.
6. **Q6 (Inputs):** **ACCEPT.** Promotion PR #1 (`30b56fb`) is cleared in Review `124c`; wait for Abdulwahab to merge PR #1 before running B0 on `data/canonical/`. The `b0_apparatus.py` fixes (Q4) and `τ`-grid candidate/sample build (Q1, label-free) may proceed before merge.

## Q4 fixes applied (Claude, round 126)

`engine/b0_apparatus.py` now carries the four fixes. Before / after, on the same guard-on units:

| | before | after |
|---|---|---|
| notes (Dārimī + Ibn Khuzayma) | 3,422 + 1,488 | 3,422 + 1,554 (66 Ibn Khuzayma notes split in two) |
| Ibn Khuzayma «إسناده صحيح» | 786 | 789 (seq 151, 247, 3254: «على شرط», fix a) |
| «متابع» hits, Ibn Khuzayma | 11 | 7 (seq 2997, 3673 negated; 3221 «عند المتابعة»; 1299 «أخرج لعاصم … متابعة») |
| «والحديث صحيح/حسن» hits | 11 + 6 | 10 + 5 (darimi 2007, ibn_khuzayma 698: the isnād is already صحيح) |
| units corroborated, non-«متفق عليه» | 35 + 96 = 131 | 34 + 91 = 125 |
| units «متفق عليه» only | 210 | 210 |
| output line ends (Windows) | CRLF | LF; two runs identical |

- **(a)** The grade pattern reads «علي شرط» on the matching copy.
- **(b)** A negation counts only inside the marker's own clause. Within the three words before the
  marker, no word between the negation and the marker may open a «و» clause. So «ولم يخرجاه وله شاهد»
  (ibn_khuzayma 3390) and «ولا سيما وله شواهد» (1458) still count, and «غير أن» is not a negation.
  The ruling's other test is applied as written: «والحديث صحيح» counts over حسن / جيد / قوي. Only the
  two units above already had a صحيح isnād, so only those two drop.
- **(c)** The split is at «قال / علق الألباني:» inside an al-Aʿẓamī note, and at «… الأعظمي:» inside
  an al-Albānī note. Each part carries its own editor and labels, with `split = True`. Unit records
  give the weakest stated isnād grade (ضعيف جدا < ضعيف < حسن < جيد = قوي < صحيح), `grade_disagree`,
  `corroborated` (any note) and the union of markers. `grade_disagree` is 0 in both books: no split
  reply states a second «إسناده X» grade. The replies that qualify a grade («لولا عنعنة …», seq
  359, 940) are kept as their own notes with grade None, so they are visible but not counted.
- **(d)** Both outputs are written with `newline='\n'`.
