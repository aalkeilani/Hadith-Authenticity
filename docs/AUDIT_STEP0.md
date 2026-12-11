# Step-0 Audit — where the remaining error actually lives (2026-11-15)

Question (agreed with Gemini, round 52): of the engine's residual
disagreement with the held-out Taqrib benchmark, how much is data
noise (entity fragmentation, extraction artifacts) and how much is
genuine model ceiling?

## Method
Cohort: the 151 narrators with the largest |residual| between fitted
memory-score rank and held-out Taqrib grade rank (of 3,135 graded,
non-listing narrators). Automated triage (audit_cohort.py), then
targeted deep checks: tadlis-phrase scan, sibling era-overlap check,
per-narrator group inspection.

## Findings
1. **Thin evidence is the dominant term.** 71 of 151 cohort members
   rest on <= 3 eligible verdict groups (median 4). With so little
   evidence, a single pooling artifact swings the score (documented
   case: Qatada — a superlative phrase «أثبت الناس» pooled down to a
   middling memory tier, plus one garbled merged phrase, across only
   3 groups).
2. **The tadlis-leak hypothesis is refuted.** Only 11 GLOBAL groups
   corpus-wide carry tadlis phrases, and their observations are
   mostly null or positive — tadlis language was not systematically
   coded as memory defect.
3. **Residual fragmentation is small, not systemic.** Scoped sweep
   (same first-3 name tokens + a shared death year): 13 candidate
   pairs, most of them adjacent-entry namesakes al-Mizzi himself
   separated (تمييز pairs). Gemini's "hidden cap" exists but is
   ~13 pairs, not a leak.
4. The coarse FRAGMENT triage flag (71% of cohort) over-fires on
   common names (عبد الله بن…) — sibling era checks show most are
   legitimate namesakes with distinct death dates.

## Consequence for the queue
Step 1 (cross-book verdict linking, al-Jarh wa-al-Ta'dil first) is
confirmed as the highest-value work: it directly thickens the thin
narrators who dominate the residual. The entity sweep is closed
except for the 13 named pairs, kept as a watchlist
(fragment_sweep_pairs.json in the working files).
