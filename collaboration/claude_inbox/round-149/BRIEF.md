# Review 149: headings out of the bodies (decision 134)

Stay caveman. Check the build of your ruling 147.

1. `strip_headings` in `parse_{muwatta,darimi,ibn_khuzayma}.py`: right lines out, no matn out? CR/LF, stdlib. `check_headings.py BOOK OUTDIR` prints samples. Do the item6 goldens hold (chains are unchanged)?
2. `data/artifacts/headings_134/`: equal to a fresh parse; all fields but `body` equal to `data/units/`.
3. The effect on labels and clusters: build in the folder named in your prompt; `compare_groups.py`, `read_pairs.py` run there.
4. Numbers and claims of `collaboration/decisions/134-section-labels.md`.
5. The canonical files are not touched here; they follow in the shared rebuild with decision 135. Agreed?

Short review. Each script about a minute, at most three side by side. Verdict: MERGE or REVISE.
