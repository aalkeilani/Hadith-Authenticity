# Data: corpus, provenance, and artifacts

## Provenance

- **Text corpus:** the Shamela v4 text corpus, distributed as a dataset on
  Hugging Face (`AuthenticIlm/Shamela4_Full_DB`). Each book is a `pages.jsonl`
  of page records (page_id, book_id, part, page number, sequence number, body).
- **The library:** Phase 1 of the project collected the hadith and rijāl
  shelves of that corpus — **2,747 books** — converting each book's pages to a
  clean searchable `.txt` (header with title/author/category, page markers,
  part separators, HTML stripped) and uploading it to a Google Drive folder
  tree, "Hadith books", organized by Shamela category:
  كتب السنة (hadith collections) · شروح الحديث (commentaries) ·
  التخريج والأطراف (takhrīj) · العلل والسؤالات (ʿilal and questions) ·
  علوم الحديث (hadith sciences) · التراجم والطبقات (biographies) ·
  الغريب والمعاجم (gharīb and dictionaries, added by approval after the main
  run). Total ≈ 5 GB. The collector is `src/library/collect_books.py`
  (resumable; state kept in `state.json` + `catalog_rows.jsonl`).
- **Backbone book:** *Tahdhīb al-Kamāl* by al-Mizzī — Shamela book 1716,
  **19,002 pages**, with its table of contents (book 3076 export) of 10,456
  titles. The modern edition's cross-reference apparatus (Bashshār ʿAwwād
  Maʿrūf) is part of the digital text and is parsed separately from al-Mizzī's
  own text.
- **Held-out benchmark book:** *Taqrīb al-Tahdhīb* by Ibn Ḥajar (688 pages;
  8,728 entries) — grades never enter fitting (see docs/DESIGN.md).
- **Casebook:** *al-ʿIlal* of Ibn Abī Ḥātim, al-Ḥumayd edition — Shamela book
  1207 (~1,965 numbered question-cases), drawn from the Drive library;
  al-Tirmidhī's *al-ʿIlal al-Kabīr* (book 4873) is also in the library and
  unused so far.

The classical texts are public-domain heritage; see the note in
[../LICENSE](../LICENSE).

## Why data is not in this repository

The working artifacts total gigabytes (page corpora, per-version datasets,
graphs), and several are regenerable intermediates. The repository therefore
ships code + documentation + headline results only. `data/README.md` lists the
canonical artifact filenames; this document describes them.

## Canonical data artifacts (summary schemas)

All JSONL files are one JSON object per line, UTF-8.

| Artifact | Produced by | Contents (summary) |
|---|---|---|
| `tahdhib_pages.jsonl` | corpus download | Raw Tahdhīb pages: page_id, book_id, shamela_page_id, part, page_num, sequence_num, body. 19,002 records. |
| `tahdhib_toc.jsonl` | corpus download | TOC titles with page_id (10,456). Note: contains cross-reference/duplicate titles and *no* entry for some major narrators (e.g. Qatada) — a measured limitation (round 47). |
| `taqrib_pages.jsonl`, `taqrib_toc.jsonl` | corpus download | Taqrīb pages/TOC; source of the held-out grades + backbone metadata (ṭabaqa, death, tadlīs tier). |
| `tahdhib_stage1_v*.jsonl` | stage1_extract + finalize | Stage-1 narrator rows: entry, header, pooled verdict groups, teacher/student counts, death candidates, sama notes, comparatives. |
| `tahdhib_merged_v33f.jsonl` | assembly chain + death_date_fix | The canonical row dataset entering graph/entity work: 11,579 rows with death-parse repairs applied. |
| `spans.json`, `spans_repaired.json`, `spans_repaired2.json`, `spans_merged.json` | graph rebuild + span repairs | Row → character offset of its biography span in the normalized corpus (offsets are into the separator-free, sequence-ordered page concatenation). Merged file is the operative one. |
| `graph_uid3.jsonl` | graph_rebuild | Per-row bound teacher/student row ids + raw extracted name lists. |
| `tahdhib_merged_v35e.jsonl` | build_entity_dataset | **The entity dataset:** 9,704 entities, 18,529 pooled verdict groups (obs_2d as [integrity, memory] tier lists), member-row provenance per entity. |
| `entity_map_v3.json` | entity_map + projection | row_uid → entity_id for all 11,579 rows. All entity-space consumers must use this map. |
| `graph_e2.jsonl` | build_entity_dataset | Entity transmission graph: **60,009 unique directed edges**. |
| `sama_merged.jsonl` → `sama_uid.jsonl` → `sama_e2/e3.jsonl` | extraction streams + sama_link | Explicit-hearing records (critic, raw wording, polarity from wording); 1,167 records, 358 bound to entity pairs. |
| `tadlis_tiers.json` → `tadlis_tiers_e2.json` | tadlis_scan + projection | Concealment tiers for 107 rows / 97 entities (tier 3 ×57, 2 ×32, 4 ×18). |
| `fit_pass1_ent2_params.json` / `_posteriors.json` / `_validation.json` | fit_pass1_grm | Fitted critic parameters; per-narrator two-axis posteriors (5,335); held-out validation summary (copied into `results/`). |
| `pass2_delta_pair_ent2.jsonl` | fit_pass2_delta | 222 pair-specific Δ records (student entity, teacher entity, axis, mean, sd, n_obs). |
| `pass2_bt_ent2.json` | fit_bradley_terry | Bradley–Terry π: global per entity + scoped per hub (78 hubs; π coverage 1,069). |
| `layer3_edges_ent3.jsonl` | layer3_links | Per-edge p_link, hop_fidelity, honesty (102k+ edge records over graph variants; P_link mean ≈ 0.79). |
| `ilal_cases_stage1.jsonl` | ilal_extract | 2,358 numbered ʿIlal cases; 1,270 with parseable chains. |
| `ilal_cases_classified*.jsonl` | classification passes | 337 usable cases with mode, blamed index, category, critic, quote (+ Mode B hub/challenger/rivals enrichment). |
| `ilal_bound_ent2.jsonl` | ilal_bind | 269 cases bound in entity space (Viterbi); hop attestation ≈ 25%. |
| `ilal_modeA_results_ent3.json`, `ilal_modeB_results_ent3.json` | scorers | Full per-case benchmark details (copied into `results/`). |

## Regenerating the data

1. Obtain the Shamela v4 corpus (Hugging Face dataset above).
2. Optionally run `src/library/collect_books.py` to rebuild the .txt library.
3. Extract the Tahdhīb/Taqrīb page files into a working directory.
4. Follow the run order in [PIPELINE.md](PIPELINE.md).

Expect the full chain to take hours of compute and several GB of working
space; every long stage checkpoints (see CONTRIBUTING.md).
