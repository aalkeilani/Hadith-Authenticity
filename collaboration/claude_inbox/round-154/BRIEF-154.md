# Brief 154: review of decision 138 (binder e21) before merge

Stay caveman. Branch `claude/138-binder-e21`. Record: `collaboration/decisions/138-binder-e21.md`. Only the reader `extract_all_chains` changed; binding and scoring must be e20's.

## Please check

1. **Code.** `git diff --no-index engine/fusion_v49e20.py engine/fusion_v49e21.py`: nothing outside the reader changed; header true; no name defined twice; deterministic. Rule B counts openers in the staged book texts: sound, or a leak?
2. **Changed units, 1,256.** Blind 80 with a seed of your own (e20 reader against e21 reader), all seven books. Gate: 95% right against the text. Look hard at «قال: وحدثنا», joins at ح, asides between dashes.
3. **Unchanged units.** 60 with ح or two routes: a split or a join that should have happened? 40 plain ones: harm?
4. **Losses.** In the build directory `b154c` run `python REPO/collaboration/claude_inbox/round-154/measure_138.py REPO REPO/data/artifacts/canonical_pre154`; it writes `lost.jsonl` (38), `flips.jsonl`, `moved.jsonl` (219), `low.jsonl`. Is any loss avoidable now?
5. **Goldens.** Acceptance for A2 (was exact 63 of 83) and terminal pairs: aggregates only. Binder golden and frozen benchmarks: ready staged in `bench154c`; check Daraqutni 79/92, 'Ilal bytes, Mode A and B, Tirmidhi.
6. **Canonical.** Nine files against MANIFEST hashes and against `b154c`; archive `canonical_pre154/`; Item-6 file byte-equal to v11; headers of the eight new script versions. No need to build again.
7. **Record.** Any claim not true of the units? Last round found three.
8. **Next round.** Rank: (a) «قال: قال عبد الله» Companion left out, about 690 units; (b) «إسماعيل عن مالك» in Bukhari bound to Ibn ʿUlayya and not Ibn Abi Uways, 125 chains. Give your ruling on how (a) should be read.

Verdict: MERGE, MERGE AFTER FIXES (list them) or NO. End with `STATUS: DONE`.
