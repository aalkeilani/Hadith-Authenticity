# 130 — Binder e18: a name explained by «هو» or «يعني»

**Status:** accepted (review 138: PROMOTE). Promotion waits for decision 131, so that the canonical files are replaced once. Nothing in `data/canonical/` has changed.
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

## Rules as built (`engine/fusion_v49e18.py`, after review 137)

- **D1** (in `extract_all_chains`): between two transmission words, «X، هو: ابن Y» becomes «X بن Y». When X already has a
  father, or the explanation is a kunya or nisba, the dashed form is written, which the extractor accepts. The rule runs
  after «(ح)» is read, stops at a bracket, a dash or «ح», and never crosses a second transmission word.
- **D2** (in `bind_chain`): «X - وهو ابن Y -» and «X (يعني ابن Y)» are matched as «X بن Y», and «سفيان (يعني الثوري)» as
  «سفيان الثوري». In «ابن عم نبيكم - يعني ابن عباس -» only the explanation is a name. Kin words («أبيه») are left alone.
  The printed text of the mention does not change.
- **E** (joint mentions): the و of «وهو» no longer counts as «and». This defect is older than e18 and is in the canonical
  stack: one man became two extra parallel chains, and his hadith gained support it does not have. Names that begin
  with و after a kunya or «ابن» («أبي وائل», «ابن وهب») are kept whole too. «أبي وحفص بن غياث» is still two men.

No constant changes and no row is edited.

## Full build

| Units scored | e17 | e18 | gained | lost |
|---|---|---|---|---|
| Bukhārī | 6,253 | 6,260 | 10 | 3 |
| Muslim | 4,364 | 4,681 | 318 | 1 |
| Abū Dāwūd | 3,795 | 3,971 | 179 | 3 |
| Tirmidhī | 3,518 | 3,520 | 3 | 1 |
| Nasāʾī | 4,778 | 4,806 | 40 | 12 |
| Ibn Mājah | 3,727 | 3,732 | 5 | 0 |
| Musnad | 21,452 | 21,481 | 57 | 28 |
| Other four | 13,503 | 13,503 | 0 | 0 |
| Total | 61,390 | 61,954 | 612 | 48 |

Bound chains change in 2,000 units. Bukhārī 308 is 8834, 4804, 8788, 9269, 8826, all right.

| | Unbound hops, e17 | e18 | Units scored above their best chain, e17 | e18 |
|---|---|---|---|---|
| Bukhārī | 802 | 797 | 110 | 110 |
| Muslim | 2,262 | 1,646 | 708 | 756 |
| Abū Dāwūd | 1,618 | 1,364 | 187 | 188 |
| Tirmidhī | 754 | 741 | 150 | 132 |
| Nasāʾī | 1,065 | 947 | 283 | 84 |
| Ibn Mājah | 678 | 672 | 122 | 121 |
| Musnad | 5,977 | 5,948 | 799 | 786 |

The fall in Nasāʾī is rule E: most of that support was one man read as two.

| Gate | e17 | e18 |
|---|---|---|
| Dāraquṭnī (baseline / divergence / + mursal), of 92 | 79 / 78 / 79 | 79 / 78 / 79 |
| ʿIlal Mode A top-1 / top-2 / category, of 106 | 38 / 73 / 52 | 38 / 73 / 52 |
| ʿIlal Mode B | 51/88 | 51/88 |
| ʿIlal fully bound | 174/269 | 174/269 |
| Binder golden | 48/50 | 48/50 (23 and 47 fail, as before) |
| Tirmidhī ρ / AUC | 0.285 / 0.706 (n 2,230) | 0.288 / 0.709 (n 2,233) |
| A2 development | 50/60, 46/47 decided | 50/60, 46/47 decided |
| Clusters / fused / fused below best single | 5,138 / 4,343 / 2 | 5,146 / 4,342 / 3 |

A2 rows 72,881 to 72,893: MARFU_MUSNAD 47,398 to 47,428, UNRESOLVED 21,697 to 21,675, MAQTU +3, MAWQUF +1.

## Samples (author's reading, provisional)

`smp_that.py`, seeds 13831 and 13832, 40 new bindings each, against e17. I read 71 of 80 as right (89 %; Six Books 38,
Musnad 33), 8 as wrong and 1 as newly unbound. The sample was drawn before the last correction of rule E, which moved 18
units.

- Wrong: Muslim 3 (Ḥasan b. ʿAlī al-Ḥulwānī 8670 to 3361, a right binding lost), Nasāʾī 1822 (1055), Musnad 2470 (6024),
  6717 (4755), 12955 (4990), 14563 (3347), 17150 (6932) and 19244 (5030).

## Costs

- The 48 lost units. I read all of them except those review 137 had traced. In most, the old chain held a row that does
  not match the name written (516 «أسي», 1786, 4160, 9277, 259); the place is now empty. One right binding is lost with
  its score: Nasāʾī 2458, Hārūn b. Zayd 9592 to 1937, his father. Review 138 found a second wrong loss, Tirmidhī 2202:
  e17 reached the right ʿĪsā (9276) only through the false «وهو» split, and a bare «وهو» without dashes is not read yet.
- A title pulls some men to index rows or namesakes. Counted before the last correction: al-Shāfiʿī 4754 to 7610 (5 hops),
  ʿImrān al-Qaṭṭān 4276 to 4297 (3), Saʿīd al-Maqburī 2072 to 8818 (5).
- Review 137: Abū Bakr b. ʿAyyāsh 6632 to 11002 (7 hops, Musnad).
- Review 138, whole corpus: the wider D2 gains 243 right bindings and loses 14. Three hops of Abū Dāwūd al-Ḥafarī move
  from 9188 to his second row 10589.
- One more cluster scores below its best single unit (3, was 2).

## Backlog

- Index rows as entries: lines such as «الشافعي: محمد بن إدريس الشافعي، وابن عمه …» (7610) and «عمران القطان، هو: ابن
  داور. تقدم.» (4297), and the junk rows 516, 1786, 2573, 3034, 4160, 4428 and 5184 that catch many names.
- The article: «حسين المعلم» does not reach 1217 «الحسين», nor «علي بن مبارك» 3983, «بشر بن مفضل» 699, «الزبير بن خريت»
  8752. «زكرياء» against «زكريا» (1855) is the same kind. «إسحاق الأزرق» stays unbound.
- Index rows 7915 («الرشك») and 7615 («الصغاني»); a bare «عيسى وهو ابن …»; «أبي وجزة:» with a colon (Musnad 16331).
- 6632 and 11002; 9188 and 10589; 440 split from 439; 9951 and 9952; 1238 and 5030.
- Decision 129's backlog is unchanged.

## Review 137

Review 137 (`collaboration/reviews/137-antigravity.md`) asked for three fixes and corrected the first build's figures
(+517 / −23, not +516 / −22). All three are in: rule E, the limits on D1, and D2 for kunyas, nisbas and longer names. My
first version of E also kept «أبي وحفص» together and lost five units; that is corrected. The first build's own tables
are in commit b49f358.

## Review 138

PROMOTE (`collaboration/reviews/138-antigravity.md`). Its own samples: 70 of 80 exact rows, 75 of 80 right person or right
abstention, no right binding lost; 89.8 % exact when weighted by book size. Blind A2 acceptance: no change.
46 of the 48 lost scores are right losses.

## For the reviewer

`collaboration/claude_inbox/round-138/BRIEF.md`.
