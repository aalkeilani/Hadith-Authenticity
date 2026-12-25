# Round 126 bundle: binder e15 (Companion identity)

Decision: `collaboration/decisions/126-binder-e15-companion-identity.md`.
Outputs (not canonical, not committed): `data/artifacts/rescore_e15/` with its `MANIFEST.md`.

## Build

`engine/fusion_v49e15.py` is generated from `engine/fusion_v49e14.py`. Every replacement must match
exactly once:

```
python mk_e15.py <dir>/fusion_v49e15.py six_books_fused_v65.json A A2 C K R H
```

This is the build after review 126 (decision 126 section G): K for K5 (finding 1), R for findings 2
and 3, and H, found in the rebuild (round 127). The first build of this round, commit `4eab830`, was
`A A2 C K5`. Rule groups K2, K3, K4, K5 and B are the measured alternatives of decision 126 section C.
`mk_succ_e15.py` writes the successors into `engine/`. Seven of them are e14's successors with new file
names and a header only: `musnad_fusion11`, `item6_fusion5`, `cluster_stem10`, `cluster_fuse18`,
`itemD_build5`, `itemG_mc5` and `itemG_calibrate5`. `mk_a2v3.py` wrote the other two, which also change
logic (review 126 finding 6):
- `a2_classify3` lands review 124 finding 6: the ḥukman formulas «على عهد النبي», «من السنة» and
  «أمرنا / نهينا» need a Companion terminal (7 code lines, no new constant; 5 units move on the e14
  chains);
- `a2_run3` reads the classifier and its outputs from `A2_CLASSIFIER`, `A2_OUT` and `A2_STATS`.

To run, stage the e14 canonical inputs under their old names (`data/canonical/MANIFEST.md`) in a
scratch dir. Copy the book texts, `tadlis_tiers_e4_flat.json` and `itemA_stub_audit.json` there, then:
1. `run1.py <book>` for each of the six books, then `asm65.py` (assembles `six_books_fused_v65.json`
   and compares it with v64).
2. `musnad_fusion11.py` and `item6_fusion5.py`.
3. `run_down.py` (A2 v3, clusters, Item D, Item G, in order).

## Files

| file | what |
|---|---|
| `six_v64_e15_asm.txt`, `six_v64_e15_cmpvar.txt`, `six_v64_e15_uidfreq.txt` | Six Books e14 → e15: per book, Companion-terminal share, terminal rebinds, row binding counts |
| `alias_probe.txt`, `kunya_owners_unaliased.txt`, `probe_chains.txt` | FEMALE / FRAGMENT / ALIAS of the adopted build, the numbered rows owning each unaliased kunya fragment's kunya, and 13 probe chains |
| `variants_*.txt`, `who_K5_*.txt` | the variant comparisons of decision 126 section C, and who binds the K5-contested rows |
| `gate_binder_golden.log` | `itemA_gate.py` with the adopted binder staged as `fusion_v49e11.py`: 47/50 |
| `ilal_bind_ent4.log`, `ilal_bindings_e14_e15.txt` | the ʿIlal rebind (staged as `fusion_v49e12.py`) and every changed position |
| `ilal_modes_e15.log`, `ilal_modes_e14_same104.log`, `daraqutni_e15.log` | Mode A grid / frozen and Mode B on the e15 ent4 bindings (`run_ilal.py`, `ILAL_BOUND=ilal_bound_ent4.jsonl`, in a copy of the rescore ʿIlal dir); the e14 bindings scored on the same 104 cases; Dāraquṭnī |
| `tirmidhi_blind_v64.txt`, `tirmidhi_blind_v65.txt` | `tirmidhi_validate_v62.py` on v64 and v65 (held out; run after the rule was chosen) |
| `musnad_v7_v8.txt`, `item6_v4_v5.txt`, `run_*.log` | Musnad and Item-6 e14 → e15 |
| `a2_v3_e15.log`, `a2_dev_e15.log`, `a2_dev_e14.log` | A2 labels on the e15 chains; the dev set on both |
| `cluster_*.log`, `itemD5.log`, `itemG_calibrate5.log`, `itemG_sanity_a2_totals.txt` | downstream gates |

`who.py` and `alias_probe.py` import the staged `fusion_v49e15.py` from the working directory.
`cmpvar.py`, `uidfreq.py`, `asm65.py` and `cmp_corp.py` read the canonical e14 files from
`data/canonical/` by absolute path.
