# Round 121 cascade: ent21 → rank8 → Layer 3 ent21, and the ruling-121 gates

Claude Code, 2026-12-17. This implements ruling 121: Z + T1, with the mandatory gates. Nothing in
`data/canonical/` changes in this round. The new artifacts are identified by hash in
`gates_121_cascade.json`; each one rebuilds byte-identically in about 20 s.

## What was built

| Stage | Script (new version) | Inputs | Output |
|---|---|---|---|
| Pass 1 | `engine/fit_pass1_ent21.py` | v49ksc | `fit_pass1_ent21_{params,posteriors,validation}.json` |
| Pass 2 | `engine/fit_pass2_rank8.py` | v49ksc, g4, ent21 | `pass2_delta_pair_rank8.jsonl` |
| Layer 3 | `engine/layer3_build_ent21.py` | v49ksc, g4, ent21, rank8, sama_e4, tiers | `layer3_edges_ent21.jsonl` |

- **ent21.** The fit is ent19 with β and log σ_β removed from the parameter vector. It asserts
  `res.success` and zero floating-point errors on both axes.
  - hon converged in 75 iterations (abar 1.150, cutpoints −4.657 / −3.700); mem in 60
    iterations (abar 1.948, cutpoints −3.677 / −1.241 / −0.164 / 1.611). Floating-point errors: 0.
  - The posteriors match decision 121's zero run within 0.002. The output schema is kept
    (`beta: 0.0`, `sigma_beta: 0.0`).
- **rank8.** This is a full Pass-2 refit. rank5b had re-estimated only 51 of rank5's records.
  - On v49ksc no PAIR group carries a teacher id, so every scope teacher is resolved by name.
  - rank7's name matcher misbound often on the E2 table's 1,053 Taqrib-joined rows and on
    glossary / chunk rows. Six rule repairs are listed in the script header and in decision 122 D7.
  - All 149 changed (student, axis) resolutions against rank5b were hand-audited
    (`pass2_resolution_audit_rank5b_vs_rank8.txt`).
  - Resolutions onto unanchored chunk rows: 19 (rank5b) → 3 (rank8). Ism + father agreement on
    «X بن Y» scopes: 74/113 → 122/135. Rule (ii) enforces part of this metric, so the audit is
    the evidence.
  - Pairs: 98 hon + 154 mem (rank5b: 220 records in total). Unbound scopes: 6 hon / 16 mem.
- **Layer 3 ent21.** Same logic as ent20h. 69,305 edges, mean `P_link` 0.854, clamps 244
  positive / 127 negative. The `_ROWIDX = {}` tier reset is kept on purpose; ruling 121 sends it to
  decision 122 D1.

## Ruling-121 gates

| Gate | Result |
|---|---|
| 1. ent21 converged, 0 floating-point errors, schema kept | ✓ both axes |
| 3a. Sufyan ibn Ḥusayn → al-Zuhrī Δ_mem | **−0.622 ± 0.525** (n 2). Canonical rank5b −0.641 ± 0.59. Sufyan's global mem +0.508 ± 0.303 |
| 3a. Maʿmar → al-Zuhrī | no record. The brother scope binds ʿAbd Allāh ibn Muslim ibn Shihāb (3099), Δ_mem −1.05 |
| 3a. Qatāda's scoped table | BT is frozen at rank5 and has no downstream reader. Hishām +1.19 > Hammām +0.88 ≈ Saʿīd +0.88 > Shuʿba +0.71 |
| 3b. Validation B | listing-only B sd 0.900 > explicit A (n 1–2) sd 0.704 ✓ |
| 3c. Daraqutni (≥ 74) | **77/77/78**; it was 75/75/76 on the E2 stack with canonical posteriors |
| 3d. Mode A at (−0.5, 1.0) | **37/71/33** (canonical on E2: 36/70/36). Pure-wahm Top-1 is 28/69 (was 27/69) |
| 3d. Mode B | **50/89** (51/89) |
| 3d. Binder golden | 46/50. `itemA_gate` reads no posteriors, Pass-2 or Layer 3, so it is unchanged by construction |
| Check only: frozen-cohort Spearman | 0.728 (n 1,391); common 0.587. Canonical ent19: 0.708 / 0.581 |

Flip audit at the frozen grid point:
- **Cascade vs. the zero-posterior swap:** 0 case flips. The swap's flips were reviewed in E2b.
  The Pass-2 refit and Layer-3 rebuild move no Mode A case.
- **Canonical → Z, Top-1:**
  - gains 264, 548, 1644; losses 499, 1537.
  - 4 of the 5 ride on `ilal_bound_ent3` misbindings: «مالك» → ʿAṭāʾ ibn al-Sāʾib, «الزهري» → Ṭalḥa
    ibn ʿAbd Allāh, «أنس» → Maʿbad ibn Sīrīn, «ابن عمر» → ʿUmar.
  - 548 (Muḥammad ibn Thābit al-ʿAbdī) is cleanly bound.
  - So the +1 in pure-wahm Top-1 is binding noise. It is not a signal, and it is not a win.
- **rank8 staged in place of the ʿIlal scorers' own frozen `pass2_delta_pair_ent6`** (an extra
  variant): one change, a Top-2 loss on case 1144 (HONESTY), where every hop is misbound
  («بقية» → a son of Muḥammad ibn Maslama, «نافع» → Nāfiʿ ibn Jubayr). Daraqutni and Mode B are
  unchanged.

**Verdict on ruling 121's hold condition:** the Sufyān → al-Zuhrī canary holds. Daraqutni and
Mode B show no regression on cleanly bound cases. So T1 stands, and the combined rescore can go
ahead once decision 122 is ruled.

## Residuals (not fixed here)

- One person on two live rows. A backbone row with no Taqrib join sits beside a live
  Taqrib-only row for the same person:
  - ʿAlī ibn Abī Ṭālib: backbone 3954 (E2 purged its wrong join to al-Ḥusayn) and Taqrib-only
    10573 (#4753), which is flagged non-Companion;
  - ʿAlī ibn Zayd ibn Judʿān: 9162 and 10569 (#4734);
  - Yaḥyā ibn Abī Unaysa: 9623 and 10939 (#7508).

  g4 gives edges to both rows of each pair, and rank8 follows that adjacency. Separately, 45
  Taqrib numbers sit on more than one live row. This is an E2 follow-up: a Taqrib-only row should
  join an existing backbone person when the names agree.
- An article mismatch is not bridged: «الحجاج بن أرطاة» vs a header «حجاج ...» still misbinds.
- The ʿIlal gate's frozen bindings (`ilal_bound_ent3`) dominate every Mode A / B flip seen in
  rounds 120–121 (decision 122, D4).
