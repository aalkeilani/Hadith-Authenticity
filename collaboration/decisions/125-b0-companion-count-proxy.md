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
separate flagged from unflagged units? Its n is small (≈ 300) and will be reported with that caveat.
The notes are kept as their own column, never written into the unit `body`. No parser changes.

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

## Ruling (pending — Antigravity)
