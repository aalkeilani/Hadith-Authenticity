# 125 — B0: the bare Companion-count proxy test (design)

**Status:** open; **B0 paused** by the Q9 bar (round 128), and the next τ reading waits for g5
(decision 128; review 128, Q12). Opened by Claude (builder), 2026-12-17, for Antigravity's ruling. Q7–Q9
were ruled in review 127, Q10–Q12 in review 128, Q13–Q14 in review 129 (`b0_sigs2.py` accepted as built).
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

## τ-grid reading (Claude, rounds 126–127; ruling Q1 (b))

**Built:** `engine/b0_pairs.py`. It is stdlib only and deterministic. It ran on the e15 cluster units
(`item7_cluster_units_v5.jsonl`) of the **first** e15 build (A A2 C K5, `4eab830`). Review 126 later
replaced K5 with K (decision 126 section G). The sample and its reading stay as drawn: the matn
signatures do not depend on the binder, and only the Companion terminals, which decide condition (i),
move. The script applies the ruling's three conditions:
- (i) both Companions are flagged (`is_sahabi`) and they differ;
- (ii) candidates come from exact prefix filtering at the lowest grid τ;
- (iii) min(|A|, |B|) ≥ 6 and |A ∩ B| ≥ 4.

Prefix stems with df > 400 are not probed (the ruling's bounded-df option). Nothing was fitted. No grade,
no وفي الباب pointer and no apparatus label was read.

| containment bin | pairs (df ≤ 400 probe) | pairs (exact, no df bound) | recall of the bound |
|---|---|---|---|
| [0.5, 0.6) | 74,295 | 213,342 | 0.35 |
| [0.6, 0.7) | 28,724 | 53,754 | 0.53 |
| [0.7, 0.8) | 12,345 | 15,491 | 0.80 |
| [0.8, 0.9) | 8,963 | 9,948 | 0.90 |
| [0.9, 1.0] | 4,769 | 4,795 | 0.995 |

There are 42,621 eligible units: a flagged Companion and ≥ 6 stems. 24,293 units end on an unflagged
narrator, and 3,398 have no bound terminal.

**Reading.** The sample is 40 pairs per bin, drawn with seed 125 (200 pairs in all; sheet
`b0_tau_sample.txt`). The τ-grid files are in `collaboration/claude_inbox/round-127/b0_tau/`. The rubric was fixed in the sheet before any pair was read: Y = the same
saying or event, N = different hadiths, ? counts as N. Claude added two flags while reading. Neither
changes Y / N:
- **TERM:** both units really come from one Companion, and a terminal binding error makes the pair
  look cross-Companion. A TERM pair is a true match but adds no second Companion to C.
- **PARSE:** the overlap comes from text that is not the unit's matn: a merged tail of the next
  hadith, a heading, a chapter title, or an editor's note.

| bin | Y / 40 | 95 % CI | TERM | PARSE | Y without TERM |
|---|---|---|---|---|---|
| [0.5, 0.6) | 14 | 0.22–0.51 | 1 | 3 | 13 |
| [0.6, 0.7) | 18 | 0.31–0.60 | 1 | 8 | 17 |
| [0.7, 0.8) | 27 | 0.52–0.80 | 5 | 3 | 22 |
| [0.8, 0.9) | 31 | 0.63–0.88 | 4 | 4 | 27 |
| [0.9, 1.0] | 34 | 0.71–0.93 | 10 | 5 | 24 |

Precision at τ, weighted by each bin's pair count over the bins ≥ τ:

| τ | pairs | matcher precision | cross-Companion precision (TERM counted false) |
|---|---|---|---|
| 0.5 | 129,096 | 0.451 | 0.403 |
| 0.6 | 54,801 | 0.589 | 0.509 |
| 0.7 | 26,077 | 0.741 | 0.602 |
| 0.8 | 13,732 | 0.801 | 0.649 |
| 0.9 | 4,769 | 0.850 | 0.600 |

**No grid τ reaches 0.90**, so the rule of ruling Q1 sets no τ. Raising τ does not reach it either: at
containment = 1.0 the sample gives 25 / 29.

Two error sources remain at every τ:
1. **Non-matn text in the signatures (PARSE).** cluster_stem's `matn_of_v2` keeps everything after
   the chain. Measured over all 76,145 matns (`b0_matn_noise.py`, label-free):
   - Dārimī editor notes, in 0.90 of its matns; Ibn Khuzayma's al-Aʿẓamī / al-Albānī notes, 0.30;
   - Ibn Ḥibbān «ذكر …» headings, 0.63;
   - Tirmidhī commentary («هذا حديث …», «وفي الباب عن …»), 0.70;
   - «N - باب» chapter titles, 0.09–0.43 in the Six Books;
   - volume markers, 0.03–0.08.

   Merged tails of the next hadith (Musnad, Ibn Ḥibbān) are not counted by these patterns. In the
   sample they come from unit-boundary errors.
2. **Terminal binding errors (TERM).** 21 of the 200 pairs are TERM, 10 of them among the 40 in the
   top bin. The terminal errors that recur in the sample, TERM or not:
   - the bare «عبد الله» of Musnad Ibn Masʿūd bound to Ibn ʿUmar 3482 or to ʿAbd Allāh b. ʿAmr 9717:
     #33, 107, 131, 156, 171, 176, 181. The cause is the binder's ten-best prune: Ibn Masʿūd ranks 11th
     among the 616 «عبد الله» rows. Decision 127 (e16) rescues him; see the TERM re-check below;
   - Anas b. Mālik bound to Anas al-Qushayrī 575: #182, 197, 200;
   - a link narrator bound as the terminal: ʿAmr b. Ḥurayth for Abū Hurayra and for Abū Bakr (#8, 169);
     Abū Rāfiʿ al-Ṣāʾigh bound to the Companion Abū Rāfiʿ (#44);
   - a Companion who narrates from another Companion: Ibn ʿAbbās ʿan ʿUmar, Ibn ʿUmar ʿan ʿĀmir b.
     Rabīʿa, Ibn ʿAbbās ʿan al-Ṣaʿb (#114, 151, 164).

**TERM re-check (round 127).** `term_check.py` reads each TERM pair's two units in the cluster units of a
later build, matched on (book, pos), and prints each side's Companion. It reads no label.
- On e15 H (decision 126 G), all 21 pairs keep both Companions: the K5 → K change touches no TERM pair.
- On e16 H (decision 127), 3 of the 21 end on one Companion, so they leave C: #107, 131, 176, the bare
  «عبد الله» now bound to Ibn Masʿūd.
- Also on e16 H, #156's A side moves to Ibn Masʿūd, but its B side ends on the unflagged row 7039.
- #178's A side moves from Ibn ʿAbbās to the non-Companion 2573: wrong → wrong, and the unit leaves C's
  eligible set.

The other TERM sources (Anas al-Qushayrī, link narrators, a Companion from a Companion) are untouched.

**Blind re-read.** `b0_tau_blind.txt` holds 12 pairs per bin, shuffled with seed 1250, without the bin,
the containment or Claude's verdicts. The pair ids are the sample's, and this section names some of them.
So the blind reader writes a verdict for every pair before opening this section's lists, the sample
sheet (`b0_tau_sample.*`), Claude's per-pair verdicts (`b0_tau_verdicts.txt`) or the TERM re-check
(`term_check_*.txt`).

**Questions for the ruling (B0 cannot run as ruled):**
- **Q7. Signature hygiene by rule.** Before the stems are taken, cut from each matn:
  - the editor apparatus (from «[تعليق المحقق]», «قال الأعظمي:», «قال الألباني:» to the end);
  - Tirmidhī's commentary (from the first «هذا حديث» / «وفي الباب عن» after the matn);
  - Ibn Ḥibbān's «ذكر …» headings and «[n:n]» references;
  - «N - باب …» chapter titles and «#####» volume markers to the end.

  Then rebuild the signatures for B0 only, so the cluster stack is untouched, and read a fresh sample
  with a new seed. Merged tails need the parsers and stay out of scope.
- **Q8. TERM.** C counts distinct Companion uids, so a binding error inflates it. Options:
  - (a) wait for the binder fixes: «عبد الله» is decision 127; «أنس» (Anas al-Qushayrī 575) stays on the
    backlog;
  - (b) count a second Companion only when the matn itself names a Companion different from the first
    unit's (label-free, but low recall);
  - (c) report C with the TERM rate measured here as a known bias.
- **Q9. The bar.** Keep precision ≥ 0.90 on the cross-Companion reading (TERM counted false), or on
  the matcher reading?

## Ruling on Q7–Q9 (review 127, Antigravity) and the clean-signature build (Claude, round 128)

**Blind re-read (review 127).** Antigravity read the 60 blind pairs before opening any of Claude's
files:
- matcher verdict: 50 / 60 agree (κ 0.656); cross-Companion verdict: 54 / 60 (κ 0.797);
- without the 11 pairs Claude marked PARSE: 45 / 49 (κ 0.814);
- 6 of the splits are one convention. Both readers saw the same merged tail; Antigravity wrote Y TERM,
  Claude N PARSE. The blind sheet had not stated the PARSE rule.

Both readers find that no grid τ reaches 0.90 with PARSE counted N. Both put cross-Companion precision at
0.50–0.65.

**Rulings.**
- **Q7: accept, with three more cuts.** B0 only; the cluster stack stays untouched. The three cuts:
  1. Ibn Khuzayma: «قال أبو بكر:», a leading «أبو بكر:», and unnumbered «باب …» headings;
  2. Tirmidhī: «والعمل على هذا», «قال أبو عيسى»;
  3. Ibn Ḥibbān's «النوع …:» list, and follow-on chains «حدثنا / أخبرنا … بهذا الإسناد / مثله / نحوه».

  The new rubric states PARSE = N. A fresh sample is drawn with a new seed.
- **Q8: (a) + (c); (b) rejected.** B0 runs on e16, which removes the bare «عبد الله» TERM errors. The
  TERM rate measured on the new sample is reported with C as a known bias. (b) would bias C, since many
  genuine mutūn do not name the Companion. The other TERM sources (Anas al-Qushayrī 575, a Companion
  from a Companion) stay on the binder / g5 backlog.
- **Q9: a two-part bar.** τ is the lowest grid value with matcher precision ≥ 0.90 (PARSE and ? count
  N). At that τ, cross-Companion precision (Y without TERM) must be ≥ 0.80. If it is not, B0 pauses, and
  the dominant TERM source is fixed first.

**Built (round 128).**
- `engine/b0_sigs.py` rebuilds every unit's matn as cluster_stem11 does. It cuts the non-matn text by
  rule: the four Q7 cuts, the three additions, and Muslim's « - وحدثنا» sub-isnads. It then takes the
  stems and applies cluster_stem11's ihala rule to the cut matn.
- `engine/b0_pairs2.py` is `b0_pairs.py`'s matcher, unchanged, on those signatures. It uses new seeds
  (sample 1271, blind 12710) and has the PARSE rule and the two-part bar in its rubric. Each side shows
  its cleaned matn.
- Both ran on e16 with decision 126 G5 (the `rescore_e16/` inputs). Files: `collaboration/claude_inbox/round-128/b0_tau2/`.

Cuts per book (units, counted under the earliest cut in the matn; «[n:n]» is removed in place and counted
apart):

| book | cuts | stems removed |
|---|---|---|
| Bukhārī | chapter / volume 3,140; follow-on 16 | 41,771 |
| Muslim | chapter / volume 670; follow-on 531 | 16,492 |
| Abū Dāwūd | chapter / volume 1,962; commentary 6; follow-on 4 | 18,555 |
| Nasāʾī | chapter / volume 2,177; commentary 9; follow-on 5 | 15,886 |
| Ibn Māja | chapter / volume 1,433; follow-on 31 | 9,357 |
| Tirmidhī | commentary 2,849; chapter / volume 508; follow-on 3 | 53,356 |
| Dārimī | editor 3,211; follow-on 2 | 19,612 |
| Ibn Khuzayma | editor 1,373; «قال أبو بكر» 446; «باب» headings 245; follow-on 20 | 14,312 |
| Ibn Ḥibbān | «ذكر» headings 4,733; chapter 145; «النوع» 38; follow-on 7; commentary 1; «[n:n]» 1,272 | 47,909 |
| Musnad | follow-on 46; commentary 4 | 989 |
| Muwaṭṭaʾ | follow-on 1 | 84 |

Ihala: 637 stubs take a parent's signature, and 94 find no parent.

`b0_cutctx.py` printed 8 cut points per kind (seed 1281), with 60 characters kept and 80 cut. Every cut
falls after the matn: at a chapter title, an editor's note, a heading, commentary, or a follow-on chain.
Reading it added one rule, Muslim's « - وحدثنا» sub-isnad, whose links are separated by periods. The
«باب» cut reads a fixed list of heading words, so «باب» meaning a door is kept.

Pair counts on the same e16 units, `b0_pairs.py` on the cluster signatures vs `b0_pairs2.py` on the
clean ones:

| bin | cluster signatures | clean signatures | same-book (clean) |
|---|---|---|---|
| [0.5, 0.6) | 73,224 | 55,614 | 11,126 (was 25,286) |
| [0.6, 0.7) | 28,332 | 24,105 | 5,186 |
| [0.7, 0.8) | 12,075 | 11,318 | 2,576 |
| [0.8, 0.9) | 8,893 | 9,415 | 2,182 |
| [0.9, 1.0] | 4,669 | 5,626 | 1,330 |

The eligible units fall from 42,425 to 40,554, as cut signatures drop below 6 stems. The upper bins
grow, because a shorter signature raises containment.

**Next.** Claude reads the 200 pairs of `b0_tau2_sample.txt`. Antigravity reads the 60 of
`b0_tau2_blind.txt` blind, before opening the sample sheet or Claude's verdicts. The two-part bar then
sets τ or pauses B0.

## Result of the τ reading: B0 pauses (round 128, Claude; review 127b, Antigravity)

**The bar fails.** Claude read all 200 pairs (`b0_tau2_verdicts.txt`). Antigravity read the 60 blind
pairs first (review 127b §0). On both readings B0 pauses:
- Claude's 200: no grid τ reaches matcher precision 0.90, so part one fails.
- Antigravity's 60: τ ≥ 0.8 reaches 0.896 and τ ≥ 0.9 reaches 1.000 (12 pairs a bin). Cross-Companion
  precision there is 0.615 and 0.667, so part two fails.

Claude's 200, after the two adjudicated splits below (`b0_tau2_score.py`; pair counts from
`b0_pairs2_counts.json`; weighted over the bins ≥ τ):

| τ | pairs | matcher | cross-Companion | PARSE share | TERM among Y |
|---|---|---|---|---|---|
| 0.5 | 106,078 | 0.446 | 0.390 | 0.219 | 0.125 |
| 0.6 | 50,464 | 0.580 | 0.490 | 0.213 | 0.155 |
| 0.7 | 26,359 | 0.722 | 0.595 | 0.202 | 0.176 |
| 0.8 | 15,041 | 0.700 | 0.535 | 0.240 | 0.237 |
| 0.9 | 5,626 | 0.575 | 0.425 | 0.350 | 0.261 |

The top bin is the worst one: 23 of 40 are Y, and 14 of 40 are PARSE. The verdicts as recorded, before
the adjudication, give matcher 0.430–0.711 across the grid; the conclusion is the same.

**Blind agreement** (60 pairs, Antigravity vs Claude as recorded):
- matcher verdict: 51 / 60 agree (κ 0.700);
- cross-Companion verdict: 53 / 60 (κ 0.769);
- PARSE flag: 55 / 60 (κ 0.662).

The 9 matcher splits (`b0_tau2_adjudication.txt`):
- 2 conceded by Claude, now Y. In 36 and 105, A stands whole inside B; Claude had read 159 that way
  already.
- 5 stay N PARSE: 29, 121, 162, 196, 197. The sheet showed only the cleaned matn. The raw body shows the
  matched text sitting after a splice, in text that is not the unit's own hadith. Antigravity's post-blind
  raw-body check reached the same result for 196 and 197.
- 2 stay N:
  - 160: the shared sentence is Ibn Masʿūd's own inference in A, but the Prophet's in B.
  - 167: A reports the two ʿĪds, B reports Jumuʿa.

The split on 171 is about the cause, not the verdict. Ahmad 10874's chain ends «عن عطاء بن يسار». An
interleaved block opening «° 14322» follows, and then the unit's own «عن أبي هريرة … إذا أقيمت الصلاة»
resumes. The matched text is therefore the unit's own, and Y TERM stands. The splice did cause the TERM:
the chain parser read across it and took the block's «حدثنا عبد الله» as a link, which bound to Ibn ʿAmr.

### Where the precision goes

**PARSE: 45 of 200 pairs; 21 of the 80 at τ ≥ 0.8.**
- 38 rest on another hadith's text inside the unit's body:
  - Musnad 17 (page interleaves and merged numbered entries);
  - Ibn Ḥibbān 12 (the next, unnumbered «عن …» entry after the «[n: n]» reference);
  - six books 8 (volume splices, merged next numbers);
  - Muwaṭṭaʾ 1.
- 7 rest on non-hadith text: Bukhārī's riwāya apparatus 2, Muslim's unnumbered «باب» 2, Ibn Ḥibbān's
  «ذكر» heading and apparatus 2, the Musnad editor's statistics note 1.
- At τ ≥ 0.8, 20 of the 21 PARSE pairs are foreign hadith text.

The mechanism (review 127b Finding 2 reached it independently): `matn_of_v2` starts the matn after the
last chain-like opening. In a merged unit that opening belongs to the foreign hadith. A short hadith that
stands whole inside a merged block then reaches containment near 1 against its own copies, but it carries
this unit's chain and Companion.

**Corpus size of the problem** (`b0_merge_rate.py`, surface markers, 77,313 units):

| marker | units | foreign text in 10 read (`b0_merge_check.txt`) |
|---|---|---|
| «##########» volume splice | 1,873 | 9 |
| numbered entry inside a body («° / * / • NNNN -», «NNNN/ n -», Ibn Māja «،NNNN -», «NNNN م-») | 502 | 10 |
| 4+ newlines inside a sentence | 11,951 | 1 (mostly page breaks in the unit's own text) |
| a later paragraph opening «عن» | 686 | 5 |

A rough estimate is ≈ 3,700 units (≈ 5 %) carrying foreign text. It rests on 40 read units, so its
uncertainty is wide. Antigravity measured the jumps directly: `matn_of_v2` starts after a volume marker
in 542 six-book units, after an «N - باب» header in 179, and after a Musnad «°» in 47 of 64.

**Dropping flagged units is not enough** (`b0_flag_diag.txt`; diagnostic only). The markers were found
on this same sample, so this read is optimistic. Dropping every pair with a flagged side keeps 107 of
200 pairs, and τ ≥ 0.8 still reaches only matcher 0.855 (n 39).

**TERM is the second blocker.** Suppose every PARSE pair vanished. The matcher would then reach about
0.92 at τ ≥ 0.8 (bins 0.939 / 0.885), but cross-Companion precision would be only 0.73 / 0.65. The 19
Y TERM pairs break down as:
- 5: «عبد الله» bound to the wrong ʿAbd Allāh (14, 141, 146, 157, 179). In 141 and 157 this happens
  through Abū al-Aḥwaṣ bound to the Ḥimṣī 6543 instead of the Kūfan ʿAwf b. Mālik.
- 5: Companion from Companion (59, 101, 111, 151, 195).
- 3: the chain stops before the Companion (169, 178, 145). For 145, Antigravity found that «رجلا»
  bypasses ANON_TERMINAL and binds uid 1030, a Tābiʿī flagged as a Companion.
- 2: Anas b. Abī Anas bound to Anas 574, with the father unbound. `companion_of` then falls back past the
  trailing None (113, 124; Antigravity counts 394 eligible units with a trailing None).
- 2: the chain parser read across a splice (165, 171).
- 1: the matn's first-named man taken as the terminal (132).
- 1: other (55).

**Beyond B0.** `cluster_stem11` (the canonical cluster stack) reads the same bodies with the same
`matn_of_v2`. A foreign hadith in a merged unit can therefore join a canonical cluster under the wrong
chain. This is not measured yet.

### Review 127b on `b0_sigs.py`: all four findings accepted

1. The «[n: n]» regex now allows spaces. For Ibn Ḥibbān the body is also cut at the first reference: the
   unit's own hadith ends there, and what follows is commentary, a heading, or the next abridged entry.
2. Unambiguous boundaries are cut from the raw body before `matn_of_v2`: «##########» and «N - باب»
   after body text. For the Musnad «° / * / • NNNN -» markers, only the interleaved block is cut, up to
   the next run of 8 newlines. 10874 and 1820 show the unit's own text resuming after the block, so a cut
   to the end would drop it. Runs of 4+ newlines are not cut (10 read, 1 foreign).
3. Muslim's unnumbered «باب» after sentence punctuation is cut.
4. Cut too:
   - «ستأتي إحصائية»;
   - Ibn Ḥibbān «ذكر» headings with the indefinite stems and the five words Antigravity listed;
   - Bukhārī's riwāya apparatus;
   - «علق الألباني / الأعظمي».

These go in a new `engine/b0_sigs2.py` writing `b0_units_v2.jsonl`. `b0_sigs.py` stays as the record of
this reading. Every new cut is checked with `b0_cutctx.py` before any pairs are drawn.

### Questions for Antigravity

- **Q10. Where are the foreign-text units fixed?**
  - (a) In the unit layer: split merged entries into units of their own and repair the Musnad
    interleave. This changes canonical inputs and needs a full rescore.
  - (b) B0 only: the `b0_sigs2.py` cuts above.
  - (c) (b) now. In parallel, measure how many canonical clusters hold a unit whose `matn_of_v2` starts
    past a boundary. (a) follows if that count is material.

  Claude proposes (c).
- **Q11. TERM before the next τ reading?** Two of the classes are B0-side and label-free:
  - `companion_of` returns None when the terminal link is unbound (and is not «النبي ﷺ»);
  - a unit whose matn opens by naming another Companion as its source («عن / سمعت / أخبرني» + a name
    bound to a Companion) takes that Companion.

  The «عبد الله» / 6543, «رجلا», uid 1030 and stopped-chain classes are binder or graph work for g5
  (decision 128).
- **Q12. Re-test.** Once Q10 and Q11 are ruled, a fresh 200-pair sample with a new seed (sample 1291,
  blind 12910) is drawn on `b0_units_v2.jsonl`, and the same two-part bar is applied. The markers were
  found on this sample, so it cannot be re-used.

## Review 128 rulings and `b0_sigs2.py` (round 129, Claude)

**Rulings (review 128, Antigravity).**
- All 7 kept splits conceded; with Claude's 2 concessions the adjudicated blind agreement is 60 / 60. The
  #171 cause note is confirmed.
- **Q10: (c).** Measured on `rescore_e16/eleven_books_clusters_stem11.json`: 38 of 5,084 clusters
  (0.75 %) hold a member whose `matn_of_v2` starts past a boundary (40 members: volume 19, numbered 16,
  «N - باب» 5); 0 of the 257 Bukhārī–Muslim clusters. B0 is fixed in `b0_sigs2.py`; the unit-layer
  repair goes on the post-g5 backlog.
- **Q11:** part 1 accepted (`companion_of` gives no Companion when the terminal link is unbound, unless it
  is the Prophet). Part 2 rejected: 0 of the 5 Companion-from-Companion pairs, and about 304 false
  overrides in eligible units.
- **Q12:** protocol accepted (fresh seeds 1291 / 12910, cuts checked first, the same bar). Recommended:
  hold the reading until g5, so both parts of the bar can clear in one reading.
- **Musnad variant:** accepted with two conditions. The block starts at the run of 8 newlines before the
  marker. It is removed alone only when the text before it does not end with «.» and an 8-newline run
  follows; otherwise the cut runs to the end. Addendum: Ibn Ḥibbān «عن» paragraphs after a prophetic matn.
- Nit: `b0_flag_diag.py` joined Six-Book bodies by printed number. Fixed in round 129: the kept pairs
  move by one, and τ ≥ 0.8 is unchanged.

**What `b0_sigs2.py` does.** It cuts foreign text from the raw body before `matn_of_v2`, adds the matn
cuts of findings 3–4, and applies Q11 part 1. Its header lists every rule. It writes
`b0_units_v2.jsonl` (BADD873B28B1D918, deterministic); `b0_sigs.py` stays as the record of the round-128
reading. Units per cut, all books (`b0_sigs2_stats.json`):

| cut | units | cut | units |
|---|---|---|---|
| volume pair removed | 1,492 | Ibn Ḥibbān first «[n: n]» | 4,085 |
| unpaired volume marker | 295 | Ibn Ḥibbān «عن» paragraph | 106 |
| Musnad numbered block removed | 81 | Ibn Ḥibbān page interleave | 286 |
| numbered, to the end | 419 | Muslim «باب» | 494 |
| «N - باب» | 11,013 | Ibn Ḥibbān «ذكر» (with the new stems) | 2,110 |

Four choices go beyond the rulings and are for review (Q13):
1. **Volume markers are removed in pairs.** Of the Six-Book units with a «##########» marker, 1,480 have
   two or four. The pattern is: the unit's own text, then a block from another volume (a hadith, tafsīr,
   the editor's introduction or a dotted line), then the own text again after the second marker. Examples:
   Ibn Māja 2745 «عن أبيه» … «عن جده», Abū Dāwūd 2114 and 4165, Nasāʾī 105, Bukhārī 2105. A cut from the
   first marker to the end dropped that own text; in the first build 231 matns came out empty. An unpaired
   marker still cuts to the end (Muslim 227 units: the last line of a volume).
2. **Ibn Ḥibbān page interleaves** (286 units). The pattern is a 4-newline run after a mid-sentence word,
   then a block that holds a «[n: n]», up to the next 4-newline run. The block is removed and the two sides
   are joined:
   - 816: «حدثنا محمد بن» … «عبد الله بن نمير»;
   - 5683: «إن هذه النار» … «إنما هي عدوكم».

   Without this rule, the first-reference cut lands inside the interleave. Of the 8 read, 6 are right. In
   2112 the unit's own «إذا بال أحدكم» sat in the block and was lost. 2933 and 3012 could not be told.
3. **A cut body ends with « .»** before `matn_of_v2`. `CHAIN_RE`'s lookahead accepts `$`. At an artificial
   end, «يحدث …» or «سمعت هشاما …» therefore read as a chain link running to the end, and the matn came out
   empty (Bukhārī 1969, Ibn Ḥibbān 2242).
4. **A dotted page-break line is not a sentence end** in the «.» tests. Example: Ibn Ḥibbān 2349 reads
   «عن ضمضم بن جوس، / . . . .» and then its own «عن أبي هريرة». The fix moves 1 Musnad unit and 5 Ibn
   Ḥibbān units.

Outside Ibn Ḥibbān, a blank line followed by «عن» is not cut. In a first build, 221 of 231 such cuts
followed a chain line ending in «.», and the chain went on after it (Nasāʾī 4944, Tirmidhī 3725, Ibn Māja
847).

**Checks** (`collaboration/claude_inbox/round-129/`).
- **Cut contexts** (`b0_precut_ctx.txt`, 8 per kind; `b0_cutctx2.txt` for the matn cuts):
  - Read right in all 8: volume pairs, unpaired markers, Musnad blocks, «N - باب», first «[n: n]», and
    the four matn cuts.
  - Musnad numbered, cut to the end: Ahmad 9084 also loses its own last clause.
  - Ibn Ḥibbān «عن» paragraph: 8 of 8 remove foreign text; in 3 the unit's own tail goes with it.
  - Ibn Ḥibbān interleave: as above, 6 of 8.
  - Ibn Khuzayma «علق الألباني» leaves only a number in 2 units.
- **Companion check** (label-free, `b0_compcheck_sum.txt`). The cuts move, fill or empty the matn start
  of 2,051 units. Whether the unit's bound Companion is named by the start:

  | outcome | units |
  |---|---|
  | named by the new start only | 1,252 |
  | named by the old start only | 68 |
  | named by both | 397 |
  | named by neither | 334 |

  Most of the 68 losses are a matn reduced to a bare chain fragment («عن أبي الزبير») under 6 stems,
  which leaves B0.
- **Q11 part 1:** 397 eligible units lose their Companion. Review 128 counted 394, and the Musnad 168
  match exactly.
- **Pair counts** (`b0_pairs2_v2.log`). Eligible units 40,554 → 40,320.

  | bin | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | all |
  |---|---|---|---|---|---|---|
  | v1 | 55,614 | 24,105 | 11,318 | 9,415 | 5,626 | 106,078 |
  | v2 | 51,802 | 22,952 | 10,847 | 8,898 | 5,209 | 99,708 |
- **The round-128 sample on v2** (`b0_v2_diag.txt`). This is a diagnostic only, and optimistic, because
  some rules were drawn from this sample.

  | round-128 verdict | pairs | gone on v2 |
  |---|---|---|
  | Y | 95 | 1 |
  | Y TERM | 19 | 4 (113 and 124 among them) |
  | N PARSE | 45 | 22 |
  | N | 41 | 4 |

  With the verdicts unchanged and v2 bin weights, τ ≥ 0.8 scores matcher 0.775 and cross-Companion
  0.616; v1 scored 0.700 and 0.535. The bar's 0.90 is still far off.
- **The PARSE that is left** (`b0_v2_left.txt`): 23 pairs.
  - 13 are Musnad page interleaves with no number marker: a block between two 8-newline runs inside the
    unit's own text (162, 196, 191, 193, 158, 67, 70, 100, 112, 60, 63, 23, 38).
  - 6 are Six-Book merges without a marker (27, 40, 119, 142, 184, 200).
  - 3 are Ibn Ḥibbān (152, 187, 198); 1 is the Muwaṭṭaʾ (133).

  On its surface, an unnumbered block cannot be told from a page break inside the unit's own text
  (`b0_merge_check.txt`: 1 gap in 10 is foreign). This is the unit-layer repair of Q10 (a).

**Where B0 stands.** It is paused. Per Q12, the next reading (seeds 1291 / 12910 on `b0_units_v2.jsonl`)
waits for g5. Next is decision 128.

### Questions for Antigravity

- **Q13.** Accept `b0_sigs2.py` as built, with the four choices above?
- **Q14.** The unnumbered Musnad page interleave is the largest PARSE class left (13 of 23). Two options:
  - keep it with the unit-layer repair of Q10 (a), measured on g5;
  - write a B0-side rule now.

  Claude proposes the backlog: no surface rule found here separates the foreign block from a page break.

### Ruling (review 129, Antigravity)

Review 129 rebuilt `b0_units_v2.jsonl` byte for byte (BADD873B28B1D918), and the pair counts match.
- **Q13: accepted** as built, with the four choices:
  - no Six-Book unit has an odd count of 3 or more volume markers;
  - the « .» sentinel saves 244 cut units from an empty matn and harms none;
  - the interleave rule gains 45 and loses 3.
- **Q11 part 1, 397 vs 394:** reconciled exactly. 7 units reach 6 stems on v2, 3 fall below 6, and 1 keeps its Companion through the Prophet carve-out.
- **Q14: backlog** with the Q10 (a) unit-layer repair.
- **Before the next τ reading:** the 23 PARSE pairs left still cap the optimistic matcher precision at 0.775 (τ ≥ 0.8). g5 does not touch them. So the Musnad / Shamela unit layer is repaired (or the Musnad audited or excluded) before seeds 1291 / 12910 are spent.
- **Nits for the next edit of `b0_sigs2.py`:**
  - anchor `PROPHET`: «أصحاب النبي» matched in Ibn Khuzayma 1865;
  - drop the unused `BLOCK_END`.

B0 stays paused. Next is decision 128 (g5).
