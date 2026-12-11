# Improvement plan — automated Claude track (started 2026-12-11)

## 1. Goal, as stated and as inferred

**Stated goal (README, ONBOARDING):** re-examine traditional hadith
classifications with a probabilistic isnad-fidelity engine. Each tradition
gets a score with an uncertainty interval and a bottleneck narrator. The
score is built from narrator biographies, the transmission graph and
cross-book corroboration. It is a research instrument, not a fatwa machine.

**Inferred goals (from the design record and the repo):**

1. **Trustworthy, auditable numbers.** Doctrines 1–5 (identity over
   metrics, precision over recall, measure then claim, firewalled matn,
   held-out benchmarks) are the project's spine. Every improvement must make
   numbers *more checkable*, never just higher.
2. **A consumable product layer.** Phase 4 explicitly runs a "product track"
   (Item D core column, Item G intervals, "report layer"). Today the only way
   to read a score is to open a 5 MB JSON file. Nobody outside the three
   chairs can use the engine.
3. **Reproducibility.** 458 engine scripts with versioned names
   (`fusion_v49e3…e11`, `layer3_build_ent14…20`), no tests, no CI, no map
   from canonical artifact to the script that produced it.
4. **Phase-4 throughput.** The record names the bottleneck: Pax's
   verification time. Drafts that arrive pre-checked against the dev goldens,
   with counted outputs, cost Pax less.

## 2. Ground rules for the automated track (binding)

These follow `docs/CLAUDE_ROLE.md` and Gemini's round-98 guardrails.

- **Never write** to `data/`, `engine/`, `golden/`, `library/`, `results/`
  or `archive/`. Those are Pax's (single-writer rule). Automation adds only
  new directories: `explorer/`, `tests/`, `tools/`, `docs/proposals/`,
  `automation/`, and `collaboration/claude_inbox/round-*` for drafts.
- **Findings are proposals.** Data defects go into a report with file, row,
  count and a reproduction command. Nothing is "fixed" in canonical data.
- **Held-out stays held out.** Taqrib and Tirmidhi grades and every
  `*_acceptance.jsonl` golden are never used to tune anything. Parser drafts
  are scored on `*_dev.jsonl` only.
- **No ṣaḥīḥ/ḍaʿīf labels** anywhere in the product (round-112 ruling 10).
- **The demo must always work.** Every run ends with `python -m unittest
  discover -s tests` green and the explorer starting cleanly.

## 3. Findings from the initial review (2026-12-11)

Measured while building explorer v0. Each one is a proposal for Pax.

| # | Finding | Evidence |
|---|---|---|
| F-1 | Muslim's printed numbers restart per kitab: 4,147 duplicate `num` values in `six_books_fused_v61.json` (Bukhari 2, Abu Dawud 21, Ibn Majah 4, Nasa'i 2). Any join on `(book, num)` is ambiguous. | `explorer/build_index.py` join stats |
| F-2 | Item D (`tahdhib_core_columns.jsonl`) keys Six Books/Ahmad by printed num (str) but Item-6 books by `seq` (int). Item G (`report_layer_intervals.jsonl`) keys Item-6 books by str. Same field, three conventions. | join code in `build_index.py` |
| F-3 | Item D rows are in scored-unit order and join cleanly *positionally* (60,842/60,842 verified on num + fused). A Muslim join by key would attach the wrong core score to 4,000+ units. | `tests/test_explorer.py::test_sidecar_joins_are_clean` |
| F-4 | `fit_pass1_ent19_posteriors.json`: 79 `entry|header[:20]` keys hit >1 Tahdhib row; exact-header tiebreak resolves all but 4 rows. | build stats `posterior_key_ambiguous_rows` |
| F-5 | Matn bleed: Bukhari #1's matn in `matn_units.jsonl` runs into the editor's muqaddima («المقدمه ان الحمد لله نحمده…»). | explorer, `#/hadith/bukhari/1` |
| F-6 | Front-matter rows in `tahdhib_merged_v49ks.jsonl` (row 0 «قالوا في الإمام المزي…», row 1 «مقدمة المحقق…») sit in the narrator table. Whether any chain binds to them is unmeasured. | rows 0–1 |
| F-7 | Bottleneck concentration on collectors' shaykhs: ʿAbd Allah ibn Yusuf al-Tinnisi (Taqrib «ثقة متقن», 6 strong verdicts) is the weakest link in 313 units; Qutayba ibn Saʿid in 1,609. Possible structural bias at chain position 0. Needs measurement before any claim. | `#/bottlenecks` |

## 4. Work queue

The live queue with status is `automation/TASKS.md`. Tracks, in priority
order. Each automated run takes the top open task it can finish in one run.

**Track A — Explorer (the end-user demo).** Make one hadith's evidence fully
legible: per-hop link probabilities (Layer 3), cross-book corroboration
(clusters), narrator network, Arabic-normalised search, calibration views,
exportable evidence cards, one-command launch.

**Track B — Data-integrity audits (proposal reports).** Turn F-1…F-7 into
measured reports with counts and repro commands, then unscored-unit census,
Item-E tombstone candidates under the round-112 rule.

**Track C — Reproducibility.** Canonical-invariant tests, CI, a provenance
map (which script wrote which canonical file), a read-only re-measurement of
headline numbers (per-book medians, Spearman vs Taqrib).

**Track D — Phase-4 drafts in Claude's lane.** F1b parser revision for the
18 listed failure classes (round 115), dev goldens only; A2 classifier
fixes (HUKMAN formula gaps, Hibban 2925 speech frame). Delivered to
`collaboration/claude_inbox/round-F1b` etc. for Pax's gate.

## 5. Cadence and demos

- A scheduled task starts a fresh Claude session **every hour**.
- Each run: one task, tests green, a demo note in `automation/demos/`, and
  `DEMO.md` updated with what changed and how to see it.
- Runs push to branch `claude/eloquent-fermi-z300ek` only. Merging to
  `main` stays the owner's decision.
