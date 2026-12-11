# Automated work queue

Rules: take the FIRST task with status `open` whose dependencies are done.
Set it to `in-progress <UTC timestamp>` in your first commit. If a task is
`in-progress` with a timestamp older than 3 hours, treat it as abandoned and
take it over. Mark `done <date>` with a one-line result when finished. Split
a task that will not fit in one run: finish part 1, add the rest as a new
`open` task directly below it. Add new tasks you discover at the end of the
right track, never at the top.

Ground rules: docs/IMPROVEMENT_PLAN.md §2 (never write data/, engine/,
golden/, library/, results/, archive/; acceptance goldens and Taqrib/Tirmidhi
grades never used for tuning; no sahih/da'if labels; tests green at the end).

## Track A — Explorer

- [x] A0 Explorer v0: index build, hadith/narrator/bottleneck/text views — done 2026-12-11
- [ ] A1 Per-hop link panel: for each hop of a chain show P_link and provenance from `layer3_edges_ent20h.jsonl` and the graph edge `prov`; highlight hops with no graph edge. — open
- [ ] A2 Corroboration panel: from `eleven_books_clusters_fused_stem6.json` show the cluster a unit belongs to (books, per-book scores, fused cluster score vs best single) with links to sibling units. First establish how cluster ids map to units (check `data/units/item7_cluster_units.jsonl`). — open
- [ ] A3 Arabic normalisation for search: strip harakat/tatweel, unify alef/ya/ta-marbuta in a normalised column; narrator and text search use it. — open
- [ ] A4 Narrator ego-network SVG (teachers/students, edge provenance colours, node colour = memory posterior). No external JS libraries. — open
- [ ] A5 Calibration & benchmark view: Item G interval widths by book; engine memory posterior vs held-out Taqrib grade (display only, clearly labelled held-out). — open
- [ ] A6 Evidence card export: per-hadith permalink + JSON/Markdown download with score, interval, chains, bottleneck, critics' words. — open
- [ ] A7 One-command launch: `run_demo.sh` / `run_demo.ps1` that checks Python, builds the index, opens the browser; sparse-checkout instructions so users need only ~300 MB, not 3 GB. — open
- [ ] A8 Arabic UI toggle (labels in Arabic, full RTL layout). — open

## Track B — Data-integrity audits (proposal reports → docs/proposals/)

- [ ] B1 Key-uniqueness audit (findings F-1…F-4): counts per book and per artifact, the recommended unique key (book, position) and a migration note for Pax. — open
- [ ] B2 Matn-bleed audit (F-5): find units whose matn includes editor front-matter or runs past the next unit; counts per book, examples, repro script in tools/. — open
- [ ] B3 Front-matter rows (F-6): list non-narrator rows in tahdhib_merged_v49ks; count chain bindings to them in all fused files. — open
- [ ] B4 Bottleneck position study (F-7): distribution of bottleneck chain position; position-0 rate vs posterior; is it structural? Report only, no rescoring. — open
- [ ] B5 Unscored-unit census: why `fused` is None per book (unbound link, empty chain, balagha, ...), with counts. — open
- [ ] B6 Item-E tombstone candidates: synthesis rows (uid > 9830) duplicating backbone rows by the round-112 rule (≥2 shared graph neighbours OR ≥1 shared neighbour of degree < 20); proposal table. — open

## Track C — Reproducibility

- [x] C0 Explorer smoke/integrity tests (tests/test_explorer.py) — done 2026-12-11
- [ ] C1 GitHub Actions workflow running the tests on the claude branch (sparse checkout of data/canonical + data/units only). — open
- [ ] C2 Canonical invariant tests: counts in README/BENCHMARKS (11,047 rows, 88,405 edges, 60,842 units, per-book medians) re-measured from data/canonical; any doc/artifact mismatch reported, not "fixed". — open
- [ ] C3 Provenance map: static scan of engine/ for which script writes which data/canonical file and reads which inputs; docs/PROVENANCE.md. — open
- [ ] C4 Read-only re-measurement of Spearman vs held-out Taqrib from the ent19 posteriors (frozen cohort definition from results/frozen_cohort_keys.json); compare to the 0.708 headline. — open

## Track D — Phase-4 drafts (Pax gate; dev goldens only)

- [ ] D1 F1b: revise collaboration/claude_inbox/round-F1 parsers for the 18 failure classes listed in docs/design-record/GOAL.md round 115; score on golden/golden_f1_*_dev.jsonl only; deliver to collaboration/claude_inbox/round-F1b with a report. Split into parts if needed. — open
- [ ] D2 A2 classifier fixes (round 116): HUKMAN formula gaps, Hibban 2925 speech frame, يرفعه/يبلغ به = explicit attribution; deliver to collaboration/claude_inbox/round-A2b. — open
