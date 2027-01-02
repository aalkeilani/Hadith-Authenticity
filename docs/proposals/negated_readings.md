# B21: critics' words read inside their own negation

Task B21, 2026-12-29. Report only: nothing in `data/` or `engine/` changed, and no stored score changed. For Pax.

The task asked about «لا يكتب حديثه» ("his hadith is not written"), which is also stored as «يكتب حديثه» ("his hadith is written"). That turned out to be
harmless. The same rule does real damage elsewhere: **«ليس بثقة», "he is not trustworthy", is stored as «ثقة», "trustworthy", the best word a critic has.**

**Counts renewed on 2027-01-02 (B41):** the first version had missed the narrators whose biographies were cut out later. What was added stands in `negated_books.md`, section B41.

## Correction (A23, 2026-12-29)

While these sentences were put on the narrator pages, each doubtful one was read in its place in the Tahdhīb. The numbers in this section are those of that day; the numbers below it are B41's.

- **91 of the 404 verdicts of that day, on 67 rows, are about another man** (86 of them in the fit). The Tahdhīb's text was not cut at every printed heading, so the next man's biography stands in the same row. Row 5914, the Companion
  Abū Bakra, holds the words about Abū Dāwūd al-Aʿmā; row 4759 (Muḥammad b. Isḥāq b. Manṣūr) those about Ibn Isḥāq. In 3 more the sentence is about a father, a son or a third man. This report knew of one such case, Sālim (1965).
- For these the right value is no value at all. «ليس بثقة» must not be put in the place of «ثقة»: 58 of the 270 "not trustworthy" verdicts are of this kind, on 48 rows. So "224 narrators change" and "5,227 scores would
  change" include men who were lowered for words about someone else. **Do not use them as a repair.** B26 has worked them out again: with B41, 303 narrators and 7,238 scores (`merged_biographies.md`).
- **Two verdicts are misjudged below.** Row 1213, «ما علمته ثقة», stands among words of praise and means "trustworthy, as far as I knew": the stored word is right. Row 4298, "is his hadith not written? He said: yes, it is": there
  «يكتب حديثه» is right and «لا يكتب حديثه» is false.
- `negated_readings_about.tsv` lists every case with the man who is meant. `tools/audits/negated_about.py` checks it against the source.

## Answer

1. **355 verdicts on 271 narrators say "not trustworthy" and are stored as "trustworthy".** 329 of them entered the fit. 177 of the 355 are al-Nasāʾī's, 56
   Yaḥyā b. Maʿīn's.
2. **In 136 of the 329 the value is the best there is**: honesty 2, memory 4. In 44 more, the lowest honesty stands beside the highest memory («كذاب ليس بثقة»,
   "a liar, not trustworthy").
3. **«لا يكتب حديثه» read twice changes almost nothing.** The fit takes the lowest value of a critic's words, and that is the right one. Where this is the only
   fault, 66 verdicts keep value and weight, 6 change their weight and 1 its value.
4. **With the right readings, 296 narrators change.** Memory falls for 227 of them and rises for 37; honesty falls for 248 and rises for 17.
5. **7,232 stored scores would change**: 5,260 fall and 1,972 rise. The median change is −1.4%; 948 fall by more than 5% and 218 by more than 20%.
   Most of the rises come from one man, ʿAbd Allāh b. Wahb (1,327 hadiths): «عن غير شيخ», "from more than one shaykh", had been read as the weak word «شيخ».
   For the 3,242 scored hadiths with a man called "not trustworthy", 2,995 fall, by 3% in the median.
6. **The fault is still in the newer stack on `main`.** Its narrator table (`tahdhib_merged_v49kt.jsonl`, decision 139) holds 515 of the 530 false verdicts with
   the same words, 513 of them with the same value.

## The cause

`clause_records` in `engine/extract13.py` (line 299) takes every phrase of its list that occurs anywhere in the clause:

    phrases = [p for p in PHRASES if p in clause]

«ليس بثقة» is not in the list, so only the «ثقة» inside it is found. Round 85 ruled that «ليس بثقة» is a severe verdict, honesty 0, and the lexicon now holds
it. But the extractor never produces the phrase, so the ruling reaches only the few verdicts that came from other books. The purge of round 100 (Item 2, B1)
found one such verdict (row 1603). It could not see the others, because by then the words "not" were gone.

| Phrase stored | How the text has it | Clauses |
|---|---|---|
| ثقة | denied: «ليس بثقة», «غير ثقة», «لم يكن بثقة» | 333 |
| يكتب حديثه | inside «لا يكتب حديثه» | 122 |
| حجة | denied: «ليس بحجة» | 37 |
| متروك, منكر الحديث, كذاب | denied: «ليس بمتروك». Here the stored verdict is too harsh | 27 |
| ثقة, شيخ | about other men: «يأخذ عن غير ثقة» | 6 |
| ثقة | in doubt: «ما أظنه ثقة» | 2 |
| صدوق, مستقيم الحديث, مضطرب, ضعيف, يخطئ, من كبار أصحاب | denied | 7 |

These make 530 stored verdicts on 357 narrators, 476 of them in the fit. In 44 more verdicts the critic says the word both ways in different places («ثقة» once,
«ليس بثقة» once). They are left as they are.

The canonical table holds 137 verdicts with «لا يكتب حديثه» and «يكتب حديثه» side by side, and 48 with «يكتب حديثه ولا يحتج به» ("written, but no proof") and
its first half. The task's 130 and 43 were counted in A20. The second kind is not counted as a fault here: the phrase does say that his hadith is
written, and the engine has no value for the whole phrase.

## Examples

- **Row 3258**, ʿAbd al-Raḥmān b. Abī Bakr al-Mulaykī. Al-Nasāʾī: «ليس بثقة». Stored: «ثقة», value [2, 4]. His honesty would fall from 0.15 to −0.82.
- **Row 2352**, Suwayd b. ʿAbd al-ʿAzīz. Yaḥyā says «ليس بثقة» twice; stored as «ثقة», once with [2, 4]. Memory 0.06 → −0.90, honesty −0.76 → −2.01.
- **Row 3955**, ʿAlī b. Abī Ṭalḥa. Yaʿqūb: "he is not abandoned, and he is no proof". Stored as «متروك» and «حجة» together, value [0, 4].
- **Row 6310**. Yaḥyā b. Maʿīn swears that he never criticised a man "who was not, in my view, a liar". Stored as «كذاب» for this narrator.

## Verdicts without a reading (the second question of the task)

The missing reading does no harm, because the fit does not use the readings at all. It uses the value (`obs_2d`), which was made from the words.

- About 6,800 verdicts of the canonical table have no `semantics` field; 1,858 of them carry `tokens` instead. In the fit's input, 4,758 verdicts have words and neither field. All 4,758 have a value
  and were used.
- 1,380 verdicts have an unknown token («متروك الحديث», «واه», «يضع الحديث» and others). 1,065 were used, 221 are not eligible for the fit, one
  is a bare listing, and 93 have no value. The 93 are mostly descriptions, not grades. None is a phrase that round 85 gave a value.

## How it was measured

- The extractor was run again on the text of the Tahdhīb. It gives all 10,456 stored entries exactly, and the 1,123 that were cut later, so the clause behind each verdict is known. The words before
  each phrase then decide whether it is said or denied.
- Right value: «ثقة» becomes «ليس بثقة» (honesty 0, no memory value, as round 85 ruled). Every other false phrase is dropped, not replaced. The weight in the
  fit is worked out again.
- The narrators' values were computed with the stored parameters of the fit. These give back 5,663 of 5,664 stored memory values within 0.01.
- The scores come from the engine's own `fuse_unit` on the stored chains. All 7,533 hadiths concerned first came out exactly as stored.

    python tools/audits/negated_readings.py --write

About 20 seconds. Every false verdict, with its clause and both values, is in `negated_readings_rows.jsonl`; the counts are in `negated_readings.json`.

## What this does not say

- **It is not a new fit.** A new fit would also change the critics' own parameters: al-Nasāʾī would look stricter. The numbers above keep them fixed.
- **Some of these verdicts are also filed under the wrong man or the wrong critic.** Al-Dūlābī's «ليس بثقة» in the row of Sālim b. Abī al-Jaʿd (1965) is about
  Sālim b. Abī Ḥafṣa; to correct only the word would lower the wrong man, on 151 hadiths. In 16 clauses another critic is named inside («وقال النسائي: ليس بثقة»,
  stored under al-Tirmidhī or al-Bukhārī). I did not search for more of either kind.
- **The largest falls rest on wrong links.** Several Nasāʾī chains begin «سويد عن عبد الله» and are bound to Suwayd b. ʿAbd al-ʿAzīz; al-Nasāʾī's own
  shaykh Suwayd b. Naṣr is almost certainly meant (the book names him in full 160 times, and never the other).
- One reader (Claude) read all distinct clauses that are longer than a bare «ليس بثقة», 93 at first and B41's new ones. The negation was right in each. Denials in other words («لا تقوم به
  حجة», «لا يرى عكرمة ثقة») are not counted; I saw fewer than ten.
- 16 clauses have no verdict in the table to compare with.
- The agreement with the Taqrīb was not measured, so that it plays no part in the decision.

## For Pax

1. Should the extractor take the longest phrase and refuse one that is denied? Adding «ليس بثقة» and «غير ثقة» to `PHRASES`, and removing a shorter phrase found
   inside a longer one, would cure 333 of the 534 clauses with the value already ruled, and 122 more without any new ruling.
2. What value should «ليس بحجة» have (37 clauses)? The lexicon has none.
3. The table on `main` has the same fault. A repair there needs the row file matched again and then a new fit.
4. `engine/jarh_extract.py` and `engine/mizan_extract.py` search in the same way. In al-Jarḥ wa al-Taʿdīl 29 of 1,531 verdicts read as «ثقة» are denied in the
   stored piece of text; I read all 29, and 28 are «ليس بثقة» about the narrator. Mīzān keeps no text beside its verdicts. Queued as B25, now done: `negated_books.md`.
