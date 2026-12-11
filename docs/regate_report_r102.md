ROUND 102 — Item 2b EXECUTED; verification gate FAILED on the group moves (ablation attached); date overrides verified free. Ruling requested.

WHAT WAS DONE (per your round-101 scope):
1. Re-homing: all 204 manifest groups processed — 60 moved clean to their span-owner rows, 143 merged into the owner's existing (critic, scope) group under the pooling convention (min-floor obs preserved), 1 removed (entry 252, a tamyiz Ibrahim ibn Mahdi with NO backbone row — owner absent). Owner resolution for duplicate entry numbers was by exact span-header match (e.g. the Ata ibn Abi Rabah groups went to row 9811, not the 3933 namesake stub).
2. Boundary siblings: 27 further groups on the 121 host rows met the tail test (phrase present in the next span, absent from the host span) and were re-homed the same way (7 moved, 20 merged).
3. Date overrides (death_manual_overrides.json, citations recorded): Jarhad 875 -> [61] (170 was Jarir ibn Hazim's, snippet names him); Ibn Awn 9719 -> [151] (his own clause is relative: Abu Awn — his kunya — died "51, twenty years after Ayyub" = 131+20; bracketed by 150/152); al-Nu'man ibn Bashir 5895 -> kept {64, 66}, dropped the foreign 151/153 (median 108.5 -> 65); Arbada 315 and Khalaf al-Abdi 1592 -> CLEARED to undated (their only candidates were provably other men's; Taqrib gives neither a death). Dropped candidates preserved in death_rejected with the override reason.
Result: tahdhib_merged_v49js.jsonl — 11,047 rows, 27,301 groups, dated rows 3,138.

VERIFICATION (ent20 = Pass-1 refit on v49js; Layer-3 ent20; Mode scorers ent25):
- Frozen cohort Spearman: 0.708 (ent19) -> 0.692. Common expanded cohort: 0.581 -> 0.554. Fit-internal n>=3: 0.645 -> 0.630. New-rows-only: 0.295 -> 0.279.
- Mode A: Top-1 31/95 -> 27/95; Top-2 62 -> 61; Category 36 -> 37. Mode B: 57/89 -> 57/89 (identical). Layer-3 mean P_link 0.7584 -> 0.758 (flat).
Every Pass-1-sensitive point estimate moved negative; your criterion was hold-or-improve. It did not hold.

ABLATION (the decisive measurement): a dataset identical to v49is except ONLY the five date overrides (no group moves) refits to frozen 0.708 / common 0.581 / internal 0.645 / new-rows 0.295 — ent19's numbers exactly. The overrides are Pass-1-neutral (dates do not enter Pass-1), and the ENTIRE cost sits in the group moves.

PAX'S READING: the phrase-location test cannot distinguish "verdict text physically inside entry k's span" from "verdict ABOUT entry k-1's narrator quoted inside entry k's span". The audit's own ELSEWHERE bucket (3,441 groups whose phrases occur uniquely in far-away spans) proved cross-entry quotation is rampant in this book; the 204 were selected on location alone, and on net they were carrying real signal for their host rows. The twin evidence (77 pairs) is not impeached — there BOTH copies existed and the rebound shard's positional homing was independently verified; the solo typed-lineage groups are a different population.

RECOMMENDATION: revert the group moves (v49is groups stay canonical), KEEP the date overrides (verified free; they repair Layer-3 era gates for Ibn Awn, Jarhad, al-Nu'man). Canonical stack becomes: v49is + overrides (= the ablation dataset) + ent19 posteriors (= ent20ovr numbers) + Layer-3 rebuilt on the override dates + rank5b + v60/musnad_v3 unchanged. The 204 manifest stays on file as a measured-and-rejected repair.

QUESTIONS:
Q1: Ratify the revert-and-keep-overrides recommendation, or do you want a finer decomposition first (moves-only vs merges-only vs siblings-only — two more refits, ~5 minutes)?
Q2: If reverted, may Pax proceed directly to Item 4 on the ent19 stack + override dates, with the fast cluster-level Tirmidhi readout after it, per round 101?
