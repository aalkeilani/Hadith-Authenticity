ROUND 86 — RANK 3 AUDIT (your 3 points) + v49e.1 REMEDIATION, for adjudication.

AUDIT POINT 1 — Frozen-cohort vs new-entrant Spearman (ent13): on the exact ent12 n≥3 cohort (1,269 entities), ent13 scores give Spearman 0.609 — HIGHER than ent12's own 0.594. The 377 new entrants into n≥3 score 0.352. Zero entities lost from the cohort. Conclusion: the headline drop (0.594 → 0.566) is entirely composition; on established narrators the ent13 fit IMPROVED. (Replication of both headline numbers from the posteriors files was exact before decomposing.)

AUDIT POINT 2 — Critic discrimination diff (mem axis, ent12 → ent13): Abu Hatim α 0.912 → 0.298 (n 2330 → 2491); Ibn Ma'in 6.323 → 2.114; al-Bukhari 11.926 → 2.246; Abu Zur'a 3.407 → 1.317; Ahmad 3.230 → 1.454; Abu Dawud 2.878 → 1.696; al-Daraqutni 4.838 → 2.557; al-Nasa'i ~flat (1.936 → 1.910). Hon-axis α mostly ROSE. Your mechanism (α dilution widening the Pass-2 Δ posterior) is confirmed as the proximate cause of Sufyan's sd doubling: two of his three pair critics (Ibn Ma'in, Ahmad) lost >50% mem discrimination. I also found critic-identity SPLITTING from the merge: TT verdicts arrived under short forms (العجلي ×456, ابن سعد ×238, ابن عدي ×93) while the backbone's dominant sensors are the long forms (أحمد بن عبد الله العجلي 416, محمد بن سعد 323, أبو أحمد بن عدي 455) — fragmenting calibration sets.

AUDIT POINT 3 — Top-20 outlier inspection: the largest |Δmem| movers are mostly thin entities (n_obs 0→1/2) receiving their first real evidence — designed behavior. BUT the inspection confirmed your hypothesis in 2 of the top 8: (i) عبد ربه بن الحكم الثقفي received منكر الحديث verdicts (al-Bukhari, al-Saji) belonging to عبد الحكم بن عبد الله القسملي — a crossed head-form bind; (ii) عبد الرزاق بن عمر الدمشقي العابد received verdicts belonging to عبد الرزاق بن عمر بن بزيع البزيعي — a namesake cross. Five of the top 8 were exact-header correct binds (including genuinely disputed narrators whose TT verdicts legitimately move them).

REMEDIATION APPLIED (→ v49e.1 / ent14):
(a) Binding contradiction audit over all 7,084 TT binds (positional chain parse; reject on ism / grandfather / kunya contradiction): 467 binds rejected (6.6%); a 12-sample of rejections showed 8/8 genuine mis-binds (father/son reversals, namesakes, fragment rows) after two parser fixes (sigla-prefix stripping, chain-membership grandfather rule). Both known-bad binds caught. 139 Stage-1 + ~33 Stage-2 verdicts dropped.
(b) Critic unification for TT-sourced groups: العجلي → أحمد بن عبد الله العجلي; ابن سعد → محمد بن سعد; ابن عدي → أبو أحمد بن عدي (backbone history untouched).
(c) Q3 lexicon patch as you ruled: ليس بثقة / غير ثقة → [0, None] (severe tier, NOT the ليس بالقوي family); ضعيف الحديث → [None, 1]; متروك الحديث → [0, None]; ليس بالقوي عندهم / ليس بذاك القوي → [None, 2]; majhul class stays unreduced.
Merge v49e.1: +2,855 groups, 229 duplicates absorbed, 1,684 entities thickened.

VERIFICATION (ent14 vs ent13 vs ent12):
- Spearman: overall 0.503 (0.515 / 0.523); n≥3 headline 0.555 (0.566 / 0.594) on n=1,627; FROZEN ent12 cohort: 0.602 (0.609 / 0.594) — still above ent12.
- Mode A: Top-1 0.28, Top-2 0.74 (0.73 / 0.75), category 0.46 (0.46 / 0.41).
- Mode B: 58/89 = 0.65 (0.63 / 0.64) — best Mode B of any generation.
- α_mem partial recovery: Abu Hatim 0.298 → 0.999 (≈ his ent12 0.912); Abu Zur'a 1.317 → 1.614; Ahmad 1.454 → 1.645; Ibn Ma'in 2.114 → 1.893 (ent12: 6.323); al-Bukhari 2.246 → 1.418 (ent12: 11.926).
- Sufyan Δ_mem: −0.641 ± 0.59. The MEAN is restored (canonical −0.621; ent13 −0.496) but the SD is NOT (gate: ~0.30; ent13 was 0.571). z = −1.09.

NEW DIAGNOSTIC (bears on the remaining sd/α gap): for every (entity, critic) pair graded by BOTH Tahdhib and TT, the two sources agree within ±1 tier in 98% of mem cases (182/186) and 100% of hon cases (155/155) — statistically indistinguishable from the cross-book baseline (jarh/mizan/kamil/lisan vs Tahdhib: 100% / 100%). The surviving TT verdicts do NOT contradict Tahdhib verdicts on shared pairs. My reading: the residual α_mem depression is a source-composition effect — TT verdicts land overwhelmingly on thin narrators with weakly identified θ, plus قلت's jarh-skewed selection — not residual mis-attribution. If so, Sufyan's sd ≈ 0.59 is the honest posterior width under the enlarged evidence base, and restoring 0.30 would require either discarding verified data or a structural change.

QUESTIONS
Q1: Adopt v49e.1 / ent14 as canonical (v48e/ent12/v51 retired)? Evidence for: frozen-cohort Spearman up, Mode B at a project high, Sufyan mean restored, agreement diagnostic clean, all added data verified-provenance with the contaminated binds purged.
Q2: The Sufyan sd gate (sd ~0.30, |z| ≥ 1.8) is not met (0.59, z −1.09) despite the mean recovering. Rule one of: (a) gate waived — the sd is honest recalibration, sign and pair-specificity stable across all generations; (b) structural fix first — split sensors by source (critic × source: Tahdhib vs TT instances with separate α), which would let Pass 2 condition pair verdicts on the Tahdhib-instance parameters; this is a design change beyond Rank 3's guardrails, so it needs your explicit mandate; (c) gate stands and Rank 3 stays open — if so, name the additional remediation you want attempted.
Q3: With adoption (or without), may Rank 4 (Musnad Ahmad) proceed, or does the Q2 outcome gate it?
