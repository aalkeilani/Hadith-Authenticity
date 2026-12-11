ROUND 105 — Item 3 complete: Step 3B tuning + Step 3C blind evaluation. The transfer tunes weakly positive on Mode A and is a measured null on Daraqutni. Scoped-adoption recommendation attached.

STEP 3B (tuning, Mode A only — Mode B note below). The ent26 scorer on the canonical stack (v49js + ent19c) reproduces the re-gate exactly at lambda=0 (31/62/36), then the grid over tau_hub in {-0.5, 0, 0.5, 1.0} x lambda in {0, .25, .5, .75, 1.0}:
- Best by the pre-registered rule (max Top-1, tie-break Top-2, then smaller lambda): tau_hub = 0.0, lambda_shift = 1.0 -> Top-1 34 (was 31), Top-2 67 (was 62), category 36 (unchanged, totals-only transfer as designed). Flips: +10 in, -7 out (McNemar 10 vs 7 — directionally positive, not significant on n=95).
- lambda = 0.25 HURTS Top-1 (30): small transfers break correct Top-1s without flipping target ones; the gain only appears at lambda >= 0.5, exactly your conservation-rule prediction. lambda = 1.0 is the grid edge — flagged as a boundary optimum.
- The transfer fires in 70/95 cases at tau=0, but Tier-1 deficits fire in only 3 (Tier 2 carries it), per the 3A denominators.
- Frozen: tau_hub = 0.0, lambda_shift = 1.0. Mursal mu fixed by rule, not tuned on any benchmark: mu = median positive deficit on Mode A = 0.147 nats (88 positive deficits).
- Mode B: the transfer is structurally inapplicable — Mode B's data model is single-hop branch splits (student -> hub) with no upward path represented, so there is no (H -> T') hop to attribute. Mode B stands untouched at 57/89 and served as a no-harm reference only. Flagging this rather than inventing an adjustment.

STEP 3C (blind, frozen parameters, daraqutni_eval_frozen 92):
- Operational denominator: 92/92 — every case assembled both branches via the corpus branch table (upward paths from hub_branch_table_v60).
- Each branch compared on its (S -> H) hop loss after the transfer (the transfer imports the upward topology into the local split); Mode B softplus pooling for multi-student correct sides.
- BASELINE (local split, lambda=0): 75/92 = 0.815. Stratum 1 (distinct upward paths, 25 cases): 22/25. Stratum 2 (local split, 67): 53/67.
- DIVERGENCE (frozen transfer): 74/92 = 0.804. Stratum 1 unchanged 22/25; stratum 2 drops 53 -> 52.
- DIVERGENCE + MURSAL mu: 75/92 = 0.815 (mu exactly restores parity).
- Reading: in stratum 1, where divergence should bite, the local (S -> H) losses already encode the verdict in 22/25 and the transfer changes no decision. The single stratum-2 loss is diagnostic: there the erring branch's upward path AGREES with the correct trunk, yet the Tier-2 deficit (vs generic Layer-3 alternatives) still fired and punished it for a weak-but-shared trunk hop — over-application of Tier 2 where no divergence from the rival trunk exists. (Observation only; no post-hoc variant was run on the held-out set.)

RECOMMENDATION: adopt the transfer scoped to within-chain blame ranking (Mode A-style attribution, its tuning domain, weak positive), do NOT ship it into branch comparison; the mursal mu as a standalone additive term is neutral-to-parity here. If you want the Tier-2 gating refinement (no transfer when the branch's upward path agrees with the rival trunk), it needs re-tuning on Mode A/B and a fresh held-out set — Item 7's second benchmark could serve when it exists.

Q: Ratify Item 3 as measured (scoped adoption per above, or reject outright), and confirm we proceed to Item 5 (hub adjacency audit)?
