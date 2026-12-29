# Benchmarks: construction and full results history

Both benchmarks are **validation only**. Neither was ever used in fitting
(see [../CONTRIBUTING.md](../CONTRIBUTING.md): held-out data stays held out;
never tune on the benchmark).

## Benchmark 1 — Taqrīb al-Tahdhīb (held-out grades)

Ibn Ḥajar's one-grade-per-narrator summary is the exam the Pass-1 model must
reproduce without seeing it.

- **Subset A** (dense grades — thiqa / ṣadūq / ḍaʿīf and neighbours): Spearman
  rank correlation between the engine's posterior memory/integrity means and
  the grade's rank. Design targets set in round 25: **0.68 overall, 0.80 at
  n ≥ 3 observations. Neither target was met** (see history below) — reported
  as unmet, not renegotiated.
- **Subset B** (maqbūl / mastūr — "acceptable / unknown", where Ibn Ḥajar
  interpolates from canonical corroboration): success = the engine assigns
  **high posterior variance**. Evaluated unconditionally and matched on
  observation count against thin-evidence Subset A narrators.

### Pass-1 validation history

| Fit | Dataset | Spearman overall | Spearman n ≥ 3 | Notes |
|---|---|---|---|---|
| v2 (round 24) | row space | 0.472 | 0.533 (n≥3), 0.644 (n≥5) | σ_t collapse saga; Subset B not separating |
| v3 (round 25) | row space | 0.480 | 0.549 | Scale-identification refit; Ibn Ḥibban split introduced |
| v4 (round 26) | row space (v31) | **0.510** | **0.610** | Canonical form + ε floor; Subset B separates both ways. Frozen as baseline |
| v32f refit (round 28) | row space (v32f) | 0.480 | 0.579 | Restored 2,061 wave-1 verdicts (the empty-shell bug); drop later decomposed as *compositional* — the 151 newly calibrated narrators score 0.043 (chance); on the shared calibration set v4 = v33 = 0.480/0.481 (round 29) |
| entity (round 42) | v34e | 0.481 | 0.580 | Entity projection; Subset B separates |
| entity (round 48) | **v35e (current)** | **0.482** | **0.579** | n = 3,078 / 1,106. Subset B: sd 0.829 vs A 0.714; matched listing-only 0.900 vs explicit 0.775 |

## Benchmark 2 — the ʿIlal casebook (defect localization)

### Construction

- **Source:** Ibn Abī Ḥātim, *al-ʿIlal* (al-Ḥumayd ed., Shamela book 1207),
  drawn from the project's Drive library. `src/benchmark/ilal_extract.py`
  splits 2,358 numbered cases; 1,270 carry parseable chains of 3–9 named
  narrators. (The Shamela file's page order is scrambled and the editor's
  introduction quotes cases with colliding numbers; the classification stage
  filters this pollution.)
- **Classification schema (locked):** a case is *usable* only if Abū Ḥātim or
  Abū Zurʿa actually rules the transmission defective or prefers an
  alternative. Fields: mode (A: single-chain defect / B: divergence dispute),
  blamed student index (chains written latest-first; the defective hop is
  (names[i+1] → names[i])), category (LINK_BREAK / MEMORY / PAIR / HONESTY /
  DIVERGENCE), critic, preferred student, and a supporting quote of ≤ 15
  words. **Quote guard (round 32):** the quote must name at least one chain
  narrator, else the case is excluded. Disjunctive blame, unattributable
  critics, vindicated chains, and defects blamed on narrators outside the
  chain are all unusable by construction.
- **Sampling:** batch 1 = first 160 stage-1 cases; batch 2 = cases 394–742;
  batch 3 = 200 cases stratified over case numbers > 742 (8 strata × 25,
  ~half of each stratum pre-filtered on divergence cue tokens to correct the
  Mode A skew). **Total: 337 usable cases (228 Mode A, 108 Mode B).**
- **Binding:** chains are bound to entities by a label-blind max-sum Viterbi
  binder (name match + prominence prior; +3.0 attested edge / +1.5 raw-list
  era-feasible / 0 feasible / −4.0 anachronistic). 269 of 337 cases bound;
  hop attestation ≈ 25% in the final binding.
- **Scoring:** Mode A per-hop loss L = −ln P_link − ln F − ln θ^hon; Top-1 /
  Top-2 defective-hop recall + category recall (chance ≈ 0.25 / 0.50).
  Mode B: specialist score per student of the hub (global η, signed π terms,
  Δ, collective-consensus synthetic peers, attestation bonus); branch-side
  accuracy (chance 0.50).

### Full results history

| Version | Change | Mode A Top-1 / Top-2 / Cat | Mode B |
|---|---|---|---|
| v1 (r32) | First scoring, 22+22 cases | 0.36 / 0.77 / 0.36 | **0.41 — below chance** (global η + link dominate; pair/hub layers starved) |
| v1.1 (r33) | Step-0 fixes: unattested fallback graded by tadlīs; Mode B de-shrinkage, collective-consensus peers, baladi term | 0.50 / 0.73 / 0.41 | 0.68 (ablation: consensus +0.18, de-shrinkage +0.09, baladi +0.00) |
| v2 (r36) | Row_uid graph rebuild (110,961 edges) | 0.45 / 0.64 / 0.45 | 0.55 (all deltas within noise at n=22/mode) |
| v2.1 (r38) | Enlarged set (A n=55, B n=52), Viterbi bindings | 0.42 / 0.76 / 0.55 | 0.54 — batch-1 numbers did not survive enlargement; Top-2 ≈ 0.76 is the replicated signal |
| v2.2 (r39) | Graded tadlīs tax, elliptical-death guard, footprint prior, Mode B link-term restriction | 0.44 / 0.76 / 0.58 | 0.56 |
| v2.3 (r40) | Era bucket softened (0.40 → 0.78); BT v3 (π coverage 988, 29 hubs); signed π in Mode B | 0.40 / 0.75 / 0.58 | 0.58 |
| v2.4 (r42) | Entity projection (9,708 entities); same 107 cases | 0.38 / 0.75 / 0.56 | 0.63 (coverage: π_global 39/52, π_scoped 1/52, Δ 0/52) |
| v2.5 (r45) | Full 337-case benchmark; link cap + attestation bonus; BT in entity space (67 hubs) | 0.34 / 0.69 / 0.47 (n=94) | 0.62 (n=88); batch 3 alone 0.67 |
| **v2.6 (r48)** | **Span repair + death-parse fix; Qatada recovered; dataset v35e** | **0.35 / 0.75 / 0.51 (n=93)** | **0.69 (n=89)** — coverage π_global 65, π_scoped 5, Δ 0 |
| v2.7 (r49) | Maʿmar false-Δ purge by rule; +26 samāʿ records | identical to v2.6 | identical — a correctness round, not a score round |

### The wahm split (mandatory decomposition of Mode A)

| Subset | v2.5 | v2.6 |
|---|---|---|
| Identifiable defects (biographical signal present) | 0.44 (n=68) | **0.46 (n=63)** |
| Pure wahm al-thiqāt (one-off slip, no signal) | 0.08 (n=26) | **0.13 (n=30)** |
| Share of Mode A that is pure wahm | ~28% | ~32% of scored subset |

The pure-wahm figure sits at chance in every version and is expected to:
it is the measured ceiling of single-chain static analysis (WHITEPAPER §6.3).

### Known benchmark limitations

- Binding covers 269/337 usable cases; hop attestation ≈ 25% — the binder,
  not the scorer, is the coverage ceiling.
- Batch-3 cases are systematically harder (longer chains, more LINK_BREAK)
  and two classification shards drifted in convention (person-directed jarḥ
  coded HONESTY in one shard; missing-link corrections coded LINK_BREAK in
  another) — category recall absorbs that noise.
- Confidence intervals at n ≈ 90/mode are ≈ ±0.10; one-to-three-case deltas
  between versions are not resolvable, and the history above should be read
  with that in mind.

## Final stack benchmarks (rounds 76–79, canonical)

- Pass-1 vs Taqrib (held out): Spearman **0.520 overall / 0.584 at n≥3**
  (validation n = 3,118). Gemini's round-25 targets (0.68 / 0.80) were not met
  and are recorded as not met.
- 'Ilal Mode A (defect localization, n = 95): Top-1 **0.31**, Top-2 **0.75**,
  category **0.45**. Pure wahm al-thiqat sits at chance by construction of the
  problem — a static isnad cannot see a reliable narrator's one-off slip; this
  is the engine's documented ceiling and the target of Phase-2 Rank 1.
- 'Ilal Mode B (head-to-head, n = 89): **0.64**.
- Six-Books fusion (six_books_fused_v50.json): 27,311 units scored (83.9%);
  fused medians — Bukhari 0.245, Muslim 0.444, Abu Dawud 0.210, Tirmidhi 0.190,
  Nasa'i 0.165, Ibn Majah 0.198.
- Blind validation vs al-Tirmidhi's grades (never fitted): Spearman ρ = **0.061**
  (fused), **0.081** (best single), **0.066** (clustered), n = 2,396. The
  round-70 figures (0.077 / 0.171) were computed on a positionally-misaligned
  artifact (bug found round 76) and are retired; see
  results/TIRMIDHI_VALIDATION.md. The weak alignment is a finding, not a
  failure: Tirmidhi's grade is a multi-dimensional composite, the engine's
  score a pure isnad-fidelity measure.
- Matn layer (Item 10): hyperbolic-payoff detector — 3 flags, hand-audit
  precision 3/3, combined presentation scores applied (one-sided, ln LR ∈
  [−2, 0]). Qur'an screen — 249 gate candidates fully classified under the
  reconciliation contract: **0 direct contradictions**. Anachronism detector
  armed but silent (edition-strata precision block; speaker-era attribution is
  the specified fix). Muttafaq negative control FPR 0/92 = 0.000 (gate ≤ 0.02).
  Al-Mawdu'at detector recall 2.1% — most fabrications are textually mundane.

## Phase 2, Rank 2 — repaired backbone stack (2026-11-16)

Dataset v48e_clean (9,828 entities): the five Tabaqat backbone gaps repaired (al-Sakhtiyani, Jubayr ibn Nufayr, Hajjaj ibn Artah, Yazid ibn Abi Ziyad recovered from the text; Ibn al-Musaffa synthesized from Taqrib + one al-Jarh verdict), four host portfolios purified, fragment 6777 unioned into Abu Bakr ibn Abi Shayba (3537), Sa'id ibn Abi Aruba's 32 teachers recovered. Graph: graph_rank2.jsonl. Tadlis: tadlis_tiers_e4.json (187 entities).

- Pass 1 Spearman vs Taqrib (held out): **0.523 overall / 0.594 at n≥3** (v47e stack: 0.520 / 0.584)
- Mode A ('Ilal defect localization, n=95): Top-1 0.28 / **Top-2 0.75** / category 0.41 (was 0.31 / 0.75 / 0.45 — Top-1/category movement case-audited to global-refit drift; no repaired entity is involved in any flipped case)
- Mode B (branch-side, n=89): **0.64** (unchanged)
- Sufyan ibn Husayn → al-Zuhri Δ_mem: **−0.621** (sd 0.298, z = −2.08; restated from −0.86). Effective pair coordinate η_v^mem + Δ_mem = 0.36 − 0.621 = **−0.261** (per the round-82 documentation rule: log both, so future refits never confuse an η↔Δ shift with loss of pair signal; −0.621 also returns the parameter to its rounds-55–66 band of −0.637..−0.678)
- Six-Books fusion v51: **27,327 units scored (83.9%)**; medians Bukhari 0.257, Muslim 0.456, Abu Dawud 0.221, Tirmidhi 0.201, Nasa'i 0.175, Ibn Majah 0.210; muttafaq cluster median 0.532; fragment 6777 holds 0 bottlenecks, entity 3537 holds 720 in Ibn Majah
- Tirmidhi blind validation on v51: ρ_fused **0.066**, ρ_single **0.088** (weak conclusion unchanged)
- Anachronism detector unmuted (zone isolation + ≥75-year attestation margin + text-evidenced speaker): 0 flags on the corpus, muttafaq FPR 0/92, synthetic tests 4/4

## Phase 2, Rank 3 — thin-evidence expansion stack (2026-11-16, rounds 85–86)

Dataset **v49e.1_clean** (9,828 entities): Tahdhib al-Tahdhib «قلت» verdicts merged under Gemini's four guardrails (post-قلت only, quoted-critic attribution, listings excluded), 36/68 ambiguous strict links resolved by adjudication, Kamil wave-2 residue measured (only 5/369 bind — the rest are narrators absent from the backbone), pair-template scan a measured near-null (6 hits corpus-wide). Merge: +2,855 groups, 229 duplicates absorbed, 1,684 entities thickened. Post-merge audit (round 86) purged 467 crossed TT binds (positional chain-contradiction parser; both top-8 namesake collisions caught), unified split critic sensors (العجلي/ابن سعد/ابن عدي → long forms), and applied the Q3 lexicon patch (ليس بثقة → severe tier [0, None], NOT the ليس بالقوي family; majhul class stays unreduced). Cross-source agreement on shared (entity, critic) pairs: 98% mem / 100% hon — indistinguishable from the cross-book baseline. Graph: graph_rank2 with stub 5654's 122 bleed edges purged. Tadlis: tadlis_tiers_e4 (187).

- Pass 1 Spearman vs Taqrib (held out), per the round-86 dual-cohort documentation rule: **frozen ent12 n≥3 cohort (n=1,269): 0.602** (ent12 itself: 0.594) — the fit improved on established narrators; **expanded n≥3 cohort: 0.555 (n=1,627)**; overall 0.503 (n=3,226). The expanded-cohort figure is lower purely by composition: ~358 formerly starved narrators graduated into n≥3 for the first time (their own ρ = 0.352). Fitted entities 5,555 → 5,902.
- Mode A (n=95): Top-1 0.28 / **Top-2 0.74** / category 0.46
- Mode B (n=89): **0.65** (58/89) — project best. Δ_pair coverage of Mode B cases: still 0/89 (Δ records 220; no Rank-3 source yielded new scoped pairs — the pair evidence for those cases is not in the sources at extractable density)
- Sufyan ibn Husayn → al-Zuhri Δ_mem: **−0.641** (sd 0.59, z = −1.09). Effective pair coordinate η_v^mem + Δ_mem = −0.06 − 0.641 = **−0.70**. Round-86 ruling: the old sd 0.298 was artificially narrow (Ibn Ma'in's ent12 α_mem = 6.323 was a quasi-separability spike; ent14 α_mem values sit in a calibrated 1.4–1.9 band), so the 0.30-sd gate is waived and −0.641 ± 0.59 is the canonical anchor; critic×source sensor splitting was considered and rejected.
- Six-Books fusion v53: **27,334 units scored**; medians Bukhari 0.235, Muslim 0.425, Abu Dawud 0.199, Tirmidhi 0.178, Nasa'i 0.156, Ibn Majah 0.185 (uniform small dip vs v51 — thin narrators now carry real middling verdicts instead of stub priors, and α_mem normalized)
- Tirmidhi blind validation on v53: ρ_fused **0.074**, ρ_single **0.095** (n=2,399; weak conclusion unchanged)

Canonical stack: v49e.1_clean + graph_rank2 (5654-purged) + fit_pass1_ent14 + pass2_delta_pair_rank4 + layer3_edges_ent14 + pass2_bt_rank4 + tadlis_tiers_e4 + six_books_fused_v53.

## Rank 4 — Musnad Ahmad ingestion (round 87, Gemini-ratified)
- Musnad Ahmad (Arna'ut ed.): 27,028 units; 23,700 scored (87.7% on the ent14 stack); fused median 0.251 (p10 0.079, p90 0.555). Ziyadat Abd Allah: 588 units tagged (provenance only). Section clamps: 93.
- Seven-books clusters: 3,264 multi-unit; 1,014 Six-Books clusters gained Ahmad units; 881 clusters with a measurable Ahmad delta (median +0.103, mean +0.131, 65% ≥ +0.05); muttafaq clusters (32) median 0.558.
- Daraqutni frozen-92 re-measure (Rank-1 instrument verbatim): Six-Books control reproduces 4/92; seven books 5/92. Gate stays closed until post-Rank 5 (round-87 protocol).

## Rank 4b — Ahmad ibn Hanbal + Abu Bakr backbone repair (round 88, Gemini-ratified)
- New entities: Ahmad ibn Hanbal uid 9828 (entry 96; death 241), Abu Bakr al-Siddiq uid 9829 (entry 3418; death 13). Shells 7396/7397 → 9828; 8003/8086/8087 → 9829. Dataset v49e2_clean (9,830 rows); graph_rank2b; entity_map_v5.
- Binder fixes (general): STOP += «ابي»; ancestor-kunya rule (بن/ابن-preceded kunya bigram penalized) + case-insensitive kunya forms; subset-bonus core-length cap ≤ 12 tokens.
- Verification — all headline metrics IDENTICAL to ent14: Spearman 0.503 overall / 0.555 n≥3; Sufyan Δ_mem −0.641 ± 0.59; Mode A Top-1 0.28 / Top-2 0.74 / category 0.46; Mode B 58/89 = 0.65.
- Targeted gains: Abu Dawud position-0 Ahmad binds 0 → 199; fragment row 90 zero binds; Musnad section clamps 93 → 126; Tirmidhi validation improved: ρ_fused 0.106, ρ_single 0.124 (n=2,293).
- Musnad on the new stack: 22,417/27,028 scored (82.9%); the drop vs 87.7% is decomposed (811 bare-«أبي» possessive chains that previously scored through junk binds; 619 wrong-namesake/prose-core scaffolding) and was ruled an integrity gain. Ziyadat re-tagged: 921. Abu Bakr terminal chains: 8 Musnad + 4 Six-Books; 0 multi-unit clusters (his mutaba'at anchor on other Companions).
- Seven-books clusters rebuilt: 3,283 multi-unit; 884 Ahmad-delta clusters, median +0.099; muttafaq median 0.532.
- Six-Books fusion v54 medians: Bukhari 0.229, Muslim 0.419, Abu Dawud 0.198, Tirmidhi 0.184, Nasa'i 0.159, Ibn Majah 0.184.

Canonical stack: v49e2_clean + graph_rank2b + fit_pass1_ent15 + pass2_delta_pair_rank5 + layer3_edges_ent15 + pass2_bt_rank5 + tadlis_tiers_e4 + six_books_fused_v54 + musnad_ahmad_scored (ent15 stack) + seven_books_clusters_fused.

## Rank 5 — chain & mention recovery, stem clustering, Daraqutni gate closed (rounds 89–91, Gemini-ratified)

Stage 1 (rounds 89–90): fragment 1874 tombstoned into 1873 (Zuhayr ibn Muhammad); Ahmad ibn Salih al-Misri synthesized as uid 9830 (9 adjudicated verdict groups; local posterior under frozen ent15 params hon 0.118 ± 0.883, mem 0.952 ± 0.572; 96 units bind him, 83 scored). Deterministic kin-reference resolver for «أبي/أبيه/جده» mentions (bypasses token-DP; patronymic + graph-teacher primary, corpus-exact secondary with era gap 15–60): 969 scored Musnad units route through a resolved kin step. Nasab-prefix binder rule locked (+0.6 head-match / −0.3 descendant-tail; pure-nasab cores exempt from the ≤12-token subset-bonus cap). Muslim hawala splitting completed (1,067 «ح» units) and conjunction-opening expansion: multi-chain Six-Books units 214 → 687. Accepted cost (no fallback, permanently): Six Books scored net −688 and Musnad −761 by artifact diff — decomposition shows the losses were chains that scored only through phantom token-binds; Musnad median rose 0.251 → 0.264 and section clamps 126 → 178.

Stage 2 (round 91): stem/lemma clustering (guardrailed light stemmer; full rebuild, no legacy seeding; Jaccard ≥ 0.55 within Companion anchors) replaces surface clustering as canonical: 3,131 clusters; Ahmad units clustered 3,234 → 3,896 (+20%); 1,087 Ahmad-delta clusters, median +0.095. Muttafaq median 0.497 on reproducible clusters — the v54-era 0.532 partly measured a legacy-seed artifact (18/32 legacy B&M clusters are held by seed unions, not by current-text similarity under either metric).

Stage 3 (round 91): the frozen-92 Daraqutni gate re-ran on the enlarged corpus (controls reproduce 4/92 six books, 5/92 seven; stem pairing 5/92 and 7/92). Detector fires: one, a fragment-alignment false positive. Stage-B 3-way adjudication of all 7 pairs: 0 incompatible propositions, 7 benign paraphrases. The quoted-wordings fallback population is empty (0/85). **Gate CLOSED PERMANENTLY — intra-cluster matn diffing is never wired into production scoring.** Finding: recoverable wahm al-thiqat in 'Ilal criticism is topological/isnad-relational; surviving canonical text variants are benign riwaya bi-l-ma'na or ihala shorthand. Wahm detection lives in isnad/DAG + Pass-2 (Mode A/B); the matn layer stays firewalled and one-sided.

- Canonical stack after Rank 5: v49e4_clean (9,831) + graph_rank2d + ent15 posteriors_plus (5,883) + pass2 rank5 + Layer-3 ent15p + six_books_fused_v56 (24,861 scored) + stem clusters. Benchmarks byte-identical through the surgery: frozen cohort 0.602; expanded 0.503/0.555; Mode A 0.28/0.74/0.46; Mode B 58/89 = 0.65; Sufyan Δ_mem −0.641 ± 0.59. Tirmidhi on v56: ρ_fused 0.115 / ρ_single 0.131 (n=2,180).

## Rank 6 — sama' recovery closed; contested-edge rule shipped (round 92, Gemini-ratified)

The 837 unbound sama' records are extraction-normalized paraphrases (a minority in English), not verbatim spans; the entry field does not index Tahdhib entries for most, and parties are often single-token names or stub rows. Five recovery strategies were built and audited; the final argument-parsed pass yielded 9 proposals, of which a full manual audit accepted **zero** (frame traps, reversed hearers, وجادة misread as sama', an exception construction «لم يسمع … إلا ثلاثة أشياء» that a hard clamp would have falsified). Rank 6 closed as measured-and-unrecoverable; un-audited intermediates deleted; sama_e4 (436 records, 379 pairs) remains canonical.

Shipped: the contested-edge rule in Layer 3 (layer3_edges_ent16) — per-pair majority vote replaces the neg-first rule; 10/379 pairs are contested, 4 ties lose their clamps (neg clamps 70 → 68, pos 151 unchanged, mean P_link 0.789 unchanged). Fusion v57: 3,990 units shift in the third decimal; every headline identical to v56.

## Rank 7 — GRM co-locality / era / polemic weighting: MEASURED NULL (round 93, Gemini-ratified)

α_{c,i} = α_c · exp(γ_local·I_local + γ_era·I_era) with N(0, 0.25²) prior + [−0.5, +0.5] box; β_polemic as a location shift for al-Juzjani → Kufans (cell n = 29). Coverage over 17,681 eligible groups: I_local = 1 for 6.5%, I_era = 1 for 19.2%. Fitted: mem γ_local = **−0.170**, γ_era = +0.114, β_polemic = **+0.003**; hon γ_local = +0.499 (at the box bound), γ_era = +0.362, β_polemic = −0.072 — on an axis that is quasi-separated in both fits (ᾱ_hon ≈ 5.1–5.5) and therefore not decision-grade. Gate: frozen cohort 0.602 → 0.602; expanded 0.502/0.554; Mode A 0.29/0.74/0.46; Mode B 58/89; Sufyan Δ_mem −0.633 ± 0.593; P_link identical on all 116,706 edges. ent17 REJECTED.

Interpretation (Gemini, round 93): in a GRM, discrimination measures tracking of the pooled consensus, not raw knowledge — local critics issue granular, qualified verdicts that deviate from the simplified consensus (flatter fitted slope), while distant compilers issue clean summary grades; on the honesty axis local residency genuinely sharpens separation, but that axis is already saturated. β_polemic ≈ 0 because al-Juzjani's baseline threshold already absorbs his strictness — his preserved verdicts already target Kufans disproportionately, leaving no within-critic contrast.

## FINAL Phase-2 production stack (locked, round 93)

Dataset tahdhib_merged_v49e4_clean.jsonl (9,831 rows) + graph_rank2d + fit_pass1_ent15 posteriors_plus (5,883; frozen cohort 0.602, expanded 0.503/0.555) + pass2_delta_pair_rank5 (220 records; Sufyan Δ_mem −0.641 ± 0.59) + pass2_bt_rank5 (1,861 π, 87 scoped hubs) + layer3_edges_ent16 (116,706 edges, mean P_link 0.789; 151 pos / 68 neg sama clamps) + tadlis_tiers_e4 (187) + six_books_fused_v57 (24,861 scored; medians Bukhari 0.244, Muslim 0.440, Abu Dawud 0.209, Tirmidhi 0.190, Nasa'i 0.171, Ibn Majah 0.190; Tirmidhi ρ 0.115/0.131) + musnad_ahmad_scored (21,656/27,028, median 0.264) + seven_books stem clusters (3,131; 1,087 Ahmad-delta, median +0.095) + Item-10 matn layer (firewalled, one-sided). 'Ilal suite: Mode A Top-1 0.28 / Top-2 0.74 / category 0.46 (n=95); Mode B 58/89 = 0.65.

**Phase 2 complete: Ranks 0–7 all executed and adjudicated (2026-11-16).**

## Phase-3 Item 1 stack (ratified round 99, 2026-11-16 — "Ratified With Caveats")

Dataset tahdhib_merged_v49fs.jsonl (11,047 rows) + graph_v49f (69,525 edges) + fit_pass1_ent18 posteriors (6,516; frozen cohort 0.697, strict common cohort 0.554, expanded 0.558/0.630) + pass2_delta_pair_rank5 + pass2_bt_rank5 (Pass 2 frozen by design) + layer3_edges_ent18 (127,848 edges, mean P_link 0.7612; 151 pos / 68 neg sama clamps) + tadlis_tiers_e4 (187) + six_books_fused_v59 (25,155 scored; medians Bukhari 0.255, Muslim 0.448, Abu Dawud 0.213, Tirmidhi 0.194, Nasa'i 0.170, Ibn Majah 0.187; Tirmidhi ρ 0.100/0.107) + musnad_ahmad_scored_v2 (21,812/27,028, median 0.265) + seven_books stem clusters + Item-10 matn layer. 'Ilal suite on this stack: Mode A Top-1 0.34 / Top-2 0.67 / category 0.39 (n=95); Mode B 58/89 = 0.65. Accepted costs vs the Phase-2 stack: Tirmidhi ρ 0.115 → 0.100, Mode A category 0.46 → 0.39 (Step 1A 0.41), in exchange for 1,216 recovered bindable entities and fused coverage 24,861 → 25,155.

**Phase 3 Item 1 complete: Steps 1A and 1B both ratified (rounds 98–99).**

## External 'Ilal validation — al-Daraqutni frozen set (added 2026-11-16, round 105)
Permanent held-out metric (daraqutni_eval_frozen.jsonl, 92 chain disputes; local-split branch comparison, Mode B softplus pooling; branches assembled via the corpus branch table, 92/92 assembled):
- Overall: **75/92 = 0.815**
- Stratum 1 (distinct upward paths assembled): 22/25 = 0.880
- Stratum 2 (local hub split): 53/67 = 0.791
- Item-3 blame transfer on this set: 74/92 (transfer NOT adopted for branch comparison; scoped to within-chain Mode A ranking only, where it lifts Top-1 31 -> 34). Mursal mu = 0.147 unwired (restored parity only).

## Phase 3 Items 2–7 — FINAL locked stack (ratified round 110, 2026-11-18; Phase 3 CLOSED)

Backbone & posteriors: tahdhib_merged_v49ks.jsonl (11,047 rows; 30 duplicate syntheses tombstoned in Item 5D; 3,138 sanitized death dates + 5 audited manual overrides) + fit_pass1_ent19 (frozen cohort Spearman 0.708; common expanded cohort 0.581) + pass2_delta_pair_rank5b / pass2_bt_rank5 (frozen).
Graph & Layer 3: graph_v49g2.jsonl (88,405 biographically grounded bidirectional edges; era plausibility 0.987 on dated pairs; 5/5 hub canaries) + layer3_edges_ent20h (88,697 edges, mean P_link 0.823; all 245 pos / 127 neg majority sama_e4 clamps active).
Scored corpora (11 books): six_books_fused_v61 (25,477; medians Bukhari 0.358, Muslim 0.542, Abu Dawud 0.273, Tirmidhi 0.268, Nasa'i 0.259, Ibn Majah 0.250) + musnad_ahmad_scored_v4 (21,999/27,028, median 0.360) + item6_books_fused (Muwatta 1,403 scored, p50 0.348; Darimi 3,196, 0.248; Ibn Khuzayma 2,455, 0.205; Ibn Hibban 6,312, 0.110).
Clusters: eleven_books_clusters_stem6 (3,666 clusters; muttafaq 15, fused median 0.703; new-books corroboration delta median +0.053 over 199 mixed clusters).
'Ilal suite: Mode A with ent26 within-chain blame transfer 38/68/35 (Top-1/Top-2/category; unshifted 32/63/35); Mode B 50/89 = 0.562 on the clean graph (honest baseline; the legacy 57/89 rode on era-implausible attestation — Item 5 finding, dual-graph fallback rejected round 108); Daraqutni local split 74/92, 75/92 with transfer (transfer scoped to Mode A only).

Item ledger (headline outcomes): Item 2 — polarity purge (1,173 groups), hon-slope regularization, 818-record residue sweep (+354 groups), whitelist 177→377; Item 2b — 204-group re-homing MEASURED NEGATIVE, reverted (5 date overrides kept); Item 3 — ent26 blame transfer shipped within-chain only; Item 4 — speech-boundary matn slicing (16,257 re-sliced) + ihala inheritance (507), muttafaq median 0.497→0.589 (0.703 on v61); Item 5 — graph rebuilt from raw lists (root causes: 6,000-char teacher-zone cap, header-block guard, era-unsanitized single-best binding), 30 synthesis duplicates tombstoned; Item 6 — four-book ingestion under the Golden Parse Gate (Claude parsers, dev 100/100, acceptance 93/100 with all diffs pre-adjudicated; 17,716 units, bind rates 0.969–0.981); Item 7 — diagnostics below.

### Item 7 diagnostic closures (round 110)
- Tirmidhi validation RESOLVED: on v61, rho_fused 0.116 / rho_single 0.131 (n=2,240). The drag is the shawahid slice: units where al-Tirmidhi cites cross-Companion corroboration (وفي الباب, n=476) rho 0.057 vs single-route units (n=1,764) rho 0.134/0.154; S^(1/L) per-hop normalization 0.165 (single-route); stem6 cluster-mean rho 0.199 (n=148). The engine is blind to the external routes those grades rest on — a known, bounded blindness, not a scoring defect.
- Collector-tier benchmark: Tier A1 (Sahihayn + Muwatta, n=10,886) vs held-out Tirmidhi weak strata (ord<=1, n=329): AUC 0.727.
- Tahdhib al-Kamal horizon (DOCUMENTED DIAGNOSTIC — never production scoring): position-0 trim lifts Ibn Khuzayma AUC 0.503→0.625 (median 0.205→0.289) and Ibn Hibban 0.308→0.459 (0.110→0.190). Raw scores on post-300 AH collections are bounded by al-Mizzi's Six-Books biographical horizon. Principled remedies if ever pursued: a score_tahdhib_core metadata field, or ingesting post-Tahdhib tarajim (Tarikh al-Islam / Siyar / Lisan).
- Mode B continuous-attestation ablation: NEGATIVE (v1 50/89, v2 51/89; 0 of the 14 Item-5 flipped cases recovered). Pointer closed.
- Cluster recall (7A): the 580/17,716 new-book clustered rate decomposes as ~39% binder-level anchor misses, ~49% genuine absence of a >=0.55 parallel, ~11% wording divergence, ~4% commentary bleed (hypothesis rejected). Global anchor/containment/candidate fixes were tested and rejected on partition-stability guards. Adopted hygiene: chainless editorial-note units carry no matn signature (stem6).

### Queued for Phase 4 (not yet opened)
Binder terminal-repair & synthesis stub-capture guard (round-110 spec): (i) audit surviving Item-1B syntheses for cross-reference/stub entries; demote stub rows beneath canonical backbone rows in terminal DP emission scoring; (ii) index multi-chain units under the union of resolved Companion anchors across all chains; (iii) gate on a 50-pair golden terminal-binding test.

## Phase 4 combined rescore — canonical stack (decisions 122–124; reviews 124 / 124b, 2026-12-17)

This stack replaced the round-110 stack above in `data/canonical/` (PR #1). The round-110 files are in `data/artifacts/canonical_pre124/`. Files, hashes and staging names: `data/canonical/MANIFEST.md`. All figures are from decision 124 (section D, addendum, promotion) and were reproduced by Antigravity.

- Backbone & posteriors: `tahdhib_merged_v49ksc.jsonl` (11,047 rows; E2 Taqrib-join repair, Companion flag, synthesis twins, pointer rows), `fit_pass1_ent21` (sigma_beta hyperprior). Frozen-cohort Spearman 0.728 (was 0.708); common cohort 0.587 (was 0.581); hon AUC, fabricator + matruk, 0.905 (ent19 on the same table: 0.877). Pass-2 `rank9` pair deltas; `pass2_bt_rank5` unchanged.
- Graph & Layer 3: `graph_v49g4` (69,030 edges, was 88,405) and `layer3_edges_ent22` (69,305).
- Binder `fusion_v49e14`:
  - Variant B: a non-Companion DAG source enters with its own F·TH, not 1.0.
  - Every used chain's collector end is a sink.
  - Binder golden 47/50 (was 46/50).
  - Sufyan ibn Husayn → al-Zuhri Δ −0.622.
- Scored corpora (61,588 units): Six Books v64 (Bukhari 6,318 / p50 0.264, Muslim 4,376 / 0.255, Abu Dawud 3,808 / 0.223, Tirmidhi 3,509 / 0.191, Nasa'i 4,767 / 0.210, Ibn Majah 3,713 / 0.178); Musnad v7 21,603 / 0.263; Item-6 v4 (Muwatta 1,406 / 0.527, Darimi 3,201 / 0.248, Ibn Khuzayma 2,503 / 0.213, Ibn Hibban 6,384 / 0.114).
  - The medians fall against v61. Decision 123 (D6) and Variant B decompose the fall.
  - Abu Dawud (−5.9 %) and Tirmidhi (−2.6 %) lose coverage. These are units whose terminal no longer binds (precision over recall; decision 124 D).
- Tirmidhi blind (held out): ρ_fused 0.240 (was 0.116), strong / weak strata AUC 0.675 (was 0.603), n = 2,218.
- 'Ilal and Daraqutni (unchanged by e13 → e14):
  - Daraqutni base / div / mursal 77/77/78 (was 74/75/76).
  - Mode A, ent3 bindings: 37/71/33 (95). Mode A, ent4 bindings: 38/75/49 (106).
  - Mode B: 50/89 (ent3), 47/88 (ent4; the −3 was ruled in decision 123 Q4).
- A2 labels (`a2_labels_v2.jsonl`, 72,881 chained units): MARFU_MUSNAD 46,233, MARFU_HUKMAN 623, MARFU_MURSAL 421, MAWQUF 1,572, MAQTU 1,113, UNRESOLVED 22,919. Acceptance set (91 units, run by Antigravity): decided 52/53, headline 40/40.
- Clusters `stem9` (deterministic): 5,091 clusters; 4,348 fused; mean gain +0.101; 3 negative gains (dropped-source truncations). Muttafaq 250, fused median 0.473. The v61 figure, 15, was a text-order alignment defect.
- Item D v4: 5,092 core narrators, `gate_bad` 0.
- Item G v4: 7,489 rows, 0 NaN, 0 inverted; median width 0.099 (p90 0.168); the source weight is drawn like the hops.

## Canonical stack of 2026-12-26: binder e16 on graph g6 (decisions 126–128; reviews 126, 127, 130–132)

This stack replaced the round-124 stack above in `data/canonical/`; that stack is in `data/artifacts/canonical_pre132/`. Details, costs and before/after counts: decision 128, sections I to K. Backbone table and Pass-1 posteriors are unchanged, so the Spearman figures against Taqrib above still hold.

- Graph `graph_v49g6` (71,904 edges, was 69,030; reciprocal 27,771, was 17,261), Pass-2 `rank10` (209 records), Layer-3 `ent23` (72,172).
- Scored corpora (60,926 units, was 61,588): Six Books v66 (Bukhari 6,233 / p50 0.285, Muslim 4,331 / 0.286, Abu Dawud 3,757 / 0.249, Tirmidhi 3,484 / 0.216, Nasa'i 4,736 / 0.231, Ibn Majah 3,680 / 0.217); Musnad v9 21,317 / 0.291; Item-6 v6 (Muwatta 1,390 / 0.532, Darimi 3,174 / 0.281, Ibn Khuzayma 2,467 / 0.235, Ibn Hibban 6,357 / 0.132).
- Tirmidhi blind (held out): ρ_fused 0.285 (was 0.240), strong / weak strata AUC 0.703 (was 0.675), n = 2,210. On the 2,183 units scored in both stacks: 0.241 → 0.282. More attested links raise scores by themselves, so ρ is a consistency check, not proof of identity (decision 127 C).
- Daraqutni base / div / mursal 79/78/79 of 92 (was 77/77/78). Sufyan ibn Husayn → al-Zuhri Δ −0.622.
- 'Ilal, ent4 bindings: Mode A frozen Top-1 / Top-2 / category 37/71/49 of 102 (was 38/75/49 of 106); Mode B 51/88 (was 47/88). The Mode A fall is on record as a regression. Review 132 audited the graph step only (41/103 on e16 with g4 → 37/102): none of its seven lost cases comes from a bad graph edge.
- Binder golden 48/50 (was 47/50).
- A2 labels (`a2_labels_v4.jsonl`, 72,881 chained units): MARFU_MUSNAD 47,288, MARFU_HUKMAN 653, MARFU_MURSAL 415, MAWQUF 1,599, MAQTU 1,109, UNRESOLVED 21,817. Acceptance set (run by Antigravity): exact 58/83, decided 54/55, headline 39/39 without MARFU_MURSAL, 41/41 with it. The 40/40 above counts MARFU_MURSAL; without it the e14 figure is 38/38.
- Clusters `stem11`: 5,127 clusters; 4,332 fused; mean gain +0.101; 2 negative gains. Muttafaq 245, fused median 0.487 (was 250, 0.473).
- Known wrong binds carried: 16 chains of Usama b. Zayd the Companion (331) go to al-Laythi (332), and Bukhari 1 opens with 2573, not al-Humaydi (2863).
- Item D v6: 5,092 core narrators, `gate_bad` 0. Item G v6: 7,479 rows, 0 NaN, 0 inverted, 6 zero-width (was 10); median width 0.109 (was 0.099), p90 0.173.

## Canonical stack of 2026-12-27: binder e17 on graph g6 (decision 129; reviews 134, 135)

This stack replaced the e16 stack above; that stack is in `data/artifacts/canonical_pre135/`. Only the binder changed, so the Pass-1, Pass-2, Layer-3 and graph figures above still hold.

- Scored corpora (61,390 units, was 60,926; 471 units gain a score, 7 lose it): Six Books v67 (Bukhari 6,253 / 0.286, Muslim 4,364 / 0.285, Abu Dawud 3,795 / 0.250, Tirmidhi 3,518 / 0.216, Nasa'i 4,778 / 0.230, Ibn Majah 3,727 / 0.216); Musnad v10 21,452 / 0.291; Item-6 v7 (Muwatta 1,393 / 0.531, Darimi 3,190 / 0.282, Ibn Khuzayma 2,504 / 0.237, Ibn Hibban 6,416 / 0.133).
- Tirmidhi blind (held out): ρ_fused 0.285, AUC 0.706 (was 0.703), n = 2,230 (was 2,210). On the 2,210 units scored in both stacks ρ falls slightly, 0.2851 → 0.2822; AUC is 0.703 in both.
- Daraqutni base / div / mursal 79/78/79 of 92, unchanged. 'Ilal: 174 of 269 cases fully bound (was 168); Mode A frozen 38/73/52 of 106 (was 37/71/49 of 102); Mode B 51/88, unchanged. Binder golden 48/50, unchanged.
- A2 labels (`a2_labels_v5.jsonl`, 72,881 chained units): MARFU_MUSNAD 47,398, MARFU_HUKMAN 654, MARFU_MURSAL 414, MAWQUF 1,599, MAQTU 1,119, UNRESOLVED 21,697. Acceptance set (run by Antigravity): exact 59/83 (was 58), decided 55/56, headline 40/40 without MARFU_MURSAL, 42/42 with it.
- Clusters `stem12`: 5,138 clusters; 4,343 fused; mean gain +0.100; 2 negative gains. Muttafaq 245, fused median 0.484 (was 0.487).
- Item D v7: 5,092 core narrators, `gate_bad` 0. Item G v7: 7,510 rows, 0 NaN, 0 inverted, 2 zero-width (was 6); median width 0.110 (was 0.109), p90 0.173.
- Random changed bindings, e16 → e17, read by hand. Antigravity, weighted over all changes: 91.9% the right row, 94.5% the right person. Without al-Layth and al-Humaydi: Antigravity 61 of 70 right row, 64 of 70 right person; Claude 58 of 70. Each reader found 2 right bindings lost in 70.
- Bukhari 1 now opens with al-Humaydi (2863) and binds all six men; Yahya b. Saʿid there is still his synthesis row 10949, which has no posterior, not the backbone row 6241. Known faults carried: that split grows (10949 265 → 331 hops, 6241 1,644 → 1,571); 16 chains of Usama b. Zayd the Companion (331) go to al-Laythi (332); names written «X، هو: ابن Y» are dropped from the chain (Bukhari 308 loses Zayd b. Aslam), and some Bukhari texts are cut because the source file has pages out of order.

## Canonical stack of 2026-12-27 (second): binder e18, texts in page order (decisions 130, 131; reviews 137–140)

This stack replaced the e17 stack above; that stack is in `data/artifacts/canonical_pre141/`. The binder, five source texts, the Musnad units and the Musnad section clamp changed. The Pass-1, Pass-2, Layer-3 and graph figures above still hold.

- Scored corpora (62,637 units, was 61,390): the binder gains 612 and loses 48, the page order and sections gain 895 and lose 212. Six Books v68 (Bukhari 6,304 / 0.285, Muslim 4,681 / 0.284, Abu Dawud 3,991 / 0.247, Tirmidhi 3,580 / 0.214, Nasa'i 4,820 / 0.225, Ibn Majah 3,749 / 0.215); Musnad v11 22,009 / 0.289; Item-6 v8 unchanged (13,503).
- Tirmidhi blind (held out): ρ_fused 0.288 (was 0.285), AUC 0.710 (was 0.706), n = 2,263 (was 2,230).
- Daraqutni base / div / mursal 79/78/79 of 92, 'Ilal Mode A 38/73/52 of 106, Mode B 51/88, binder golden 48/50: all unchanged. These gates read their own frozen inputs, so the page order does not touch them.
- A2 labels (`a2_labels_v6.jsonl`, 73,136 chained units): MARFU_MUSNAD 48,848, MARFU_HUKMAN 665, MARFU_MURSAL 414, MAWQUF 1,543, MAQTU 1,074, UNRESOLVED 20,592. Acceptance set (run by Antigravity): unchanged, exact 59/83, decided 55/56.
- Clusters `stem13`: 5,809 clusters (was 5,138); 4,881 fused; mean gain +0.100; 3 negative gains (was 2). Muttafaq 239 (was 245), fused median 0.492.
- Item D v8: 5,092 core narrators, `gate_bad` 0. Item G v8: 7,557 rows, 0 NaN or inverted, 3 zero-width; median width 0.110, p90 0.172.
- Musnad section clamp, all 501 read by Antigravity: 494 name the right man.
- Known faults carried: 104 units have one usable chain and score above it, because the chain names a man twice (older than this stack); 39 scores the first build of decision 131 had right are not given; Muslim's and the Item-6 books' page order is not repaired.

## Canonical stack of 2026-12-28: Ibn Hibban in page order (decision 132; reviews 142, 143)

Seven files changed; the ones they replaced are in `data/artifacts/canonical_pre143/`. The binder, the narrator table, the graph, the Six Books and the Musnad are those of the stack above, and so are their figures.

- Scored corpora (62,671 units, was 62,637): Item-6 v9, Ibn Hibban 6,450 / 0.127 (was 6,416 / 0.133; +76 / -42, 549 scores change, 531 of them down). Muwatta, Darimi and Ibn Khuzayma unchanged.
- Of the changed scores, 58 were above 0.5, and 2 are now: their chains had been cut after a name or two.
- Tirmidhi blind, Daraqutni, 'Ilal Mode A and B, binder golden: unchanged, none reads Ibn Hibban.
- A2 labels (`a2_labels_v7.jsonl`, 73,138 chained units): MARFU_MUSNAD 49,480, MARFU_HUKMAN 678, MARFU_MURSAL 411, MAWQUF 1,541, MAQTU 1,039, UNRESOLVED 19,989. Acceptance set (run by Antigravity in review 142): exact 59/83, decided 57/58 (was 55/56).
- Item-6 acceptance set, Ibn Hibban (run by Antigravity in review 142): chains 22/25 (was 23/25). The one difference is a chain the golden recorded from the cut text, now 8 links instead of 7.
- Clusters `stem14`: 5,902 clusters (was 5,809); 4,961 fused; mean gain +0.099; 3 negative gains. Muttafaq 239, fused median 0.494.
- Item D v9: `gate_bad` 0. Item G v9: 7,557 rows, 0 NaN or inverted, 1 zero-width; median width 0.109, p90 0.172.
- Known faults carried: those of the stack above except this book's page order; 6146 and 6847 stay cut; Muslim's records without a number of their own are glued to the unit before them.

## Canonical stack of decision 133: Muslim's records (binder e19; reviews 144 to 146)

Seven files changed; the ones they replaced are in `data/artifacts/canonical_pre146/`. The Musnad, the Item-6 books and the other five of the Six Books keep their scores.

- Muslim: 4,733 scored (was 4,681; +71 / -19), median 0.302 (was 0.284); 737 scores rise, 138 fall. All corpora: 62,723 scored units (was 62,671).
- Tirmidhi blind, 'Ilal Mode A and B, Daraqutni, binder golden, A2 acceptance: unchanged (run by Antigravity on the final files, review 146).
- A2 labels (`a2_labels_v8.jsonl`, 73,135 chained units): MARFU_MUSNAD 49,500, MARFU_HUKMAN 680, MARFU_MURSAL 411, MAWQUF 1,545, MAQTU 1,042, UNRESOLVED 19,957.
- Clusters `stem15`: 6,094 (was 5,902); 5,151 fused; mean gain +0.101; 5 negative gains (was 3). Muttafaq 342 fused, median 0.510 (was 239, 0.494). Of the
  pairs of a Bukhari and a Muslim unit 163 are gained and 10 real ones lost.
- Item D v10: `gate_bad` 0. Item G v10: 7,557 rows, 0 inverted, 2 zero-width; median width 0.109, p90 0.172.
- Known faults: three A2 labels are lost to the closing phrase "or as he said"; 62 of Muslim's records have no unit; nested hawala markers can misplace a head.

## Canonical stack of decision 135: skipped narrators (binder e20; ruling 148, review 150)

Eight files changed; the ones they replaced are in `data/artifacts/canonical_pre150/`. The Item-6 books keep their scores. Counts, samples and losses: decision 135.

- Scored units: 63,089 (was 62,723). Bukhari 6,373, Muslim 4,860, Abu Dawud 4,084, Tirmidhi 3,641, Nasai 4,825, Ibn Majah 3,739 (10 fewer), Ahmad 22,030. 422 scores are lost, 788 gained. Medians fall by 0.001 to 0.013.
- Tirmidhi blind: n 2,286, rho 0.287 fused, 0.288 single, AUC 0.709 (was 2,263, 0.288, 0.286, 0.710). 'Ilal binding (bytes), Mode A and B, Daraqutni 79/78/79 and the binder golden: unchanged.
- A2 labels (`a2_labels_v9.jsonl`, 73,603 chained units): MARFU_MUSNAD 51,218, MARFU_HUKMAN 708, MARFU_MURSAL 424, MAWQUF 1,613, MAQTU 1,074, UNRESOLVED 18,566.
- Clusters `stem16`: 6,269 (was 6,094); 5,300 fused; mean gain +0.101; 5 negative gains (was 5). Muttafaq 368 fused, median 0.506 (was 342, 0.510). Of the pairs of a Bukhari and a Muslim unit 52 are gained and 12 lost.
- Item D v11: `gate_bad` 0. Item G v11: 7,569 rows, 0 inverted, 1 zero-width; median width 0.107, p90 0.170.
- Chain auditor (`round-150/audit_chains.py`), Six Books and Musnad: ends lost 3,081 to 539, men skipped 2,641 to 1,184 (most of what is left is a second route).
- Known faults: about 300 chains still end before their last man; 58 labels leave MARFU_MUSNAD; four units have no chain any more.

## Canonical stack of decision 136: the four Item-6 parsers (ruling 151, review 152)

Seven files changed; the ones they replaced are in `data/artifacts/canonical_pre151/`. The Six Books and the Musnad keep their scores, byte for byte, so the benchmarks above that read them stand. Counts, samples and losses: decision 136.

- Scored Item-6 units: 13,643 (was 13,537). Muwatta 1,400, Darimi 3,191, Ibn Khuzayma 2,518, Ibn Hibban 6,534. 69 scores are lost, 175 gained.
- A2 labels (`a2_labels_v10.jsonl`, 73,605 chained units): MARFU_MUSNAD 51,974, MARFU_HUKMAN 715, MARFU_MURSAL 420, MAWQUF 1,583, MAQTU 1,081, UNRESOLVED 17,832.
- Clusters `stem17`: 6,793 (was 6,269); 5,794 fused; 5 negative gains (was 5).
- Item D v12: 63,195 rows, `gate_bad` 0. Item G v12: 7,569 rows, 0 inverted, 0 zero-width; median width 0.108, p90 0.172. Tirmidhi AUC 0.709 fused, 0.710 median.
- Item-6 dev golden 95/100 (was 99): three men of the story the golden keeps, one golden labelled on a cut chain, one that differed before.
- Known faults: 96 units hold a chain that joins two routes (was 92); about 45 chains still end before a remark; Companions who speak only after a scene are left out (of 50 dropped men read blind, 36 were rightly dropped); 55 Muwatta labels leave MAWQUF.

## Canonical stack of decision 137: joined routes (review 153)

Seven files changed; the ones they replaced are in `data/artifacts/canonical_pre153/`. The Six Books and the Musnad keep their scores, byte for byte, so the benchmarks above that read them stand. Counts, checks and losses: decision 137.

- Scored Item-6 units: 13,653 (was 13,643). Muwatta 1,401, Darimi 3,191, Ibn Khuzayma 2,523, Ibn Hibban 6,538. 10 gained, none lost. 107 units have changed chains.
- A2 labels (`a2_labels_v11.jsonl`, 73,605 chained units): MARFU_MUSNAD 51,974, MARFU_HUKMAN 715, MARFU_MURSAL 420, MAWQUF 1,583, MAQTU 1,083, UNRESOLVED 17,830.
- Clusters `stem18`: 6,797 (was 6,793); 5,798 fused; 5 negative gains (was 5).
- Item D v13: 63,205 rows, `gate_bad` 0. Item G v13: 7,569 rows, 0 inverted, 2 zero-width (newly sampled, scores unchanged); median width 0.108, p90 0.171. Tirmidhi AUC 0.709 fused, 0.710 median.
- Item-6 dev golden 95/100, the same misses. Planted joined routes, 600, seed 777: both routes right 76%, second left out 15%, wrong 9%.
- Known faults: 12 second routes are left out because the book does not show their teacher; Darimi 1034, 1117 and 3050 are still joined in part, likewise Ibn Hibban 2620 and Ibn Khuzayma 136.

## Canonical stack of decision 138: binder e21 (review 154)

Nine files changed; the ones they replaced are in `data/artifacts/canonical_pre154/`. The Item-6 books keep their scores, byte for byte. Counts, checks and losses: decision 138.

- Scored units: 63,495 (was 63,205). Bukhari 6,407, Muslim 4,886, Abu Dawud 4,119, Tirmidhi 3,652, Nasai 4,857, Ibn Majah 3,751, Ahmad 22,170. 35 scores are lost, 325 gained. Medians fall by at most 0.001.
- Tirmidhi blind: n 2,292, rho 0.285 fused, 0.286 single, AUC 0.709 (was 2,286, 0.287, 0.288, 0.709). 'Ilal binding (bytes), Mode A and B, Daraqutni 79/78/79 and the binder golden: unchanged.
- A2 labels (`a2_labels_v12.jsonl`, 73,662 chained units): MARFU_MUSNAD 52,382, MARFU_HUKMAN 722, MARFU_MURSAL 422, MAWQUF 1,598, MAQTU 1,086, UNRESOLVED 17,452.
- Clusters `stem19`: 6,848 (was 6,797); 5,856 fused; mean gain +0.101; 4 negative gains (was 5). Of the pairs of a Bukhari and a Muslim unit 9 are gained and none lost.
- Item D v14: 63,495 rows, `gate_bad` 0. Item G v14: 7,557 rows, 0 inverted, 0 zero-width; median width 0.108, p90 0.171.
- Known faults: about 690 units leave out a Companion after «قال: قال»; 127 Bukhari chains bind Ibn Abi Uways to Ibn ʿUlayya, and 165 narrators are looked up under a key they share with another (all older than this stack).

## Canonical stack of decision 139: every man his own rating (review 155)

Thirteen files changed name; the ones they replaced are in `data/artifacts/canonical_pre155/`. Chains, A2 labels and matn clusters are those of decision 138. Counts, checks and losses: decision 139.

- Scored units: 63,495, the same. 1,618 rise by more than 0.05, 9 fall by as much; the median move is -0.007 and medians fall by at most 0.008.
- Pass-1 `ent22`: Spearman 0.626, 0.688 with three verdicts or more (`ent21`: 0.602, 0.667); most of that is men without a verdict of their own leaving the sample. On equal men (`engine/frozen_eval_ent22.py`): frozen cohort 0.725 and 0.725 (n 1,423),
  three verdicts or more 0.687 and 0.688 (n 1,880). The 0.728 given for `ent21` above looked men up by the short key.
- Pass-2 `rank11`: 209 pairs; Sufyan b. Husayn to al-Zuhri -0.653 (was -0.622). Layer-3 `ent24`: 72,172 edges.
- Tirmidhi blind: n 2,292, rho 0.291 fused, 0.292 single, AUC 0.717 (was 0.285, 0.286, 0.709).
- 'Ilal Mode A 39/75/52 at the frozen setting (was 39/73/52), 43/77/52 at the best of its grid (was 42/75/52); Mode B 51/88; Daraqutni 79/78/79; binder golden and 'Ilal binding (bytes) unchanged.
- Clusters `stem20`: 6,848; 5,856 fused; mean gain +0.100; 5 negative gains (was 4). Item D v15: 63,495 rows, `gate_bad` 0. Item G v15: 7,561 rows, 0 inverted, 1 zero-width (a chain without a rated man); median width 0.112, p90 0.176.
- Known faults: 664 recovered men have no rating; 113 Tahdhib rows carry a namesake's Taqrib record; some critics' entries are linked to the wrong Tahdhib row; the faults named for decision 138 other than the short key.
