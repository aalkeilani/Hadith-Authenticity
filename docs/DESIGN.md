# Design decision log (condensed)

Condensed from the project's full design record (50 rounds, 2026-11-13/14).
Each entry: the locked decision, in one to three lines, with its round.
"Locked" means: superseding it requires a measured argument (see
[../CONTRIBUTING.md](../CONTRIBUTING.md)).

## Backbone and scope

- **Backbone = Taqrīb + Tahdhīb headers only** — identity, ṭabaqa, death dates,
  tadlīs tiers. Taqrīb's summary *grades are discarded as model input* and kept
  solely as the held-out benchmark. (Round 1–3)
- **The parser is Tahdhīb-specific.** Other rijāl books (Mīzān, al-Kāmil,
  al-Jarḥ wa-al-Taʿdīl, al-Tārīkh al-Kabīr) are entity-linking + prose-extraction
  tasks against the Tahdhīb backbone, never parser runs. (Round 6)
- **Layer-2 fits are global.** The Basra/Kufa slice is an evaluation/reporting
  slice only, not a fitting subset. (Round 23)
- **No per-book inclusion bias; book priors = 0.** Once attributed quotes are
  deduplicated, a book-level prior double-counts the negativity. (Round 3)
- **Cross-reference footnotes** in the Shamela Tahdhīb text are the modern
  editor's (Bashshār ʿAwwād Maʿrūf) apparatus, not al-Mizzī's; they are parsed
  into a dedicated cross-book-refs dictionary, not the verdict stream. (Round 7)

## Extraction

- **Two-stage hybrid parser:** deterministic Stage 1 (segmentation, lists,
  pooling, attestation flags) + constrained-LLM Stage 2 only for the ambiguous
  residue. Stage 2 selects IDs strictly from candidate lists or returns
  UNRESOLVED_RAW; it always sees a 3-segment window, neighbours read-only.
  (Rounds 4–5, 17–18)
- **Pooling before fitting, and after every merge.** Verdicts pool at
  (Critic, Narrator, Scope) before the GRM; the reducer re-runs over the
  Stage-1 ∪ Stage-2 union, and again after entity projection. (Rounds 4, 18, 42)
- **Doctrinal labels never enter the reliability scale.** Segments about a
  narrator's theological leanings are classified separately (with a
  proselytizer flag); mixed segments keep their verdict class and carry the
  label as a field. (Round 17)
- **Joint attributions are independent verdicts.** "Qāla X wa-Y: thiqa" is
  editorial compression (jamʿ fī al-ʿibāra), not copying; dependence discounting
  applies only to explicit citation / known derivative compilers. (Round 17)
- **Relators are provenance, not critics.** Verdicts quoted through a critic's
  students are credited to the critic (deterministic remapping for
  single-principal relators); nested attributions rebind to the inner terminal
  critic. (Rounds 18–19)
- **Ibn Saʿd is a full critic.** His grading verdicts are genuine jarḥ
  wa-taʿdīl; only his death/ṭabaqāt statements route to the biographical
  channel. (Round 19)

## Critic model and narrator latents

- **Ordinal graded-response model**, canonical slope-intercept form
  P(Y ≤ c) = logit⁻¹(τ̄_c − β_k − α_k η_i), ε = 0.05 robust floor. Per-critic
  discrimination α_k is fitted only for critics with N ≥ 50 groups
  (31 of 171 qualify). (Rounds 24–26)
- **Two axes, always separate:** integrity (3 levels: upright / accusation
  class / fabricator) and memory (5 levels, 0–4), each with its own phrase
  lexicon; bare ḍaʿīf maps to (null, 1). (Rounds 21–23)
- **Ibn Ḥibban split.** His *Kitāb al-Thiqāt* listings are removed from the
  ordinal likelihood entirely (they are 96.5% of his groups and fitted as a
  hyper-consistent constant-response stream, α = 5.12, ~240× Fisher weight). Listing-only
  narrators get fixed weak priors: memory N(+0.15, 0.90²), integrity
  N(+0.50, 0.85²). Explicit verdicts always supersede listings. (Rounds 25–26)
- **Companion prior.** is_sahabi ⇒ integrity Beta(99,1), memory Beta(19,1)
  (μ = 0.95, high precision, *not* zero variance). Mursal al-ṣaḥābī: no P_time
  penalty for the unnamed intermediary. (Round 15)
- **Canonical-usage statements are quarantined metadata** (a compiler's
  "he narrated for him / used him as proof", Six-Books header codes):
  validation and selection modeling only, never GRM evidence. (Design lock)

## Pair penalties and peer rankings

- **Δ_pair ≠ peer rank.** Δ_pair is an absolute edge-fidelity penalty fitted in
  Pass 2 against *frozen* Pass-1 posteriors; peer rank is a relative dominance
  weight for divergence disputes. Separate fields, separate consumers.
  (Rounds 4, 26)
- **Comparatives → baseline-anchored Bradley–Terry** (π_base pinned at 0).
  Pseudo-counts are directional: a positive comparative is a pseudo-win over
  base (α₀ ≈ 0.35); only an explicit negative peer-rank earns a pseudo-loss.
  Superlatives expand at solver time into degree-weighted synthetic wins,
  w = min(1, 5/M). Comparative tuples stay out of the GRM likelihood. (Rounds 6–7, 34)
- **π maps to exactly two places:** divergence dominance via signed differences,
  and a bounded positive single-hop edge modifier γ·max(0, π_v|u − π_base).
  (Round 7)

## Edges and attestation

- **P_link = P_time × P_space × P_mode**, with P_time a *feasibility gate*
  (era centers per ṭabaqa; death-candidate multisets; lifespan imputation
  TruncNormal(68, 12, [35, 95]); minimum hearing age 10), never a contact
  probability. (Rounds 27–29)
- **Attestation A_uv is three-state:** +1 listed ⇒ P_link → ~0.99;
  0 unlisted ⇒ **neutral** (absence is not evidence);
  −1 explicit prose denial ⇒ P_link → ~0.01–0.02. (Rounds 4, 33)
- **P_mode:** non-concealer attested 0.97; tadlīs tiers {1: 0.97, 2: 0.75,
  3: 0.40, 4–5: 0.15}. (Round 29)
- **Edge modifiers are sparse rule-activated constants**, zero unless explicitly
  flagged (ikhtilāṭ lists, pair-specific verdicts). Common-link bottleneck
  bound applies at chain level. (Rounds 1–3)
- **Ambiguous names (al-muhmal)** resolve probabilistically (top-k candidates,
  priors from unambiguous chains only, within ṭabaqa/city feasibility). The
  instance-level Shamela ID tag is never used on an ambiguous chain. (Round 3)
- **Death dates are attributed candidate multisets** with source snippets —
  never winner-take-all. (Design lock; vindicated round 48, when a stored
  single value of 1007 for a 117 death corrupted a hub's whole neighbourhood.)

## Entity projection

- **Projection before fitting** (round-41 ruling): all tables project to
  entity space and re-pool there; dedupe happens *after* projection.
  (Rounds 41–42)
- **Span-collision merges skip large groups** (> 5 rows = kunya-index pages,
  pollution to quarantine, not biographies). Cross-section same-name rows are
  deliberately *not* merged on name alone (tamyīz sections separate
  namesakes) — a documented residual. (Round 42)
- **Relational-qualifier guard** (round 49): a pair-scope name containing
  "akhī/akhu X" ("brother of X") binds only to entities whose header opens
  with the pre-qualifier name — never to the famous relative. Plus a
  head-sequence bonus in scope-teacher binding. The Maʿmar purge is its
  regression case.

## Benchmarking

- **The ʿIlal benchmark is validation, never training.** Case usability
  requires an actual defect ruling by Abū Ḥātim / Abū Zurʿa and a supporting
  quote naming a chain narrator (the round-32 quote guard). (Rounds 30–32)
- **Mode A loss** L(u→v) = −ln P_link − ln F − ln θ^hon(v); blame attaches to
  the blamed narrator's *incoming* hop; chains are written latest-first.
  (Rounds 30–31)
- **The wahm split is mandatory reporting:** headline Mode A always decomposes
  into identifiable defects vs pure wahm al-thiqāt. (Round 44)
- **Tier-mean η is the Mode B default** for small-n narrators; the weak-prior
  grid alternative was measured worse (top-category boundary runaway) and is
  kept only as a comparison. (Rounds 34–35)

## Matn

- **The matn layer is last and firewalled.** Qurʾān anchored at 1.0;
  contradiction penalties only with high contradiction *and* no attested
  early reconciliation; shudhūdh judged on discrete propositions, never on
  text embeddings. Content plausibility must never contaminate chain evidence.
  (Rounds 1–3; still unbuilt — see docs/ROADMAP.md)
