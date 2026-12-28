# Review 139: page order and Musnad sections (decision 131)

Stay caveman. Branch `claude/131-page-order`. Read `collaboration/decisions/131-page-order.md` first.

Staged, read only: `SCRATCH/e19` (new build), `SCRATCH/e18b` (baseline, binder e18), SCRATCH =
`C:/Users/aalke/AppData/Local/Temp/claude/s/276866716673/scratchpad`. In `e19`, `fusion_v49e17.py` is binder e18 and
`musnad_fusion13.py` is `engine/musnad_fusion14.py` under the old names; the outputs carry the e17 file names. Ordered texts:
`e19/<book>.txt`, `e19/musnad_units.jsonl`. Sources: `data/artifacts/<book>.txt`, `data/texts/musnad_ahmad_raw.txt`.

Check:
1. `page_order.py`: does it drop or move real hadith text? Compare source pages with the output, all six books. Pages left out:
   any hadith in them?
2. `musnad_segment2.py`: wrong headings, missed headings, a section that resolves to a namesake.
3. The clamp (`clamp_fits` in `engine/musnad_fusion14.py`): own sample of accepted and refused clamps. Right refused, wrong accepted.
4. Own samples of changed and lost units, own seeds: `sample_changed.py` (copy to your folder, run with `e19` as working
   directory: `six SEED N`, `mus SEED N`, `sixlost`, `muslost`).
5. Figures: `count_units.py OLD NEW` writes `changed_units.json` in the current directory, so run it from your folder.
6. The A2 acceptance golden, which only you run.

Rule: PROMOTE, REVISE or REJECT, with numbers. On PROMOTE, decisions 130 and 131 go to `data/canonical/` together.
Write `collaboration/reviews/139-antigravity.md`.
At most three Python jobs at once. Change no tracked file. Do not commit, push or switch branch.
