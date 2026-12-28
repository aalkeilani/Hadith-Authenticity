# Round 128 bundle: review 127 follow-up (the «أبيها» fix) and the clean-signature τ sample

Decisions: `collaboration/decisions/126-binder-e15-companion-identity.md` (section G5, the fix),
`127-binder-e16-prune-rescue.md` (section G, the ruling and the corrected 2835 reading),
`125-b0-companion-count-proxy.md` (last section, the Q7–Q9 rulings and the clean-signature build).
Reviews: `collaboration/reviews/127-antigravity.md`, `127b-antigravity.md` (the addendum on this bundle and the blind 60).

## The «أبيها» fix (review 127 finding 1, decision 126 G5)

`round-126/mk_e15.py` group H now puts «أبيها» in KIN_OTHER and leaves KIN_FATHER as e14 had it.
`engine/fusion_v49e15.py` (sha256 first 16: 9271CF975F4CF620) and `engine/fusion_v49e16.py`
(14019517E7940EFF) are regenerated:

```
python collaboration/claude_inbox/round-126/mk_e15.py engine/fusion_v49e15.py six_books_fused_v65.json A A2 C K R H
python collaboration/claude_inbox/round-127/mk_e16.py engine/fusion_v49e16.py tie
```

Both builds and every gate ran again in scratch staging dirs (run order: the round-126 README).
`data/artifacts/rescore_e15/` and `rescore_e16/` are regenerated (not committed; new `MANIFEST.md`).

| file | what |
|---|---|
| `abiha_fix_logs/fixdelta_e15.txt`, `fixdelta_e16.txt` | every bound-chain difference, H build → H build with the fix (`fixdelta.py`): 3 chains in 2 units |
| `abiha_fix_logs/ilal*`, `dq*`, `gate*` | ʿIlal bind, Mode A / B, Dāraquṭnī, binder golden (dev): byte-identical to the H builds' logs |
| `abiha_fix_logs/e15f_*`, `e16f_*` | Six-Book assembly, A2, clusters, Item D / G, Item G sanity, A2 dev, Item-6 comparison |
| `abiha_fix_logs/tv_v65f.txt`, `tv_v66f.txt` | Tirmidhī validation (blind), unchanged |
| `fixdelta.py`, `fixdelta2.py` | the chain-difference tools (Six Books / Musnad / Item-6; per-unit list) |
| `gates_f.py` | runs the ʿIlal bind, `run_ilal.py`, the Dāraquṭnī eval and `itemA_gate.py` for one staged build |
| `chk2835.py`, `chk2835.txt` | bound chains ending on 2835 / 2573, by the hop before the terminal (decision 127 G) |

## The clean-signature τ sample (decision 125, rulings Q7–Q9)

`engine/b0_sigs.py` cuts the non-matn text from every matn and writes `b0_units_v1.jsonl` (52,002,814
bytes, sha256 first 16 0E0F6F69F4063C29; not committed; it rebuilds in a few minutes from the
`rescore_e16/` inputs). `engine/b0_pairs2.py` runs the matcher on it and draws the sample.

| file in `b0_tau2/` | what |
|---|---|
| `b0_tau2_sample.txt`, `.jsonl` | the 200 pairs (40 per bin, seed 1271) with the rubric in the header: Claude reads these |
| `b0_tau2_blind.txt` | 60 of them (12 per bin, seed 12710), without bin or containment: Antigravity reads these blind, first |
| `b0_pairs2_counts.json`, `b0_pairs2.log` | pair counts per bin on the clean signatures |
| `b0_pairs_v6_counts.log` | `b0_pairs.py` (cluster signatures) on the same e16 units, counts only, for comparison |
| `b0_sigs.log`, `b0_sigs_stats.json` | cuts per book and stems removed |
| `b0_cutctx.py`, `b0_cutctx.txt` | 8 cut points per cut kind (seed 1281), the text kept and the text cut |

### The reading and the bar (decision 125, last section): B0 pauses

Run `b0_tau2_score.py ../../../reviews/127b-antigravity.md` from `b0_tau2/`.

| file in `b0_tau2/` | what |
|---|---|
| `b0_tau2_verdicts.txt` | Claude's verdicts on all 200 pairs, one line each (`id verdict [PARSE] [TERM] | note`) |
| `b0_tau2_adjudication.txt` | the 9 matcher splits with Antigravity's blind lines: 2 conceded (36, 105), 7 kept with the raw-body reason |
| `b0_tau2_score.py` | per-bin precision, the weighted precision at each τ, the two-part bar, TERM among Y, blind κ |
| `b0_merge_rate.py`, `.txt` | units whose body carries another hadith's text, by surface marker and book (77,313 units) |
| `b0_merge_check.txt` | 10 flagged units per marker (seed 1282), read to see how often a marker means foreign text |
| `b0_flag_diag.py`, `.txt` | diagnostic only: the sample re-scored without pairs that have a flagged side |