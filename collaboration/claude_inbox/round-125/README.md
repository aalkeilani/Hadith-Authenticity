# Round 125 bundle: B0 design

Decision: `collaboration/decisions/125-b0-companion-count-proxy.md`.

| file | what |
|---|---|
| `b0_probe.py` | feasibility probe on the e13 outputs (cluster matcher J >= 0.55 across Companions). Not a B0 result. It keys chapters by printed number; the real run must not. |
| `b0_probe_e13.txt` | its output |
| `b0_apparatus.jsonl`, `b0_apparatus.log` | `engine/b0_apparatus.py` (with the ruling-125 Q4 fixes) on the guard-on Dārimī and Ibn Khuzayma units: 4,976 editor notes (66 Ibn Khuzayma notes split where the other editor's reply begins), each with an isnād grade and a corroboration flag. Held-out labels: never fit. |
| `b0_apparatus_units.jsonl` | the same, one record per unit (Q4 c): 3,415 Dārimī + 1,488 Ibn Khuzayma units. |

Run the probe from a scratch dir holding `item7_cluster_units_v3.jsonl`, `tirmidhi_grades.json` and
`tirmidhi.txt`: `python b0_probe.py > b0_probe_e13.txt`. It imports `engine/fusion_v49e13.py` and
`engine/tirmidhi_validate_v62.py` by absolute path.

Run the extractor on the guard-on units in `data/units/`:
`python engine/b0_apparatus.py data/units/item6_units_darimi_prod.jsonl data/units/item6_units_ibn_khuzayma_prod.jsonl b0_apparatus.jsonl b0_apparatus_units.jsonl`.
Outputs are LF on every platform; two runs are byte-identical (sha256 first 8: notes `BB404159`,
units `9BB6715A`, Windows run).
