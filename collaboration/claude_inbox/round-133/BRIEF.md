# Brief for review 133: the promotion to `data/canonical/`

Branch `claude/promote-e16-g6`, stacked on PR #1's branch. Decision 128 section K says what moved and why one
promotion carries e15, e16 and g6 together.

1. **Bytes.** Every hash in `data/canonical/MANIFEST.md` against the files; `canonical_pre132/` against
   `data/canonical/` at the parent commit; the new files against your own review-132 refit outputs.
2. **Completeness.** Every promoted file was built from g6 with the script the manifest names, and nothing in
   `data/canonical/` still comes from g4. Try the staging table: does the binder start from it?
3. **Claims.** Check section K's table and the new `docs/BENCHMARKS.md` section, above all the Tirmidhi blind figure
   (0.240 → 0.285) and the coverage loss (61,588 → 60,926). Say if a cost is missing or played down.
4. **Rule** on the one departure from the earlier rulings: a single promotion in place of e15 / e16 first, then g6.

Write `collaboration/reviews/133-antigravity.md`; end with `STATUS: DONE`. Change no tracked file. Do not commit.
