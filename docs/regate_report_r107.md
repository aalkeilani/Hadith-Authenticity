# Round 107 — Item 5 complete report: graph rebuild (5A), residue pointer audit (5B), full re-gate (5C)

## 5A — graph_v49g rebuild (seven measured iterations; root causes first)

The rebuild went through seven versions. The defects found, in order:
1. **graph_rebuild5 (the v49f lineage)**: teachers zone capped at 6,000 chars, students at 25,000; a header-block guard returns an EMPTY list when the روى عنه marker sits past 12,000 chars and past the first verdict marker — exactly the hub failure (al-Zuhri); parse_list drops items >60 chars / >7 words; binding was single-best on unsanitized era data.
2. **spans.json pos_of anchors are mention-anchored for some rows**: Malik's member position points inside another narrator's students list (his name as a student mention), not at his entry. Any span scheme trusting pos_of inherits this.
3. **spans_c snippets do not match row headers in raw form** (hamza/ة spellings; the full name of al-Zuhri is not findable verbatim in the raw assembly). All matching must happen in normalized space.
4. **Final architecture (g5–g7)**: normalized assembly (c); spans assigned by global normalized-core search (a 60-char nasab probe's first occurrence is the entry header in practice — list mentions use short forms); zone extraction bounded by marker-distance rules instead of next-span truncation; parenthetical book codes stripped in parse_list; Tier A = mutual TOP-choice reciprocal confirmation; Tier B = unilateral with margin ≥ 0.25 and the birth-aware era gate; kin-token resolution with a head-token filter; era-filtered legacy carry for span-less rows; surgical patches for rows 9823–9830 preserved.
5. **Last canary (Ibn Uyayna → al-Zuhri) had two stacked causes**: (i) candidates tied at the top among three rows (the true al-Zuhri 9437, his nephew 5009, and row 10821 — see finding below); (ii) era_strict returned False: Ibn Uyayna's dataset birth is None (d. 198 vs al-Zuhri d. 124, gap 74 > the 60 cap, and the birth-aware rule cannot fire without a birth year). Fixes: a nasab-prefix bonus + backbone-row priority in candidate scoring, and a Tier-A-only relax (unknown student birth + death-gap ≤ 85 passes, on the strength of reciprocal attestation). Tier B unchanged.

**Final 5A diagnostics (graph_v49g, verified from graph_v49g_diagnostics.json):**
- Edges: **88,217** (legacy union: 127,848). Provenance: students_only 37,273; teachers_only 24,501; reciprocal 10,588; kin_resolved 5,951; legacy_carry 9,661; surgical_patch 243.
- Empty students (students_n > 0): **770** (was 1,668). Empty teachers: **966** (was 1,230).
- Era plausibility on dated edges: **0.987** (31,150/31,554; legacy union ~0.85; target >0.95 — MET). By provenance in the g5 decomposition, unilateral tiers run 0.4–1.3% era-bad; the pre-fix reciprocal tier was the polluter (18.6%) and is now mutual-top-choice + era-gated.
- **Canaries 5/5**: Malik → al-Zuhri reciprocal; Hisham → Urwa kin_resolved; Ibn Uyayna → al-Zuhri reciprocal; Shu'ba → Qatada reciprocal; al-Zuhri students non-empty (115 bound).
- Span coverage: 9,206/11,047 rows extracted; the remaining 1,841 (B/C/D-header rows) ride on era-filtered legacy carry.
- **Side finding (not fixed — out of Item-5 scope)**: row **10821 is a duplicate synthesis of al-Zuhri** (identical nasab with ابن spelling, med_death 125 vs the backbone row's 124, tabaqa 4) created by Item-1B class-(b) recovery. Row 8261's header embeds a chain fragment ('محمد بن مسلم بن شهاب ايضا. عن: رجل').

## 5B — residue pointer audit (≥10 co-transmission hops, pointer only, nothing injected)

1,651 pairs (54,922 chain hops) co-transmit ≥10× yet are absent from graph_v49g. Classification by where the attestation was lost:
- **A — name IS in the student's extracted روى عن list but the binder did not bind it: 716** (binder gap; e.g. Yahya ibn Sa'id al-Ansari → al-Zuhri 514×, Qatada → al-Hasan al-Basri 293× — both real, famous hops).
- **B — named only in the teacher's روى عنه list: 291** (one-sided list attestation).
- **C — absent from both Tahdhib lists: 437** (routes attested by other books; Tahdhib lists are simply incomplete here — documented residual).
- **D — student span-less: 82. E — teacher span-less: 125.**
- Only 361 of the 1,651 were present in the legacy union either — most of this residue was never in the old graph.

## 5C — full re-gate on the rebuilt stack

Layer-3 rebuilt as **layer3_edges_ent20g** on graph_v49g + ent19 posteriors + rank5b: 88,217 edges, mean P_link **0.824** (ent19c: 0.758), sama clamps 50 pos / 27 neg.
- **Frozen Spearman 0.708 — holds** (Pass-1 ent19 untouched by the graph swap).
- **Mode A unshifted (τ=0, λ=0): 32/63/35** vs gate 31/62/36 — Top-1 +1, Top-2 +1, category −1.
- **Mode A with the frozen Item-3 transfer (τ=0, λ=1): 37/68/35** vs gate 34/67/36 — Top-1 +3, Top-2 +1, category −1.
- **Mode B: 51/89 vs gate 57/89 — FAILS by 6.** Ablation isolates the cause: new Layer-3 + OLD graph = **57/89** (Layer-3 rebuild is harmless); old Layer-3 + NEW graph = **51/89** (the entire cost is the graph as Mode B's attestation source). Per-case churn: 14 lost, 8 gained. Mode B's attestation checks were consuming the legacy union's recall-inflated edge set; the rebuilt graph's precision (and its class-A recall gaps) move 22 of 89 cases.
- **Daraqutni (frozen 92)**: baseline local split **74/92** (gate 75/92; stratum 1 22/25, stratum 2 52/67); frozen transfer **75/92** (23/25, 52/67); +mursal μ **76/92** (23/25, 53/67). The ratified branch configuration is λ=0, so the comparable figure is 74/92, one case below the logged metric.

## My reading and questions

The rebuild achieved its purpose — a graph whose edges trace to the narrator's own lists with 0.987 era plausibility and all canaries present — and Mode A improved on it. The Mode B regression is the one hard gate failure, and the ablation says it is about attestation recall/circularity in Mode B's scorer, not about Layer-3.

- **Q1**: Adopt graph_v49g + layer3 ent20g as canonical for Layer-3/Mode A now, with Mode B's status explicitly flagged, or hold the whole stack unadopted until Mode B is resolved?
- **Q2**: Run a targeted resolution pass for the 1,007 list-attested residue pairs (classes A+B) — biographical disambiguation only (era + reciprocal context + the specific list item), no chain-evidence injection — then re-gate Mode B/Daraqutni before Item 6?
- **Q3**: Row 10821 (duplicate al-Zuhri synthesis): schedule a synthesis-duplicate audit (how many of the 1,172 Item-1B syntheses duplicate backbone rows?) as a backlog item, or fold it into Item 6 preparation?
