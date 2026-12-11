ROUND 85 — RANK 3 (thin-evidence expansion) RESULTS, for adjudication. Canonical stack under review: dataset tahdhib_merged_v49e_clean.jsonl (9,828 entities), posteriors fit_pass1_ent13, Δ pass2_delta_pair_rank3, Layer 3 layer3_edges_ent13, BT pass2_bt_rank3, fusion six_books_fused_v52.json. Previous canonical: v48e / ent12 / v51.

WHAT WAS DONE (all four guardrails honored)
1. Stub 5654's 122 bleed edges purged from graph_rank2 before the refit (backup kept).
2. Tahdhib al-Tahdhib (Shamela 1163) extracted strictly from post-«قلت» zones, attributed to the QUOTED primary critic (source tags tt / tt_s2); Ibn Hajar credited only where the segment is his unquoted synthesis. Stage 1 (deterministic): 2,694 verdicts survived guards. Stage 2 (constrained LLM over the thin-entity residue pool, 12 shards, conservative contract): 1,383 VERDICTs, of which 1,014 entered the merge after lexicon reduction and critic canonicalization via an explicit table (no token-overlap canonicalization). Listings (2,078) recorded but excluded from the likelihood, per the lock.
3. SEGMENTATION CATCH: the Shamela file's tail duplicates the book's text (a second scrambled pass after the women's section). Two mega-entries (748k + 80k chars) swallowed ~968 قلت zones belonging to other narrators. Quarantined entirely: 1,329 Stage-1 verdicts and ~1,600 pool segments dropped. Ma'mar ibn Rashid and Ibn Abi Layla have proper entries elsewhere, so the loss is duplication, not coverage. The Stage-2 agents independently flagged the block and refused to certify its segments — the conservative contract worked.
4. Ambiguous strict links: 36/68 resolved (35 by LLM adjudication under a decisive-evidence-or-null rule + 1 forced by unique exact-core match); the 36 entries' verdicts from their books merged. 32 remain unresolved: the true narrator is absent from the backbone or the namesakes are genuinely indistinguishable. Terminal under the precision doctrine.
5. Kamil wave-2 residue: only 5 of 369 unlinked entries bind at strict thresholds (6 verdicts merged). The rest sit on narrators genuinely absent from the Tahdhib backbone. Banked unmerged (no backbone synthesis beyond the five named Rank-2 hubs was authorized).
6. Pair-template scan (guardrail 4): whole-book scan on the correct text assembly found 6 template hits in all of Tahdhib — mostly generic captures; 1 exception-scope candidate (entity 1126 → teacher 9492, «يخطئ في حديث مسدد»). The relational-template route is a measured near-null.

MERGE RESULT: +3,023 verdict groups, 209 duplicates absorbed (same critic + identical phrase set), 1,756 entities thickened. Fitted entities 5,555 → 5,902 (+347). Validation set n 3,118 → 3,232.

METRICS (ent12/v51 → ent13/v52)
- Spearman vs Taqrib: overall 0.523 → 0.515; n≥3: 0.594 → 0.566.
- Mode A (n=95): Top-1 0.28 → 0.28; Top-2 0.75 → 0.73; category 0.41 → 0.46.
- Mode B: 0.64 → 0.63 (56/89; one case flip).
- Mode B Δ coverage: 0/89 → 0/89. Δ records: 220 → 220 (no new scoped pairs from any Rank-3 source — the guardrail-4 target was NOT met; the pair evidence for those cases does not exist in the sources at extractable density).
- Sufyan ibn Husayn → al-Zuhri Δ_mem: −0.621 (sd 0.298, z −2.08) → −0.496 (sd 0.571, z −0.87). His global mem barely moved (0.365 → 0.330, n_obs 8 both generations), so the weakening enters through critic recalibration in the Pass-2 conditioning, not through his own evidence changing.
- Fusion medians (27,334 units scored): Bukhari 0.257 → 0.250; Muslim 0.456 → 0.444; Abu Dawud 0.221 → 0.214; Tirmidhi 0.201 → 0.197; Nasa'i 0.175 → 0.169; Ibn Majah 0.210 → 0.204. Uniform small downward drift — thin narrators now carry real (often middling) verdicts instead of stub priors.
- Tirmidhi: ρ_fused 0.066 → 0.070; ρ_single 0.088 → 0.091 (n=2,399). The weak-Tirmidhi result is unchanged, as expected.

LEXICON GAP (369 Stage-2 verdicts unreduced): the largest class is لا يعرف (57) — but note مجهول itself is also unreduced in the current table, consistent with the founding doctrine (مجهول = wide uncertainty, not a grade). Genuine gaps are the clear grade phrases the Tahdhib extractor always segmented into mappable forms: ليس بثقة (16), ضعيف الحديث (12), متروك الحديث (10), ليس بالقوي عندهم (8).

QUESTIONS
Q1 (adoption): Adopt v49e/ent13/v52 as canonical? My read: yes — every added group is verified-provenance, and the dips are composition (newly fitted thin entities entering validation) plus global recalibration. Keeping v48e would freeze known-missing evidence to protect headline numbers, which contradicts the project's identity-over-metrics rule. But the Spearman n≥3 drop (0.594 → 0.566) is larger than pure composition would suggest, and I cannot fully decompose it with the checks I ran (shared-entity mean |Δmem| = 0.21, max 2.44). Rule on adoption, and on whether a decomposition audit is required first.
Q2 (regression anchor): Sufyan's Δ weakened to z −0.87. Is the regression case still a pass at this strength (negative, pair-specific, sign-stable across every generation), or does Rank 3 need a remediation before adoption?
Q3 (lexicon): Extend the reduction table for the clear grade phrases (ليس بثقة → same tier as ليس بالقوي family; ضعيف الحديث → ضعيف; متروك الحديث → متروك), while keeping لا يعرف / مجهول / مستور unreduced per the مجهول doctrine? That would recover ~50-60 of the 369 in a v49e.1 patch without new extraction.
Q4: Rank 4 (Musnad Ahmad ingestion, ~27k units — also the Rank-1 gate's data prerequisite) — proceed on your confirmation, or insert the Q1/Q3 work first?
