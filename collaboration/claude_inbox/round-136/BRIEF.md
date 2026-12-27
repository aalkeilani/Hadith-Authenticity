# Brief for review 136: the promotion of e17 to `data/canonical/`

Stay caveman. Branch `claude/promote-e17`, stacked on `claude/129-full-names`. Your ruling: review 135, Q6.

1. **Bytes.** Every hash in `data/canonical/MANIFEST.md` against the files; `data/artifacts/canonical_pre135/` against
   `data/canonical/` at commit b7f864c; the nine new files against your own review-135 rebuild (the three fused files by units).
2. **Completeness.** Does anything in `data/canonical/` still come from e16? Does the binder start from the staging table,
   with `header_names_v2.jsonl`?
3. **Claims.** Check the new `docs/BENCHMARKS.md` section and decision 129, "Promotion" and "Backlog". Say if a cost is missing
   or played down.
4. **Golden set.** `golden_binder_candidates.jsonl` here holds the unlabelled candidates you asked for (review 135, Q3).
   Say if the slices are right. Label them in your own time as `golden/golden_binder_chains.jsonl`; that does not block this review.

Do not rebuild the stack again. Write `collaboration/reviews/136-antigravity.md`; end with `STATUS: DONE`. Change no tracked
file. Do not commit.