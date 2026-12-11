# Results — headline outputs of the current build (v35e / v2.6–v2.7)

Committed files (all < 1 MB):

| File | Contents |
|---|---|
| `fit_pass1_ent2_validation.json` | Pass-1 held-out Taqrīb validation summary |
| `ilal_modeA_results_ent3.json` | Full per-case Mode A benchmark details (n = 93 scored) |
| `ilal_modeB_results_ent3.json` | Full per-case Mode B benchmark details (n = 89 scored) |

## Headline numbers

**Pass 1 (held-out Taqrīb, never fitted)** — from
`fit_pass1_ent2_validation.json`:
Spearman 0.482 overall (n = 3,078); 0.579 at n ≥ 3 (n = 1,106).
Subset B posterior sd 0.829 vs Subset A 0.714; matched listing-only B sd 0.900
vs explicit thin-evidence A sd 0.775. (Round-25 targets 0.68 / 0.80: not met.)

**Mode A (single-chain defect localization):**
Top-1 0.35 · Top-2 0.75 · category recall 0.51.
Decomposed: identifiable defects Top-1 0.46 (n = 63); pure wahm al-thiqāt
Top-1 0.13 (n = 30) — chance, by design of the problem (see
../docs/BENCHMARKS.md).

**Mode B (hub-divergence disputes):** 0.69 (61/89).
Signal coverage on scored cases: global π 65/89, scoped π 5/89, Δ 0/89.

**Regression anchors** (must hold in any future build — see
../CONTRIBUTING.md): Sufyan ibn Ḥusayn → al-Zuhrī Δ_mem ≈ −0.64;
Qatada entity ≈ 98 teachers / 64 students with canonical scoped table;
no Maʿmar → al-Zuhrī Δ (purged namesake error).

Full history, including every version that scored worse:
[../docs/BENCHMARKS.md](../docs/BENCHMARKS.md).
