# Brief 152: review of decision 136 (the four Item-6 parsers) before merge

Stay caveman. Branch `claude/136-item6-skipped`. Record: `collaboration/decisions/136-item6-parsers.md`. Gates: your ruling 151, section 5. Commits after the ruling: 092c891 (repair), b801e1a (remarks between two men),
7b3ecd6 (wives, pairs), then the promotion.

## Please check

1. **Parsers.** `round-151/make_units.py REPO OUT` gives the bytes of `data/artifacts/skipped_136/`. The shared part is the same in all four files.
2. **Goldens.** Acceptance set (gate 93), terminal pairs, A2 labels: aggregates only in the review. Dev is 95.
3. **Fresh blind samples**, seeds of your own: longer chains 50; dropped men 50; kept men 30; Ibn Hibban texts 30. Give the three late rules (`past_gloss`, `said_by`, `past_remark`) a sample of their own, 30: they are not in your ruling.
4. **Lost scores (69) and moves above 0.15 (225):** `measure_136.py` lists them in a build directory. Built: `b151f` in the scratch directory. No need to build again; check hashes against `data/canonical/`.
5. **Canonical.** Seven files, MANIFEST rows, archive `canonical_pre151/`, Six Books and Musnad untouched, script headers of the seven new versions.
6. **Your call:** gates not met (Muwatta raw ends 22 against 18; planted words 83% against 85%; about 45 real ends left against 15). And the joined routes, Ibn Khuzayma 342: may that wait for a round of its own?

Verdict: MERGE, MERGE AFTER FIXES (list them) or NO. End with `STATUS: DONE`.
