# Round 131 bundle: the review-130 fixes, the final graph_v49g6 and its refit

Decision: `collaboration/decisions/128-g5-graph-v49g6.md` section H. Script: `engine/graph_rebuild_g12.py` (54F4B3675138C019).
Staging as in `round-130/README.md`. The graph and refit outputs are in `data/artifacts/graph_g6/` (not committed; MANIFEST there).

- `loo_v.txt`: each rule left out, on the build that still had W; `loo_x.txt`: S on the final build, and W added.
- `remclass_x.txt`, `kinchk_x.txt`, `g12_measure_x.txt`: g4 against the final graph.
- `spotread_S_x.txt` (20/20) and `spotread_W_v.txt` (16-17/20, W turned off): the sampled edges with their items.
- `lostchk.py`, `lost2.py`: the true pairs g6 lost. `logs/`: builds, refit, gates.
