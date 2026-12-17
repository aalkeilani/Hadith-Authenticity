# Item E, round E2 — report (Claude Code, 2026-12-17)

E2 implements ruling 119 (Antigravity) and the two further defects of decision 120. The result
is a candidate narrator table, `tahdhib_merged_v49ksc.jsonl`, and a candidate graph,
`graph_v49g4`. Nothing in `data/canonical/` changed. Adoption happens at the combined rescore,
after review.

## Pipeline (reproducible; scratch dir, inputs staged from data/ and round-E1)

```
python itemE2_taqrib_audit.py        # -> itemE2_taqrib_audit.jsonl   (needs tahdhib_pages/toc, asm_c.txt, extract13.py)
python itemE2_sahabi_audit.py        # -> itemE2_sahabi_audit.jsonl
python itemE2_pointer_audit.py       # -> itemE2_pointer_audit.jsonl
python itemE2_apply.py --only swap,purge,home,deaths,e1,sahabi --edges graph_v49g3_edges.jsonl
PYTHONHASHSEED=any python graph_rebuild_g10.py      # pre-pass graph, renamed graph_v49g4pre_edges.jsonl
python itemE2_apply.py --edges graph_v49g4pre_edges.jsonl   # all steps; rule 8(b) on the corrected graph
python graph_rebuild_g10.py          # final graph_v49g4
```

- The two passes exist because twin rule 8(b) needs the corrected graph. The g3 graph read
  many rows' lists from other entries.
- g10 is deterministic: `graph_v49g4_edges.jsonl` and `graph_v49g4.jsonl` are byte-identical
  under `PYTHONHASHSEED` 1 and 12345.

## Table changes (v49ksb → v49ksc; manifest `itemE2_changes.jsonl`, counts `itemE2_summary.json`)

| Step | Rule (decision) | Rows |
|---|---|---|
| swap | mutual SWAP pairs, cross fit ≥ 2.5 both ways, unique in the bucket (119-1) | 17 pairs |
| purge | CONFLICT_NAME joins → `taqrib` None, kept as `taqrib_misjoin` (119-2a) | 260 |
| home | purged entry to its unique backbone home, inverse-unique (119-2b) | 73 (40 held: home has an entry) |
| twins | SYN_UNIQUE synthesis row → backbone twin, four guards (119-5) | 138 (held: 8(b) 129, target has entry 118, death conflict 10, collision 8, home claim 1) |
| e1 | round-E1 ruled tombstones not already made by `twins` | 3 (10019→1014, 10347→3086, 10669→4629; the other 2 were twins with the same targets) |
| sahabi | v2b text rule (119-4) | 607 → False, 235 → True (live is_sahabi 786) |
| deaths | Step-1A v4 re-run on rows whose entry changed (119-3) + E2-d guard (120) | 75 prelim / 27 final |
| pointers | resolvable cross-reference rows tombstoned into their entry (120-P) | 104 |

Before/after:
- Live rows: 11,010 → 10,765.
- Live rows with a Taqrib entry: 7,508 → 7,318.
- No row was edited by hand. The invariant holds: no live row whose entry E2 introduced or
  changed shares that Taqrib number with another live row.
- The 45 pre-existing duplicate numbers among untouched joins are counted, not changed. They
  include the AGREE homonym misjoins the ruling asked to log (3724, 4274, 5422, 6844, 9748).

### Audit results (ruling-119 versions)
**Taqrib audit:**
- AGREE 5,607
- SHORT 333
- CONFLICT_NAME 260 (287 before the ruling's guards; 27 rescued by the «عبد» glue, sigla and
  lead-in fixes)
- CONFLICT_DEEP 74
- VARIANT 34
- SWAP 34
- ALT_AGREE 9
- XREF_AGREE 6
- Synthesis rows: UNIQUE 404, NONE 671, MUBHAM 33, AMBIG 43

No AGREE join became worse than in 09f4c98.

**Companion flag (v2b):** measured on AGREE joins against Taqrib tabaqa 1, used only as a
check and never as an input:

| | Precision | Recall |
|---|---|---|
| old flag | 0.541 | 0.872 |
| v2b | 0.927 | 0.892 |

One fix since the ruling: the opening of «X. عن: …» now stops at «عن:». Row 7280, Abu Nasr
al-Hilali, was flagged from his teacher's chain. 3 rows changed; precision and recall are
unchanged.

### Large death moves (all 11 with |Δ| > 10 hand-read)
**Right:**
- 3482 Ibn ʿUmar 224 → 73.5
- 792 Thabit al-Bunani 215 → 123
- swap pairs:
  - 3081 al-Nufayli 99 → 234 ⇄ 9724 Abu Hashim 234 → 98.5
  - 4000/4001 ʿAli ibn Nasr al-Jahdami elder/younger 250/187 → 187/250
- 4927 Muhammad ibn Sinan al-Qazzaz 223 → 271
- 9442 Abu Hamza al-Sukkari 261 → 167.5
- 9719 Ibn ʿAwn 91 → 151. This agrees with the round-101 manual override; the stored 91 was
  stale.

**Unknown:**
- 3832 ʿAtaʾ ibn Abi Marwan 135 → 162.5. Both of its death candidates read like another
  man's entry, a pre-existing extraction defect.

**Wrong in the first run:**
- 4902 Muhammad ibn Saʿd ibn Zurara 148 → 230. His only teacher is Abu Umama (d. 86); the 230
  came from another man's sentence. With the old entry purged he had no era window, so the
  restored candidate went untested. **E2-d** (decision 120): with no window, a restored
  candidate must fit at least one dated graph teacher (−5 ≤ d − dt ≤ 85, the widest bound of
  era_strict). It fires on this one row only; the other 13 window-less restorations are kept
  (Zakariyya ibn Abi Zaʾida 147, Ibn Abi al-Mawal 173, Abu Bakr ibn ʿAbd al-Rahman 94, Ibrahim
  ibn Abi Shayba 265 …).

## Graph g10 (graph_v49g4) — decision 120-G

| | g3 (E1) | g4 (E2) |
|---|---|---|
| spans | 9,194, of which 2,643 start off an entry head | 8,286, all on entry heads |
| edges | 88,080 | 69,030 |
| chain-attested edges | 10,101 (0.115) | 11,363 (0.165) |
| hop-instance coverage | 0.435 | 0.454 |
| frequent hops covered | 2,638 / 5,875 | 2,836 / 5,875 |
| reciprocal | 10,589 | 17,261 |
| era plausibility | 0.997 | 0.997 |

- Canaries hold: Malik → al-Zuhri reciprocal, Hisham → ʿUrwa kin_resolved, Ibn ʿUyayna →
  al-Zuhri reciprocal, Shuʿba → Qatada reciprocal.
- **Edges only in g3: 34,884**, of which students_only 20,131 and teachers_only 8,400.
- **Edges only in g4: 15,834**, of which reciprocal 3,134.
- Largest degree corrections (`graph_g3_to_g4_summary.json`):
  - «محمد غير منسوب» (9863): 418 → 18 teachers.
  - Hisham ibn ʿUrwa: 253 → 40 teachers.
  - Ibn ʿUmar: 8 → 155 students.
  - Ibn ʿAbbas: 14 → 138 students.
  - Thabit al-Bunani: 2 → 117 students.
- E1 identity bindings: 5 of the 6 ruled BIND pairs now come from the correctly placed lists.
  The sixth (9696 → 4727, Yunus ibn Muhammad ← al-Layth) is added by rule with provenance
  `identity_bound_e1`.

## Gates (final stack: v49ksc + graph_v49g4; `gates_E2.json`)

| Gate | Required | E1 | E2 |
|---|---|---|---|
| Daraqutni (baseline / transfer / + mursal) | ≥ 74/92 | 74 / 75 / 76 | **75 / 75 / 76** |
| ʿIlal Mode A Top-1 / Top-2 / Cat | 38/68/35 (ruling 119) | 38 / 68 / 35 | **36 / 68 / 36** — Top-1 −2, Cat +1 |
| ʿIlal Mode B | 50/89 | 50/89 | **51/89** |
| Binder golden (itemA_gate) | ≥ 46/50 | 46/50 | **46/50** |
| Era plausibility, canaries | hold | 0.997, pass | 0.997, pass |
| Maʿmar → al-Zuhri, Sufyan ibn Ḥusayn → al-Zuhri edges | present | yes | yes |
| Qatada students / teachers | — | 111 / 130 | 109 / 125 |

**Mode A: two Top-1 cases lost — a stated gate miss, put to the ruling in decision 120.**
- Case flips: lost 205, 264, 1306; gained 431.
- Ablation: E2 rows + E1 graph gives 37; E1 rows + E2 graph gives 37. Each half costs one case.
- All three lost cases ride on wrong bindings in the frozen `ilal_bound_ent3.jsonl`:
  - 205: «أبي هريرة» is bound to 6984, a mawla «أبو عبد الله المدني». The new, correct edge
    Dawud ibn Qays → Nuʿaym al-Mujmir moves the blame down the chain.
  - 264: «ابن أبي ليلى» is bound to 4285 ʿImran, and «ابن عمر» to 9186 ʿUmar. The v2b flags
    (Nafiʿ no longer a Companion, ʿUmar now one) are right, but they change hop losses on a
    misbound chain.
  - 1306: «أبي جعفر الرازي», «حميد» and «أنس» are all bound to other men.
- BENCHMARKS.md puts the interval at n ≈ 90 per mode near ±0.10. The benchmark binding is held
  out and is not refit here.

**Binder golden:**
- Case 22 passes again: twin 10600 → 4153 removed the ambiguous father.
- Case 30 fails. «عبد الرحمن بن أبي بكرة عن أبيه» now binds the son to backbone 3260, which
  is right. The kin hop no longer lands on pointer row 6650, but it cannot reach 5914 either:
  5914's stored header stops before «أبو بكرة», and `resolve_father` reads the teacher's ism.
  In E1 the case passed only through the synthesis twin 10387.
- Cases 23, 37 and 47 also failed in E1.

**Pass-1 Spearman vs held-out Taqrib** (`fit_pass1_ent19.py` refit; `frozen_eval_ent19` method):

| Fit | Frozen cohort (n≥3) | Common expanded |
|---|---|---|
| ent19 canonical (fit on v49is) | 0.708 | 0.581 |
| refit on v49ksb (control, E1 table) | 0.690 | 0.556 |
| **refit on v49ksc (E2)**, frozen labels | **0.697** | **0.568** |
| refit on v49ksc (E2), repaired labels | 0.697 (n = 1,427) | 0.666 (n = 1,807) |

Live cohort, common to both refits, n ≥ 3:

| Labels | Control (ksb) | E2 (ksc) |
|---|---|---|
| frozen ksb labels | 0.616 | 0.624 |
| repaired ksc labels | 0.622 | 0.624 |

- The fit's own validation: control 0.569 / 0.633, E2 0.585 / 0.643.
- E2 improves on its control everywhere.
- The gap to 0.708 predates E2. It is the round-101 group moves (GOAL round 101: ent20 0.692,
  "the entire cost sits in the group moves"). Those moves are in v49ks/ksb, while the frozen
  posteriors were fit on v49is.
- Decision 120 asks whether the combined rescore keeps the frozen ent19 posteriors or refits.
- The Sufyan ibn Ḥusayn Δ ≈ −0.64 regression case is a Pass-2 delta. Pass-2 is frozen and was
  not refit in E2.

## Residuals (known, not fixed here)
- Death candidates are mis-scoped on some rows (3832 reads ʿAtaʾ al-Khurasani's entry). This is
  a stage-1 extraction defect; E2 only re-applies the rules.
- Pointer rows: BULLET_HOLD 67, NONE 51, AMBIG 6 and XREF_ENTRY 20 stay live.
- 187 purged entries are not homed. Each row keeps its object as `taqrib_misjoin`.
- AGREE homonym misjoins (same ism and father, wrong man) are invisible to the nasab test.
  The E1 ruling caught 3 by hand reading; a rule-level detector is future work.
- The frozen ʿIlal binding `ilal_bound_ent3.jsonl` has wrong bindings: 3 of the lost Mode A
  cases above, and earlier rounds' Item-A residue.

## Files
- `engine/itemE2_taqrib_audit.py`, `itemE2_sahabi_audit.py`, `itemE2_pointer_audit.py`: audits.
- `engine/itemE2_apply.py`: the apply.
- `engine/graph_rebuild_g10.py`: the graph build.
- This directory:
  - `itemE2_changes.jsonl`: every change and its rule.
  - `itemE2_summary.json`.
  - `itemE2_pointer_audit.jsonl`.
  - `itemE2_taqrib_audit_nonagree.jsonl`: every non-AGREE verdict.
  - `itemE2_sahabi_changed.jsonl`: 842 flag changes with formula.
  - `graph_g3_to_g4_summary.json`.
  - `gates_E2.json`.
