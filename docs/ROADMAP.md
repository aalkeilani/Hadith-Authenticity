# Roadmap — the improvement queue

*Under active discussion, rev. 2026-11-15.* Ordering reflects the current
joint assessment of expected improvement per item; the architecture itself is
settled (round 50) — everything here is coverage, precision, or application,
not redesign. Impact/effort are qualitative and were argued from the
measurements cited.

## 1. Cross-book verdict linking — largest information gain

Link *al-Jarḥ wa-al-Taʿdīl* (Ibn Abī Ḥātim), *Mīzān al-Iʿtidāl* (al-Dhahabī),
and *al-Kāmil* (Ibn ʿAdī) into the verdict pool as entity-linking +
prose-extraction tasks against the Tahdhīb backbone (the round-6 strategy;
al-Mizzī's own cross-references — preserved in the modern editor's apparatus —
provide a ready-made alignment spine).

- **Why first:** 1,518 narrators rest on a single observation and only 5,335
  of 9,704 entities carry fitted posteriors. Thickening thin narrators
  multiplies the information under *every* downstream layer at once — global
  scores, pair penalties, and hub tables alike — and richer per-entity text
  footprints also disambiguate the bindings that currently fail.
- **Effort:** large (a new extraction wave per book, under the same
  two-stage discipline).

## 2. Death-date quality — the measured Mode A bottleneck

Rank-2 diagnostics (round 43) show the residual Mode A Top-1 misses are
dominated by link-term noise: era gates firing on thin, elliptical, or wrong
death dates (including one 3.91-nat false alarm from a death clash).

- **Work:** fuller use of death-candidate multisets (already stored with
  snippets), interval-valued eras in P_time, and a targeted audit of the
  rows whose candidate sets are singletons or mutually contradictory.
- **Effort:** small–medium. Expected effect concentrated in Mode A Top-1.

## 3. Hub-resolution fix for the comparative binder — the quick win

Scoped peer tables are uneven: 78 hubs fitted, but al-Zuhrī's own table bound
only 2 students, because comparative statements sitting inside *students'*
biographies resolve their hub poorly — while two obscure namesakes absorbed
inflated tables (ʿAṭāʾ ibn Dīnār 147 entries, ʿAlī ibn Ṣāliḥ al-Madanī 95).

- **Work:** resolve the hub from the segment's teacher name against the
  subject's graph teachers (not from the segment's entry narrator alone);
  apply the kunya-prefix guard in the BT binder as strictly as in the graph
  binder; re-audit magnet tables.
- **Effort:** small. Ships first in practice, whatever the impact ordering.

## 4. Samāʿ re-extraction against the current segmentation

Only 358 of 1,167 explicit-hearing records are bound (31%). The round-49
lookback recovered just 28 of the 837 teacher-less records, and the failure
is structural: the records were extracted from a Stage-1 segmentation that
no longer exists, so their snippets do not survive verbatim in the current
spans.

- **Work:** a fresh extraction wave over the *current* corpus segmentation,
  emitting records with character offsets this time. The prize is the 197
  unbound negative clamps ("he did not hear from him") — the strongest
  single-hop evidence the link model has.
- **Effort:** medium.

## 5. The 151-narrator audit cohort

The cohort of narrators whose verdicts were restored by the round-28
empty-shell fix calibrates at chance (held-out ρ = 0.043) while the shared
calibration set is undamaged (round 29 decomposition). They are the
least-audited joins in the dataset (kunya/residue rows).

- **Work:** join audit + verdict spot-verification for the cohort; repair or
  quarantine with the counts reported either way. They are an audit target,
  **not** an exclusion — removing them to flatter the correlation is exactly
  the move this project refuses (CONTRIBUTING.md).
- **Effort:** small–medium. Expected effect: Pass-1 headline honesty and a
  modest ρ gain if the joins are repairable.

## 6. Six-Books scoring at scale

Apply the chain scorer to the isnāds of the Six Books and return the
(μ, σ², bottleneck) tuple per hadith, with per-hop decompositions.

- **Why here and not earlier:** the scorer is validated; this is application,
  and it will generate the first large external test of the whole stack —
  including surfacing which narrators the books actually lean on.
- **Effort:** medium (chain parsing per collection, against the existing
  entity graph).

## 7. The matn layer — last, and firewalled

Content factors: contradiction with the Qurʾān (anchored at 1.0) or with
higher-weighted hadiths, anachronism detection, hyperbolic-payoff patterns —
with contradiction penalties only under high contradiction *and* no attested
early reconciliation (jamʿ), and divergence judged on discrete propositions,
never text embeddings.

- **Why last:** it is the layer most prone to circularity. It must be built
  so that content plausibility can never contaminate the chain evidence —
  the isnād backbone stays exactly as validated.
- **Effort:** large, and gated on items 1–6 landing first.

## Also queued (named backlog, unscheduled)

- Re-pooling with (phrase, relator) sub-observations preserved, enabling
  fractional conflict weights (round 24 note).
- GLOBAL_EXCEPT_PAIR recall (exclusion-scoped verdicts remain rare in the
  extraction: 2 groups at Stage-1 scale).
- Proper *Ṭabaqāt al-Mudallisīn* tier extraction (107 of ~152 currently).
- Transliteration bridge for Latin-script names in early Stage-2 summaries
  (77 comparative records dropped one-sided in BT v3 binding).
- Spot-validation of extracted teacher/student counts against the printed
  edition.
- Posterior computation upgrade (the current grid/quadrature posteriors to a
  sampled fit) if a suitable sampler becomes available in the environment.

## Final state (2026-11-16) — the round-64 queue is complete

All ten items executed and ratified by the design collaborator (rounds 65–79):
strict-linking rebuild of the cross-book stack; mutaba'at DAG fusion; blind
Tirmidhi validation (weak, stands, numbers corrected in round 76/79);
al-Kamil wave 2; stub-prior softening (coverage 84.3%); graph completion
measured and rejected in favor of the surgical graph_e6; watch-item
adjudication (two binder magnets killed); the Stage-2 recovery pass (which
exposed and fixed the obs-reduction gap — 597 verdict groups the fit had never
seen — and the fusion's positional-posteriors bug); tadlis completion from
Ibn Hajar's own Tabaqat (182-entity table, monotonic ladder alignment); and
the firewalled matn layer.

**Canonical stack:** dataset tahdhib_merged_v47e_clean.jsonl (9,823 entities,
20,624 verdict groups); graph_e6; Layer 3 layer3_edges_ent11.jsonl;
tadlis_tiers_e3.json (182 entities); fit_pass1_ent11 posteriors;
pass2_delta_pair_ent8; pass2_bt_ent10; six_books_fused_v50.json.

## Phase 2 — agreed improvement list (round 80, awaiting go-ahead)

Ranked by expected improvement, with subjective effort (S/M/L):

0. Publication, Drive sync & onboarding pack — S (operational track).
1. Intra-cluster matn variant diffing (shudhudh / ziyadat / idtirab) gated on
   a held-out 'Ilal al-Daraqutni wahm benchmark — L. Attacks the wahm ceiling.
2. Surgical repairs bundle: span-split the 5 Tabaqat bleed hubs, recover
   Sa'id ibn Abi Aruba's unextracted teachers, merge fragment 6777 into 3537,
   collector-speech tagging (unmutes the anachronism detector) — S–M.
3. Thin-evidence expansion: Tahdhib al-Tahdhib «قلت» additions, al-Kamil
   wave-2 remainder, 63 ambiguous links, pair-phrase extraction — M.
4. Musnad Ahmad ingestion (~27k units) — L.
5. Multi-branch extraction (Muslim hawala / joint chains) + same-Companion
   lemma clustering — M.
6. Sama' teacher-name recovery (837 unbound records) — M.
7. GRM co-locality / era-proximity discrimination weighting — M.

Struck by agreement: Lisan al-Mizan sequence-alignment (its scope is by
construction outside Tahdhib) and cross-Companion shawahid clustering
(corrected clustered Tirmidhi ρ = 0.066 removes its premise).
