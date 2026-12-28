# Review 141: promotion of decisions 130 and 131

Stay caveman. Branch `claude/promote-e18`. The rules are accepted (reviews 138, 140); check only the promotion.

1. The nine new files in `data/canonical/` against the build you reviewed, `SCRATCH/e19b` (e17 file names; run times in the summaries differ).
   SCRATCH = `C:/Users/aalke/AppData/Local/Temp/claude/s/276866716673/scratchpad`. My clean build from the repository: `SCRATCH/prom18`.
2. The nine replaced files are in `data/artifacts/canonical_pre141/` byte for byte (compare with `claude/promote-e17`), with their manifest.
3. MANIFEST.md: every hash, every staging name, and that `round-141/build_e18.py` stages what the manifest says. A full run is not required.
4. The seven new scripts (`item6_fusion8`, `a2_run6`, `cluster_stem13`, `cluster_fuse21`, `itemD_build8`, `itemG_mc8`, `itemG_calibrate8`)
   differ from their predecessors only in names and header.
5. Figures in `docs/BENCHMARKS.md`, README, AGENTS.md and decisions 130 and 131. Nothing else in the repository still calls e17 the adopted stack.
6. The regression cases in CONTRIBUTING.md hold (graph and fits did not change).

Rule: MERGE or REVISE. At most three Python jobs at once. Change no tracked file. Do not commit, push or switch branch.
