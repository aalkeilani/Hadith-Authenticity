# Contributing to the Hadith Authenticity Engine

This project was built under a specific working discipline, and it matters more
than any single piece of code: **the corpus is the arbiter.** This document
writes the discipline down so collaborators inherit it.

## The evidence discipline

1. **Every claim is measured against the corpus before it enters the spec.**
   Design proposals — from any contributor, human or model — are hypotheses.
   Several confident, plausible claims died on measurement during the design
   rounds (a "~50,000 verdicts" estimate, a "most joins are wrong" estimate, a
   hub key-mismatch theory of a coverage gap). That is the process working.
   Bring numbers, or label the claim as unmeasured.

2. **Report failures and regressions plainly, in the same breath as successes.**
   When a metric falls at larger n, say so (it happened: category recall
   0.72 → 0.55 on benchmark enlargement; Mode B 0.68 → 0.54). When a fix you
   advocated for does not reproduce its predicted effect, say so. When your own
   probe misfires, retract by name. A result that is only reported when it
   flatters the reporter is not a result.

3. **Fix by rule, never by hand-editing data.** If one record is wrong because
   of a namesake collision, the fix is a binding rule that fixes the class
   (e.g. the relational-qualifier guard, round 49), with the before/after counts
   reported. Hand deletions do not scale and cannot be audited.

4. **Held-out data stays held out.** Taqrīb grades are never fitted.
   The ʿIlal cases are never trained on. If a change needs benchmark numbers to
   justify itself, it is tuning, and it does not merge.

5. **Never tune on the benchmark.** Scorer constants change only on a
   classically-motivated or measurement-diagnosed basis, with the mechanism
   stated, and the change is then *reported against* the benchmark — including
   when it loses. (Precedent: a link-cap that won on a subset was reverted when
   it failed to reproduce on the full set; a flat link prior was implemented,
   measured, and reverted the same way.)

6. **Absence is not evidence unless the source is exhaustive.** Al-Mizzī's
   lists are selective; an unattested hop is neutral. Any change that converts
   missing data into negative evidence needs a corpus-level justification.

## Regression cases that must always pass

Run these before and after any change that touches extraction, binding, or
fitting. A regression here blocks the change.

| Case | Expected |
|---|---|
| **Sufyan ibn Ḥusayn → al-Zuhrī Δ_mem** | ≈ **−0.64** (sd ≈ 0.53, 2 obs) in `pass2_delta_pair_ent2.jsonl`, with Sufyan's global memory score near-neutral. This is the pair-channel canary: Ibn Ḥajar's held-out «ثقة في غير الزهري باتفاقهم» must keep being rediscovered, not fitted. |
| **Qatada's neighbourhood** | Entity for Qatada ibn Diʿāma holds ~98 teachers / ~64 students, including Hisham al-Dastawaʾī, Shuʿba, Saʿīd ibn Abī ʿArūba, Hammām; his scoped table opens Hisham +1.04 / Saʿīd +0.89 / Hammām +0.88 / Shuʿba +0.69. |
| **Maʿmar → al-Zuhrī** | **No** large negative Δ. The historical −1.04 was a namesake error (the verdict concerned al-Zuhrī's brother, entity of ʿAbd Allāh ibn Muslim ibn Shihāb); the relational-qualifier guard must keep it purged. |
| **Pass-1 held-out Spearman** | ≈ 0.48 overall / 0.58 at n ≥ 3 on the v35e dataset; Subset B variance separation intact (listing-only sd > explicit thin-evidence sd). |
| **ʿIlal benchmark (v2.6 bindings)** | Mode A Top-2 ≈ 0.75; identifiable-defect Top-1 ≈ 0.46; pure-wahm Top-1 stays at chance (~0.13) — a *rise* there on the same bindings is suspicious, not good news; Mode B ≈ 0.69. |

## Code conventions

- **Python ≥ 3.11, standard library + numpy/scipy only.** Extraction and
  binding code is deliberately dependency-free (stdlib); model code adds
  numpy/scipy. New dependencies need a justification in the change description.
- **Scripts are the pipeline.** Each stage is a standalone script that reads
  named input artifacts and writes named output artifacts (JSONL preferred,
  one record per line, UTF-8, `ensure_ascii=False`). The header comment of
  every file in `src/` states its role, inputs, outputs, and prototype origin —
  keep that header accurate when you change a file.
- **Long jobs must checkpoint.** Jobs that run for minutes write incremental
  output and can resume (the graph rebuild's chunked `graph_uid*.jsonl` is the
  model). A job that dies silently at 90% is a process bug, not bad luck.
- **Verify patches landed.** Before running a modified script, grep the file
  for the change. String-replace patches that silently no-op cost this project
  real rounds (see GOAL round 15); the two-minute check is cheaper.
- **Verify process state from files on disk**, not from process listings:
  `pgrep -f <script>` matches the checking shell itself. Check the output
  artifact's size/timestamp, or `/proc/<pid>` directly.
- **Arabic text:** normalize for *matching* (strip diacritics, unify
  hamza/ة/ى forms) but never store the normalized form over the original.
  Raw phrases are evidence; keep them verbatim in the data.

## Proposing changes

1. State the claim and the measurement that supports it (or the measurement
   you will run).
2. State what it touches: extraction / entities / model / benchmark, and which
   regression cases are at risk.
3. Run it; report the numbers — including the ones that got worse.
4. If the change alters a locked design decision, cite the round in
   [docs/DESIGN.md](docs/DESIGN.md) and say explicitly that you are proposing
   to supersede it, and why.

Design discussion convention (from the 50 rounds): proposals arrive as
*adjudications* — concede / refute-by-measurement / accept-with-amendment —
not as preferences. Disagreement is welcome; unmeasured certainty is not.

## A note on tone toward the sources

The critics whose verdicts this engine fuses were careful scholars working
inside a rigorous tradition. The engine's disagreements with any of them are
statistical statements about evidence, stated with uncertainties — not
verdicts on their worth. Keep the documentation in that register.
