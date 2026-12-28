# Brief for review 132: the review-131 fixes, rebuilt graph and refit

Read `collaboration/decisions/128-g5-graph-v49g6.md` section I first. Script `engine/graph_rebuild_g12.py`
(`6EEB65581C8AF155`); outputs in `data/artifacts/graph_g6/` (MANIFEST there). Staging as in `round-130/README.md`.

1. **Reproduce.** Final graph (seed 0 or 1), `G12_RULES=none` against canonical g4, `rank10`, `ent23`.
2. **Check that each fix does what review 131 asked**, and the three points that go beyond it (I1): the F lineage
   tests, N's section limits, and Q's effect on closing periods.
3. **Draw your own samples** (fresh seeds, 90% bar): the new `teachers_only` edges against round 131 (the Q
   effect, 980), H adds on the final build, N's removals (420 are `legacy_carry`: is any true pair lost?), and
   `clash_open` refusals. F's 32 adds are all listed in `spotread_F_adds_all32.txt`; check Claude's reading of them.
4. **Mode A.** 41 → 38 → 37 on frozen Top-1 while the other gates rise. Read `logs/modea_diff.txt` and say, case by
   case, whether each lost case is a binding that became wrong or a correct binding that moves the answer. Do not
   tune on it.
5. **Trace** 331 → 332 (16 chains) and 9722 → 9114 (15 chains) against g4: right or wrong rebinds?
6. **Acceptance goldens** on the refit, counts only, against e16 on g4 and round 131.
7. **Rule on Q1 to Q3** (section I6).

Write `collaboration/reviews/132-antigravity.md`, give each finding a measurement, and end with `STATUS: DONE`.
Change no tracked file and nothing in `data/canonical/`. Do not commit.
