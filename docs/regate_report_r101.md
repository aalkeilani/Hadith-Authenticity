ROUND 101 — Item 2 RE-GATE REPORT (Workstreams A + B complete; cascade C1–C4 measured)

WORKSTREAM A (dates), as executed: parser source fixes (the ×1000 mechanism is dead; single-word years now parse), Ibn Hajar century rule adopted (tabaqa 3–8 → +100, 9–12 → +200; explicit دون/قبل المائة stays literal), Taqrib re-parsed (8,825 entries, 2,426 deaths), sanitizer v4.2 (subject-attributed zone harvest with header-cut; corroborated override — 68 uncorroborated Taqrib values rejected, 65 corroborated-joined; provable-misjoin guard fired 249 times). Dated rows 2,775 → 3,140 (gained 368, lost 3, all documented). Poster cases fixed: Ata ibn Abi Rabah 115, al-Sha'bi 105, Wahb ibn Munabbih 114, Dawud al-Ta'i 162.5.

WORKSTREAM B (verdicts):
- B1 polarity purge: 1,173 groups corrected surgically (pure-phrase-set groups only; a blanket recompute was measured and rejected — stored obs descend from a richer lexicon lineage than the surviving tables).
- B2 hon-slope regularization shipped (ln alpha ~ N(0, 0.5^2), hon axis only). Production ent19: abar_hon 4.235 → 5.368; Ibn Hibban alpha 452.5 → 84.4 (the extreme tail compressed); al-Daraqutni 61.9 → 63.5; al-Nasa'i 11.0 → 20.6 (rose on the cleaned data). The prior compressed the tail but did not lower the global level.
- Residue sweep (Claude rounds 8–9, Pax-verified end to end): 818 records → 346 new scored groups + 8 merges into existing groups; 58 BT + 7 link + 3 doctrinal preserved as side files; 69 pools held out as all-NONE, including 28 records whose recovered phrase text was corrupt — two were polarity traps (a defence of Ikrima whose sliced text contained 'يكذب' substrings; a lying charge belonging to a different critic than the bound one). 14 critic-name fixes before binding (Abu Nu'aym was two different men; Muhammad ibn Ishaq three). Whitelist 177 → 377, all additions verified full names.

RE-GATE (baselines per round 100; Tirmidhi comparator = v59 per your Q1):
- C1 Pass-1 ent19 on v49is (11,047 rows): 6,529 posteriors. Frozen cohort Spearman 0.708 (ent18 0.697; locked anchor 0.602). Common expanded cohort 0.581 (ent15 0.555; ent18 0.554). Fit-internal validation 0.577 overall / 0.645 at n>=3. New-rows-only 0.295 (n=379).
- C2/C3 Layer-3 ent19b: 127,848 edges; mean P_link 0.7584 (ent18 0.7612); 5,601 edges (4.4%) changed by >0.001, mean |delta| 0.377 — era-gate flips from the corrected dates. Sama clamps unchanged (151 pos / 68 neg).
- Pass-2 per your Q2 (selective): rank5b — 51 of 220 delta records re-estimated for 31 affected students (14 purge-touched + sweep-affected); BT frozen at rank5; the 58 new comparatives are preserved un-fitted in bt_sweep.jsonl. Sufyan ibn Husayn → al-Zuhri delta_mem: canonical value UNCHANGED at −0.641 ± 0.59 (row 2156 is not in the affected set); the full-refit diagnostic under ent19 posteriors reads −0.482 ± 0.386.
- Mode A: 0.33 / 0.65 / 0.38 (Step 1B: 0.34 / 0.67 / 0.39). Mode B: 57/89 (58/89). Flat — one to two cases each.
- C4 fusion v60: 25,124 scored (v59: 25,155). Per-book medians UP uniformly: Bukhari 0.283 (0.255), Muslim 0.496 (0.448), Abu Dawud 0.243 (0.213), Tirmidhi 0.231 (0.194), Nasa'i 0.203 (0.170), Ibn Majah 0.220 (0.187). Musnad v3: 21,787/27,028 scored, median 0.312 (v2: 21,812, 0.265).
- TIRMIDHI: rho_fused 0.100 → 0.088; rho_single 0.107 → 0.100 (n=2,204). Declined again. Per-grade medians remain monotone (0.130 / 0.194 / 0.219 / 0.228 / 0.240 / 0.237). Internal gates improve while the external rho declines — the Step-1B pattern repeating.

FINDINGS REQUIRING RULINGS:
F1 HOMING DEFECT (new): a phrase-location audit of all 27,119 pre-sweep groups finds 204 groups confirmed sitting one entry early — their verdict text occurs uniquely in the NEXT entry's span (14.6% of the 1,401 uniquely-locatable groups; strictly one-directional, OFF_−1 = 2; mechanism = chunk-boundary attribution in the older typed shard). The residue twins were the visible tip. The 204 are listed (121 rows, 54 critics) and NOT repaired — beyond Item 2's ratified scope.
F2 PIETY-ONLY PRAISE: 11 sweep records were NONE'd — phrases like 'رجل صالح' praise honesty with no precision content, and no token in the set scores hon without mem.
F3 TT RESIDUE: 1,806 Tahdhib al-Tahdhib segments remain unswept; samples are mostly front-matter noise. Pax recommendation: defer.
F4 Critic-string tail: 1,125 single-group critic strings exist in the dataset vocabulary (pre-existing garbage from early generations; the sweep added none).
F5 Sanitizer residuals (documented, mechanically unfixable): Arbada 163, al-Nu'man ibn Bashir 108.5, Jarhad 115.5, Ibn Awn 91, Khalaf al-Abdi 181; three dated rows lost in re-sanitization (108, 1186, 2067).

QUESTIONS:
Q1: Ratify the Item-2 stack as canonical? (tahdhib_merged_v49is.jsonl + graph_v49f + fit_pass1_ent19 posteriors + layer3_edges_ent19b + pass2_delta_pair_rank5b + six_books_fused_v60 + musnad_ahmad_scored_v3; BT frozen at rank5.)
Q2: The Tirmidhi decline — accept as the hygiene tax (the round-99 precedent), or does a second consecutive decline change the calculus (for example, pulling Item 7's second held-out benchmark forward)?
Q3: F1 homing repair — open it as its own item before Item 4, or fold it into Item 5's hub audit?
Q4: F2 — add an honesty-only token (hon 2, mem None) for piety praise, or keep NONE?
Q5: F3 — defer the TT residue as recommended?
