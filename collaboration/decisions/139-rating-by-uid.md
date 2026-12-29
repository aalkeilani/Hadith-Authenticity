# Decision 139: every man his own rating

Status: **adopted** (review 155: code and data pass; the errors it found in this record are mended below). Scores are evidence-weighted estimates, not rulings.

## What was wrong

A narrator's rating (his Pass-1 posterior for memory and honesty) could be another man's, for two reasons.

1. **A short key.** Pass 1 saved each rating under «entry number | first 20 letters of the header», and Pass 2, Layer 3, the binder and the benchmark scorers read it back the same way. 128 living rows got a rating saved from another header; for 68 of them
   the values differ from what they should have (165 and 105 with the rows removed as duplicates). Ibn ʿUlayya (423), one of the most used men of Bukhari and Ahmad, had memory −0.849, the rating of a row next to him; his own was +0.862 on the old table and is +0.821 now.
2. **Verdicts of other men.** 1,173 rows were recovered from the Taqrib because no Tahdhib entry was linked to them. They were given every verdict in seven critics' books on any man of the same own name and father's name. Some rows carried 38 critics, those of many men; Abu Bakr b. Abi Shayba (10338) carried «يضع الحديث», said of ʿAbd Allah b. Muhammad b. Abi Usama; ʿUbayd Allah b. ʿAbd Allah b. ʿUtba, one of the seven jurists of Medina, carried the verdicts of several strangers.

## What changed

- **A. Ratings by row.** `fit_pass1_ent22` saves `uid`; `fit_pass2_rank11`, `layer3_build_ent24`, `fusion_v49e22` and the scorers `ilal_score_ent29`, `ilal_score_b_ent27`, `daraqutni_eval_item5e` look up by it. The model of each is unchanged.
- **B. Verdicts matched to the man.** `engine/synth_verdicts.py` goes through the same hits again and keeps an entry only if own name and father agree in full, no name further up disagrees, a grandfather, kunya, nisba or byname is shared as well (a town, «الأنصاري» or «القرشي»
  alone is too little), and no other man we know shares as much. With `--as-before` it gives back the old verdicts of all 664 rows exactly, so nothing else touched them since. The new table is `tahdhib_merged_v49kt.jsonl`.
- **C. The same man in the Tahdhib.** 317 recovered rows are men who have a Tahdhib row too (Hashim b. al-Qasim, 10912 and 5982; Abu Bakr b. Abi Shayba, 10338 and 3537). The same rule of names finds it, and one generation may be missing in one of the two books
  if a kunya or byname agrees as well. `same_man` holds it, and the recovered row takes that row's rating where it has one (253 rows, 4,127 uses). Rows are not merged and no name binds differently.
- **D. No list is no evidence.** An unrated man with one student at most counts as −0.45. A recovered row has no list of students at all, so all of them got −0.45, ʿUbayd Allah b. ʿAbd Allah b. ʿUtba with his 18 students in the graph included.
  For these rows the graph now decides: five students or more 0.25, otherwise 0. The two values and the limit of five are the old ones.

No grade of the Taqrib and no golden label is read, and no constant is fitted. The binder looked at `groups` to tell a man from a cross-reference; `verdicts_withdrawn` keeps that answer as it was, so that names bind as before.

## Verdicts

| entries of the critics' books, by recovered row | |
|---|---:|
| another man (a name in the line, or the kunya, disagrees) | 2,737 |
| nothing shared but own name and father | 1,575 |
| the same and a town | 98 |
| another man we know fits as well | 111 |
| kept | 184 |
| rows removed as duplicates earlier | 123 rows |

Of the 664 rows with verdicts, 61 keep all, 67 some, 536 none; critic groups 2,964 → 250. I read the 195 entries an earlier run kept against the Taqrib's name and found no wrong one; the last run drops 12 of them, because the man's own Tahdhib entry fits as well, and adds one.
Some true ones are lost: «nothing shared but the father» holds a few men whom the critic names no further. That is the price of precision here: review 155 read 80 refused entries and estimates about 97 of the 4,521 to be true and lost for good (2%).
I also read all links of C. Two are wrong, and no chain uses either: 10504 ʿUbayd Allah b. Muhammad b. Hafs, whom the Taqrib calls «not Ibn ʿAʾisha», goes to Ibn ʿAʾisha (3631); and, found by review 155, 10184 Sulayman b. Ayyub of Basra goes to Sulayman b. Ayyub al-Asadi of Damascus (2229),
because grandfather and kunya agree and the nisbas are then not compared.
The first full build was stopped: a check of the most used men without a link showed that the rule missed Ibn Abi Shayba, Harmala b. Yahya and 24 others, because a generation is skipped or because words of the page before stand in front of the entry.

## Was it right to take them away?

The Taqrib's grades are held out, so they can judge (`engine/frozen_eval_ent22.py`; Spearman of the memory rating with the grade). «Before» is step A, every man under his own row but with the old verdicts.

| | n | before | now |
|---|---:|---:|---:|
| frozen cohort | 1,423 | 0.725 | 0.725 |
| rated in both fits, three verdicts or more | 1,880 | 0.687 | 0.688 |
| rated in both fits | 3,601 | 0.624 | 0.626 |
| **men rated only before** | 268 | **0.107** | – |

The ratings built on the pooled verdicts said next to nothing about their men; everybody else's stay as good as they were. Over all rated men the fit's own check goes from 0.602 (0.667 at three verdicts or more) to 0.626 (0.688); most of that is those men leaving the sample, not a better model.

## Scores, step by step

Measured on the chains of decision 138, each step with the ones before it; units of the eleven books that move by more than 0.05 against decision 138.

| | up | down |
|---|---:|---:|
| A, own rating | 612 | 215 |
| B, own verdicts | 841 | 267 |
| C, the same man in the Tahdhib | 1,424 | 20 |
| D, no list is no evidence | 1,618 | 9 |

B lowers the medians by 0.003 to 0.010, book by book. The reason (measured in review 155): without the false, mostly harsh verdicts the four cut points of the memory scale move down by 0.16 to 0.29, and the memory rating of rows whose verdicts did not change falls by 0.054 (median).

## The full build

`collaboration/claude_inbox/round-155/build_139.py` makes all thirteen files from the repository; `measure_139.py` and `men_139.py` give the figures here.

| | scored | median | up / down | moved > 0.05 | > 0.15 |
|---|---:|---:|---:|---:|---:|
| Bukhari | 6,407 | 0.282 → 0.282 | 809 / 5,598 | 353 | 41 |
| Muslim | 4,886 | 0.289 → 0.289 | 632 / 4,254 | 154 | 7 |
| Abu Dawud | 4,119 | 0.242 → 0.240 | 583 / 3,536 | 161 | 6 |
| Tirmidhi | 3,652 | 0.213 → 0.208 | 337 / 3,315 | 91 | 4 |
| Nasai | 4,857 | 0.219 → 0.218 | 626 / 4,231 | 141 | 4 |
| Ibn Maja | 3,751 | 0.204 → 0.201 | 400 / 3,351 | 60 | 1 |
| Ahmad | 22,170 | 0.284 → 0.280 | 2,312 / 19,852 | 473 | 35 |
| Muwatta | 1,401 | 0.555 → 0.547 | 55 / 1,346 | 21 | 0 |
| Darimi | 3,191 | 0.283 → 0.278 | 292 / 2,896 | 83 | 3 |
| Ibn Khuzayma | 2,523 | 0.237 → 0.233 | 228 / 2,295 | 43 | 0 |
| Ibn Hibban | 6,538 | 0.125 → 0.123 | 868 / 5,668 | 47 | 1 |

- **Most scores go down a little** (median move −0.007), because the fit's scale shifts; the large moves are nearly all up (1,618 against 9 beyond 0.05). 42 of the 102 beyond 0.15 come from Abu Maʿmar al-Muqʿad (10314), 32 from Ibn ʿUlayya.
- **Unchanged:** every chain and count of all eleven books, the A2 labels (bytes), the matn clusters (bytes), units below their best single chain (28).
- **Regression pairs:** Sufyan b. Husayn → al-Zuhri −0.622 → −0.653; five pairs with Qatada, largest move 0.04; no pair of Maʿmar with al-Zuhri among the 209.
- **Held out:** Tirmidhi rho 0.285 → 0.291 fused, 0.286 → 0.292 single, AUC 0.709 → 0.717 (n 2,292). ʿIlal Mode A 39/73/52 → 39/75/52 at the frozen setting, best of the grid 42/75/52 → 43/77/52; Mode B 51 of 88; Daraqutni 79/78/79 of 92; binder golden 29 pass, 1 fail, 20 not located; ʿIlal binding the same bytes.
- **Clusters:** 5,856 fused as before, median 0.390 → 0.387, mean gain +0.101 → +0.100, 4 → 5 negative gains.
- **Intervals** (Item G; the sample is drawn by score, so other units are in it): median width 0.108 → 0.112. One has zero width, Ibn Hibban 2110, whose chain has no rated man; its score is the one of before. Scored units of that kind fall from 13 to 12.
- **One man rated right in a wrong place:** Hammad b. Nujayh al-Razi (10076) gets the rating of his own entry, −1.11, and Ahmad 2086 falls by 0.16. The binding there is older than this round and not checked.

## Open

- 664 recovered men have no rating now (3,619 uses). Of the most used I looked for eight in the table (ʿUbayd Allah b. ʿAbd Allah b. ʿUtba, Hajjaj b. Muhammad, Jaʿfar b. Sulayman and others): none has an entry of his own, so the extraction from the Tahdhib most likely lost them. To be checked in the source.
- `synth_verdicts.py` still misses a few men whose heading has a colon before the kunya (Habban b. Hilal, 10017 and 1008, 73 uses); five recovered rows with verdicts of their own and a Tahdhib row count twice in the fit; three kept entries of the Mizan run into the entries after them (one unit).
- **113 Tahdhib rows carry the Taqrib record of a namesake** (Fudayl b. ʿIyad, 9294, that of al-Khawlani). The rating does not read it, but the generation in it is used by the era gate, and the grade by the check above. Next round.
- **Links of the critics' books to Tahdhib rows** were made by another matcher. Of the 338 links (of about 1,930 with a verdict) that share least with their man I read 44: 9 are wrong and 3 doubtful (9430 Muhammad b. Kathir al-ʿAbdi has an entry of al-Sulami). That is up to 5% of all links, if the well supported ones are right; those were not sampled. Next round.
- «إسماعيل» at the head of a chain in Bukhari is bound to Ibn ʿUlayya, who died before Bukhari was born; it should be Ibn Abi Uways (132 chains open with him, not each of them read; older than this round). Ibn ʿUlayya's better rating now raises these chains for a wrong reason.
- 10994, a client of Muhammad b. al-Qasim, stands in 116 units, most likely for the well-known Yunus b. ʿUbayd.
