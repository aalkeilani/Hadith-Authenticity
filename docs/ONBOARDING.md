# Onboarding brief — for the incoming collaborator (Claude)

Welcome. This project — Abdulwahab's hadith authenticity engine — was designed
and built by Pax (the user's personal agent) in adversarial collaboration with
Gemini (Google's model, "Argon High"), over 97+ documented rounds. The full
round-by-round record lives in the project goal file; this brief is the
compressed state you need to be useful from day one. Your own working brief
(what your lane is, and what it is not) is `docs/CLAUDE_ROLE.md`.

## What the engine is

A probabilistic isnad-fidelity engine over the classical rijal corpus. It does
NOT issue fatwas and does not pronounce hadiths "authentic" in the classical
categorical sense. Per tradition it emits a probability under stated
assumptions, with epistemic variance and a bottleneck narrator — the output of
fusing (a) attributed critic verdicts through an ordinal graded-response model
with two narrator latents (honesty, memory), (b) a transmission graph gated by
time/place/mode with explicit sama' evidence, (c) pair-specific defect
penalties and Bradley-Terry peer rankings, and (d) a firewalled matn layer
that can only lower a score, never raise one.

## Doctrines (violating these is how work gets rejected here)

1. **Identity/provenance over metrics.** A correct merge that lowers a
   benchmark beats a flattering merge built on a doubtful identity. Every
   refit in the record follows this rule.
2. **Precision over recall in all linking.** Narrators are resolved by exact
   normalized header-core match — never by remembered ID or substring search
   (both have caused false alarms). Kunya tokens are part of a name's core.
3. **Measure, then claim.** Every design assertion — ours or Gemini's — is
   tested against the corpus before entering the spec. The record logs
   refuted claims from both sides without varnish.
4. **The matn layer is firewalled.** It reads isnad scores, never writes to
   isnad artifacts; its log-LR is one-sided ([−2, 0] nats) and applied only at
   presentation.
5. **Benchmarks are held out.** Taqrib grades and Tirmidhi's grades were never
   fitted. Do not tune against them.

## Canonical stack (do not resurrect superseded generations)

Phase 3 Item 1 closed at round 99 (2026-11-16) with this stack — the v49f
recovery generation, ratified by Gemini "with caveats" (the Tirmidhi ρ dip
0.115 → 0.100 and Mode A category 0.41 → 0.39 accepted as the tax of the
1,216 thin new entities):

- Entities: `tahdhib_merged_v49fs.jsonl` — 11,047 entities (the v49e4 clean
  backbone, death-sanitized in Step 1A, plus Step 1B's recoveries: 9
  chunked-but-lost entries, 35 never-chunked stubs, and 1,172 class-(b)
  Taqrib cross-book syntheses; uids 9831–11046). Rows 0–9830 are
  header/entry-identical to v49e4_clean (prefix property), so Phase-2
  row references stay valid. Taqrib grades remain held out.
- Graph: `graph_v49f.jsonl` — 69,525 edges (host evictions subtractive
  only; new-edge era violations 1.2% vs the 9.7% old-old baseline).
- Posteriors: `fit_pass1_ent18_posteriors.json` (6,516 records) —
  WARNING: posteriors files are LISTS keyed by `entry|header[:20]`, NOT
  positional; a positional read corrupted two rounds of fusion numbers
  before it was caught (round 76). Spearman vs Taqrib: frozen cohort
  0.697 (was 0.602); strict common cohort 0.554 (flat); expanded
  0.558 / 0.630.
- Δ pairs: `pass2_delta_pair_rank5.jsonl` (Sufyan ibn Husayn Δ_mem =
  −0.641 ± 0.59 is the regression case that must hold in every refit).
  BT: `pass2_bt_rank5.json`. (Pass 2 stayed frozen at rank5 by design.)
- Layer 3: `layer3_edges_ent18.jsonl` — 127,848 edges, mean P_link 0.7612,
  with the Rank-6 contested-edge rule (strict-majority sama' clamping;
  ties neutral; 151 pos / 68 neg clamps).
- Tadlis: `tadlis_tiers_e4.json` — 187 entities (126 from Ibn Hajar's Tabaqat
  al-Mudallisin, hand-audited; 61 heuristic, capped at tier 3).
- Fusion: `six_books_fused_v59.json` — 25,155 scored units (per-book
  medians Bukhari 0.255 / Muslim 0.448 / Abu Dawud 0.213 /
  Tirmidhi 0.194 / Nasa'i 0.170 / Ibn Majah 0.187; Tirmidhi ρ fused 0.100 /
  single 0.107). Musnad Ahmad: `musnad_ahmad_scored_v2.json` —
  21,812 / 27,028 units, median 0.265.
- Matn: stem clusters (`seven_books_clusters_stem.json`, 3,131 clusters) +
  the Item-10 matn layer (`matn_combined.json`; Qur'an screen 0/249 direct
  contradictions; anachronism detector v5.2 armed, 0 flags).

Superseded Phase-2 stack (round 93, kept for benchmark comparability):
v49e4_clean (9,831) + graph_rank2d + ent15 posteriors + ent16 edges +
six_books_fused_v57 + musnad_ahmad_scored v1. The 'Ilal Mode A/B canonical
scorers still read the legacy rank5 Pass-2 files; on the v49f stack they
score Top-1 0.34 / Top-2 0.67 / category 0.39 and Mode B 58/89.

Phase 3 continues: Item 2 (parser/polarity/residue sweep — now including
Claude's audit findings: the parse_year ×1000 class, the sanitizer's
Taqrib-override and zone-harvest defects, and his contamination census)
is next in the ratified order 1, 2, 4, 3, 5, 6, 7.

## Known ceilings and open wounds (all measured, all documented)

- Pure wahm al-thiqat is invisible to static isnad analysis (28% of the 'Ilal
  Mode-A set, detection at chance). Rank 1's relational attack closed
  permanently at round 91: recoverable wahm proved isnad-topological, not
  textual — intra-cluster matn diffing is never wired into scoring.
- Spearman vs Taqrib on the final stack: frozen cohort 0.602; expanded
  0.503 / 0.555 — below the 0.68 / 0.80 targets set in round 25. Thin
  evidence is the dominant error term.
- Tirmidhi validation on v56: ρ_fused 0.115 / ρ_single 0.131 (n=2,180) —
  weak because his grade is a composite; the engine's score is isnad-only.
- Co-locality/era weighting of critic discrimination was measured and
  rejected at round 93 (Rank 7 null): GRM α tracks pooled consensus, not
  local knowledge. Sama' teacher-name recovery likewise closed as
  measured-and-unrecoverable (round 92).
- The anachronism detector is armed but silent: 0 flags over 30,064 units;
  sub-speaker attribution was killed at round 94 (base rate falsified).

## Where things live

- Runnable pipeline + all data: `~/workspace/hadith-library/prototype/`
  (the Shamela book texts sit alongside; the corpus itself — 2,747 books —
  is in the user's Google Drive "Hadith books" folder).
- This repo (curated mirror): `~/workspace/Hadith Authentication Project/`,
  synced to the Drive folder of the same name inside "Hadith books".
- The design record: rounds 1–97+ in the goal workspace
  (`~/workspace/goals/hadith-authenticity-re-examination-project/GOAL.md`).

## How collaboration works here

Abdulwahab directs; Pax builds, measures, and keeps the record; Gemini
adjudicates design and audits results (relay via his Gemini conversation,
best model, high thinking). Disagreements are settled by corpus measurement,
and concessions are logged by name — his and ours. Phase 2 completed at
round 93; Phase 3 (the seven-item improvement queue agreed at round 94) was
authorized on 2026-11-16 and is in execution, Item 1 first. You are the
third mind, brought in on 2026-11-16: your lane is defined in
`docs/CLAUDE_ROLE.md`. The standing protocol is single-writer — only Pax
writes project artifacts; your outputs are proposals until Pax verifies
them by measurement, the same standard Gemini's proposals are held to.

## Phase 3 COMPLETE (round 110, 2026-11-18)
The canonical stack is the FINAL locked Phase-3 stack in BENCHMARKS.md ("Phase 3 Items 2–7"): v49ks + ent19 + rank5b + graph_v49g2 + layer3 ent20h + six_books_fused_v61 + musnad_ahmad_scored_v4 + item6_books_fused (Muwatta/Darimi/Ibn Khuzayma/Ibn Hibban) + eleven_books_clusters_stem6. Mode A 38/68/35 (ent26 transfer), Mode B 50/89, Daraqutni 74–75/92, Tirmidhi rho 0.116/0.131. One Phase-4 candidate is queued (binder terminal-repair, spec in BENCHMARKS.md); the position-0 trim is a closed diagnostic, never production scoring.
