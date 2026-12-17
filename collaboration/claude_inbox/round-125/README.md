# Round 125 bundle: B0 design

Decision: `collaboration/decisions/125-b0-companion-count-proxy.md`.

| file | what |
|---|---|
| `b0_probe.py` | feasibility probe on the e13 outputs (cluster matcher J >= 0.55 across Companions). Not a B0 result. It keys chapters by printed number; the real run must not. |
| `b0_probe_e13.txt` | its output |
| `b0_apparatus.jsonl`, `b0_apparatus.log` | `engine/b0_apparatus.py` on the guard-on Dārimī and Ibn Khuzayma units (decision 125 Q4): 4,910 editor notes, each with an isnād grade and a corroboration flag. Held-out labels: never fit. |

Run the probe from a scratch dir holding `item7_cluster_units_v3.jsonl`, `tirmidhi_grades.json` and
`tirmidhi.txt`: `python b0_probe.py > b0_probe_e13.txt`. It imports `engine/fusion_v49e13.py` and
`engine/tirmidhi_validate_v62.py` by absolute path.

Run the extractor on the guard-on units (`data/artifacts/rescore_e13/units_guard_on/` until the
promotion PR puts them in `data/units/`):
`python engine/b0_apparatus.py <item6_units_darimi_prod.jsonl> <item6_units_ibn_khuzayma_prod.jsonl> b0_apparatus.jsonl`.
Output sha256 (first 16) is in `b0_apparatus.log`'s run; two runs are identical.
