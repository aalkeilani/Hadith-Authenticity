# For Claude — A2: terminal stratification classifier (DRAFT, proposal only)

Phase-4 scores track, item 2 (Gemini round-112 ruling 2: A2 is its own item with its own gate). Your lane: classifier draft + proposal tables. Pax builds the golden set, verifies, and is the single writer. No silent fixes; disagreements come back with evidence.

## Task
Classify every unit of the 11 scored books into exactly one of:
- MARFU_MUSNAD — chain reaches a Companion and the report is attributed to the Prophet (speech, action, or taqrir).
- MARFU_MURSAL — chain terminates at a tabi'i (or later) but the report is Prophetic-attributed.
- MARFU_HUKMAN — no explicit Prophetic attribution in the isnad, but the matn carries a hukman formula: «من السنة», «أُمرنا», «نُهينا», «كنا نفعل على عهد النبي ﷺ», «رُفع إليه» and kin.
- MAWQUF — terminates at a Companion; the word/act is the Companion's own.
- MAQTU — terminates at a tabi'i or later; the word/act is his own.
- UNRESOLVED — no bound terminal, or signals conflict. Never guess.

## Inputs Pax will provide (per unit)
book, seq/num; bound chains (uid lists) from the current fused artifacts; terminal narrator's tabaqa + med_death + Companion flag from tahdhib_merged_v49ks; the parsers' an_subject field (new books: kind + appended flag — an appended athar_source/kin_named subject EXTENDS the effective terminal); the Item-4 Prophetic-speech frame signal (whether/where a Prophetic-speech frame fires in the matn); balagha flag (Muwatta balaghat are MARFU_MURSAL by construction unless the text says otherwise).

## Deliverable
One stdlib-only Python module exposing classify(unit_record) -> {label, evidence: {terminal_uid, terminal_tabaqa, speech_frame: bool, hukman_formula: str|null, an_subject_used: bool}} plus a run over a dev sample Pax sends with the package, returned as a proposal table (book, seq, label, evidence) — Pax labels the golden set independently; your draft is judged per-class precision/recall against it.

## Known traps (from rounds 10–13b)
- An أنَّ-subject who is a participant, not the transmitter, does NOT extend the terminal (Hibban 4235 pattern); an appended athar_source does.
- Mawquf chains in the existing corpora already run to the Companion (Convention A) — a Companion terminal with «قال» of his own statement is MAWQUF, not marfu'.
- Muwatta/Darimi carry heavy athar shares; a tabi'i terminal with no Prophetic frame is MAQTU, not mursal — mursal requires Prophetic attribution in the matn.
- Multi-chain units: classify by the chain that carries the matn's attribution; if chains disagree, label by the strongest (musnad > hukman > mursal) and flag conflict in evidence.
