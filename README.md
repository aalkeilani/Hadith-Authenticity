# Hadith Authenticity — a probabilistic re-examination engine

A research project that re-examines traditional hadith classifications
(صحيح، حسن، موضوع، مرسل، غريب…) with a probabilistic model: every hadith
receives an authenticity/credibility score with an uncertainty interval,
built from narrator biographies (علم الرجال / الجرح والتعديل), transmission
graphs, and cross-book corroboration.

**This is a research instrument, not a fatwa machine.** Scores are
evidence-weighted estimates with explicit uncertainty — a مجهول (unknown)
narrator widens the interval rather than zeroing the score.

## Status (December 2026) — Phase 4 of 4, in progress

- **Phase 1 — Corpus:** ~2,750 books collected in searchable digital Arabic
  text (hadith collections + narrator-biography works). See `library/`.
- **Phase 2 — Design:** the scoring model, gates, and benchmarks are locked
  in the design record (`docs/design-record/GOAL.md`, rounds 1–116).
- **Phase 3 — Backbone built and frozen:** 11,047 narrator rows
  (Tahdhib-based, with verdict groups), an 88,405-edge transmission graph,
  Layer-3 link probabilities, and frozen narrator posteriors.
  60,842 units across 11 books carry scores (Six Books fusion, Musnad
  Ahmad, Muwatta, Darimi, Ibn Khuzayma, Ibn Hibban + cluster layer).
- **Phase 4 — in progress:** sequence A → A2 → E → one combined 11-book
  rescore → B0 → B1 (shawahid corroboration layer), with the report layer
  (score intervals) in parallel.
  - Item A (binder terminal-repair) — **closed**: synthesis terminal
    captures fell 1,221 → 276; binder `fusion_v49e11` adopted.
  - Item A2 (marfuʿ/mawquf classifier) — **live** at the combined rescore:
    `a2_labels_v11.jsonl` labels 73,605 chained units, a column beside the score.
    Acceptance set (run by Antigravity): decided 57/58, headline 42/42 (review 143).
  - Item D (Tahdhib-core sidecar) and Item G (Monte-Carlo score
    intervals) — **done**.
  - Item E (residue sweep: duplicate tombstones + identity bindings) —
    round E1 delivered (birth-year and era-gate repairs, deterministic
    graph builder g9, candidate graph_v49g3; Daraqutni and Modes A/B
    unchanged); accepted by Antigravity, adoption at the combined rescore. See `collaboration/claude_inbox/round-E1/`.
    Round E2 (decisions 119-120: Taqrib-join repair, Companion flag, synthesis twins,
    pointer rows, entry-head span alignment g10 -> candidate v49ksc + graph_v49g4;
    Daraqutni 75/92, Mode B 51/89, binder golden 46/50, Mode A 36/68/36) accepted with fixes
    (ruling 120); fixes landed. Decision 121 (Pass-1 sigma_beta singularity; the beta = 0 repair
    fit_pass1_ent21) ruled Z + T1: adopted at the combined rescore after its cascade gates.
    See `collaboration/claude_inbox/round-E2/`.
    The 121 cascade is built (fit_pass1_ent21 -> fit_pass2_rank8 -> layer3_build_ent21) and every
    ruling-121 gate passes: Sufyan -> al-Zuhri delta -0.622, Daraqutni 77/92, Mode A 37/71/33,
    Mode B 50/89. See `collaboration/claude_inbox/round-121-cascade/`.
  - Combined rescore (decisions 122–124) — **done; promoted to `data/canonical/` in PR #1**.
    Stack: narrator table `v49ksc`, graph g4 (69,030 edges), Pass-1 `ent21`, Pass-2 `rank9`,
    Layer-3 `ent22`, binder `fusion_v49e14`. Scores for 61,588 units across 11 books, 5,091 matn
    clusters (deterministic), A2 labels, Item D and Item G rebuilt. Gates: Daraqutni 77/92,
    Mode A 37/71/33, Mode B 50/89, binder golden 47/50, Tirmidhi blind ρ 0.240 (was 0.116).
    See `collaboration/decisions/124-rescore-a2-step7-gates.md` and `data/canonical/MANIFEST.md`.
  - Binder e15 / e16 and graph g6 (decisions 126–128) — **accepted (reviews 132, 133); promoted to
    `data/canonical/` on `claude/promote-e16-g6`, after PR #1**. Graph `graph_v49g6` (71,904 edges), Pass-2
    `rank10`, Layer-3 `ent23`, binder `fusion_v49e16`. Scores for 60,926 units (was 61,588), 5,127 clusters.
    Gates: Daraqutni 79/92, Mode B 51/88, binder golden 48/50, Tirmidhi blind ρ 0.285 (was 0.240);
    Mode A 37/102 (was 38/106). See `collaboration/decisions/128-g5-graph-v49g6.md` section K.
  - Binder e17, names the binder could not see (decision 129) — **accepted (review 135); promoted to `data/canonical/` on
    `claude/promote-e17`, after `claude/promote-e16-g6`**. al-Layth 662 → 2,180 bound hops, al-Humaydi 0 → 82; scores for
    61,390 units (was 60,926), 5,138 clusters. Gates hold or improve; Tirmidhi blind ρ on common units 0.2851 → 0.2822.
  - Binder e18 and the page order of the source texts (decisions 130, 131) — **accepted (reviews 138, 140); merged to `main` in PR #3**. Names such as «زيد، هو: ابن أسلم» are read, five of the Six
    Books and the Musnad are read in page order, and the Musnad knows 345 sections by their Companion (was 9). Scores for 62,637
    units (was 61,390), 5,809 clusters. Gates hold; Tirmidhi blind ρ 0.288.
  - Page order of Ibn Hibban (decision 132) — **accepted (review 142); promoted to `data/canonical/` on `claude/132-page-order`**. More than half of
    his hadiths were cut or ran into another page; 715 chains change. Scores for 62,671 units (was 62,637), 5,902 clusters.
  - Muslim's records (decision 133) — **promoted to `data/canonical/` on `claude/133-muslim-records` (reviews 144 to 146)**. Routes without a number of
    their own were read as part of the hadith printed before them; they now go to the hadith with their serial. Scores for 62,723 units
    (was 62,671), 6,094 clusters, 366 with Bukhari and Muslim (was 256).
  - B0 (bare Companion-count proxy test) — paused by its own precision bar (decision 125,
    round 128); the next reading runs on graph g6.
  - Item F1 (Musnad al-Tayalisi + Musnad al-Humaydi parsers) — round F1b
    accepted by Antigravity (dev 53/53, acceptance 39/52, no longer
    held out); a fresh acceptance sample is needed before promotion.
  - Skipped narrators (decision 135) — **promoted to `data/canonical/` on `claude/135-skipped-narrators` (ruling 148, review 150)**. The binder `fusion_v49e20` reads men
    it used to jump over or to lose at the end of a chain («أن أبا هريرة قال»). In the Six Books and the Musnad the ends lost fall from 3,081 to 539 by our own auditor, and 1,718
    more units carry the label MARFU_MUSNAD. Scores for 63,089 units. See `collaboration/decisions/135-skipped-narrators.md`.
  - Item-6 parsers (decision 136) — **promoted to `data/canonical/` on `claude/136-item6-skipped` (ruling 151, review 152)**. The parsers of the Muwatta, Darimi, Ibn Khuzayma and Ibn Hibban read chains to
    their end and leave out men of the story. 13,643 of these units have a score (was 13,537); clusters 6,793 (was 6,269). See `collaboration/decisions/136-item6-parsers.md`.
  - Joined routes (decision 137) — **promoted to `data/canonical/` on `claude/137-joined-routes` (review 153)**. The same four parsers split two routes that the books print as one line; 107 units change,
    13,653 have a score (was 13,643), none is lost. See `collaboration/decisions/137-joined-routes.md`.
  - Binder e21 (decision 138) — **promoted to `data/canonical/` on `claude/138-binder-e21` (review 154)**. The reader of the Six Books and the Musnad knows more second routes and more ways of
    introducing a man. 49,842 of their hadiths have a score (was 49,552), 408 more units carry MARFU_MUSNAD, 26 units score below their best single chain (was 37). See `collaboration/decisions/138-binder-e21.md`.
  - Every man his own rating (decision 139) — **promoted to `data/canonical/` on `claude/139-rating-by-uid` (review 155)**. 105 narrators carried another man's rating through a short key, and 599 rows
    critics' verdicts that cannot be shown to be theirs, many said of namesakes. Chains and labels stay; 1,618 units rise by more than 0.05, 9 fall by as much, the median moves by −0.007; Tirmidhi blind ρ 0.291 (was 0.285). See `collaboration/decisions/139-rating-by-uid.md`.

Frozen benchmarks: Spearman ρ 0.708 against held-out Taqrib grades
(never used as features); Daraqutni agreement 74/92 (hard no-regression
gate); Mode A / Mode B transfer suites in `docs/BENCHMARKS.md`. On the
canonical stack: Pass-1 ρ 0.725 (ent22, the 1,423 men of the frozen cohort with a row of their own), Daraqutni 79/92.

## Repository layout

| Path | What it holds |
|---|---|
| `WHITEPAPER.md` | The project whitepaper |
| `docs/` | Design docs (DESIGN, PIPELINE, DATA, BENCHMARKS, GLOSSARY, ROADMAP, CLAUDE_ROLE, ONBOARDING, AUDIT_STEP0) + all round reports, specs and item notes from the working directory |
| `docs/design-record/` | `GOAL.md` — the complete design record, rounds 1–116, plus the goal workspace files |
| `library/` | The Phase-1 library: `pipeline.py`, the book catalog (`Hadith_Library_Catalog.csv`, `catalog_rows.jsonl`), collection state, and `data/` |
| `engine/` | All engine code (450+ Python files): parsers, the chain binder (`fusion_v49e22.py` is the adopted binder; it built the canonical stack), graph rebuilds, scoring passes, evaluators. File names are preserved exactly as worked — scripts reference each other by these names |
| `data/canonical/` | The frozen canonical stack (binder e22 on graph g6, decisions 130 to 139): `tahdhib_merged_v49kt.jsonl`, `graph_v49g6.jsonl` (+ edges), `layer3_edges_ent24.jsonl`, `fit_pass1_ent22_posteriors.json`, the Pass-2 files, the fused score files (`six_books_fused_v72`, `musnad_ahmad_scored_v14`, `item6_books_fused_v13`), A2 labels, cluster files, the Item-D sidecar and Item-G intervals. `MANIFEST.md` gives hashes and staging names; the stacks it replaced are in `data/artifacts/canonical_pre155/`, `canonical_pre154/`, `canonical_pre153/`, `canonical_pre151/`, `canonical_pre150/`, `canonical_pre146/`, `canonical_pre143/`, `canonical_pre141/`, `canonical_pre135/`, `canonical_pre132/` and `canonical_pre124/` |
| `data/texts/` | Raw book texts as parsed (Musnad Ahmad, Tayalisi, Humaydi, Tahdhib assembly…) |
| `data/units/` | Parsed per-book unit files and cluster-unit files |
| `data/artifacts/` | Every other working artifact: intermediate passes, shard outputs (`*_shards/`, `stage2_*`, `phrase_pass_*`, `relay/`), audits, diagnostics |
| `golden/` | Hand-labelled golden sets that gate every component (item-6 parsers, A2 classifier, terminal binder, F1 parsers) |
| `collaboration/` | Claude's delivered rounds (`claude_inbox/`) — parser/classifier drafts that Pax verified against the goldens before adoption |
| `results/` | Evaluation results and summaries (Six Books, Tirmidhi validation, Daraqutni…) |
| `archive/` | Parser backups (`.bak_*`) and run logs, kept for provenance |

## How work is verified

No component ships on its author's say-so. Parsers and binders must pass
hand-labelled golden sets; design changes are adjudicated in the design
record; benchmark suites (Tirmidhi, Daraqutni, Mode A/B) are frozen and
act as no-regression gates. Division of labour: Pax (architecture,
verification, sole writer of the canonical datasets), Claude (code audit,
parser/classifier drafts — proposal tables only), Gemini (design
adjudication).

## Working copies

This repository is the organized archive of the project. The live working
directories (Pax's machine) remain the source of new work; verified
milestones are pushed here.
