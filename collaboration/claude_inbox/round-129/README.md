# Round 129 bundle: `b0_sigs2.py` (review 127b findings 1–4, review 128 rulings)

Decision: `collaboration/decisions/125-b0-companion-count-proxy.md`, last section. Reviews:
`collaboration/reviews/127b-antigravity.md` (findings 1–4), `128-antigravity.md` (Q10–Q12, the Musnad
variant). B0 stays paused (Q12): no new τ sample is drawn in this round.

`engine/b0_sigs2.py` builds `b0_units_v2.jsonl` (50,836,250 bytes, sha256 first 16 BADD873B28B1D918; two
runs identical; not committed). It runs in the staged e16 folder of round 128, about 25 s, next to
`b0_sigs.py` and everything that script opens.

```
python engine/b0_sigs2.py        # in the staged folder; writes b0_units_v2.jsonl, b0_sigs2_stats.json, b0_precut_ctx.txt
B0_UNITS=b0_units_v2.jsonl B0_COUNTS_ONLY=1 python engine/b0_pairs2.py
```

| file | what |
|---|---|
| `b0_sigs2.log`, `b0_sigs2_stats.json` | units per cut kind and book, stems removed, matn starts moved, Companions dropped (Q11 part 1) |
| `b0_precut_ctx.txt` | 8 body cuts per kind (seed 1291): the text kept before the cut and the text removed |
| `b0_cutctx2.py`, `b0_cutctx2.txt` | 8 of each new matn cut (seed 1292): Muslim «باب», editor notes, Ibn Ḥibbān «ذكر», Bukhārī apparatus |
| `b0_compcheck.py`, `b0_compcheck.txt`, `b0_compcheck_sum.py`, `b0_compcheck_sum.txt` | label-free: does the unit's bound Companion appear by the old or the new matn start, per cut kind |
| `b0_pairs2_v2.log` | pair counts per bin on v2 (`B0_COUNTS_ONLY=1`) |
| `b0_v2_diag.py`, `b0_v2_diag.txt` | diagnostic only (optimistic): the 200 round-128 pairs looked up on v2, by their round-128 verdict |
| `b0_v2_left.py`, `b0_v2_left.txt` | the round-128 PARSE pairs that still form a pair on v2, with their notes |

Also in this round: `round-128/b0_tau2/b0_flag_diag.py` keys the Six Books by unit position (review 128
nit); `b0_flag_diag.txt` is regenerated (kept pairs 190 → 189, 162 → 161, 107 → 106; τ ≥ 0.8 unchanged).
