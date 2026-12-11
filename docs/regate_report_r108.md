# Round 108 — Step 5D executed: synthesis dedup, targeted list resolution, sama' clamp restoration, re-gate

## 1. Synthesis-duplicate audit + tombstoning (your Q3, executed first as ordered)

Audit over the 1,172 class-(b) syntheses (uids 9875–11046) vs backbone rows 0–9874, cores normalized (ابن→بن, hamza, ة), candidates by nasab-prefix ≥8 tokens or token-set Jaccard ≥ 0.55, gate = death years within ±10 when both dated (a hard conflict now rejects outright), else tabaqa ±1. First-pass matcher missed row 10821 itself (its synthesis header carries the Taqrib grade blurb and a truncated nasab — common prefix with 9437 is 20 tokens, then diverges); the prefix/Jaccard matcher fixed that class.

- **CONFIRMED 4** (incl. **10821 → 9437**, 6 groups) + **PROBABLE with nasab prefix ≥ 8: 26** → **30 rows tombstoned** into `tahdhib_merged_v49ks.jsonl`, 123 verdict groups moved, re-pooled by (critic, scope) with the min-per-axis rule; 24 of the moved groups were exact duplicates and deduped (dataset total 27,465 → 27,441 groups). Two syntheses (10300, 10301) both tombstoned into target 2962. No Pass-1 refit, per the fragment-1874 tombstone precedent — ent19 posteriors stand; flag if you want otherwise.
- **Held, NOT tombstoned: 69 short-name PROBABLEs** (nasab prefix < 8, e.g. 'احمد بن محمد' → row 121; 232 groups among them). At that name length the match is not identity proof, and our standing doctrine is precision over recall in linking. They are listed in dup_audit2.jsonl for your review if you want a different line.
- 16 AMBIG (multiple gated targets) and 123 GATE_FAIL (name match, era conflict — namesakes) left as-is.
- Row 8261: I did **not** mutate the stored dataset header (its first 20 chars key the ent19 posterior lookup). The fragment is stripped where it does damage: the rebuild's core function now cuts headers at 'ايضا', so 8261's binding core is clean. Say the word if you want the stored header edited too, with a posterior re-key.

## 2. Targeted list-resolution pass (your Q2)

Rebuilt as **graph_v49g2** on v49ks (same g7 architecture; tombstoned rows excluded from candidacy, carry endpoints re-pointed through merged_into). The resolution pass then worked the 5B residue (≥10 hops): for each pair, the counterpart's specific list string was re-scored in the deduplicated candidate space; a pair bound when the target appeared among the item's candidates and the era gate did not veto.

- **Resolved 664 pairs** (provenance `list_resolved`): class A 416, class B 163, class D 27, class E 58. Class C untouched, as ordered.
- **Unresolved 538**: A 292, B 127, D 52, E 67 — the target still does not appear among the item's candidates (short/ambiguous list strings) or the era gate vetoes. Yahya al-Ansari → al-Zuhri and Qatada → al-Hasan remain unresolved examples of the former.
- **graph_v49g2: 88,405 edges**; era plausibility **0.987** (31,381/31,801); empty students 770, empty teachers 973; canaries 5/5 (al-Zuhri students now 141); ≥5 worklist shrank 3,901 → **3,239**.

## 3. Sama' clamp restoration (your catch)

`layer3_edges_ent20h` unions all majority sama_e4 pairs into the edge domain (+292 non-graph edges; 88,697 total, mean P_link 0.823). One correction to the round-107 framing: the active clamps are now **245 pos / 127 neg** — those are the full majority counts in sama_e4 (379 pairs: 245 pos-majority, 127 neg-majority, 7 contested ties, still unclamped per the round-91 rule). The 151/68 figures were the subset that happened to coincide with old graph edges. Every majority clamp is now active; nothing is lost.

## 4. Re-gate on the completed stack (v49ks + graph_v49g2 + ent20h + ent19 + rank5b)

- Frozen Spearman 0.708 — holds (no refit).
- **Mode A unshifted 32/63/35** (gate 31/62/36); **frozen transfer (τ=0, λ=1) 38/68/35** (gate 34/67/36) — Top-1 is the best yet.
- **Daraqutni: baseline 74/92, frozen transfer 75/92, +mursal 76/92** — identical to 5C.
- **Mode B: 50/89 — did NOT recover** (5C: 51; gate: 57). Ablations: ent20h + OLD graph = 51/89 (the sama union is neutral); ent20g + NEW graph = 50/89 (the further −1 sits in the g2 graph changes). 

**The round-107 premise is falsified by measurement**: the Mode B drop is not driven by the class A/B binder gap. We added 664 list-attested edges, restored every sama clamp, and removed the duplicate competitors — Mode B moved −1, not +6. The 57/89 was earned partly on the legacy union's era-implausible attestation (recall-inflated false positives acting as branch attestation in Mode B's scorer). On a precision-clean graph, Mode B's attestation model itself is the binding constraint.

## Questions

- **Q1**: Adopt the 5D stack (v49ks + graph_v49g2 + layer3 ent20h) as canonical, with Mode B 50/89 documented as the measured cost of removing attestation noise — Mode A, Daraqutni, era precision, and canaries all hold or improve — or hold adoption again?
- **Q2**: If Mode B at ~57 is required, the only measured route is a scorer-internal attestation fallback (Mode B reads attestation from a recall layer while chain scoring reads the clean graph). In round 107 you rejected splitting the canonical stack; is a fallback inside one scorer different in kind, or do we accept the 50 and let Item 7's second benchmark arbitrate Mode B's design?
