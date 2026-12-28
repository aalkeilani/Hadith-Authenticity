# AGENTS.md

Shared rules for every AI agent working in this repository: Claude Code and
Antigravity. `CLAUDE.md` imports this file; keep the rules here only.

## What this repository is

A probabilistic re-examination of hadith classifications. Each hadith gets an
authenticity score with an uncertainty interval, built from narrator biographies
(Tahdhib-based backbone), an 88k-edge transmission graph, and cross-book
corroboration. It is a research instrument: scores are evidence-weighted
estimates, not rulings. Keep that register in code comments and docs.

This repo is the project's working home. Historical work ran in Pax's working directory
(`~/workspace/hadith-library/prototype/`). New work happens in this repository. Current status and phase plan: `README.md`. The full
design record (rounds 1–116) is `docs/design-record/GOAL.md`.

## Roles and hand-off (supersedes the old Pax/Claude/Gemini split)

- **Abdulwahab** — director. Sets goals. Since 2026-12-28 Claude merges its own pull
  requests once Antigravity's review says MERGE and the gates pass (his instruction). Keep messages to
  him short; ask only direct questions.
- **Claude Code** — builder. Writes and runs code, rebuilds data, runs the gates
  and benchmarks, keeps the docs and design record current, opens PRs.
- **Antigravity** — design judge and second reader. Reviews Claude's PRs, rules
  on open design questions, and may build items itself.

Hand-off protocol:
1. Never edit another agent's branch. Claude uses `claude/*`, Antigravity uses
   `antigravity/*`. All changes reach `main` through a PR.
2. Every PR is reviewed by the other agent before merge. Review findings go in
   the PR or in `collaboration/reviews/<PR#>-<agent>.md`. The author fixes or
   refutes each finding with a measurement.
3. Open design questions go in `collaboration/decisions/NNN-<slug>.md`: question,
   options, measurements, ruling, and who ruled. This continues the round
   numbering of `docs/design-record/GOAL.md`.
4. `data/canonical/` changes only through a merged PR that states before/after
   counts and passes the regression cases below.

## Evidence discipline (from `CONTRIBUTING.md`)

- Every claim must be measured against the corpus before it counts. Bring numbers
  or label the claim unmeasured.
- Report regressions in the same breath as wins.
- Fix by rule, never by hand-editing data records. Report before/after counts.
- Held-out data stays held out: Taqrib grades and ʿIlal cases are never fitted.
  Never tune constants on a benchmark.
- Absence is not evidence unless the source is exhaustive. An unattested hop is
  neutral.
- Arabic: normalize only for *matching* (diacritics, hamza/ة/ى). Never store the
  normalized form over the original text.
- After patching a script, grep it to confirm the patch landed before running it.

## Layout notes that aren't obvious

- Docs (`PIPELINE.md`, `DATA.md`, script headers) refer to `src/...`. In this
  repo that tree is **`engine/`** (`engine/extraction`, `entities`, `model`,
  `benchmark`, `library` = curated canonical pipeline).
- `engine/*.py` at the top level are the flat working scripts (~450). Versioned
  names (`fit_pass1_ent2` … `ent21`, `fusion_v49e3` … `e21`) are the history of
  one stage. The **highest/adopted version is the live one**. Notably,
  `engine/fusion_v49e21.py` is the adopted binder: it built the canonical
  stack (decisions 126–138). `engine/working/` is
  the unabridged prototype script set kept for provenance.
- Scripts reference each other and their artifacts **by exact filename**. Do not
  rename files.
- `golden/` holds hand-labelled gate sets. `*_dev.jsonl` files are for
  development. Acceptance sets are the real gate; the reviewing agent runs them, not the author. Never fit
  to golden labels.
- `data/` is ~2.7 GB: `canonical/` (frozen stack), `texts/` (`*_raw.txt` book
  texts), `units/` (parsed units), `artifacts/` (intermediates/shards). Avoid
  loading whole directories casually.

## Running things

Python ≥ 3.11. Only numpy + scipy beyond stdlib (`pip install -r requirements.txt`);
extraction, binding and parser code is **stdlib-only by design**. New dependencies
need justification. There is no test suite, linter, or build: verification is
golden-set gates plus regression benchmarks.

**Parsers** (the item-6/F1 family) take a raw text and write JSONL units:

```bash
python collaboration/claude_inbox/round-F1/parse_tayalisi.py data/texts/tayalisi_raw.txt /tmp/out.jsonl
python engine/parse_darimi.py data/texts/darimi_raw.txt /tmp/out.jsonl
```

Each parser also exposes `parse(text) -> list[unit]`. Gate/verify scripts
(`engine/verify_r13*.py`, `engine/itemA_gate.py`) import parsers by file path that
way. Parsers must be deterministic and give identical output for CR/LF and LF
input.

**Pipeline/model scripts** read and write **hard-coded artifact filenames in
the current working directory** (e.g. `fusion_v49e21.py` opens
`tahdhib_merged_v49ks.jsonl`, `graph_v49g2.jsonl`,
`fit_pass1_ent19_posteriors.json` …, and writes `six_books_fused_v71.json`). To
run one, stage the inputs it names (from `data/canonical/`, `data/artifacts/`,
`data/units/`, `golden/`) into a scratch directory and run it from there. The
names it opens are often older than the canonical files:
`data/canonical/MANIFEST.md` maps each canonical file to the name to stage it
under (e.g. `tahdhib_merged_v49ksc.jsonl` as `tahdhib_merged_v49ks.jsonl`). Never
let it write into `data/canonical/`. A few scripts pick inputs via environment
variables (e.g. `ILAL_BOUND=... python engine/benchmark/ilal_score_mode_a.py`).
Some verify scripts also contain absolute or `/tmp` paths from Pax's machine.
Canonical run order: `docs/PIPELINE.md`.

## Output conventions

- JSONL, one record per line, UTF-8, `json.dumps(..., ensure_ascii=False)`.
- Unit contract for book parsers: `{book, seq, num, section, body, chains,
  balagha, an_subject?, notes?}`. `seq` is the text-order index; never key on
  the printed `num`. `chains` holds collector-first, harakat-stripped name
  strings. Full rules (ح splitting, Convention A terminals, TERMINAL_GUARD, kin
  handling): `docs/claude_item6_spec.md`, `docs/claude_F1_spec.md`.
- Long jobs must checkpoint and be resumable. Check job state from output
  files on disk, not `pgrep` (it matches the checking shell).
- Keep each script's header docstring (role, inputs, outputs, stack versions)
  accurate when changing it.

## Regression cases (must hold after any change to extraction, binding or fitting)

See the table in `CONTRIBUTING.md` (Sufyan ibn Ḥusayn → al-Zuhrī Δ ≈ −0.64;
Qatada neighbourhood; *no* large negative Δ for Maʿmar → al-Zuhrī; Pass-1
Spearman; ʿIlal Mode A/B figures). The frozen headline benchmarks are in
`docs/BENCHMARKS.md`: Spearman ρ 0.708 vs held-out Taqrib, and the Daraqutni
74/92 hard no-regression gate. A sudden *rise* in pure-wahm Top-1 is suspicious,
not a win.

## Glossary

Arabic technical terms (isnad, matn, mutabaʿat, shawahid, tadlis, samaʿ,
jarh/taʿdil, marfuʿ/mawquf …): `docs/GLOSSARY.md`. Onboarding doctrines
("identity over metrics, precision over recall in all linking"):
`docs/ONBOARDING.md`.
