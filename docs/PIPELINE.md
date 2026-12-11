# Pipeline: file map and run order

Every file in `src/` is a copy of a working prototype script, renamed for
clarity, with a header comment stating its role, inputs, outputs, and
prototype origin. The prototype originals live in the project's working
directory (`~/workspace/hadith-library/prototype/`); this repository is the
clean, shareable snapshot. **Copies, not moves** — the prototype remains the
live working tree.

## File map

| Repo file | Prototype origin | Role in one line |
|---|---|---|
| `src/library/collect_books.py` | `hadith-library/pipeline.py` | Phase-1 collector: Shamela v4 → per-book .txt → Drive library (2,747 books) |
| `src/extraction/stage1_extract.py` | `extract13.py` | Stage-1 deterministic Tahdhīb extractor (v0.4 lineage: segmentation, scopes, pooling) |
| `src/extraction/merge_stage2.py` | `merge_stage2.py` | Stage-2 wave-1 merge onto Stage-1 v19, with post-merge re-pooling |
| `src/extraction/stage1_assemble_merge.py` | `merge_all.py` | Assembly: Stage-2 waves 1+2 merged onto repaired Stage-1 (v24) |
| `src/extraction/stage1_assemble_v32.py` | `build_v32_final.py` | Assembly: builds v32f (restores wave-1 phrases; round-28 bug) |
| `src/extraction/stage1_assemble_v33.py` | `fix_v33.py` | Assembly: round-29 precedence lock → v33 |
| `src/extraction/death_date_fix.py` | `death_fix.py` | Death-date snippet re-parse (teen+miʾa misparse; 1007 → 117 class) |
| `src/extraction/span_repair.py` | `span_repair.py` | Span re-location v1: TOC-assisted (421 accepted) |
| `src/extraction/span_repair_order_constrained.py` | `span_repair2.py` | Span re-location v2: order-constrained header search (988 accepted; recovered Qatada) |
| `src/extraction/graph_rebuild.py` | `graph_rebuild5.py` | Checkpointed row_uid graph rebuild (final form; kunya-prefix guard) |
| `src/extraction/tadlis_scan.py` | `tadlis_scan.py` | Tadlīs tier recovery (107 rows) |
| `src/extraction/sama_link.py` | `relink_uid.py` | Re-links Δ_pair and samāʿ records onto row_uids via the rebuilt graph |
| `src/extraction/sama_repair.py` | `sama_repair.py` | Samāʿ lookback re-extraction for teacher-less records (28 recovered) |
| `src/entities/entity_map.py` | `entity_map2.py` | Row → entity map (span collisions, entry+core, Taqrīb no., stubs, overrides) |
| `src/entities/build_entity_dataset.py` | `build_entity_dataset2.py` | Entity projection + re-pooling → v35e, graph_e2, sama_e2, tadlīs_e2 |
| `src/model/fit_pass1_grm.py` | `fit_pass1_ent2.py` | Pass 1: global two-axis GRM (the frozen baseline fit) |
| `src/model/fit_pass2_delta.py` | `fit_pass2_ent2.py` | Pass 2: Δ_pair vs frozen Pass-1 (incl. round-49 relational-qualifier guard) |
| `src/model/fit_bradley_terry.py` | `bt_bind_ent2.py` | Comparative binding + baseline-anchored Bradley–Terry π (global + scoped) |
| `src/model/layer3_links.py` | `layer3_build_ent3.py` | Layer 3 edges: P_link × fidelity × honesty per directed edge |
| `src/benchmark/ilal_extract.py` | `ilal_extract.py` | ʿIlal stage 1: numbered cases + isnād parsing |
| `src/benchmark/ilal_bind.py` | `ilal_bind_ent2.py` | Viterbi chain binder (label-blind) |
| `src/benchmark/ilal_score_mode_a.py` | `ilal_score_ent3.py` | Mode A scorer (defect localization + wahm split) |
| `src/benchmark/ilal_score_mode_b.py` | `ilal_score_b_ent3.py` | Mode B scorer (hub divergence + coverage logging) |

## End-to-end run order

Working directory = a data directory holding the artifacts named in
[DATA.md](DATA.md). Scripts currently read/write fixed artifact filenames in
the working directory (a known wart — see "Gaps" below).

```bash
# 0. Library (optional; only to rebuild the .txt book library)
python src/library/collect_books.py

# 1. Extraction & assembly  (inputs: tahdhib_pages.jsonl, tahdhib_toc.jsonl)
python src/extraction/stage1_extract.py
#    [prototype chain: extract13 -> pipeline_finalize -> tahdhib_stage1_v19;
#     Stage-2 LLM shards run under the locked contract — see docs/DESIGN.md]
python src/extraction/merge_stage2.py            # -> v20
python src/extraction/stage1_assemble_merge.py   # waves 1+2 -> v2x
python src/extraction/stage1_assemble_v32.py     # -> v32f
python src/extraction/stage1_assemble_v33.py     # -> v33
python src/extraction/death_date_fix.py          # -> v33f

# 2. Graph integrity
python src/extraction/span_repair.py                       # -> spans_repaired.json
python src/extraction/span_repair_order_constrained.py     # -> spans_repaired2.json
python src/extraction/graph_rebuild.py                     # -> graph_uid3.jsonl
python src/extraction/tadlis_scan.py                       # -> tadlis_tiers.json
python src/extraction/sama_link.py                         # -> sama_uid.jsonl
python src/extraction/sama_repair.py                       # -> sama_repaired.jsonl

# 3. Entities
python src/entities/entity_map.py              # -> entity_map_v3base.json
python src/entities/build_entity_dataset.py    # -> v35e + graph_e2 (60,009 edges)

# 4. Model
python src/model/fit_pass1_grm.py              # -> params/posteriors/validation
python src/model/fit_pass2_delta.py            # -> 222 Delta_pair records
python src/model/fit_bradley_terry.py          # -> pi (1,069 entities, 78 hubs)
python src/model/layer3_links.py               # -> layer3_edges_ent3.jsonl

# 5. Benchmark (validation only)
python src/benchmark/ilal_extract.py           # -> ilal_cases_stage1.jsonl
#    [classification passes under the locked schema — docs/BENCHMARKS.md]
python src/benchmark/ilal_bind.py              # -> ilal_bound_ent2.jsonl
ILAL_BOUND=ilal_bound_ent2.jsonl python src/benchmark/ilal_score_mode_a.py
ILAL_BOUND=ilal_bound_ent2.jsonl python src/benchmark/ilal_score_mode_b.py
```

## Gaps and known warts (stated, not hidden)

- **`pipeline_finalize.py` is not in this snapshot.** The prototype's Stage-1
  finalize chain (Taqrīb join passes → critic canonicalization → whitelist
  roles) exists in the working tree as `pipeline_finalize.py` plus the
  `taqrib_join*.py` family; it was outside the canonical copy set for this
  snapshot. The assembly scripts above consume its outputs
  (`tahdhib_stage1_v19/v24.jsonl`). Porting it is a named TODO.
- **`merge_stage2.py` imports the prototype's `extract12` module** for shared
  lexicon/helper code (the final extractor is `extract13`). Running it
  standalone requires that module alongside; noted in its header.
- **Stage-2 LLM shard production is not a single script.** The residue
  classification ran as sharded worker passes under the locked contract
  (docs/DESIGN.md); the shard inputs/outputs are data artifacts, and the
  merge side is fully scripted here.
- **`sama_repair2.py`** (entity-sibling span expansion variant) exists in the
  prototype and produced identical yield (28) to `sama_repair.py`; only the
  canonical `sama_repair.py` is copied.
- **Fixed filenames / no CLI.** Prototype scripts read and write hard-coded
  artifact names in the working directory and select inputs via environment
  variables in a few cases (`ILAL_BOUND`). A configuration pass (argparse +
  a single `config` for artifact paths) is the first refactoring a
  collaborator should propose.
- **Versioned intermediates.** The prototype accumulated ~85 scripts across
  50 rounds (extract.py → extract13.py, fit_pass1.py → fit_pass1_ent2.py, …).
  This snapshot copies only the canonical final form of each stage; the full
  archaeology remains in the working tree and in the design record.
