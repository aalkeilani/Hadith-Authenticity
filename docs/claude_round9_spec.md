# Round 9 — verdict-clause classification (Item 2, Workstream B, part 2)

## Your lane (unchanged)
Proposal table only. Pax verifies and applies. Your round-8 critic
identifications were verified and accepted (labelled sample 7/7; spot checks
against the source text passed, including your al-Shadhakuni correction at
entry 918). This round classifies the verdict CLAUSES of the records you
identified, so they can enter the fit.

## Input
`sweep_clauses.jsonl` — 442 records. Each has: line (echo it), entry, critic
(already bound by Pax — do not change), scope_kind / scope_teacher, phrases
(the verdict clause text, one or more), phrase_source, note.

## Task
For EVERY phrase in every record, assign exactly one token from this closed
set, judging the verdict the phrase expresses ABOUT THE ENTRY'S NARRATOR:

- POS_STRONG — strong praise of reliability/precision (thiqa-class, superlatives, "most precise of X's companions")
- POS_MILD — moderate praise (saduq-class, "no harm in him", good-hadith praise)
- POS_WEAK — faint praise / barely acceptable ("his hadith may be written", salih al-hadith class)
- LISTING_POS — the phrase merely reports a listing in a thiqat book (Ibn Hibban etc.), no explicit verdict
- FIDELITY_NEG — impugns his TRANSMISSION fidelity specifically (errors, confusion, ikhtilat, wahm) without impugning honesty
- JARH_MILD — mild disparagement (layyin, "not strong", weakness noted in passing)
- JARH — clear disparagement (da'if-class, munkar al-hadith, "abandoned by the critics" short of lying)
- JARH_STRONG — severe: accused of lying / fabrication-adjacent (kadhhab, yada'u al-hadith, "not thiqa")
- FATAL_JARH — the severest tier: matrūk, dhāhib al-hadith, sāqit, or Bukhari's coded verdicts (fīhi nazar, sakatū 'anhu, munkar al-hadith when Bukhari is the critic)
- NONE — the clause carries no verdict on the narrator (pure narrative, isnad material, a verdict on a HADITH rather than the man, or a verdict on someone else)

Tier consequences (so you classify with open eyes — these feed an ordinal
model): POS_STRONG (hon 2, mem 4); POS_MILD (2, 3); POS_WEAK (—, 2);
LISTING_POS (2, 3); FIDELITY_NEG (—, 1); JARH_MILD (—, 2); JARH (—, 1);
JARH_STRONG (—, 1) unless the phrase is in the severe-honesty class
(lying/fabrication), which the pipeline maps to hon 0; FATAL_JARH (hon 0, —).

## Rules
- One token per phrase, in the order the phrases appear in the record.
- Judge the phrase in its context (the note helps; the critic's identity
  matters for coded language — e.g. Bukhari's "fihi nazar" is FATAL_JARH,
  another critic's may be JARH).
- If a phrase praises one axis and impugns another, choose the token for the
  DOMINANT verdict; note the split in basis.
- Scoped phrases (scope_kind PAIR — a verdict about the narrator's
  transmission from one teacher) are classified the same way.
- Do not soften: if the wording is violent jarh ("to be thrown in the
  cesspit"), it is JARH_STRONG or FATAL_JARH, not JARH.
- If you cannot tell, use NONE with basis "unclear" — an honest NONE beats a
  guessed token.

## Output — one JSONL row per input record (all 442), fields:
- line: echo
- tokens: list of tokens, one per phrase, same order
- confidence: "high" | "medium" | "low" (per record)
- basis: one short line per record — the wording that drove the choice
