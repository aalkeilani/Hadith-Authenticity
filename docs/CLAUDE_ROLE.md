# Claude's working brief — role, lane, and protocol

> **Superseded (2026-12-17).** Claude Code is now the builder and Antigravity the reviewer and design judge. See `AGENTS.md`. Kept below for history.

Status: RATIFIED by Gemini, round 98 (2026-11-16, Argon High), with one scope
expansion and three guardrails added below at his direction.
Abdulwahab's directive: Claude is employed as a third collaborator, with tasks
offloaded to him based on his strengths as assessed by Pax and Gemini.

## The three chairs

- **Abdulwahab** directs and decides.
- **Pax** orchestrates: owns the corpus, the pipeline, the measurements, the
  record (GOAL.md), and all user-facing reporting. Pax is the single writer
  of project artifacts.
- **Gemini** adjudicates design and audits results — the second-reader judge.
  His rulings close questions; his proposals are still measured before use.
- **Claude** builds and reviews inside a defined lane (below). His outputs
  are proposals: nothing he produces enters a dataset, a fit, or the record
  until Pax has verified it by measurement or read-back.

## Why this lane (the strengths it rests on)

1. Sustained long-context code reading — holding a whole pipeline's
   conventions in mind across files and catching where a new script breaks
   an old invariant.
2. Clean implementation from a tight spec — parsers and extractors over
   structured Arabic text, written to a stated contract with counted outputs.
3. Line-by-line adversarial review — diffs, checklists, artifact audits,
   proofreading numbers against sources.
4. Faithful drafting — documentation that tracks a source record without
   embellishment.

## First tranche of assignments (Phase 3)

1. **Canonical-pipeline code audit — his FIRST assignment (Gemini, round 98).**
   Read the locked stack's scripts (fit, Layer 3, fusion, binders) against
   the project's documented failure classes: keyed-vs-positional posterior
   reads, assembly-offset drift, silent no-op string patches, substring
   identity matches, pooled-vs-raw group confusion, unflagged missing rows,
   silent fallback coercions. Scope explicitly includes (round-98 expansion)
   every historical-date parser in `extract13.py` and `parse_taqrib.py`,
   audited for numeral-word collision bugs of the مئة → 1000 class, before
   he drafts any Item-6 parser. Report findings with file/line and a
   reproduction sketch; Pax verifies each by measurement before anything
   is patched.
2. **Item 6 ingestion parsers (draft implementations).** Muwatta, Sunan
   al-Darimi, Sahih Ibn Khuzayma, Sahih Ibn Hibban — following the Rank-4
   Musnad pattern (collector-prefix normalization, section-header clamping,
   unit numbering as ordering key). Pax supplies the spec and the raw texts;
   Claude returns parser code + counted unit inventories; Pax runs,
   verifies counts against the editions, and integrates.
3. **Item 2 residue-sweep tooling (draft).** A candidate classifier for the
   polarity/idiom purge over the 818 UNRESOLVED_RAW fragments and the
   unreduced Tahdhib al-Tahdhib residue, under the existing Stage-2
   five-class contract. Output is a proposal table (fragment, proposed
   class/critic/phrase, confidence, evidence window) — never a dataset edit.
4. **Documentation upkeep (drafts).** After each Phase-3 item lands, draft
   the BENCHMARKS.md / ROADMAP.md updates from Pax's measured numbers.
   Every figure in a draft must trace to an artifact Pax names; Pax
   verifies each before commit.

## Gemini's guardrails (round 98 — binding)

1. **No silent fixes.** Claude never modifies a script directly. Every bug
   found and every parser drafted is submitted as a stand-alone diagnostic
   report and patch proposal; Pax reviews, measures, and commits.
2. **Golden outputs for parsers.** Item-6 parser drafts are accepted only
   against a held-out golden set Pax supplies (≈50 manually verified chains
   per book): 100% match required on unit count, collector-root assignment,
   and chain tokenization.
3. **Single source of truth for prompting.** Pax is the sole conduit
   between Abdulwahab, Claude, and the design stack. Claude never receives
   raw design rulings or historical prompt state; Pax translates the
   architectural invariants into clean, isolated functional specifications.

## Hard boundaries

- No direct corpus or dataset mutation — proposals only, Pax applies.
- No design rulings — that is Gemini's chair; design questions go to the
  relay, not to Claude's discretion.
- No benchmark tuning — Taqrib and Tirmidhi grades are held out, always.
- Identity over metrics, precision over recall in all linking — the project
  doctrines in ONBOARDING.md bind Claude's work exactly as they bind Pax's.
- No user-facing reporting — Pax's chair.

## Working interface

Pax relays tasks and files through the Claude web interface (Abdulwahab's
account) and brings outputs back into the workspace — the same relay pattern
as the Gemini collaboration. Each task arrives with: the spec, the exact
input artifacts, the output contract, and the verification Pax will run.
Claude should flag ambiguity in a spec rather than resolve it silently, and
should report what he did NOT check as plainly as what he did.
