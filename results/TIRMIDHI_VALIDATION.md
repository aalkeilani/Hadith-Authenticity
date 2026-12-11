# Blind validation vs al-Tirmidhi's own grades (Item 3, round 70)

Al-Tirmidhi grades most units in his Sunan explicitly
("هذا حديث حسن صحيح" and related forms). Those grades were never
used in any fitting, making them a blind external label set:
2,744 graded units, 2,029 of which also carry an engine score.

## Result
- Spearman correlation between his ordinal grade (0–5) and the
  engine's unit score: **rho = 0.077** (p = 0.0005). Against the
  best single chain: 0.074.
- The per-grade medians are correctly ordered — grade 0: 0.169,
  1: 0.168, 2: 0.188, 3: 0.190, 4: 0.206, 5: 0.223 — but the
  separation is small and the distributions overlap widely.
- On the subset of graded units belonging to cross-book matn
  clusters (n = 103), the cluster-fused score correlates at
  rho = 0.171 vs 0.090 for the best single chain — fusion helps,
  on a small sample.

## Honest reading
This is a weak validation, and it is recorded as one. Three
reasons, in likely order of importance: his grades fold in
textual (matn) considerations and attestation breadth that an
isnad-only unit score does not claim to measure (the cluster
score, which adds breadth, does better); his "gharib" is often
descriptive of a single chain rather than a judgment of weakness,
and a single strong chain scores well with the engine; and the
explicit-grade form almost never carries his negative judgments
(grade 0 has n = 8) — those live in commentary phrases
("we know it only from this route", "its isnad is not strong",
"not preserved", "there is disturbance in it"), which were
extracted but not mapped in this round.

## Correction (round 76, 2026-11-15)
The ρ = 0.077 above was computed against a fusion artifact whose posteriors were loaded positionally instead of by key (see FUSION.md round-76 addendum). Recomputed with the identical script, labels and grade mapping against the key-aligned fusion4 artifact (six_books_fused_v47.json): **ρ_fused = 0.061 (n=2,396, p=0.003); ρ_single = 0.081**. Per-grade fused medians remain broadly increasing (grade 0: 0.111 → grade 4: 0.203; grade 5: 0.186, n=138). The conclusion is unchanged: blind validation against Tirmidhi's composite grades is weak.

## Addendum (round 79): clustered variant recomputed on the corrected stack
The round-70 clustered figure (ρ = 0.171) was computed on the positionally-misaligned fusion artifact and does not reproduce. Re-derived under the round-76 method (cluster-fused score where a graded unit is clustered, its own fused score otherwise) on the corrected artifacts (v47 clusters / v50 units): **ρ_clustered = 0.066** (p = 0.0012, n = 2,396; 114 graded units clustered). All corrected variants are uniformly weak: fused 0.061, single 0.081, clustered 0.066. The 0.171 is retired.
