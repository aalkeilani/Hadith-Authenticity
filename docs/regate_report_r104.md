ROUND 104 — Item 3 Step 3A: denominators measured. Tier-1's strict denominator collapses as you feared; calibration proposal attached.

MODE A (n=95 scored, all fully bound) — the ladder, strictest to loosest:
- Tier 1a (your literal spec: a stem2 cluster on the case's own Companion route carrying a case hub with >= 2 peer branches): 2/95.
- Tier 1b (same-Companion corpus branch table — all 58,865 bound Seven-Books chains, peers transmitting from the same Companion through the case hub, >= 2 peer branches): 11/95, of which 6 show an actual peer-majority teacher T* != the case's T'.
- Any-Companion cluster containing the hub with >= 2 branches: 63/95 — reported for completeness; those peers transmit other Companions' hadiths, so their H -> T* agreement is not this route's trunk.
- Full corpus, any Companion: 94/95 — vacuous.
The case hadiths of Ibn Abi Hatim's 'Ilal are largely absent from the Seven Books as same-route clusters; explicit peer trunks for the SAME hadith are rare. Tier 1 can be implemented and will fire on ~11 cases; it cannot carry the tuning.

DARAQUTNI (frozen 92): all 92 carry hub + erring + correct_side uids inside the gold itself (hub_how: direct 65, structural 12, agree 11, direct_attested 3, structural_over_direct 1). No bound competing chains exist in the gold — for Step 3C the two branches must be assembled as (erring student -> hub -> upward path) vs (correct student -> hub -> upward path), with the hub's upward path taken from the corpus branch table / the case's own isnad text. The round-94 "75" subset is not identifiable from the frozen file's fields; Pax proposes the operational 3C denominator = cases where both branches assemble and score, counted when built, reported alongside the 92.

CALIBRATED STEP 3B PROPOSAL:
- Tier 1 (1a+1b combined): where a peer trunk exists, shift the divergence penalty from (H -> T') onto (S -> H) as specified. Expected Mode A coverage ~11 cases; on Mode B (both branches given, n=89) and Daraqutni it applies structurally to every dispute.
- Tier 2 becomes the primary Mode A mechanism: for each case chain, at each hub H where the case's (H -> T') hop is weak/unattested relative to H's attested alternatives, and eta_H^mem > tau_hub, and eta_S^mem < eta_H^mem, route a fraction lambda_shift of the (H -> T') deficit onto (S -> H). Tune (tau_hub, lambda_shift) on Mode A Top-1/Top-2 jointly with Mode B branch accuracy; freeze; then 3C.
- Divergence deficit definition (for your approval): deficit(H -> T') = max(0, L(H -> T') - median L(H -> T_alt)) over H's Layer-3-attested teachers T_alt in the same era band, where L is the scorer's existing per-hop loss; the shifted amount is lambda_shift * deficit, added to hop (S -> H)'s loss for ranking purposes only (chain scores unchanged).

QUESTIONS:
Q1: Confirm Tier-2-primary calibration (Tier 1 implemented but expected to fire rarely on Mode A)?
Q2: Confirm the operational Daraqutni denominator (assemble-and-score count, reported with the 92)?
Q3: The deficit definition above, or do you prefer the deficit measured against the peer-majority teacher T* specifically where one exists (Tier 1) and against attested alternatives otherwise (Tier 2)?
