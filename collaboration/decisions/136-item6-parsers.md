# Decision 136: the four Item-6 parsers read chains to their end, and leave out men of the story

Status: **adopted** (ruling 151; review 152: parsers and data pass, six corrections to this record made). Scores are evidence-weighted estimates, not rulings.

## What was wrong

The Muwatta, Darimi, Ibn Khuzayma and Ibn Hibban have parsers of their own. Decision 135 repaired the reader of the Six Books and the Musnad, not these. Ruling 151 measured three faults:

1. **Chains stopped early.** Causes: a full stop between two men, «أنها سمعت», «حدثهما», digits of footnotes, and in Ibn Hibban a first printing of the hadith cut by the next heading and then printed again after «[N]».
2. **Men of the story were read as narrators.** «أن شاة لسودة ماتت»: the rule for «أن X» took any verb.
3. **Headings stayed at the end of the text** of about 7,000 hadiths of Ibn Hibban.

The ruling: repair the four parsers, do not replace them with `fusion_v49e20` (which would lose 713 to 1,780 scores).

## What changed

`engine/parse_{muwatta,darimi,ibn_khuzayma,ibn_hibban}.py`. The four share one identical part, changed in the same way in each. Narrator table, graph, Pass 1, Pass 2, Layer 3, binder and all constants are untouched.

| rule | example |
|---|---|
| one loop reads on after a man, whatever form the next step has | «سمع عمرو جابرا», «أن أبا الخير حدثه أنه سمع عقبة» |
| a full stop, a comma, a footnote digit between two men is no end | «ثابت . عن أنس» |
| `is_source`: the man of «أن X …» is a narrator when he speaks, reports or is asked; in a report that does not name the Prophet also when it states his habit or ruling | «أن عمر كان يصلي» stays, «أن بريرة أعتقت» goes |
| `past_gloss`, `said_by`, `past_remark`: a remark between two men is no end | «وهو أبو بشر، عن», «قال القعنبي عن مالك», «ببيت المقدس، قال: حدثنا» |
| `drop_preview` (Ibn Hibban): the first printing goes when «[N]» repeats the hadith under the same number | 651 texts |
| `strip_headings` (Ibn Hibban): headings at the very end of the text go | 7,000 texts |

The third group came late. Reading the lost scores of a full build showed chains that stop before a remark, a class both auditors were blind to, because they flag an end only when a word of
transmission stands directly behind it. `audit_ends.py` was written for it. A last reading of the labels that got weaker found two more faults, fixed by rule in five units: «عائشة، زوج النبي ﷺ قالت» and
«أن عمر وعثمان كانا يصليان».

## Units

| | man of the story removed | chains longer | other | shorter | text changed |
|---|---:|---:|---:|---:|---:|
| Muwatta | 158 | 15 | 2 | 1 | 0 |
| Darimi | 38 | 57 | 1 | 0 | 0 |
| Ibn Khuzayma | 37 | 109 | 19 | 4 | 0 |
| Ibn Hibban | 162 | 574 | 10 | 0 | 7,093 |

CR/LF and LF input give the same units. No unit is added or removed.

| auditor | Muwatta | Darimi | Ibn Khuzayma | Ibn Hibban |
|---|---|---|---|---|
| `audit_chains.py` (as in ruling 151), ends lost, before and after | 29, 22 | 60, 37 | 58, 31 | 361, 67 |
| the same, men skipped | 32, 32 | 53, 55 | 160, 164 | 304, 137 |
| `audit_routes.py` (fewer false alarms, every route): ends / skipped, after | 15 / 3 | 12 / 8 | 18 / 42 | 36 / 30 |
| `audit_ends.py`, chains that end before a remark, before and after | 3, 3 | 56, 40 | 135, 74 | 152, 44 |

What is left in the last row is mostly text of the hadith or a second route; about 45 are real (list below).

## Scores

| | scored | gained / lost | 10th, 50th, 90th percentile | moves above 0.15, up / down |
|---|---|---|---|---|
| Muwatta | 1,393 → 1,400 | +16 / −9 | 0.303, 0.531, 0.665 → 0.324, 0.555, 0.665 | 60 / 5 |
| Darimi | 3,190 → 3,191 | +8 / −7 | 0.108, 0.282, 0.459, no change | 9 / 14 |
| Ibn Khuzayma | 2,504 → 2,518 | +25 / −11 | 0.095, 0.237, 0.453 → 0.094, 0.236, 0.446 | 8 / 28 |
| Ibn Hibban | 6,450 → 6,534 | +126 / −42 | 0.045, 0.127, 0.237 → 0.044, 0.124, 0.225 | 4 / 97 |
| all four | 13,537 → 13,643 | +175 / −69 | | 81 / 144 |

The gate asked for 13,557. Ibn Hibban falls because a chain cut after its first men had few links to doubt.

- **A2 labels:** 73,603 → 73,605 rows. MARFU_MUSNAD 51,218 → 51,974; UNRESOLVED 18,566 → 17,832; HUKMAN 708 → 715; MURSAL 424 → 420; MAWQUF 1,613 → 1,583; MAQTU 1,074 → 1,081. Two labels outside these books
  move (Nasai 2807, MURSAL to UNRESOLVED; Abu Dawud 2294, UNRESOLVED to MAQTU), because the classifier draws its list of Companions' names from the whole corpus.
- **Clusters `stem17`:** 6,269 → 6,793; 5,794 fused (was 5,300), 5 below their best single chain (was 5, no new one). Pairs with an Item-6 book 3,671 → 6,663 (+3,095 / −103), most of them because the headings left the texts of Ibn Hibban.
- **Item D:** 63,195 rows (was 63,089), `gate_bad` 0. **Item G:** 7,569 rows, 0 NaN, 0 inverted, 0 zero width; median width 0.108, p90 0.172.
- **Six Books and Musnad:** byte-identical (`A020BB9DFA882754`, `5FD1F4C3A40057F3`). So the Daraqutni and 'Ilal figures and the Taqrib correlation, which read only those files and the untouched fit, cannot move; they were
  not run again. Tirmidhi AUC, run again: 0.709 fused, 0.710 median.

## Read by hand

| sample | right |
|---|---|
| chains that became longer or otherwise different, 52 (seed 1364) | 50; both faults fixed |
| men dropped as part of the story, 90 | 83; all but two ambiguous ones fixed (Ibn Khuzayma 1864, Darimi 1241) |
| fresh 60 (seed 13699) | about 54; left are Kaʿb b. ʿUjra (Ibn Hibban 2036), Hisham b. Hakim (5612), Samura (Ibn Khuzayma 1578), Ibn ʿUmar (2695) |
| all 168 units changed by the second parser commit | right but for four oddities of name or print and one fault, Darimi 872 (below) |
| all lost scores | 67 of 69 explained: a man or kin word newly read has no entry, or a man of the story is gone. Faults: Ibn Hibban 746, where «رجل» is read as a narrator, and 1041, printed twice |
| all moves above 0.15 | Muwatta: men of the story removed. Ibn Hibban: chains that were cut after one to three men are now read in full |
| A2 flips, 30 (seed 41) | 29; Muwatta 8 was wrong and is fixed |
| all labels that fell back to UNRESOLVED (155 before the last fix, 151 now) | read for the men who speak later in the story; see below |
| Ibn Hibban texts, all | 0 of 7,000 removed endings open unlike a heading; two hold words of a hadith (1788, 3213) and are real headings |
| clusters with an Item-6 book on both sides, 14 of the new pairs | 14 are the same hadith |

**Outside check.** Five repaired chains were looked up through the Qaf library in other editions and reference works (Ibn Hibban 846 and 3854, Ibn Khuzayma 118 and 1885, Darimi 1630): all five agree man by man.

## Gates of ruling 151 that are not met

- `audit_chains.py`, ends in the Muwatta: 22, the gate said 18. The other three books and the total (157, gate 165) pass. Of the 22, 7 are the false alarm «سألت X عن», 7 are men of the story dropped on purpose, 4 «أن أباه», 3 no persons, 1 other.
- Planted words of the text at the end of a chain: 83.5% found (167 of 200, seed 15107), the gate said 85%; 85.0% with the reviewer's seed 15207. Before it was 14%. Ends taken from units with several routes: 76 and 77%.
- «At most 15 real ends left»: not met. By `audit_ends.py` about 45 remain, in 15,624 chained units.

Dev golden: 95 of 100 (was 99, gate 95). Muwatta 5, Darimi 1421, Ibn Khuzayma 745: the golden keeps a man of the story whom ruling 151 drops. Ibn Hibban 1180: the golden was labelled on a cut chain. Ibn Hibban 748 differed before.

## Regressions and limits

- **Dropped men are the weak point.** In the reviewer's blind sample of 50, 36 were right to drop (gate 45, waived); the author's own reading had said 83 of 90. Most of the rest are Companions who speak after a scene. In Ibn Hibban it is 14 of 15.
- **A man of the story who later speaks is left out.** «أن حذيفة استسقى … وقال: سمعت رسول الله ﷺ» (Ibn Hibban 5343), likewise 4511, 5612, Darimi 1421, 2671, Ibn Khuzayma 1495, 2125. In as many other
  reports the later speaker is somebody else (Muwatta 24, 33; Ibn Hibban 1449, 2820, 7148), so no rule on form alone separates them, and precision goes first.
- **Acts of a Companion told by his freedman** («أن ابن عمر دبر جاريتين له») lose their last man in the Muwatta and their label MAWQUF. The ruling accepts this; the score is then that of the man who tells it.
- Ibn Hibban 3489 («أن عائشة وأم سلمة زوجي النبي ﷺ قالتا») still stops too early. A rule for it was tried and made a father of the story a narrator (Ibn Khuzayma 2342), so it was taken out.
- Ends still lost: Ibn Khuzayma 40, 222, 348, 378, 535, 830, 890, 1171, 1508, 1559, 1591, 1664, 1861, 2077, 2090, 2223, 2298, 2310, 2336, 2571, 2647, 2686, 2734, 2849, 2898, 3044, 3057; Ibn Hibban 448, 462, 1187, 2360,
  2538, 2643, 2771, 3548, 3736, 4624, 7249, 7315, 7362; Darimi 438, 666, 669, 1130, 1183, 1430, 1823, 1859, 2235, 2563; Muwatta 12, 144, 232.
- Print: Ibn Hibban 1764 and 7414 are cut in our export; 14 hadiths of Ibn Hibban are still glued to the one before (`٥٢٤٣_`, `٥٢٩٥ –`, `٥٧٩٢]`, 2479 …) and so is the one after seq 164.
- **Two routes joined into one chain**, so that a man stands in it twice: 96 units (was 92; Darimi 13, Ibn Khuzayma 35, Ibn Hibban 48). New or longer: Ibn Khuzayma 342 («…، وعمرو، عن عطاء»), whose score falls from
  0.620 to 0.089, below its best single chain (0.410); Ibn Hibban 6988 (0.006 to 0.000); Ibn Hibban 1041, printed twice in our text, which loses its score. Ibn Khuzayma 1113 and 1833 barely move. An old fault of the
  way routes are split; it needs a round of its own.

## Review 152: the reviewer's own checks

Acceptance golden 95 → 96 of 100. A2 labels golden: exact 59 → 63 of 83, decided 62 of 63. Terminal pairs 46 → 44 of 50: two men of the story dropped, two chains that became longer. Blind samples: longer chains 48 of 50, kept men 29 of 30,
the three late rules 29 of 30, Ibn Hibban texts 30 of 30, new cluster pairs 20 of 20, lost pairs 15 of 15 harmless. The unmet gates are waived.

**Next Item-6 round:** split routes that are joined (96 units); `said_by` reads the author's own remark as a man (Darimi 872, 0.535 to 0.081); «رجل» after «سمعت» (Ibn Hibban 746); a second teacher lost behind a remark of place
(Ibn Hibban 2570, 6307, 6387; Ibn Khuzayma 1533, 1871); «حدثنا:» (Darimi 919); a nisba read twice (Ibn Khuzayma 325); the call to prayer counted as naming the Prophet (Ibn Khuzayma 1864); a misprint that joins two names
(Ibn Hibban 5277); Companions who speak after a scene.

## Files

`collaboration/claude_inbox/round-151/build_136.py` rebuilds the seven canonical files from this repository, `make_units.py` the unit files in `data/artifacts/skipped_136/`. New versions of scripts, changed only in the names of
their inputs and outputs: `item6_fusion10`, `a2_run10`, `cluster_stem17`, `cluster_fuse25`, `itemD_build12`, `itemG_mc12`, `itemG_calibrate12`. `item6_fusion10` reads binder e20 (fusion9 read e18); a control run of the old units through
it gives the scores of `item6_books_fused_v9.json` in all four books, so every change comes from the parsers. The files replaced are in `data/artifacts/canonical_pre151/`.
