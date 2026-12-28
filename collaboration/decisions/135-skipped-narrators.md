# Decision 135: narrators a chain skips, or loses at its end

Status: **adopted** (ruling 148; review 150: code and data pass, four corrections to this record made). Binder e20 built the canonical stack. Scores are evidence-weighted estimates, not rulings.

## How it was found

1. Every chained unit of the Six Books and every unit of the Muwatta (33,528) was compared, in memory, with another digital edition (fawazahmed0/hadith-api,
   Unlicense; its own source is not stated, so it may share ancestors with ours). `round-148/compare_editions.js`, `export_for_compare.py`.
2. Reading the disagreements showed men missing from our chains although our own text names them. Bukhari 3670, «أخبرني سعيد بن المسيب، أن أبا هريرة قال», ended at Said.

**Corrections to the first version of this record (ruling 148).** `skipped.py` read an old Ibn Hibban file; the candidate totals are 3,031 lost ends and 3,930 skips, not 3,002 and
3,716. Shababa was not lost to «two full stops» but because the reader dropped every name with the letters «باب» in it («شبابة», «خباب», «لبابة»).
«skipped.py» finds only half of planted lost ends, so `round-150/audit_chains.py` replaces it.

## What changed: `engine/fusion_v49e20.py` (rules A to M in its header), `engine/musnad_fusion15.py`

Only the reader (`extract_all_chains`) changed. The narrator table, graph, Pass 1, Pass 2, Layer 3, `bind_chain`, `a2_classify3.py` and all constants are those of e19.

| rule | what e19 did | what e20 does |
|---|---|---|
| A, I, K | matched «باب», «النبي», «سمع», «ان» inside names; dropped «زر», «ذر» | matches whole words |
| B, G, L | missed «أن عائشة أخبرته», «حدثاه», «أنه قال: أخبرني», «سمعنا قيسا» | reads them |
| C | «حدثنا أبو بكر، وعلي بن محمد، قالا» lost both men | keeps the pair |
| D, E, M | stopped at, or jumped over, «يرفعه», «فيما قرئ عليه», «ذكر عن أبيه», «- وكان يتيما في حجر عروة - عن» | reads on |
| F (Wave 2) | «أن أبا هريرة قال» was no link | a link, if the words before «أن» are clean, the name is a name and the verb is one of speech, question or hearing |
| H | jumped over a man when the words after him were unknown | reads him by the form of his name |
| J | Muslim's «(قال إسحاق: أخبرنا. وقال الآخرون: حدثنا)» hid the shaykh | reads him |

**H and M go beyond the ruling's list.** H came from reading what A to G left; M from reading the losses of a first full build, where chains stopped at a remark
once the man before it was read. H has a sample of its own below.

## Defect classes (Six Books and Musnad; `class_counts.py`)

| class | e19 misses | e20 reads |
|---|---:|---:|
| a word inside a name | 594 | 582 |
| two-letter names | 153 | 149 |
| comma before «و» | 692 | 666 |
| «أن X قال» | 505 | 494 |
| «أن X سئل» | 13 | 13 |
| «أن X أخبره» / the dual | 26 / 5 | 22 / 5 |
| must stay out: «أن X قال: يا رسول الله» / «بلغني أن X» / speaks to someone | 32 / 14 / 80 | 0 / 0 / 2 |

`audit_chains.py`, all seven books, old and new: ends lost 3,081 and 539; men skipped 2,641 and 1,184; names not located 103 and 77.
It finds 198, 193, 200 and 198 of 200 planted errors (inside removed, end removed, inside swapped, end swapped).

## Scores

| | scored | gained / lost | median | last man a Companion | fused below best single |
|---|---|---|---|---|---|
| Bukhari | 6,304 → 6,373 | +83 / −14 | 0.285 → 0.282 | 75.9 → 80.0% | 2 → 2 |
| Muslim | 4,733 → 4,860 | +172 / −45 | 0.302 → 0.289 | 75.8 → 78.2% | 10 → 17 |
| Abu Dawud | 3,991 → 4,084 | +119 / −26 | 0.247 → 0.242 | 69.5 → 72.5% | 5 → 5 |
| Tirmidhi | 3,580 → 3,641 | +95 / −34 | 0.214 → 0.213 | 81.2 → 81.5% | 0 → 0 |
| Nasai | 4,820 → 4,825 | +34 / −29 | 0.225 → 0.220 | 71.5 → 74.4% | 2 → 2 |
| Ibn Majah | 3,749 → 3,739 | +26 / −36 | 0.215 → 0.205 | 82.3 → 84.1% | 2 → 2 |
| Ahmad | 22,009 → 22,030 | +259 / −238 | 0.289 → 0.284 | 76.1 → 78.8% | 9 → 9 |

The medians fall because a man who was jumped over now counts. The Item-6 books keep their scores.

**What each group of rules does** (three separate builds; Wave 1 = all rules but F, H and J. `E20_BYFORM=0` switches off H and J together):

| | e19 | Wave 1 | + F («أن X قال») | + H and J = e20 |
|---|---:|---:|---:|---:|
| scored, Bukhari | 6,304 | 6,307 | 6,332 | 6,373 |
| scored, Muslim | 4,733 | 4,737 | 4,747 | 4,860 |
| scored, Abu Dawud | 3,991 | 3,997 | 3,998 | 4,084 |
| scored, Tirmidhi | 3,580 | 3,572 | 3,574 | 3,641 |
| scored, Nasai | 4,820 | 4,813 | 4,826 | 4,825 |
| scored, Ibn Majah | 3,749 | 3,734 | 3,734 | 3,739 |
| scored, Ahmad | 22,009 | 21,985 | 21,996 | 22,030 |
| median, Bukhari / Muslim / Ahmad | .285 / .302 / .289 | .285 / .301 / .287 | .284 / .301 / .286 | .282 / .289 / .284 |
| last man a Companion, Bukhari / Muslim / Ahmad | 75.9 / 75.8 / 76.1% | 76.6 / 76.2 / 76.7% | 79.4 / 77.3 / 77.4% | 80.0 / 78.2 / 78.8% |
| scores lost | | 199 | 208 | 422 |
| auditor: ends lost / men skipped | 3,081 / 2,641 | 2,676 / 1,870 | 1,944 / 1,880 | 539 / 1,184 |
| MARFU_MUSNAD / UNRESOLVED (the A2 counts of the middle columns include decision 134) | 49,500 / 19,957 | 49,924 / 19,605 | 50,520 / 18,999 | 51,218 / 18,566 |

H and J together do the most, and cost the most: half of the lost scores and Muslim's rise in «fused below best single» come with it.

- **A2 labels:** 73,135 → 73,603 rows. MARFU_MUSNAD 49,500 → 51,218; UNRESOLVED 19,957 → 18,566; HUKMAN 680 → 708; MURSAL 411 → 424; MAWQUF 1,545 → 1,613; MAQTU 1,042 → 1,074.
- **Clusters `stem16`:** 6,094 → 6,269; 5,300 fused, mean gain +0.101; clusters with Bukhari and Muslim 366 → 396; B–M pairs 469 → 509 (+52 / −12). Negative gains 5 → 5.
- **Item D:** 63,089 rows, `gate_bad` 0. **Item G:** 7,569 rows, 0 NaN, 0 inverted, 1 zero width.

## Frozen benchmarks

Binder golden: 0 differences between e19 and e20 (the author's runner; the reviewer runs the full one). 'Ilal binding 174/269, bytes equal (`C3DB8C03B2EF3D4E`). Daraqutni 79/78/79.
'Ilal Mode A 42/75/52 (best row), Mode B 51/88. Tirmidhi blind n 2,286, ρ 0.287 fused and 0.288 single, AUC 0.709 (was 2,263, 0.288, 0.286, 0.710).

## Read by hand

| sample | right |
|---|---|
| Wave 1, 50, blind (seed 15018) | 47; two of the three faults are now fixed (rule L) |
| Wave 2, 50, blind (seed 15018) | 49; one man of the story (Nasai 936) |
| every unit that rules L (26) and M (43) change | all |
| rules H and J, 40 of 3,485 units (3,301 through H, 184 through J alone; seed 15150) | 39; Nasai 5722 reads «شراب» as a man |
| A2 flips, 30 | the last man is right in 30; the label in 28 (Ahmad 4316, Muslim 146 are limits of the classifier) |
| lost scores, 24 of 422 | all: a man newly read has no entry |
| left by the auditor: ends, 30 of 539 | about 18 are real misses («انه : سمع جابرا», «أن أم سلمة حدثتها»), so roughly 300 remain |
| left by the auditor: skips, 30 of 1,184 | 26 are a second route, 1 a skipped man (Ahmad 16366), 1 a cut name (Nasai 3170, as in e19), 2 join two routes |

An earlier sample (seed 15017) failed at about 46 of 50. Its faults were fixed by rule, and the seed was changed before the count above.

**Outside checks.** Twelve chains were looked up in the commentaries through the Qaf library: 11 of the new chains agree in full, and 1 of the old ones. Bukhari 7397 still misses Abu Hurayra behind
«وكان من أصحاب أبي هريرة». Against the second edition, chains that agree name by name: Bukhari 6,465 → 6,529, Abu Dawud 3,489 → 3,559, Tirmidhi 2,839 → 2,916, Ibn Majah 3,278 → 3,350,
Nasai 4,589 → 4,586, Muslim 3,657 → 3,460. Muslim's fall comes from the measure: the page counts «قرأت على» and the names of the joined teachers as words between two men.
With «قرأت على» allowed, 320 units leave «agrees»; 251 of them only gained the first teacher, and in 22 read of the other 69 the new chain is the right one.

## Regressions and limits

- **422 scores are lost.** 373 because a man newly read has no entry («رجل» 107, «زيد بن حباب» without the article 27, kin words, pairs that do not bind), 45 because a man read before has none, 4 because no chain is left.
- **Four units have no chain any more:** Muslim 42 (unit 4138), Ibn Majah 1234 (unit 1226), Ahmad 7266 and Ahmad 13014. (The first version said two: `losses.py` does not see the empty rows of the Musnad.)
- **58 labels leave MARFU_MUSNAD.** In about 30 the old chain had jumped over a man, over a remark to a second route, or both, and the new one stops at the remark (Abu Dawud 640, Tirmidhi 1106). In most of the
  others the man newly read has no entry or is a kin word. Four are in Darimi and Ibn Khuzayma, whose chains did not change. For three (Darimi seq 498, Ibn Khuzayma seq 524 and 4439) the heading in
  their text went (decision 134). Darimi seq 1876 has the same text and chain; its label changes because the list of Companions' names that `a2_run9` draws from the corpus now holds Sawda.
- **Muslim, fused below the best single chain: 10 → 17.** Two old cases went (units 2888, 3220) and nine came. In eight, one of
  a unit's chains rightly carries a further man and the other ends early at a shared one; in units 3733 and 5666 that other chain stops at a bracket still not read, «(قال أبو بكر: عن أبي سنان)»
  (unit 5666 falls from 0.525 to 0.002). In the ninth, unit 316 (Muslim 312), chain 4 ends falsely on Bishr b. al-Hakam, Muslim's own shaykh, above al-Mughira. e19 made the same fault.
- **Two new negative clusters** (units): Muslim 4519 + Tirmidhi 4039, whose chains rightly reach Aisha now; and Muslim 316 + 317, through the false end in unit 316 just named.
- **12 Bukhari–Muslim pairs are lost**, among them real ones (Bukhari 1657 and Muslim 2228): one side now ends on its Companion, the other still stops before him.
- Not done from Wave 1, item 6: «اسمه:», «(قال مسلم: …)», «وليس بـ», «جميعا -المعنى-». Still not read: «أن X قال له», bare «أن أباه قال», «أخبروني أنهم سمعوا».
- **Next:** Wave 3 (the Item-6 parsers), in a round of its own.

## Review 150: the reviewer's own checks

Fresh blind seed 15077: Wave 1 49/50, Wave 2 47/50 (two men of the story: Ahmad 7644, 23661), rule H 27/30 (one false route join, Ahmad 16212). 0 of 172 heroes appended, 0 of 12 «بلغني» links.
Blind A2 acceptance unchanged (59/83, 57/58, 42/42). Binder golden: no difference. Rules H, L and M may stay.

**Backlog for e21, about 22 units:** Bukhari 6345, Ahmad 27140, 4364, 21152 and others, where H takes a word of the text for a man; «نحو» as the end of an isnad (Ahmad 16212); the two men of the story above;
«هشام بن حكيم يقرأ» (5 units); Muslim 42, where rule J runs before the text is kept for the second reading; Muslim 312, Bishr b. al-Hakam.
**`audit_chains.py` before Wave 3:** it does not normalize Item-6 names, never checks the first man, seldom sees a word of the text added at the end (14%), and skips units with two routes and Muslim's attached records.

## Files

`round-150/build_e20_135.py` rebuilds the eight canonical files from this repository. The files they replace are in `data/artifacts/canonical_pre150/`.
