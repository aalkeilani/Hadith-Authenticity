# Round 130 bundle: g5, the Tahdhīb lists re-resolved by rule (`graph_v49g6`)

Decision: `collaboration/decisions/128-g5-graph-v49g6.md`. Script: `engine/graph_rebuild_g12.py`
(sha256 first 16 `28D48C24D5BEEB9A`). Graph: `data/artifacts/graph_g6/` (not committed; `MANIFEST.md`
there). Continues review 129 ("proceed directly to Decision 128 (g5)") and decision 127 F2.

## Reproduce

Stage into one scratch directory:
- from `data/canonical/`: `tahdhib_merged_v49ksc.jsonl`;
- the g10 inputs: `asm_c.txt` (`data/texts`), `spans_c.json`, `graph_v49f.jsonl`,
  `item5_pointer_audit_ge10.jsonl`, `six_books_fused_v60.json`, `musnad_ahmad_scored_v3.json`,
  `itemE_bind_v2.jsonl` (round-E1).

For the measures, also stage:
- `six_books_fused_v66.json`, `musnad_ahmad_scored_v9.json`, `item6_books_fused_v6.json` from
  `data/artifacts/rescore_e16/`;
- `data/canonical/graph_v49g4_edges.jsonl` as `canon_g4_edges.jsonl`.

```
python -X utf8 graph_rebuild_g12.py                     # default rules -> graph_v49g6*  (about 6 min)
G12_RULES=none python -X utf8 graph_rebuild_g12.py      # g4: edges A8724B61F814CB1A
G12_TAG=LnoS G12_RULES=T,C,J,E,L,K,A,M,W python -X utf8 graph_rebuild_g12.py   # one leave-one-out
python -X utf8 g12_measure.py canon_g4_edges.jsonl graph_v49g6_edges.jsonl
python -X utf8 loo_table.py graph_v49g6_edges.jsonl S=graph_v49g6_LnoS_edges.jsonl ...
G12_RULES=T,C,J,E,L,K,A,M,S,W python -X utf8 remclass.py canon_g4_edges.jsonl graph_v49g6_edges.jsonl 40
```

`launch2.ps1` starts builds in parallel (PowerShell 5.1: `tag=RULES=SEED`). PYTHONHASHSEED 0 and 1
give identical files.

## Files

| file | what |
|---|---|
| `measure_g4_g6.txt` | `g12_measure.py`, g4 against g6: edges, reciprocal, era plausibility, chain attestation and coverage (e16 and v60 chains), named edges |
| `loo_table.txt` | `loo_table.py`: each rule left out of the final set (decision 128 section C table) |
| `remclass_g4_fin.txt` | `remclass.py`: the e16-attested edges g6 removes, by class (moved twin / name / alias, the al-Layth correction, other), with the "other" list |
| `laythchk.txt` | `laythchk.py`: g4's edges on Shuʿayb b. al-Layth 8990 and where g6 has them |
| `stubedges_fin.txt` | `stubedges.py`: edges on list-less pointer / «أيضا» stub rows |
| `g12diag_residuals.txt` | `g12diag.py` on the section E residuals: 8694→8601, 4327→9114, 6632/11002→9225, 9365→2284 |
| `g12_measure.py`, `loo_table.py`, `remchk.py`, `remclass.py`, `g12diag.py`, `stubedges.py`, `stubchk.py`, `aliaschk.py`, `laythchk.py`, `findrow.py` | the tools (each has its usage in its header) |
| `logs/run_g6.log` | the final build (untagged), with binding stats, item prep, provenance, canaries |
| `logs/run_fin.log`, `run_fin1.log` | the same build tagged, PYTHONHASHSEED 0 and 1 |
| `logs/run_none2.log` | `G12_RULES=none` on the final script: g4 byte for byte |
| `logs/run_Lno*.log` | the leave-one-out builds; `run_b6.log` is the build without W (the script before W's final twin key; with W off that code is not reached) |

## Trials that did not stay (decision 128 section B)

- **C, inner «.» cut.** It gave cross-reference stubs clean cores. 8251 «ليث بن سعد. حدثني…» outscored
  al-Layth.
- **C, any-«:» cut.** It cost 474 e16 hops for 300 gained, by breaking merged section heads.
- **K, «ابي» as a STOP word.** It emptied «سعيد بن ابي سعيد» and lost Saʿīd al-Maqburī → Abū Hurayra
  (488 hops).
- **K, dropping the kunya.** It lost Abū Kurayb 5133 → 9362.
- **S, first build.** Two defects:
  - punctuation stayed on alias tokens: «الشعبي،» never matched;
  - kunya nouns counted for any item.
  Both were fixed before the final build.
- **W, first twin key.** The key was the first three words with بن counted, so «محمد بن عبد» made
  twins of different men: 15,314 skips. The final key skips بن and joins «عبد X»: 3,061 skips.
- **Z.** Measured and left off (section B).
