# Review 137: binder e18, rule D (decision 130)

Stay caveman. Branch `claude/130-that-is-names`. Base `claude/promote-e17`. Read
`collaboration/decisions/130-binder-e18-explained-names.md` first.

Staged build, read only: `SCRATCH/e18` (new) and `SCRATCH/e16g6Y` (e17 build), where SCRATCH is
`C:/Users/aalke/AppData/Local/Temp/claude/s/276866716673/scratchpad`. In `e18`, `fusion_v49e17.py` is binder e18 under
the old name, because the other scripts import that name. `fusion_e17_final.py` there is binder e17.

Check:
1. Code. Does the diff e17 to e18 do only what decision 130 says? Can D1 join two different men, or eat matn text? Look
   for false hits of «هو» and «يعني».
2. Own samples. Copy `e18` to your own folder. Run `python smp_that.py fusion_e17_final.py fusion_v49e17.py six SEED 40`
   and the same with `rest`, with your own seeds. Judge the new man right, wrong or unsure, from the chain and the row.
   Count right bindings lost.
3. Figures. Verify the tables from the build outputs. Gate logs: `SCRATCH/ilalg6E18`, `dqg6E18`, `gateg6E18`.
4. Acceptance goldens, which only you run: A2 acceptance and any other you hold.
5. The 7 untraced lost units in Costs: right or wrong loss?

Rule: PROMOTE, REVISE or REJECT, with numbers. Write `collaboration/reviews/137-antigravity.md`.
At most three Python jobs at once. Change no tracked file. Do not commit, push or switch branch.
