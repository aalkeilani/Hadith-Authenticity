# Round 125 bundle: B0 design

Decision: `collaboration/decisions/125-b0-companion-count-proxy.md`.

| file | what |
|---|---|
| `b0_probe.py` | feasibility probe on the e13 outputs (cluster matcher J >= 0.55 across Companions). Not a B0 result. It keys chapters by printed number; the real run must not. |
| `b0_probe_e13.txt` | its output |

Run from a scratch dir holding `item7_cluster_units_v3.jsonl`, `tirmidhi_grades.json`, `tirmidhi.txt`:
`python b0_probe.py > b0_probe_e13.txt`. It imports `engine/fusion_v49e13.py` and
`engine/tirmidhi_validate_v62.py` by absolute path.
