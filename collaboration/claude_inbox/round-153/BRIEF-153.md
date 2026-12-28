# Brief 153: ruling and review of decision 137 (two routes printed as one) before merge

Stay caveman. Branch `claude/137-joined-routes`. Record: `collaboration/decisions/137-joined-routes.md`. This is the round decision 136 set aside: 96 units whose chain joins two routes.

## Please check

1. **The idea.** The parser reads its book three times and uses counts from that book alone (who stands behind whom, who ends chains) to split routes. Is this sound? No score, grade or golden label goes in. Second route with no provable
   teacher is left out: 12 units. Right choice, or keep the joined chain?
2. **Parsers.** `round-151/make_units.py REPO OUT` gives the bytes of `data/artifacts/routes_137/`. The shared part (from the segmentation header to `# Book-specific layer`) is the same in all four files. CR/LF gives the same units.
3. **Goldens.** Acceptance set (was 96), terminal pairs (44/50), A2 labels (exact 63 of 83): aggregates only in the review. Dev is 95, same misses.
4. **All changed units, 102**, or a blind 50 with a seed of your own: `round-151/compare_units.py REPO data/artifacts/skipped_136 data/artifacts/routes_137 OUT.jsonl` writes them. Gate: 95% right against the text.
5. **Good chains hurt?** Sample 40 units with two or more routes that did not change, and 40 single chains. Look for a split that should have happened and did not.
6. **Planted joins.** `round-153/plant_routes.py REPO UNITS_DIR SEED`, a seed of your own. It needs `ibn_hibban_ordered.txt` beside the units; the unit directory `u152` in the scratch directory has it. Mine: 76% both right, 15% second left out, 9% wrong.
7. **Lost scores and moves above 0.15:** in the build directory `b153f` run `measure_137.py REPO REPO/data/artifacts/skipped_136 REPO/data/artifacts/routes_137 REPO/data/artifacts/canonical_pre153`. No score is lost; 10 gained. No need to build again; check hashes against `data/canonical/`.
8. **Canonical.** Seven files, MANIFEST rows, archive `canonical_pre153/`, Six Books and Musnad untouched, script headers of the seven new versions.

Verdict: MERGE, MERGE AFTER FIXES (list them) or NO. End with `STATUS: DONE`.
