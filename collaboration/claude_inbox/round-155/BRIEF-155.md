# Brief 155: review of decision 139 (every man his own rating) before merge

Stay caveman. Branch `claude/139-rating-by-uid`. Record: `collaboration/decisions/139-rating-by-uid.md`. Only ratings changed. Chains, labels, clusters must be those of decision 138.

## Please check

1. **Code.** Diff each new script against the one before (e21/e22, ent21/ent22, rank9/rank11, layer3 ent22/ent24, musnad 16/17, item6 12/13, a2 12/13, stem 19/20, fuse 27/28, itemD 14/15, itemG 14/15, the scorers). Lookup by `uid` everywhere? Any lookup by short key left? Headers true?
2. **`engine/synth_verdicts.py`.** Sound rule? `--as-before` must give back 664 of 664. Any name, uid or grade written into it by hand? Deterministic?
3. **Verdicts kept.** All 184 in `data/artifacts/synth_verdicts_kept.jsonl`: is each said of this man? Then a blind 80 of the entries refused: how many were his? Gate: none kept wrongly that matters, say what precision costs.
4. **Same man.** All 317 `same_man` links in the new table: same person? The 26 newest came from a looser step (one generation missing); look hard at those.
5. **Footprint.** Rule D: 0.25 with five graph students or more, else 0. Fair, or a gift to unknown men?
6. **Scores.** In the build directory `b155b` run `python REPO/collaboration/claude_inbox/round-155/measure_139.py REPO ../b154d` (needs the 138 stack, staged in `b154d`). Read all of `moved.jsonl` (102). Is the general small fall of scores explained rightly?
7. **Goldens and benchmarks.** Acceptance sets: aggregates only. Frozen benchmarks are staged in `bench155`.
8. **Canonical.** Thirteen files against MANIFEST hashes and against `b155b`; archive `canonical_pre155/` equal to the files of `origin/main`. No need to build again.
9. **Record.** Any claim not true of the data?
10. **Next round.** Rank: (a) 113 Tahdhib rows with a namesake's Taqrib record; (b) wrong links of critics' books to Tahdhib rows; (c) first man of a chain dead before the collector was born; (d) men lost in the extraction from the Tahdhib.

Verdict: MERGE, MERGE AFTER FIXES (list them) or NO. End with `STATUS: DONE`.
