# B25: critics' words misread in the other books

Task B25, 2026-12-30. Report only: nothing in `data/` or `engine/` changed, and no stored score changed. For Pax.

B21 found that the Tahdhīb's extractor stores «ليس بثقة» ("not trustworthy") as «ثقة» ("trustworthy"). **Counts renewed on 2027-01-02 (B41, last section before «What the first part does not say»).** This report asks the same of the seven other books of criticism
(al-Jarḥ wa al-Taʿdīl, Mīzān, Lisān, al-Kāmil, al-Majrūḥīn, al-ʿUqaylī, al-Tārīkh al-Kabīr) and of Ibn Ḥajar's Tahdhīb al-Tahdhīb.

## Answer

1. **Yes, the same fault is there: 376 of 4,728 verdicts read as "trustworthy" are denials in the text.** Mīzān has 160 (of 1,156), Lisān 89 (of 317), al-Kāmil 47 (of 99).
2. **There is a second fault, as frequent: a word found inside another word.** «واه» ("feeble") is found in «رواه» ("he narrated it"), and «لين» ("soft") in «إلينا» ("to us"), «علينا» and «المجهولين».
   536 verdicts are of this kind. «قواه», "he strengthened him", is read as "feeble" too.
3. **380 verdict groups on 319 rows of the fit's table hold such a word**, 352 of them in the fit. Most faulty verdicts (788 of 1,054) never reached the table, because their entry is linked to no row or the critic was dropped.
4. **245 of the 380 stand on rows made up from several books, and `main` has already removed nearly all of those.** Of the other 135, on 127 narrators, 132 were compared with `main` (v49kt): it still has 130 with the same words and value.
5. **With the right readings 5,694 stored scores would change**: 4,497 rise and 1,197 fall, by +1.6% in the median. 131 fall by more than 5%, 13 by more than 20%. The denied words lower scores, the words inside words raise them.
6. **Together with B21 (as corrected by A23) 11,870 stored scores would change**: 6,188 rise, 5,682 fall; 1,000 fall by more than 5%.
7. **Found on the way, in the Tahdhīb: 605 sentences that begin «وقال النسائي: …» are stored under the critic quoted before him.** 569 are in the table, 491 in the fit. See below.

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

The Tahdhīb often goes from one critic to the next: "al-Bukhārī said: …. And al-Nasāʾī said: weak." In 605 clauses the second name stands in the clause itself, and the verdict is still stored under the first: al-Nasāʾī's words
under Abū Ḥātim (37), Abū Dāwūd (29), al-Bukhārī (25) and al-Tirmidhī (19), Abū Ḥātim's under Abū Zurʿa (40) and Yaḥyā b. Maʿīn (30).

- B21 saw 16 of these, because it looked only at denied words.
- In 94 of the 569 the right critic also holds the same word on that row, so the sentence counts twice. In the others he lacks it.
- The fit gives each critic a weight of his own, so the words count with the wrong one. The effect on the scores is measured in B30 below, which also finds many more of them.
- I read 40 at random; all 40 name the other critic. The list is `other_critic_rows.jsonl`.

A sentence about another *man* is rarer: 20 clauses open with another man's name before the word, and I read all 20. Most of them are about that other man («شعيب بن أبي حمزة ثقة» in the row of Muḥammad b. al-Walīd). They belong to B26.

## How it was measured

- Each extractor was run again on its stored entries. Seven of the eight runs give the stored file exactly. For al-Majrūḥīn the stored file lacks 104 verdicts «شيخ» that the extractor finds; nothing else differs.
- For the Tahdhīb al-Tahdhīb the extractor was not run again. The stored text beside each verdict was used.
- The rule for denials is B21's. For the two short words a closed list of forms counts as the word itself («واه», «واهي», «لينه» …); everything else is another word.
- The right value: «ثقة» becomes «ليس بثقة» (honesty 0, no memory value, as round 85 ruled). Any other false word is taken out, and the extractor's next word in the same window takes its place. I read all 31 such replacements;
  8 are not said of the narrator («اما من ثقة فلا») and are left out.
- A group is left alone when another source of the same group does say the word, or when the Tahdhīb's own copy could not be shown to be false (19 groups).
- Narrators and scores were worked out as in B21, with the stored parameters and the engine's own `fuse_unit`. All 5,740 hadiths concerned (12,191 with B21) first came out exactly as stored.

    python tools/audits/negated_books.py --write

About 30 seconds. Every case is in `negated_books_rows.jsonl`, the counts in `negated_books.json`.

## Correction and additions (A24, 2026-12-30)

The Explorer now shows these cases on the narrator page (`explorer/misread_panel.py`). Checked against the canonical table (v49ks) for that:

- **6 of the groups no longer stand there.** Their rows (10213, 10292, 10295, 10506, 10737, 10774), all made up from several books, have no verdicts left in it. The others stand at the same place with the same words and value.
- **In 18 of the 520 places of the wrong-critic list the first critic says the word himself in another sentence**, so the word stands rightly under him too. `places` in `other_critic_rows.jsonl` now says this for each place (`he_says_it_too`).
  One more place (row 2948, group 5) holds another verdict in the canonical table.

## B30: words under the wrong critic, in full (2026-12-31)

B25 found 605 sentences of the Tahdhīb stored under the critic quoted before. This section looks for all of them and measures the effect. Report only: no stored verdict or score changed.

The names were corrected on 2027-01-01 (B36, at the end of this section), the counts on 2027-01-02 (B41).

### Answer

1. **The fault is much larger than B25 saw: 3,194 words of praise or blame stand under a critic who did not say them**, on 1,778 rows. 527 of them are about another man altogether (B26). That leaves 2,667 words on 1,561 rows, and the fit uses 2,121 of them.
2. **The largest single error is one line of code.** «ʿAbd Allāh b. Aḥmad b. Ḥanbal, from his father» is stored as *Abū Ḥātim*, because the engine knows only one "his father". 304 words of Aḥmad b. Ḥanbal are affected.
3. **Often the man who asked is stored as the critic.** «Ibn Abī Ḥātim said: I asked my father, and he said: trustworthy» counts as the son's verdict. So do 124 words of Abū Dāwūd, stored under al-Ājurrī.
4. **If the words the fit uses are moved to the men who said them, 1,200 narrators and 46,855 of the 60,842 stored scores change, nearly all of them very little.** 26,794 fall, 20,061 rise, the median is −0.1%. 1,360 fall by more than 5%, 247 by more than 20%.
5. **Together with B21 and B25, 48,712 scores change**: 21,584 rise, 27,128 fall, 2,258 fall by more than 5%.
6. **`main` (v49kt) has the same fault**: 3,193 of the 3,194 words stand there under the same critic.

### The causes

| Cause | Words | About the man himself, in the fit |
|---|---|---|
| **The next critic.** «al-Bukhārī said: he is spoken of. And al-Nasāʾī said: weak.» A short statement without a word of the lexicon is taken for a bare name and joined to the next one (1,191). The same happens after a question (241). 15 have another cause. | 1,447 | 1,015 |
| **The man who was asked.** «I asked Abū Dāwūd about him, and he said: trustworthy», under al-Ājurrī. | 1,096 | 674 |
| **"His father".** Always taken for Abū Ḥātim, also after the sons of Aḥmad and of Ibn al-Madīnī. | 345 | 283 |
| **Two men in one name.** «النسائي. وقال أبو حاتم» is stored as a critic of that name. | 139 | 44 |
| **A remark after a listing.** «Ibn Ḥibbān listed him in the Thiqāt, and said: he errs», or «Ibn Saʿd listed him in the second class, and said: trustworthy», goes to the critic before. The engine cuts at «وقال » with a space, not at «وقال:». | 146 | 94 |
| **"X added".** «زاد أبو حاتم: …» after a statement of several critics. | 21 | 11 |

In `engine/extract13.py` these are: the step that joins «bare attribution stubs» (up to 70 letters without a word of the lexicon), the step that joins a question to the next segment, `RELATOR_TABLE` (`(None, 'أبيه', 'أبو حاتم الرازي')`), `ATTR`, and `SEG_SPLIT`.
The engine does have a rule for Ibn Abī Ḥātim's questions, but it looks for «ابن أبي حاتم» and the book writes «عبد الرحمن بن أبي حاتم», so it applies in 1 of 110 such passages.

### Examples

- **ʿAwn b. ʿUmāra (4330).** «al-Bukhārī said: you accept some and reject some. And Abū Dāwūd said: weak.» Stored: al-Bukhārī says "weak".
- **ʿAbd Allāh b. Wahb (3164), in 1,327 scored hadiths.** Abū Zurʿa and Abū Ḥātim call him trustworthy, sound and truthful. Stored: Ibn Abī Ḥātim says so. His memory would go from 0.00 to 0.46.
- **Khālid al-Ḥadhdhāʾ (1548).** «Trustworthy» is said by Ibn Maʿīn and al-Nasāʾī. Stored: Aḥmad. His memory would go from 0.57 to 0.91.
- **Ziyād b. Abī Ziyād (1892).** «ʿAbd Allāh b. ʿAlī b. al-Madīnī, from his father: he is nothing». Stored: Abū Ḥātim.

### How it was measured

- The extractor was run again and gives the stored extraction exactly. For each word the tool follows who is speaking at its place in the passage: a new «X said:», a question and its answer, «X added», a remark after a listing.
- The word is taken from the first critic, unless he says it himself in another sentence (118 words), and given to the man who said it. If he already has it (357 words), nothing is added.
- A denied word arrives as the text has it: «ليس بثقة», not «ثقة». The 527 words about another man are not moved.
- Narrators and scores were worked out as in B21, with the stored parameters and the engine's own `fuse_unit`. All 46,996 hadiths concerned first came out exactly as stored. B21 and B25 without this repair give B25's numbers again (11,870).
- 660 of the 672 places in B25's list are found again.

**Read by eye:** 60 random cases, then 60 new ones after a correction of the rules. In all 60 of the second sample the stored critic is not the speaker; in 57 the man named here is the right one. One of the three misses followed a pattern that was then added. B36 read the suspicious passages and sampled 60 again (below).

    python tools/audits/wrong_critic.py --write --other-table <v49kt.jsonl from main>

About a minute. Every case is in `wrong_critic_rows.jsonl`, the counts in `wrong_critic.json`.

### Also found

- **Some words are no verdict at all.** The month «ذو الحجة» is read as «حجة», "a proof", the highest praise, and «ولهم شيخ آخر» ("there is another shaykh of this name") as «شيخ». 270 words, 303 verdicts in the table, 162 in the fit (57 times the month). B34 below finds 1,089 in all.
- **«مذاهب الحديث» ("schools of hadith") is read as «ذاهب الحديث»**, a severe rejection, in the row of ʿAbd al-Raḥmān b. Mahdī. It has no effect now, because it stands under a man whom the fit leaves out.
- **One critic often has several names.** 34 critics of the fit stand under more than one spelling («أبو أحمد بن عدي» 398 and «ابن عدي» 355; «أحمد» 80 beside «أحمد بن حنبل»): 1,117 verdicts under the rarer one, each with a weight of its own. «أبيه» ("his father", 100), «غيره» ("someone else", 23) and «مرة» ("another time", 21) are critics too. Done in B35 (`critic_names.md`), which finds 65 such critics.

### What this does not say

- **Two rows were not looked at** (9827 and 9830: no text of theirs could be cut from the book). The 974 rows that were missing until B41 are in the counts now.
- **It is not a new fit.** The weight of each critic was fitted with the wrong words. Ibn Abī Ḥātim and al-Ājurrī, for example, would have fewer words of their own in it.
- **536 words are open**: the speaker is not the stored critic, or his name could not be read. They stay where they are. 89 more stand inside a question («I said: is he trustworthy?») and are nobody's verdict.
- **Words of critics the fit leaves out were not counted in point 4.** 546 words about the man himself stand under such a critic (a rare questioner, for example) and would enter the fit for the first time. Many are pieces of a story. (Read since: B34 below; 478 are verdicts.) Moving them as well changes 50,762 scores, 3,116 of them down by more than 5%. Many of those falls come from two narrators whose words are false readings (Ibn Mahdī's above, and ʿĪsā b. Yūnus, 4426, where "the liar" is somebody else).
- **A few of the names given can still be wrong.** The four that A27 had seen are corrected (B36).
- 96 words belong to men whom the fit does not take as critics. Their word is lost to the fit when it is moved.
- 51 words were left alone, because another book gives the first critic a verdict in the same group.
- Two rare forms are listed but not moved: the critic named after the word («قاله النسائي», 8) and without a colon (15).
- A word of Ibn Ḥibbān's joins his listing in the Thiqāt, as the engine does it, and the fit reads such a group as a listing only.

### B36: the names corrected (2027-01-01)

A27 had seen four wrong names. B36 read the passages where such a mistake is likely: all 91 with a second «I asked» or «I heard» before the word, all 125 whose passage is shown shortened, 61 where the word stands far behind its speaker, and 175 with a rarely named critic.

- **Of the 2,391 names, 32 changed and 25 were taken back.** 43 words are new, so the list now holds 2,409. Each of these 100 changes was read.
- **The patterns behind the wrong names:** the man asked is named afterwards («وسألته، يعني يحيى بن معين»); the critic asked quotes an earlier one («سمعت يحيى يحلف»; «قال وكيع»); «from Yaḥyā, that he was asked»; «Aḥmad mentioned him, and said»; two men asked at once.
- **New words:** mostly Ibn Saʿd's, after «ذكره محمد بن سعد في الطبقة الثانية، وقال», and Ibn Maʿīn's, whom al-Dārimī calls only "him".
- **Taken back:** words of the question itself («I said: is he trustworthy?»), and five places where Ibn Saʿd quotes al-Wāqidī or al-Zuhrī on a date and goes on «and he was trustworthy». The verdict there may be Ibn Saʿd's own, so the word stays with him.
- **Ten places were settled by hand** (`HAND` in the tool), for example row 3164 («شيخ» is Ibn ʿUyayna's) and row 2527 («متروك» is al-Dāraquṭnī's).
- **The four of A27:** 3164, 118 and 2527 now have the right name. On 3006 the speaker is Abū Maʿmar, whom the table does not know as a critic, so the word is open.

**Read by eye:** 60 new random cases. In all 60 the stored critic is not the speaker, and the man named here is the right one. In one of them two men had been asked and only the first was named; that was corrected afterwards, with three others like it.
The sample is not fully independent: some of its passages were among those read before.

**Effect** (numbers of that day)**:** small. 35,182 scores instead of 35,133 change with B30 alone. Together with B21, B25 and B34, 1,608 fall by more than 5% instead of 1,882.

## B34: words that are no verdict (2026-12-31)

The extractor looks for the letters of a phrase anywhere in a sentence. So the month «ذو الحجة» counts as «حجة» ("a proof"), and «I wrote from a thousand shaykhs» as «شيخ». B30 saw 224 such verdicts. This section looks for all of them and
measures the effect. Report only: no stored verdict or score changed.

### Answer

1. **1,089 words in the table are no verdict on the man, and the fit uses 515 of them**, on 431 rows. 640 of the 1,089 were on neither earlier list (B30's and A26's).
2. **Without them 349 narrators and 30,522 of the 60,842 stored scores change**: 19,722 rise, 10,800 fall, the median is +0.9%. 1,037 fall by more than 5%, 23 by more than 20%. Most of the movement comes from a few men who stand in very many chains (see the examples).
3. **The month and the namesakes alone, which B30 had found, change 5,699 scores.** The larger part comes from stories and from words about other people.
4. **Together with B21, B25 and B30, 51,622 scores change**: 29,210 rise, 22,412 fall, 2,857 fall by more than 5% (B30 as corrected by B36).
5. **`main` (v49kt) has all 1,089**, under the same critics, and uses the same 515 in its fit.

### What the words are

| Kind | Words | In the fit | Example |
|---|---|---|---|
| A story: an old man, an unnamed shaykh, somebody's teacher | 332 | 118 | «كتبت عن ألف شيخ», "I wrote from a thousand shaykhs" |
| Another man of the same name | 168 | 110 | «ولهم شيخ آخر يقال له», "they have another shaykh called …" |
| Said of other people | 224 | 129 | «إذا روى عنه ثقة», "if a trustworthy man narrates from him" |
| The month | 139 | 57 | «مات في ذي الحجة» |
| A pilgrimage, or a year of a life | 45 | 26 | «حج ستين حجة», "he made sixty pilgrimages" |
| An argument | 35 | 11 | «ما رأيت أحدا يتكلم فيه بحجة», "I saw nobody speak against him with an argument" |
| Denied in a way B21 does not see | 39 | 28 | «أثقة هو؟ قال: لا»; «لا تقوم به الحجة» |
| Part of a name | 35 | 10 | «سليمان بن أبي شيخ» |
| Said of a hadith | 19 | 5 | «وإسناده ضعيف» |
| Another sense | 26 | 6 | «فاختلط سيفه», "he drew his sword" |
| Asked, and not answered with yes | 18 | 13 | «هو ثقة؟ قال: لا أدري» |
| Letters inside another word | 9 | 2 | «مذاهب الحديث»; «فليس بذاكر» |

By word: «شيخ» 556, «حجة» 241, «ثقة» 102, «ضعيف» 51, «كذاب» 36, all others 103.

### Examples

- **Al-Walīd b. Muslim (6161), in 603 scored hadiths.** «وكان ابن أبي السفر كذابا», "Ibn Abī al-Safar was a liar". Stored: Yaḥyā b. Maʿīn calls al-Walīd a liar. His honesty would go from −1.62 to 0.
- **Rawḥ b. ʿUbāda (1803), in 721.** Ibn Maʿīn mocks a man who "narrates from twenty shaykhs who are liars" and then refuses Rawḥ. Stored: he calls Rawḥ a liar. Honesty from −0.62 to 0.32.
- **Ḥammād b. Zayd (1375), in 1,100.** Ibn Ḥibbān: "we give every shaykh his due". Stored: he calls Ḥammād «شيخ», a weak word of praise. Memory from 0.37 to 0.59.
- **Ḥammād b. Salama (1376), in 2,212.** He died in Dhū al-Ḥijja. Stored: Ibn Ḥibbān calls him «حجة». Honesty from 0.76 to 0.61.
- **Wakīʿ (6123), in 2,297.** "My father told me from a shaykh he named", and "this is our shaykh Ḥammād b. Masʿada". Memory from 0.43 to 0.83.
- **Abū Nuʿaym (4483).** «إذا رفعت أبا نعيم من الحديث فليس بشيء», "take Abū Nuʿaym out of hadith and nothing is left". Stored as «ليس بشيء», "he is nothing".

### The 546 words that B30 left apart

B30 did not count 546 words under critics whom the fit leaves out, because many seemed to be pieces of stories. They were read: **68 are no verdict on the man, the other 478 are.** With all sound words moved, B30's repair changes 49,356 scores and 1,473 fall by more than 5%; with the 68 false ones it is 50,762 and 3,116. So the other 478
can be moved without harm. The 68 are among the 1,089, and so are 78 more words that B30 would have moved (59 of them in the fit).

### How it was measured

- Every form of every phrase was listed (13,112 places, and 1,565 more in B41). About 2,500 suspicious places were read by eye; 784 of them are in `no_verdict_words.tsv`, one line each, with the kind and the passage. Two rules of B30 find the month and «شيخ آخر» without a line.
- A word is taken out only if the critic says it nowhere else on that row (32 times he does). Five verdicts were left alone, because another book gives them too. «ثقة» that the text denies becomes «ليس بثقة», as in B21 (10 in the fit).
- 511 of the 515 stored values follow the lexicon's rule, so the new values were worked out with the same rule. Narrators and scores as in B21. All 30,653 hadiths concerned first came out exactly as stored.
- **The rest, sampled:** of 150 random words of the fit that are not on the list, 1 was no verdict either («ثقة؟ فأشار بيده أن لا», added since, with its two copies).

    python tools/audits/no_verdict_words.py --write --other-table <v49kt.jsonl from main>

Under a minute. Every case is in `no_verdict_words_rows.jsonl`, the counts in `no_verdict_words.json`. In the rows `changes` says whether the fit would read another value without the false words of that verdict (456 of the 515).
The Explorer strikes these words out on the narrator page (A29).

### What this section does not say

- **It is not a new fit**, and the verdicts on the 784 places are one reader's (Claude's).
- **Some words are left that are wrong.** At the rate of the sample (1 in 150 of about 10,100) some dozens, but one case is too few for a firm number.
- 102 of the 515 stand in a biography that belongs to another man (B26) and would go with that repair too. Without them 30,005 scores change, and only 453 fall by more than 5%.
- Kept as verdicts: «نعم الشيخ», «شيخنا», "a shaykh of the people of X called …" when it is the man himself, and «شيخ لشعبة» from Abū Ḥātim, which may only mean "a teacher of Shuʿba".
- A26's list has 30 words that are not here: most are verdicts on another man, or the critic says the word elsewhere too.
- The seven other books were not read for this.

## B41: the rows that were missing (2027-01-02)

B21, B30 and B34 went from the entries of the Tahdhīb to the rows by the heading. 974 rows with verdicts of the fit were never reached: their biographies had been swallowed at a page boundary or joined to the man before, and were cut out later. Report only: no stored verdict or score changed.

### What was done

- **The later cutting was made again.** For 1,123 biographies the engine's own rule (`repair_missing_entries.py`) gives the stored verdicts exactly. For 146 more the text under the man's own printed heading was taken. Two rows stay out: 9827 and 9830 have no text in the book that could be cut.
- **About 30% of these sentences had never been read by any audit** (1,256 of 4,214), because they stood in no entry at all. The rest also stand in the entry of the man before; they are counted once as a sentence, and once for each row that holds them.
- All six tools were run again in order.

### What it adds

| | Before | Now |
|---|---|---|
| B21: verdicts read inside a negation | 404 | 530 |
| B26: verdicts about another man | 2,257 | 2,294 |
| B30: words under the wrong critic | 2,409 | 3,194 |
| B34: words that are no verdict | 751 | 1,089 |
| Scores that change with B21, B25, B30 and B34 together | 41,796 | 51,622 |
| of these, down by more than 5% | 1,608 | 2,857 |

### Examples

- **Yaḥyā b. Abī Kathīr (9645), in 603 scored hadiths.** Nine verdicts in his row are about the next man, Yaḥyā b. al-Mutawakkil: "weak", "feeble in hadith". Memory from −1.39 to 0.42 without them (B26).
- **Yaḥyā b. Saʿīd al-Qaṭṭān (9637), in 1,390.** Stored: he is «ضعيف». The sentence: "Sufyān al-Thawrī tried to pass off a weak man on me, and he could not." Twice «شيخ» is about Hushaym or about "fifty shaykhs". Memory from 0.48 to 1.36 (B34).
- **Hishām b. ʿUrwa (9596), in 2,094.** «ثقة» and «حجة» stand under «يحيى»; Ibn Saʿd and al-ʿIjlī say them. Memory from 1.68 to 1.47 (B30).
- **Sufyān b. ʿUyayna (8883), in 3,959.** "The last pilgrimage («حجة») he made" is stored as Ibn Saʿd's word "a proof". Memory from 0.93 to 0.90 (B34). And al-ʿIjlī's «ثقة» stands under Ibn al-Madīnī (B30: 0.83).
- **Al-Zuhrī (9437), in 2,790:** none of these faults. But in the canonical table, and on `main`, his row also holds «مجهول» ("unknown"), «ضعيف» and «واه» without a source, which cannot be about him. The fit's input does not have them, so these tools do not see them. 23 rows have 112 such verdicts. Queued as B46.

### How sure is this

- 60 random new words of B30 were read: in all 60 the stored critic is not the speaker, and the man named is the right one.
- All 126 new cases of B21 and all 37 of B26 were read; 4 of B21's went into the table of cases read by hand.
- For B34 496 suspicious places that nobody had read and 120 that had been read only for the man before were judged one by one. 150 lines were added. About 700 plain places («وقال النسائي: ثقة») were not read singly. The 120 words that come from the older lines were read again and stand.
- One reader (Claude).

## What the first part does not say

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
3. Should every word be stored under the man who says it (B30: 2,667 words, in 605 of B25's clauses and many more)? Four small changes in `extract13.py` cover most of it: no joining of short statements,
   the answer of a question to the man asked, «his father» by whose son is speaking, and a cut at «وقال:».
4. Should one critic have one name before the next fit (B35: 201 names, 1,970 verdicts; `critic_names.md`)?
5. Should the 1,089 words of B34 be taken out (515 in the fit)? `no_verdict_words_rows.jsonl` names row, verdict and word. In `extract13.py` four small rules would stop most of it: no «حجة» after «ذي», «ذو» or a number,
   no «شيخ» with «ال», before «آخر» or after a number, no «ثقة» or «ضعيف» after «روى عنه» or «حدث عنه», and no plural («الكذابين», «المتروكين»).
