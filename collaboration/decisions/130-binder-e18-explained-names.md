# 130 — Binder e18: a name explained by «هو» or «يعني»

**Status:** built, review 137 pending. Nothing in `data/canonical/` has changed.
**Continues:** decision 129. The director's check of Bukhārī 308 found the defect.
**Baseline:** binder e17 on graph g6 (`claude/promote-e17`), same graph, posteriors and constants.

## Question

Collectors often complete a short name: «زيد، هو: ابن أسلم», «حماد - وهو ابن زيد -», «سليمان (يعني ابن بلال)».
How should the binder read these?

## Findings

1. With a comma, the man disappears. The extractor ends a name at a comma, so Bukhārī 308 lost Zayd b. Aslam and
   joined his neighbours directly.
2. With dashes or brackets, the man is extracted, but the matcher receives the dashes and «يعني» as name words. He is
   then often unbound or bound to an unrelated row. The table's text holds 2,766 such chains (Musnad 1,309, Muslim 653,
   Nasāʾī 424, Abū Dāwūd 348, Tirmidhī 24, Ibn Mājah 5, Bukhārī 3).

## Rule D as built (`engine/fusion_v49e18.py`)

- **D1** (in `extract_all_chains`): between two transmission words, «X، هو: ابن Y» becomes «X بن Y». When X already has a
  father, or the explanation is a kunya or nisba, the dashed form is written instead, which the extractor accepts.
- **D2** (in `bind_chain`): a mention of the form «X - وهو ابن Y -» or «X (يعني ابن Y)» is matched as «X بن Y». A name
  that already has a father is left alone. The printed text of the mention does not change.

No constant changes and no row is edited. D1 was tried in two forms on 239 units: the dashed form and the joined form.
They bound 190 of 227 comparable units alike. In most of the 37 others the joined form gave the right man, so it was kept.

## Full build

| Units scored | e17 | e18 | gained | lost |
|---|---|---|---|---|
| Six Books | 26,435 | 26,904 | 474 | 5 |
| Musnad | 21,452 | 21,477 | 42 | 17 |
| Other four | 13,503 | 13,503 | 0 | 0 |
| Total | 61,390 | 61,884 | 516 | 22 |

Unbound hops fall in Muslim (2,262 to 1,734), Abū Dāwūd (1,618 to 1,395), Nasāʾī (1,065 to 1,026) and slightly in
Bukhārī (802 to 798), the Musnad (5,977 to 5,966) and Ibn Mājah (678 to 676). 1,521 units change (Six Books 1,024,
Musnad 497). Bukhārī 308 is now 8834, 4804, 8788, 9269, 8826, all right.

| Gate | e17 | e18 |
|---|---|---|
| Dāraquṭnī (baseline / divergence / + mursal), of 92 | 79 / 78 / 79 | 79 / 78 / 79 |
| ʿIlal Mode A top-1 / top-2 / category, of 106 | 38 / 73 / 52 | 38 / 73 / 52 |
| ʿIlal Mode B | 51/88 | 51/88 |
| ʿIlal fully bound | 174/269 | 174/269 |
| Binder golden | 48/50 | 48/50 (23 and 47 fail, as before) |
| Tirmidhī ρ / AUC (n 2,230) | 0.285 / 0.706 | 0.285 / 0.706 |
| A2 development | 50/60, 46/47 decided | 50/60, 46/47 decided |
| Clusters / fused / negative gain | 5,138 / 4,343 / 2 | 5,146 / 4,347 / 2 |

A2 labels: MARFU_MUSNAD 47,398 to 47,421, UNRESOLVED 21,697 to 21,682.

## Samples (author's reading, provisional)

`smp_that.py` draws new bindings at random (seeds 13801 and 13802, 40 each). I read 68 of 80 as right (85 %), 10 as
wrong and 2 as newly unbound. The counts are 35 of 40 in the Six Books and 33 of 40 in the Musnad.

- Wrong: Abū Dāwūd 4091 (11002, should be 6632), Muslim 136 (2573), Muslim 137 (8285), Bukhārī 6420 (2072, should be
  Saʿīd b. Abī Hind), Bukhārī 6512 (3089), Musnad 7533, 17150, 24305, 26002 and 27198.
- At least one right binding is lost: Shurayḥ b. Hāniʾ in Musnad 24305 (2423 to 2424). There the name before him changed.

## Costs

The 22 units that lost their score:
- In 12 the old chain held 4160, 516 or 9277, rows that do not match the name written. The place is now empty, so the
  chain no longer reaches the scoring threshold.
- Bukhārī 3399 and 4609 gain a final «ابن عم نبيكم - يعني ابن عباس -», which does not bind. Bukhārī 5143 gains
  «زكرياء بن أبي زائدة», which does not bind either.
- The other 7 were not traced (Nasāʾī 3863; Musnad 1600, 5112, 19982, 21920, 24698, 25803).

## Backlog

- The article inside a lineage: «علي بن مبارك» does not reach 3983 «علي بن المبارك», nor «الزبير بن خريت» 8752. «زكرياء» against «زكريا» (1855) is the same kind.
- «ابن عم نبيكم - يعني ابن عباس -» and other explanations of a name that has no ism.
- Decision 129's backlog is unchanged.

## For the reviewer

`collaboration/claude_inbox/round-137/BRIEF.md`.
