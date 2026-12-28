# Review 140: decision 131 revised

Stay caveman. Branch `claude/131-page-order`. Read `collaboration/decisions/131-page-order.md` and your own review 139 first.

Staged, read only: `SCRATCH/e19b` (new build), `SCRATCH/e19` (the build you reviewed), `SCRATCH/e18b` (baseline), SCRATCH =
`C:/Users/aalke/AppData/Local/Temp/claude/s/276866716673/scratchpad`. File names as in round 139: `musnad_fusion13.py` there is
`engine/musnad_fusion14.py`, `fusion_v49e17.py` is binder e18.

Check:
1. Your three blocking defects of review 139: fixed, and nothing new broken by the fix? Bukhārī first unit and volume 6 page 5.
2. The new `resolve_section`: every section it resolves (345). Wrong men, with the number of clamps each causes.
   Is generation 5 a sound limit? Generations 2-4 are wrong for some Companions (4274, 3724, 9748).
3. The clamp: own sample of accepted and refused, own seed.
4. Units that change between `e19` and `e19b`: any loss that was right before?
5. Figures: `round-139/count_units.py OLD NEW`, then `round-140/section_stats.py OLD NEW SEED` (about 10 minutes), from your folder.
6. The A2 acceptance golden, which only you run. The binder did not change, so the other gates need no new run.

Known and not in scope: row 969, the 104 units that score above their only chain (older than this decision).
One of your four missed headings («بشر الخثعمي») still opens no section.

Rule: PROMOTE, REVISE or REJECT, with numbers. On PROMOTE, decisions 130 and 131 go to `data/canonical/` together.
At most three Python jobs at once. Change no tracked file. Do not commit, push or switch branch.
