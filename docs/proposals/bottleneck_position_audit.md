# B4: Where the 'bottleneck' falls in a chain (report, 2026-12-22)

This report is read-only; nothing was rescored and nothing under `data/` changed. Tool: `tools/audits/bottleneck_position.py`. Numbers: `bottleneck_position_audit.json`. It answers finding F-7: why do strong narrators such as Qutayba b. Saʿīd and al-Tinnīsī top the «weakest links» list?

## Answer

**It is structural.** In 58,228 of 58,703 single-chain units (99.2%), the stored bottleneck is the collector's own shaykh, the first link of the chain. That follows from how the bottleneck is defined, and says nothing about those narrators.

## Why

In `engine/fusion_v49e11.py` (`fuse_unit`), the bottleneck is the node with the lowest `faithful` value, where

    faithful(v) = TH_v × F_v × (1 − Π(1 − faithful(teacher) × p_link))

`faithful` is cumulative from the Companion's side: each narrator's value is his own factor times everything upstream of him. On a single chain it can only fall as the chain approaches the collector. The minimum is therefore always the last node reached, which is the collector's shaykh. A shaykh who appears in many chains is the bottleneck of all of them, however strong he is.

## Measurement

| position of the stored bottleneck (0 = collector's shaykh) | single-chain units |
|---|---|
| 0 | 58,228 (99.2%) |
| 1 | 130 (0.2%) |
| 2 | 117 (0.2%) |
| 3 | 100 (0.2%) |
| 4 | 70 (0.1%) |
| 5 | 28 (0.0%) |
| 6+ | 30 (0.1%) |

The 475 exceptions are chains where two nodes tie or a narrator repeats. In the 2,139 multi-chain units, the bottleneck is the first link of one of the chains in 1,673 (78.2%).

| book | scored units | single-chain | bottleneck at position 0 |
|---|---|---|---|
| Bukhari | 5,834 | 5,777 | 5,688 (98.5%) |
| Muslim | 3,649 | 3,470 | 3,426 (98.7%) |
| Abū Dāwūd | 4,045 | 3,987 | 3,943 (98.9%) |
| Tirmidhī | 3,603 | 3,559 | 3,481 (97.8%) |
| Nasāʾī | 4,588 | 4,335 | 4,303 (99.3%) |
| Ibn Mājah | 3,758 | 3,743 | 3,701 (98.9%) |
| Muwaṭṭaʾ | 1,403 | 1,364 | 1,360 (99.7%) |
| Dārimī | 3,196 | 3,001 | 2,997 (99.9%) |
| Ibn Khuzayma | 2,455 | 1,688 | 1,685 (99.8%) |
| Ibn Ḥibbān | 6,312 | 5,896 | 5,884 (99.8%) |
| Aḥmad | 21,999 | 21,883 | 21,760 (99.4%) |

## A per-hop alternative

A diagnostic that matches the label «weakest link» is the hop with the lowest own factor, `p_link × F × TH`: the single step that costs the chain most. It was computed with the engine's own `hop_params`, read-only. The chain score is unchanged; only the diagnostic differs.

| position of the weakest hop (0 = collector's shaykh ← his teacher) | single-chain units |
|---|---|
| 0 | 23,002 (39.2%) |
| 1 | 16,038 (27.3%) |
| 2 | 11,099 (18.9%) |
| 3 | 5,601 (9.5%) |
| 4 | 2,146 (3.7%) |
| 5 | 584 (1.0%) |
| 6+ | 233 (0.4%) |

The weakest hop is at position 0 in 39.2% of units, against 99.2% for the stored bottleneck. The two diagnostics name the same narrator in 23,095 units (39.3%).

Who tops each list (single-chain units):

| narrator | as the engine's bottleneck | as the student of the weakest hop |
|---|---|---|
| قتيبة بن سعيد بن جميل بن طريف بن عبد الله الث (uid 4584) | 1,585 | 516 |
| عفان بن مسلم بن عبد الله الصفار ، أبو عثمان ا (uid 9818) | 1,501 | 515 |
| وكيع بن الجراح بن مليح الرؤاسي ، أبو سفيان ال (uid 6123) | 1,492 | 576 |
| يحيى بن سعيد بن قيس بن عمرو بن سهل ابن ثعلبة  (uid 6241) | 1,490 | 1,056 |
| عبد الرزاق بن همام بن نافع الحميري ، مولاهم،  (uid 3463) | 1,268 | 769 |
| محمد بن بشار بن عثمان بن داود بن كيسان العبدي (uid 4780) | 1,064 | 205 |
| سفيان بن عيينة بن أبي عمران ، واسمه: ميمون ال (uid 8883) | 785 | 1,643 |
| محمد بن مسلم بن عبيد الله بن عبد الله بن شهاب (uid 9437) | 284 | 858 |
| قتادة بن دعامة بن قتادة بن عزيز بن عمرو ابن ر (uid 2398) | 59 | 742 |
| عبد الله ، أبو موسى الهمداني. (uid 2573) | 402 | 634 |

Qutayba b. Saʿīd is the engine's bottleneck in 1,585 units but the weakest hop in 516. Under the per-hop view the list is led by narrators at genuinely costly steps: Sufyān b. ʿUyayna (1,643; partly a namesake-binding question, see K1), al-Zuhrī (858), Qatāda (742), and row 2573 «عبد الله، أبو موسى الهمداني» (634), which K1 found to be a wrong binding for al-Ḥumaydī and others.

## Consequences

1. **The «Weakest links» page and the «weakest link» card in the Explorer are mislabelled.** In 99% of single chains they point at the collector's shaykh by construction. Anyone reading them as "this narrator is the problem" is misled.
2. **Nothing is wrong with the scores.** The fused score does not use the bottleneck.
3. **Suggested change for Pax:** store a per-hop diagnostic beside the bottleneck (the weakest hop's student, teacher and factor), or redefine the bottleneck that way. Until then the Explorer should relabel the field. That is queued as task A9.

## Not checked
- The per-hop view was computed for single-chain units only. Multi-chain units need a definition that accounts for parallel routes.
- The weakest hop depends on bindings. Where a mention is bound to the wrong row (K1, K9, B3), the hop named is wrong too.
- No Taqrib grade was used.
