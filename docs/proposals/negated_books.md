# B25: critics' words misread in the other books

Task B25, 2026-12-30. Report only: nothing in `data/` or `engine/` changed, and no stored score changed. For Pax.

B21 found that the Tahdhīb's extractor stores «ليس بثقة» ("not trustworthy") as «ثقة» ("trustworthy"). This report asks the same of the seven other books of criticism
(al-Jarḥ wa al-Taʿdīl, Mīzān, Lisān, al-Kāmil, al-Majrūḥīn, al-ʿUqaylī, al-Tārīkh al-Kabīr) and of Ibn Ḥajar's Tahdhīb al-Tahdhīb.

## Answer

1. **Yes, the same fault is there: 376 of 4,728 verdicts read as "trustworthy" are denials in the text.** Mīzān has 160 (of 1,156), Lisān 89 (of 317), al-Kāmil 47 (of 99).
2. **There is a second fault, as frequent: a word found inside another word.** «واه» ("feeble") is found in «رواه» ("he narrated it"), and «لين» ("soft") in «إلينا» ("to us"), «علينا» and «المجهولين».
   536 verdicts are of this kind. «قواه», "he strengthened him", is read as "feeble" too.
3. **377 verdict groups on 317 rows of the fit's table hold such a word**, 349 of them in the fit. Most faulty verdicts (788 of 1,054) never reached the table, because their entry is linked to no row or the critic was dropped.
4. **245 of the 377 stand on rows made up from several books, and `main` has already removed nearly all of those.** Of the other 132, on 125 narrators, `main` (v49kt) still has 130 with the same words and value.
5. **With the right readings 5,685 stored scores would change**: 4,498 rise and 1,187 fall, by +1.6% in the median. 110 fall by more than 5%, 13 by more than 20%. The denied words lower scores, the words inside words raise them.
6. **Together with B21 (as corrected by A23) 10,073 stored scores would change**: 5,822 rise, 4,251 fall; 904 fall by more than 5%.
7. **Found on the way, in the Tahdhīb: 546 sentences that begin «وقال النسائي: …» are stored under the critic quoted before him.** 509 are in the table, 436 in the fit. See below.

## Per book

| Book | Verdicts | Denied | Inside «لا يكتب حديثه» | Inside another word | "Trustworthy", of these denied |
|---|---|---|---|---|---|
| al-Jarḥ wa al-Taʿdīl | 6,101 | 48 | 10 | 56 | 1,531, 31 |
| Mīzān al-Iʿtidāl | 6,305 | 201 | 0 | 243 | 1,156, 160 |
| Lisān al-Mīzān | 3,626 | 105 | 0 | 201 | 317, 89 |
| al-Kāmil (both passes) | 1,887 | 55 | 29 | 6 | 99, 47 |
| al-Majrūḥīn | 1,063 | 1 | 3 | 0 | 14, 1 |
| al-ʿUqaylī | 1,761 | 17 | 0 | 28 | 31, 14 |
| al-Tārīkh al-Kabīr | 368 | 0 | 0 | 2 | 5, 0 |
| Tahdhīb al-Tahdhīb (both passes) | 4,077 | 48 | 0 | 0 | 1,575, 34 |

Mīzān has one more, a word about other men («أخذها عن غير ثقة»).

## The cause

`map_phrase` returns the first phrase of its list that occurs anywhere in a window of 70 to 90 letters (`if p in window`). It does not look at the word before, nor at the edges of the word.
Only `kamil_extract2.py` knows «ليس بثقه» and checks the edges of «لين», and only `majruhin_extract.py` looks for whole words. The verbs have the same fault («لم يضعفه», "he did not call him weak", counts as "weak").

## Examples

- **Ḥammād b. Zayd (1375).** Abū Ḥātim: «حماد بن زيد أحب إلينا من عبد الوارث ... من أئمة المسلمين». Stored: «لين», "soft". He stands in 1,100 of the scored hadiths; his memory would go from 0.37 to 0.70.
- **Al-Ḥakam b. ʿAbd al-Raḥmān (1333).** Mīzān: «صالح الحديث، وقواه ابن حبان» ("sound in hadith, and Ibn Ḥibbān strengthened him"). Stored: «واه», "feeble".
- **Abū Uways (2938).** Yaḥyā b. Maʿīn: «أبو أويس المدني ليس بثقة». Stored: «ثقة».
- **Abū Ḥanīfa (9580).** Al-ʿUqaylī: «هذا الحديث رواه ابو حنيفة». Stored: al-ʿUqaylī calls him «واه». The sentence holds no such verdict.

## Sentences under the wrong critic

The Tahdhīb often goes from one critic to the next: "al-Bukhārī said: …. And al-Nasāʾī said: weak." In 546 clauses the second name stands in the clause itself, and the verdict is still stored under the first: al-Nasāʾī's words
under Abū Ḥātim (36), Abū Dāwūd (23), al-Bukhārī (21) and al-Tirmidhī (16), Abū Ḥātim's under Abū Zurʿa (33) and Yaḥyā b. Maʿīn (27).

- B21 saw 11 of these, because it looked only at denied words.
- In 72 of the 509 the right critic also holds the same word on that row, so the sentence counts twice. In the others he lacks it.
- The fit gives each critic his own strictness, so the words count with the wrong weight. The effect on the scores was not measured (queued as B30).
- I read 40 at random; all 40 name the other critic. The list is `other_critic_rows.jsonl`.

A sentence about another *man* is rarer: 20 clauses open with another man's name before the word, and I read all 20. Most of them are about that other man («شعيب بن أبي حمزة ثقة» in the row of Muḥammad b. al-Walīd). They belong to B26.

## How it was measured

- Each extractor was run again on its stored entries. Seven of the eight runs give the stored file exactly. For al-Majrūḥīn the stored file lacks 104 verdicts «شيخ» that the extractor finds; nothing else differs.
- For the Tahdhīb al-Tahdhīb the extractor was not run again. The stored text beside each verdict was used.
- The rule for denials is B21's. For the two short words a closed list of forms counts as the word itself («واه», «واهي», «لينه» …); everything else is another word.
- The right value: «ثقة» becomes «ليس بثقة» (honesty 0, no memory value, as round 85 ruled). Any other false word is taken out, and the extractor's next word in the same window takes its place. I read all 31 such replacements;
  8 are not said of the narrator («اما من ثقة فلا») and are left out.
- A group is left alone when another source of the same group does say the word, or when the Tahdhīb's own copy could not be shown to be false (22 groups).
- Narrators and scores were worked out as in B21, with the stored parameters and the engine's own `fuse_unit`. All 5,731 hadiths concerned (10,193 with B21) first came out exactly as stored.

    python tools/audits/negated_books.py --write

About 30 seconds. Every case is in `negated_books_rows.jsonl`, the counts in `negated_books.json`.

## Correction and additions (A24, 2026-12-30)

The Explorer now shows these cases on the narrator page (`explorer/misread_panel.py`). Checked against the canonical table (v49ks) for that:

- **6 of the 377 groups no longer stand there.** Their rows (10213, 10292, 10295, 10506, 10737, 10774), all made up from several books, have no verdicts left in it. The other 371 stand at the same place with the same words and value.
- **In 18 of the 520 places of the wrong-critic list the first critic says the word himself in another sentence**, so the word stands rightly under him too. `places` in `other_critic_rows.jsonl` now says this for each place (`he_says_it_too`).
  One more place (row 2948, group 5) holds another verdict in the canonical table.

## What this does not say

- **It is not a new fit**, and the two repairs together are not a finished repair either: B26 (two men in one row) is still open.
- **On the 192 made-up rows the verdict is often about someone else.** 794 of 1,716 book entries were given to more than one such row, 61 of them to 37 rows each. There "not trustworthy" must not be put in the place of "trustworthy" without asking who is
  meant. They change 746 scores by themselves.
- Some links are wrong as well. Row 3286, the Companion ʿAbd al-Raḥmān b. Ḥasana, holds «ليس بثقة» by Yaḥyā and al-Nasāʾī, which cannot be about him.
- Plurals about other men («أحد المتروكين», «من الكذابين») and «شيخ» inside «شيخنا» or «المشيخة» were not counted. I saw some dozens.
- Every denied window that is more than a bare «ليس بثقة» was read (about 300), and 40 random ones of the second kind. In three or so the denial is about another man or about a hadith.
- `data/` was not searched for other short words with the same fault; the extractors' lists were looked through by eye.

## For Pax

1. Should `map_phrase` look for whole words and refuse a denied one? That would cure both faults in all books without a new ruling, except «ليس بحجة», which still has no value (B21, question 2).
2. `main` still has 130 of the 132 cases on ordinary rows. A repair there needs the merge run again and then a new fit, best together with B21's.
3. Should a clause that names a critic itself be stored under him (546 clauses)?
