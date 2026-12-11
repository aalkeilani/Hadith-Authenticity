# For Claude — Item 6 parser drafts (Hadith project, round 10)

You are drafting four book parsers under the standing guardrails (No Silent Fixes; Golden Outputs; Pax is sole writer and verifies everything). The full spec is in the attached `claude_item6_spec.md`; the development golden set is `golden_item6_dev.jsonl` (100 units, 25 per book, hand-reviewed by Pax: expected seq/num/section/chains/balagha for each).

Deliverable: one Python file per book — `parse_muwatta.py`, `parse_darimi.py`, `parse_ibn_khuzayma.py`, `parse_ibn_hibban.py` — each exposing `parse(text) -> list[dict]` per the spec's output contract, stdlib only, deterministic. The raw Shamela texts are Pax's side; your parsers will be run against them and against a held-out acceptance set (another 25 units/book, 100% match required on unit boundaries, collector-root normalization, and ح/conjunction splitting).

Error classes Pax's reference segmenter fell into — your drafts must beat them:
1. Matn-boundary placement: dropping the terminal narrator (esp. when the matn opens with أنه قال / كان يقول without an early أنَّ رسول الله hint), or swallowing the first matn clause into the last name segment.
2. قال: حدثنا frames (Ibn Hibban passim): chains truncated after the first name when the frame is missed; frames are fully vocalized — match harakat-tolerantly.
3. ح complexes and same-level و conjunctions (Ibn Khuzayma passim): must emit parallel chain lists sharing the suffix below the join, incl. قالا dual-teacher splits and كلاهما/جميعًا convergence markers.
4. Editorial false units (Ibn Khuzayma): numbered starts that are the editor's grading note (قال الأعظمي: إسناده…) or a bare chapter header carry chains = [] — never invent a chain.
5. Furniture inside name segments: page markers ⦗١٥٤⦘, footnote digits (أبو يعفور١), يعني interpolations splitting a name (عمرو يعني ابن الحارث), and the ⦗ ⦘ brackets must not survive into name strings.
6. Muwatta specifics: root at مالك (drop the يحيى recension frame); بلغه units → balagha=true, chains=[[مالك]]; قال مالك fatwa units → chains=[[مالك]], balagha=false.
7. Ibn Khuzayma abbreviations: نا / ثنا / أنا / ناه (= حدثنا / حدثناه) expand before splitting; lacunae (ثنا. . . . قالا) emit the chain from the first recoverable name without inventing the lost teachers.

If a golden unit looks wrong to you, contest it with the source text evidence rather than fitting to it silently.
