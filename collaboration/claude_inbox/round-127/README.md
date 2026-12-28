# Round 127 bundle: the review-126 rebuild of e15, binder e16 (prune rescue), the τ-grid reading

Decisions: `collaboration/decisions/126-binder-e15-companion-identity.md` (section G, the rebuild),
`127-binder-e16-prune-rescue.md`, and the τ-grid addendum of `125-b0-companion-count-proxy.md`.
Outputs (not canonical, not committed): `data/artifacts/rescore_e15/` (regenerated) and
`data/artifacts/rescore_e16/`, each with its `MANIFEST.md`.

## Build

```
python collaboration/claude_inbox/round-126/mk_e15.py engine/fusion_v49e15.py six_books_fused_v65.json A A2 C K R H
python collaboration/claude_inbox/round-127/mk_e16.py engine/fusion_v49e16.py tie
```

`mk_e16.py` reads `engine/fusion_v49e15.py` (or the build named by a third argument) and writes the e16
binder. Variant `edge` is the measured alternative without the tie condition. `mk_succ_e16.py` writes
the e16 successors (`musnad_fusion12`, `item6_fusion6`, `cluster_stem11`, `cluster_fuse19`,
`itemD_build6`, `itemG_mc6`, `itemG_calibrate6`, `a2_run4`). They are e15's with new file names and a
header only. The classifier is still `a2_classify3`. The run order is the one in the round-126 README.

The e15 successors' headers now name the H rules (`round-126/mk_succ_e15.py` re-run: header text only).

## Tools (scratch-dir scripts; they import the staged binder named by `FZ`)

| file | what |
|---|---|
| `posdiff.py A.json B.json [N]` | every-position rebind diff between two Six-Book fused files |
| `group_ctx.py A.json B.json N [SEED K]` | the N largest rebind groups with their contexts, and a uniform random sample of K rebound positions for adjudication |
| `dbg_dp.py BOOK NUM…` | the kept (and rescued) candidates of every mention, with scores and graph links |
| `who_mentions.py V.json ROW…` | the mention strings that bind each row |
| `musnad_sec.py UNITS SECTION SCORED…` | terminal counts of one Musnad section across builds |
| `modes.py DIR…` | the ʿIlal Mode A / B and Dāraquṭnī summary lines of `run_ilal.py` / `daraqutni_eval_item5d.py` logs |
| `term_check.py SAMPLE VERDICTS SIX MUSNAD ITEM6` | the τ-grid TERM pairs: each side's Companion terminal in a given build |

## Files

| file | what |
|---|---|
| `sample_K5_e15r_verdicts.txt`, `grp_K5_e15r.txt`, `posdiff_K5_e15r.txt`, `ilal_K5_e15r.txt` | first build (K5) → e15′ (K + R): the identity sample (decision 126 G3), the groups, the position diff, the ʿIlal changes |
| `sample_e15r_e16edge_verdicts.txt`, `grp_e15r_e16edge.txt`, `posdiff_e15r_e16edge.txt`, `ilal_e15r_e16edge.txt` | e15′ → edge rescue |
| `sample_e15r_e16tie_verdicts.txt`, `grp_e15r_e16tie.txt`, `ilal_e15r_e16tie.txt` | e15′ → tie rescue |
| `sample_e16tie_k5tie_verdicts.txt`, `grp_e16tie_k5tie.txt` | tie → K5 + R + tie (decision 127 C) |
| `ilal_modes_variants.txt`, `tirmidhi_blind_variants.txt` | ʿIlal / Dāraquṭnī and Tirmidhī lines of every variant (pre-H builds) |
| `h_*.txt` | the H builds (A A2 C K R H, and tie on it): gates, groups, downstream |
| `b0_tau/` | the τ-grid reading of decision 125: sample, blind sheet, Claude's verdicts, scorer, matn-noise counts |
| `g5_probe_mawla.md`, `g5probe_mawla_count.py` / `.txt`, `g5probe_mawla_edges.py` / `.txt` | read-only probe for decision 127 ask 2: g4's list parser leaves «مولاه» items unbound (Ibn ʿUmar 3482 → Nāfiʿ 5837 missing); counts and edge check for the candidate g5 rule |
