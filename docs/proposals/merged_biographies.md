# B26: narrator rows that hold two men's biographies

Task B26, 2026-12-30. Report only: nothing in `data/` or `engine/` changed, and no stored score changed. For Pax.

The Tahdhīb was cut into entries at the titles of its table of contents. Many entries run on into the next man's biography, and the critics' words about him are stored for the first man.

**Correction (A26, 2026-12-30).** Where two titles stand on one page, a row can be headed by the first man although its entry carries the second man's title. The first version took the title for the row's man; the row's own header now decides. 7 words left the list and 3 joined it, and 45 now name the other man or his row differently. In rows 136, 282, 687, 1885 and 6064 the "other man" had been the row's own. The scores hardly moved.

**Counts renewed (B41, 2027-01-02).** The texts that were cut out later are now read too, and 19 headings printed as «(٦٩٠٨ -)» are seen. 37 verdicts joined the list and none left it. The most important: the row of **Yaḥyā b. Abī Kathīr (9645), in 603 scored hadiths, holds nine verdicts about the next man, Yaḥyā b. al-Mutawakkil** («ضعيف», «واهي الحديث», «منكر الحديث»). Without them his memory goes from −1.39 to 0.42.

## Answer

1. **2,831 of the 10,415 entries hold a second biography** with a number or sigla of its own. A23's rough count was 1,658. Short «•» references are not counted; with them it is 4,416 entries.
2. **2,294 stored verdicts on 721 rows hold a word that was said only of another man.** 1,645 of them (620 rows) entered the fit, 589 with the best value there is. In 2,085 of the 2,294 nothing is left when those words are taken out.
3. **Most are counted twice.** Later versions of the table gave the second man a row of his own, but left his verdicts in the first row too. 2,306 of the 2,825 words also stand in his own row.
4. **Without the other men's words 603 narrators change and 15,480 stored scores move**: 7,417 fall and 8,063 rise. Most moves are tiny (median +0.1%); 961 scores fall by more than 5% and 45 by more than 20%.
5. **B21 again, with no value for words about another man:** 303 narrators and 7,238 scores change (5,136 fall, 2,102 rise, median −1.3%). B21 says 296 and 7,232. Both repairs together: 835 narrators, 20,435 scores (11,219 fall, 9,216 rise, median −0.5%).
6. **The table on `main` has the same fault**: 2,276 of the 2,294 verdicts stand there with the same words.

## Examples

| Row | Its man | Holds the critics' words about |
|---|---|---|
| 3482 | ʿAbd Allāh b. ʿUmar, the Companion | ʿAbd al-ʿAzīz b. al-Khaṭṭāb of Kufa, three critics |
| 5895 | al-Nuʿmān b. Bashīr, a Companion | Abū Ḥanīfa and al-Nuʿmān b. Rāshid |
| 2322 | Sahl b. Saʿd, a Companion | Sahl b. Ṣāliḥ of Antioch |
| 4727 | al-Layth b. Saʿd | Layth b. Abī Sulaym: "weak", "confused in hadith" |
| 1376 | Ḥammād b. Salama | Ḥammād b. Abī Sulaymān |
| 2282 | al-Aʿmash | Sulaymān b. Mūsā |

With the foreign words gone, al-Layth's memory rises from 0.34 to 0.60; that of Ḥammād b. Salama falls from 0.94 to 0.70.

## The causes

- **A heading without a title** (2,490 of the 2,825 words). The next man has a printed heading, but the table of contents does not list him. 1,575 men are in this position; 1,319 of them have a row in the table by now.
- **Two titles on one page** (198 words). `load_book_hybrid` in `engine/extract13.py` takes the page from the first title to its end, and then again from its top to the second title. So the page's other men come in. This happens in 1,372 of the 2,831 entries, mostly short ones without verdicts.
- **Two entries joined in one row** (137 words). 302 rows join men whom the edition numbers separately. In 109 of them the two share a printed number: the edition prints 607 numbers for two men, nine in ten of them between 3416 and 3983.

## Companions, teachers and students

- **251 rows are marked as Companions only because of words about another man.** B9 had judged 64 of them not Companions and 103 no narrators; 67 were undecided, 5 disputed and 12 are Companions all the same.
- 42 rows of Companions hold verdicts about other men.
- **In 429 rows the lists of teachers and students that the engine read are another man's.** These rows have 4,990 links in the graph. That is an upper limit, not a count of wrong links: the graph was built later from other lists as well. For 271 of the rows the other man has a row, and 888 of their 3,008 links are also his.

## How it was measured

- The engine's cutting was run again. It gives the same entries, and also says from which place in the book each one came. The printed headings were found in the whole book: 8,000 numbers, the unnumbered «- ق:» and the «•» references.
- Each critic's sentence was placed under the heading before it. A word counts as another man's only if the row's own man is nowhere given that word by that critic, also not in his own full text.
- Narrators and scores were computed as in B21, with the stored parameters. All 15,625 hadiths concerned (20,706 for both repairs) first came out exactly as stored.
- Read by eye: 50 random entries, and 80 random verdicts in two rounds of 40. All 50 entries hold another man. In the first round one verdict was the row's own; the rule was corrected (row 3990). These rounds did not catch the fault corrected in A26. In the second round one word was no verdict at all («ولهم شيخ آخر», "they have another shaykh").
- A26 read every sentence behind «شيخ», «حجة», «يخطئ», «اختلط», «مضطرب» and «أثبت الناس», and those longer than 25 letters behind the other words: 232 words (237 with B41's) are no verdict on anybody («ذو الحجة», the month, read as "proof"; «ولهم شيخ آخر»). They stand in `merged_biographies_no_verdict.tsv`; the counts above still include them.
- Check against A23: 88 of its 91 verdicts read by hand, and the one added in B41, are found.

    python tools/audits/merged_biographies.py --write

Under a minute. Each verdict, with the sentence, the man meant and his row, is in `merged_biographies_rows.jsonl`; the 251 Companion marks are in `merged_biographies_companions.jsonl`; the counts are in `merged_biographies.json`.

## Which man do the chains mean? (B31, 2026-12-31)

**Continued in B37, below; the counts of this section are those of 2026-12-31.**

**Often neither of the two.** 926 rows hold a second man; 646 of them have links that no earlier audit marks, 30,075 in all. I judged the most used names, 21,328 links on 94 rows, by the men before and after them.

| Verdict | Links |
|---|---|
| the row's own man | 16,487 |
| somebody else of that name («namesake») | 4,213 |
| the row cannot be this person at all («name») | 203 |
| the second man, and only this row holds his biography («second») | 127 |
| open | 151 |
| not judged (part of «حماد», row 1376) | 147 |

So **4,416 more links are wrong, on 4,183 hadiths, 3,318 of them scored**. 3,925 name the man who is meant. 42,935 of the 60,842 scored hadiths now rest on at least one marked link (42,214 before). On 35 of the 94 rows the judged links never mean the row's own man, on 26 they mean him in part, and on 33 always (open links aside).

### The rows the task named

- **5809, Maymūn b. ʿAbd Allāh:** neither he nor Ibn Mihrān. Most of its links are «ثابت البناني»: the heading goes on «عن: ثابت البناني», and the binder took that name for the row's. Earlier audits, nearly always B10, mark 246 of its 257 links.
- **2935, 86 and 5030** have the same fault, with names such as «عبد الله بن الزبير», «أبي هريرة» and «حسين بن علي» from their headings; earlier audits mark 214, 86 and 226 links. What was left on 2935 is mostly «عبد الله»: Ibn Masʿūd (134) and Ibn ʿUmar (20). On 86 it is Aḥmad b. Ṣāliḥ of Egypt (9830), 55 times.
- **4757, Muḥammad b. Isḥāq b. Jaʿfar:** the chains write «محمد بن جعفر» and mean Ghundar (4807: 1,049) or Ibn Abī Kathīr (4804: 24). The name fits the row only through the grandfather.
- **1075, Ḥudhayfa:** the chains mean Ibn al-Yamān, whose biography stands in this row. They carry no mark, because his own row 1076 is nearly empty.

### The largest groups

| Written | Bound to | Meant | Links |
|---|---|---|---|
| محمد بن جعفر | 4757, al-Ṣāghānī, d. 270 | Ghundar (4807), Ibn Abī Kathīr (4804) | 1,073 |
| عثمان بن عمر | 3315, al-Waqqāṣī | ʿUthmān b. ʿUmar b. Fāris (3771) | 286 |
| أبو سلمة | 1376, Ḥammād b. Salama (his by-name) | Abū Salama b. ʿAbd al-Raḥmān (6869), al-Khuzāʿī (5686) | 294 |
| عبد الله | 2573, 2935 | Ibn Masʿūd (9114), Ibn al-Mubārak (9723), Ibn ʿUmar (3482) | 342 |
| أبو بشر | 3708, no verdicts | Jaʿfar b. Iyās (893) | 233 |
| جعفر، جعفر بن محمد | 908, a teacher of Abū Dāwūd | Jaʿfar al-Ṣādiq, nearly always | 207 |
| محمد بن كثير | 5163, al-Ṣanʿānī | al-ʿAbdī (9430) | 197 |

**It matters most for ʿUthmān b. ʿUmar.** Row 3315 has memory −0.27 and honesty −0.52; the man meant has 0.95 and 0.56. His heading is misprinted («عثمانبن»), which is probably why the binder never finds him. I did not rescore anything.

**No row is headed by some well-known men.** (Corrected in B32: Ḥajjāj b. Muḥammad al-Aʿwar has row 10035, spelled «حجاج ابن محمد»; his 41 marks name him since B39.) Jaʿfar al-Ṣādiq, Aḥmad b. Saʿīd al-Dārimī and Saʿīd b. ʿAbd al-Raḥmān al-Makhzūmī open no heading here or in v49kt on `main`. 450 marks therefore name nobody (491 before B39).

### How sure is this

- 163 marks were read again, 55 at random and one from each of the 109 groups below 60 links (one mark came up twice). One was wrong and is corrected (Aḥmad 11614), and one lacked its likely row. This is the same reader twice.
- Three marks fall on hand-read Bukhari chains (development half). Two agree. In the third, Bukhari 827, the draft itself has row 3315 for ʿUthmān b. ʿUmar; I think the draft is wrong (corrected in B38).
- «محمد بن منصور» from Sufyān in al-Nasāʾī (94) is given to al-Jawwāz of Mecca. Al-Ṭūsī heard Sufyān too. Wherever al-Nasāʾī adds the town before Sufyān, it is «المكي».
- **Not judged here:** 8,747 links of other names on these rows (see B37), and the 147 of «حماد».
- `main` was not checked for these links.

The 109 rows joined by a number printed twice are listed for Pax, with the two men, in `two_man_rows_same_number.tsv`, most used first. Only 7 of the second men have a row of their own.

    python tools/audits/two_man_links.py DIR/written_names.jsonl --write

Verdicts: `two_man_links.tsv`; links: `two_man_links_units.jsonl`; counts: `two_man_links.json`. Test: `tests/test_two_man_links.py`.

## The less used names (B37, 2027-01-01)

**Most of them are right.** B32 marked 5 of the 8,747 links left over, so 8,742 remained. I judged every pair of name and row that has two links or more: 818 pairs, 7,836 links. 906 pairs with one link each are left.

| Verdict | Links |
|---|---|
| the row's own man | 6,987 |
| somebody else of that name («namesake») | 453 |
| the row cannot be this person at all («name») | 309 |
| the second man, and only this row holds his biography («second») | 6 |
| open | 81 |

So **762 more links are wrong**, 9.7% of those judged. With B31 that makes 5,178 links on 4,850 hadiths, 3,859 of them scored; 4,590 name the man who is meant (B39 added 41). Counted again in B44, 44,173 of the 60,842 scored hadiths rest on at least one mark of these audits (43,408 without B31 and B37).

What goes wrong, with the largest examples:

- **The name fits only through the grandfather:** «محمد بن آدم», al-Nasāʾī's teacher al-Miṣṣīṣī (9336), goes to Muḥammad b. ʿAbbād b. Ādam (4970), 16 times; «عبد الرحمن بن يزيد» al-Nakhaʿī (3445) goes to 3292, 9 times.
- **The by-name is shared:** Aḥmad's «أبو سلمة» is al-Khuzāʿī (5686), not Ibn al-Mājishūn (6520), 10 times; al-Awzāʿī's «أبو عمار» is Shaddād (2406), not ʿIkrima b. ʿAmmār (3886), 10 times; «أبو مالك» before Ribʿī is al-Ashjaʿī (2013), not Ziyād b. ʿIlāqa (1901).
- **The younger man of the same name:** Bukhārī's teacher Muḥammad b. Salām (4936) goes to the younger one (4937), whom the Tahdhīb lists only to tell the two apart, 10 times with «ابن سلام»; so does Ḍamra b. Ḥabīb (2578 and 2579), 5 times.
- **The full name is right, one student is not:** «عبد الله بن عمر» → 3482 is Ibn ʿUmar in 153 of 167 links; 11 mean the later al-ʿUmarī (2998), 2 Mushkudāna (3001), 1 is open.
- **No name was looked up at all:** the reader passed on «عن سعيد بن المسيب» or «أن عبد الله بن عمر» with the link word, or «أبا نضرة يـ» with a cut verb. The binder then takes any row whose text has those words: fragment rows such as 1040, 2573 and 311, and row 807, Thābit b. Qays, for 20 different names.

How sure: every wrong link was seen with the men beside it, and 60 random links judged right were read again; all 60 stand. It is the same reader both times. The rows of the men meant were chosen by heading and, where it was needed, by student or teacher. For pairs with a full name that only one row fits, the heading and the commonest neighbours were looked at, not every chain. The 64 links of «جده» → 5001 stay open (B14), as do the 10 of Abū Mālik al-Ashʿarī → 4690.

Left then: 906 names with one link each, and the 147 of «حماد». They follow in B42.

## The last names (B42, 2027-01-02)

**Every link to a row that holds two men is now judged.** That is 2,041 more links: the 906 names with one link each, the 147 of «حماد», and 988 links to seven rows that B41 added to the list, 863 of them to Yaḥyā b. Abī Kathīr (9645).

| Verdict | One link each, and B41's rows | «حماد» |
|---|---|---|
| the row's own man | 1,470 | 96 |
| somebody else of that name («namesake») | 233 | 47 |
| the row cannot be this person at all («name») | 175 | – |
| the second man, and only this row holds his biography | 4 | – |
| open | 12 | 4 |

So **455 more links are wrong**. Seven of them, «محمد بن إبراهيم» → al-Bukhārī (9339), were marked by B38 already, with the same verdicts; 448 are new, on 434 hadiths, and 373 of these name the man who is meant. Of the 906 single names 334 are wrong, nearly four in ten, far more than the «one in ten» B37 had expected: a name that occurs once is often not a name at all, but a cut sentence. In all, 5,633 links on 5,259 hadiths are wrong, 4,195 of them scored; 44,283 of the 60,842 scored hadiths rest on at least one mark up to here (43,408 without B31, B37 and B42).

What goes wrong, with the largest examples:

- **«حماد» is Ḥammād b. Zayd (1375) 36 times**, not Ibn Salama: in Muslim and Abū Dāwūd where Abū al-Rabīʿ, Qutayba, Musaddad or Sulaymān b. Ḥarb heard him. The reader had dropped the student («حدثنا أبو الربيع وأبو كامل قالا: حدثنا حماد»), so the chain could not tell; the text does. Aḥmad's own teacher «حماد» is al-Khayyāṭ (1373) from Mālik, Ibn Abī Dhiʾb and Aflaḥ, 6 times, and Abū Usāma (1364) from Hishām, 4 times. Once it is Ḥammād b. Abī Sulaymān (8694, misspelt «سلميان» in the heading).
- **Al-Nasāʾī's teacher «محمد بن إسماعيل بن إبراهيم»** is Ibn ʿUlayya's son (4761), 27 times, not al-Bukhārī (9339). Al-Tirmidhī's «محمد بن إسماعيل» is al-Bukhārī.
- **«أبو كثير» goes to Yaḥyā b. Abī Kathīr**, whose by-name is Abū Naṣr: 22 of 22 wrong. Al-Suḥaymī (7167) is meant 16 times.
- **A name cut in the verb or in a remark:** «أبا مجلز يـ» → 807, «عبد الله قلت» → 2573, «ابن» for «ابن علية».
- «عمرو بن هارون» in Ibn Māja 2137 (position) is a slip of the printed text for ʿUmar b. Hārūn (9205); the row it found belongs to a man who is not in Ibn Māja.

How sure: every link was seen with its neighbours, and the text was read for all 147 of «حماد» and for about 110 others. 60 random links judged right were read again; all 60 stand. It is the same reader both times. For Yaḥyā b. Abī Kathīr's own full name (805 links) only the list of students and teachers was read, not each chain.

Open, 16 links: among them «وقال محمد بن عيسى: حدثنا حماد» (al-Bukhārī, position 1672), where I could not settle which Ḥammād it is, and two «محمد بن الوليد» / «الملائي» whom two men fit equally well.

## What this does not say

- **It is not a new fit**, which would also change the critics' own parameters. The 92 narrators left without any verdict are given the average value here; the engine has a rule of its own for them.
- Which man the chains mean was checked later, in B31, B37 and B42 (sections above).
- 99 rows begin in the middle of a text and name nobody. Their verdicts are not judged here.
- 21 verdicts that also come from another book were left alone, and so were 521 words whose sentence stands under both men.
- Verdicts added in a later stage (`STAGE2`) keep no sentence. They were compared by critic and word only.
- `main` was compared, not scored. One reader (Claude).

## For Pax

1. Should `load_book_hybrid` cut at the printed headings instead of the titles? That would cure the first two causes at the source.
2. Until then: should the 2,294 verdicts be taken out of the first man's row? Where the second man has a row, 2,306 words are already there.
3. The 109 rows joined by a number printed twice need to be split. Ibn ʿUmar's is one of them. They are listed in `two_man_rows_same_number.tsv` (B31).
5. Should the binder match a written name only against the name that opens a heading? Rows 5809, 2935, 86 and 5030 take names out of «عن: …» (B31).
6. Should Jaʿfar al-Ṣādiq get a row? None is headed by him (B31).
4. B21's repair must not be used without this one: 92 of its 404 verdicts are about another man (A23's count).
