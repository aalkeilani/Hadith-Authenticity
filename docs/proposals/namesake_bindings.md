# B11: links that go to another man of the same name

Task B11, 2026-12-26. Report only: nothing in `data/` or `engine/` changed, and no hadith was rescored.

B10 found the links whose written name cannot be the name of the row's man. It could not see a link that goes to a *different man of the same
name*. This audit looks for those among the 260,166 links that B10 did not call wrong.

## Answer

1. **10,550 more links go to the wrong man**, on 9,157 hadiths. With B10's 65,207 that makes 75,757 of 325,394 links (23.3%, was 20.0%).
2. **65% of the scores now rest on at least one wrong link:** 39,363 of 60,842 scored hadiths (B10: 36,063).
3. **Two thirds of it is a handful of famous by-names.** «الزهري» after the first link is linked to al-Zuhrī's own row in 2 of 3,946 places. «الأوزاعي»
   (876) and «أبو قلابة» (196) never reach their man, and «الشعبي» (832) reaches him only by a second row, 119 times.
4. **The true number is still higher.** In the hand-read Bukhari chains these checks find 21 of the 71 wrong links that B10 missed.

I did not measure how much any score would change.

## The checks

| Check | Links | What it asks | Example |
|---|---|---|---|
| **By-name** | 6,886 | Does the name belong to one man in an isnad, and is the row not his? | «الأوزاعي» → Nahīk b. Yarīm al-Awzāʿī |
| **Neighbour** | 3,068 | Do the biographies not know this man beside the men before and after him, but know another of the same name there? | «علي بن يزيد» → ʿAlī b. ʿAbd al-Ḥamīd **b. Muṣʿab b. Yazīd**; meant is al-Alhānī |
| **Companion** | 1,513 | Is it a famous Companion's name on a row that is not a Companion? | «عائشة» → ʿAwf b. al-Ḥārith, her foster-brother |
| **Too young** | 988 | Did he live two generations or more after the man who heard him? | «أبي صالح», heard by al-Aʿmash → the scribe of al-Layth, died 222 |

A link can fail several checks, so the rows add up to more than 10,550. The by-names are a list of ten that I wrote by hand (`OWNER` in the script).

**D5's own two checks could not be used as they were.** They flag 6,346 and 5,206 links. I read 25 of each: about 8 and 11 were not wrong. D5 only
withholds a label, so a false alarm costs little there. The causes, now guarded against: the *student* was the wrong man; a second isnad starts in
the middle of a chain; the row was a second row of the right man; the lists of teachers have gaps.

## By book

| Book | Wrong links, B10 | New | Wrong links now | Scored hadiths with a wrong link |
|---|---|---|---|---|
| Bukhari | 22.3% | 1,078 | 26.0% | 4,017 of 5,834 (69%) |
| Muslim | 24.5% | 436 | 27.5% | 2,168 of 3,649 (59%) |
| Abū Dāwūd | 18.3% | 567 | 20.9% | 2,444 of 4,045 (60%) |
| Tirmidhī | 13.9% | 591 | 16.8% | 1,930 of 3,603 (54%) |
| Nasāʾī | 19.4% | 985 | 22.8% | 3,170 of 4,588 (69%) |
| Ibn Mājah | 11.6% | 534 | 14.3% | 1,802 of 3,758 (48%) |
| Muwaṭṭaʾ | 44.7% | 97 | 46.5% | 1,398 of 1,403 (99.6%) |
| Dārimī | 15.0% | 919 | 20.5% | 2,029 of 3,196 (63%) |
| Ibn Khuzayma | 14.0% | 933 | 18.0% | 1,619 of 2,455 (66%) |
| Ibn Ḥibbān | 24.8% | 1,733 | 28.5% | 5,709 of 6,312 (90%) |
| Aḥmad | 20.9% | 2,677 | 23.6% | 13,082 of 21,999 (59%) |

## The rows that take the most

| Row | Man | Links | Written | Meant |
|---|---|---|---|---|
| 6869 | Abū Salama b. ʿAbd al-Raḥmān al-Zuhrī | 3,106 | الزهري | Ibn Shihāb, 9437 |
| 5931 | Nahīk b. Yarīm al-Awzāʿī | 863 | الأوزاعي | ʿAbd al-Raḥmān b. ʿAmr, 9760 |
| 5563 | Muʿāwiya b. Ḥafṣ al-Shaʿbī | 652 | الشعبي | ʿĀmir b. Sharāḥīl, 2667 |
| 10973 | Yazīd b. ʿAṭāʾ, patron of Abū ʿAwāna | 634 | أبو عوانة | al-Waḍḍāḥ, 9608 |
| 10503 | ʿUbayd Allāh b. Muḥammad, «Ibn ʿĀʾisha» | 622 | عائشة | ʿĀʾisha |
| 6463 | Yaʿqūb b. Muḥammad al-Zuhrī | 610 | الزهري | Ibn Shihāb, 9437 |
| 9256 | ʿAwf b. al-Ḥārith | 590 | عائشة | ʿĀʾisha |
| 3605 | ʿUbayd Allāh b. Saʿīd, guide of al-Aʿmash | 401 | الأعمش | Sulaymān b. Mihrān, 2282 |

A likely row is given for 7,726 links: the owner of the by-name, or the one man who fits and whose entry opens with the name.

## How sure is this

| Hand-read Bukhari chains (Claude's drafts) | Wrong links, flagged | Right links, flagged |
|---|---|---|
| Development half (used to build the checks) | 13 of 36 | 0 of 133 |
| Held-out half (run once, at the end) | 8 of 35 | 0 of 133 |

Links to a second row of the right man (13 and 12) are not counted as wrong; none is flagged. The proposed row was right in all 20 cases with one.
Eighteen of the 21 hits are by-names, so this test says little about the other checks. For those I read links myself, after the last change to a rule:

| Check | Read | Not wrong after all |
|---|---|---|
| By-name | 30 (not al-Zuhrī or al-Awzāʿī) | 0 |
| Companion | 19 (not ʿĀʾisha) | 0 |
| Neighbour, no other check | 34 | 2, and 1 unclear |
| Too young, no other check, not Abū Ṣāliḥ | 29 | 1 |

So about one in fifteen «neighbour» links may be a false alarm. There was no second reader.

## Found on the way

- **The table gives some men another man's dates.** Ibn ʿUmar (row 3482) has generation 9 and death year 224, from the entry of ʿAbd Allāh b. ʿUmar
  al-Numayrī. 25 rows judged Companions have a late generation or death year. Of 7,318 rows with a Taqrib generation, 468 do not fit it: the books
  named in the two entries differ widely, or the death year does. I did not use those generations. This also weakens D5's check `too_late`.
- «ابن شهاب» is linked rightly in 2,445 of 2,480 places. The same man written «الزهري» is not. So al-Zuhrī's transmissions are split over several rows.

## By-names this audit did not know (B18, 2026-12-29)

B11 knows ten by-names by hand and asks them only after a chain's first link. B15 saw that other by-names with «ال» go to rows that look wrong. B18 lists every link
behind such a name that no audit had marked, and judges it by the men beside it.

1. **866 more links are wrong**, on 816 hadiths. The Explorer now marks them. 5,286 links were listed; 4,364 are right and 56 stay open.
2. **689 stored scores use one.** Counting B10 to B15 as well, 40,178 of 60,842 scored hadiths (66%) rest on at least one marked link, 306 more than before.
3. **For 802 of the 866 I name the row that is likely meant.** For most of the others the man has no entry that I could settle on: 36 of them are Ibn Ḥibbān's own teachers.

| Written | Wrong links | Goes to, for example | Meant |
|---|---|---|---|
| المسعودي | 139 of 158 | ʿAbd al-Malik b. Maʿn (9133) | ʿAbd al-Raḥmān b. ʿAbd Allāh, 9758 |
| المقبري | 94 of 94 | Saʿd b. Saʿīd (8818), ʿAbbād b. Abī Saʿīd (2701) | Saʿīd b. Abī Saʿīd, 2072 |
| الشيباني | 67 of 67 | al-ʿAwwām b. Ḥawshab (4321), al-Ḍaḥḥāk b. Makhlad (9046) | Abū Isḥāq Sulaymān, 2250 |
| النفيلي | 60 of 61 | Saʿīd b. Ḥafṣ (8833), ʿAlī b. ʿUthmān (3968) | ʿAbd Allāh b. Muḥammad, 3081 |
| التيمي | 59 of 59 | his son Muʿtamir (5591), Abū Ḥanīfa (9580) | Sulaymān b. Ṭarkhān, 8922 |
| الأنصاري | 41 of 47 | Muḥammad b. ʿAbd Allāh (5006), Ibn Sīrīn (9380) | in Tirmidhī, before Maʿn: Isḥāq b. Mūsā, 390 |
| الأجلح | 35 of 44 | his son ʿAbd Allāh (9084) | al-Ajlaḥ b. ʿAbd Allāh, 301 |
| الأعمش, الزهري, الأوزاعي, first link | 75 | namesakes | 2282, 9437, 9760 |

**Why B11 left them out.** Its list of by-names is short, and it skips the first link, because a collector's own teacher may bear the name. Its «neighbour» check needs the
biographies to know another man of that name in this place *and not the bound one*; for 387 of the 866 they do know the bound man beside a neighbour (a son, a brother, a man of the
same city).

**How it was done.** Every pair of name and row was judged from the names before and after it in all its chains, and from the text of the hadith for about 100 links. The verdicts are
in `by_name_links.tsv`, one line per pair, with a line of its own for a link that differs. For the 16 most frequent pairs that look right (such as «الأعمش» → 2282, 2,345 links) I
looked only at the most frequent neighbours. Afterwards I read 40 random wrong ones once more: none was a false alarm. That is the same reader twice, not a second reader.

**Left open.** «العمري» (30): ʿUbayd Allāh b. ʿUmar or his brother ʿAbd Allāh. «الأغر» after ʿAṭāʾ b. al-Sāʾib and others (14): Salmān, or Abū Muslim of Kufa. «النجراني» (4).

**Not checked.** The hand-read Bukhari drafts (development half) hold only 4 of these names, all bound rightly, so they say nothing about the wrong ones. Given names with «ال» were not
part of this: «إبراهيم عن الأسود» goes to al-Aswad b. ʿĀmir, who died in 208, about 360 times, and «الحكم» after Shuʿba to ʿAbd al-Wahhāb al-Thaqafī about 210 times (queued as B23).
The numbers above this section are B11's own and do not include these 866.

Files: `by_name_links.tsv`, `by_name_links.json`, `by_name_links_units.jsonl`. To repeat it (half a minute): `python tools/audits/by_name_links.py DIR/written_names.jsonl --write`.
Test: `tests/test_by_name_links.py`.

## Given names that go to a wrong man (B23, 2026-12-30)

B11 and B18 left one-word given names open: «إبراهيم عن الأسود», «الحكم», «أيوب». B23 asks where the man linked lived two generations or more after the man who is said to
have heard him, reads the pairs of name and row found there or beside them, and judges them by the men before and after.

1. **2,666 more links are wrong**, on 2,313 hadiths. The Explorer now marks them; 2,580 name the row that is likely meant.
2. **1,965 stored scores use one.** Counting B10 to B22 as well, 40,965 of 60,842 scored hadiths (67%) rest on at least one marked link, 526 more than before.
3. **Five names make up two thirds:** Ayyūb, Muḥammad, al-Aswad, Ibrāhīm and al-Ḥakam.

| Written | Wrong links | Goes to | Meant |
|---|---|---|---|
| أيوب | 494 of 494 | Ayyūb b. Bashīr b. Kaʿb, an unknown man (615) | al-Sakhtiyānī, 9823 |
| محمد | 406 of 406 | al-Zuhrī (9437) | after Hishām, Ayyūb, ʿAwf and others: Ibn Sīrīn, 9380 (295); before Abū Salama: Muḥammad b. ʿAmr, 9421 |
| الأسود | 362 of 365 | al-Aswad b. ʿĀmir, died 208 (498) | after Ibrāhīm: al-Aswad b. Yazīd, 504 |
| إبراهيم | 322 of 341 | Ibn Ṭahmān (212), al-Jūzajānī, died 259 (8602), and two others | mostly al-Nakhaʿī, 8601 |
| الحكم | 238 of 241 | ʿAbd al-Wahhāb al-Thaqafī (3577), al-Ḥakam b. Mūsā (8688), and one other | al-Ḥakam b. ʿUtayba, 1336 |
| هاشم | 174 of 174 | his grandson Abū Bakr b. al-Naḍr (6640) | Aḥmad's teacher Hāshim b. al-Qāsim, 5982 |
| هشام | 103 of 103 | Hishām b. ʿAmmār (6025) | before Maʿmar: Hishām b. Yūsuf, 6030; else mostly al-Dastuwāʾī, 6022 |
| حماد before Ibrāhīm or Saʿīd b. Jubayr, or after Shuʿba | 80 | Ḥammād b. Salama (1376), Ḥammād b. Zayd (1375) | Ḥammād b. Abī Sulaymān, 8694 |
| أبو عوانة, first link | 67 | Yazīd b. ʿAṭāʾ (10973), one other | al-Waḍḍāḥ, 9608 |

**How it was done.** `given_names.py --late` lists 537 links behind a one-word name with a man two generations too late. That is a question, not a verdict: for «مسدد» or «قتيبة» the
row is right, and the *student* is the wrong one. 42 pairs of name and row (with the five for B11's by-names as a first link) were then judged from the names before and after. The verdicts
stand in `given_names.tsv` as rules, the first that fits counts («after Shuʿba», «before Maʿmar»). Large groups were judged as groups; about 400 links of the small and mixed groups were read one by one. Afterwards I read
50 random marks once more: no false alarm. That is the same reader twice, not a second reader.

**Of the 4,180 links to these pairs** 57 are right, 25 stay open and 1,432 were not judged. The last are «حماد» for Ḥammād b. Salama and Ḥammād b. Zayd (1,357), where only the
places named above were read, and «أشعث» (75): Ibn Sawwār, al-Ḥumrānī or another.

**Weaker likely rows.** «محمد عن عبدة» as Bukhārī's own teacher (17) is shown as Ibn Salām, 4936, which is the usual reading. A bare «شريك», «يعقوب» or «هشام» rests on the student and teacher alone.

**Not checked.** The hand-read Bukhari drafts (development half) contain one of these links only, so they say nothing here. The search needs a generation or death year in both rows; men of the same
or the next generation are not found by it. Two big ones were seen on the way and are queued as B27: «يحيى» → Yaḥyā b. Maʿīn (471 links) and «إسماعيل» → Ismāʿīl b. ʿAyyāsh (468).

Files: `given_names.tsv`, `given_names.json`, `given_names_units.jsonl`. To repeat it (half a minute): `python tools/audits/given_names.py DIR/written_names.jsonl --write`.
Test: `tests/test_given_names.py`.

## Given names that go to a man of the same or the next generation (B27, 2026-12-30)

B23 looked only where the bound man lived two generations too late. B27 takes the pairs it left: «يحيى», «إسماعيل», «خالد», «أبيه», the rest of «حماد» and «أشعث», and
other frequent pairs of the same kind, such as «نافع».

1. **3,739 more links are wrong**, on 3,454 hadiths. With B23 the file holds 6,405 links on 5,555 hadiths; 6,301 name the row that is likely meant.
2. **Counting B10 to B22 as well, 41,803 of 60,842 scored hadiths (69%) rest on at least one marked link**, 838 more than after B23.
3. **Three names make up two thirds:** Yaḥyā, Nāfiʿ and Ismāʿīl.

| Written | Wrong links | Goes to | Meant |
|---|---|---|---|
| يحيى | 1274 of 2105 | Ibn Maʿīn (9649), Yaḥyā b. Saʿīd al-Anṣārī (6241), al-Qaṭṭān (9637) | Aḥmad's own teacher and after Musaddad, ʿAmr b. ʿAlī and others: al-Qaṭṭān, 9637; after Hishām, Shaybān, al-Awzāʿī: Ibn Abī Kathīr, 9645; after Yazīd b. Hārūn: al-Anṣārī, 6241 |
| نافع | 670 of 689 | Nāfiʿ b. Jubayr (5826) | Ibn ʿUmar's client, 5837 |
| إسماعيل | 455 of 468 | Ismāʿīl b. ʿAyyāsh (474) | before Mālik: Ibn Abī Uways, 463; before Qays: Ibn Abī Khālid, 446; Aḥmad's teacher: Ibn ʿUlayya, 423; after ʿAlī b. Ḥujr or Sulaymān b. Dāwūd mostly Ibn Jaʿfar, 439 |
| يعقوب | 401 of 402 | al-Fasawī, died 277 (9680) | Aḥmad's teacher Yaʿqūb b. Ibrāhīm b. Saʿd, 6441 |
| حماد | 240 more | Ḥammād b. Zayd (1375), Ḥammād b. Salama (1376) | the other one of the two, where the student is known to mean him |
| خالد | 174 of 644 | al-Ḥadhdhāʾ (1548), Ibn al-Ḥārith (1493) | after Wahb b. Baqiyya, ʿAmr b. ʿAwn, Musaddad: al-Ṭaḥḥān, 8711; after al-Layth: al-Jumaḥī, 8717 |
| عكرمة | 164 of 165 | ʿIkrima b. Khālid (3882) | Ibn ʿAbbās's client, 9152 |
| ابن علية | 116 of 116 | his grandson Ḥammād b. Ismāʿīl (1365) | Ismāʿīl b. ʿUlayya, 423 |
| سويد | 83 of 83 | Suwayd b. ʿAbd al-ʿAzīz (2352) | Suwayd b. Naṣr, 2360 |
| أيوب | 54 of 54 | an Ayyūb who died about 247 (630) | al-Sakhtiyānī, 9823 |
| يعلى | 50 of 52 | Yaʿlā b. Abī Yaḥyā (6481) | mostly Yaʿlā b. ʿUbayd, 6474 |

«أبيه» goes to a stranger 32 times (rows 10764, 694, 3967); the father is known in 27 of them. For row 6624, which B27 was also asked to check, all 13 links are right: Abū Bakr b.
ʿAbd al-Raḥmān is the father there. These 32 carry the check «name», because the row is someone else altogether; all others carry «namesake».

**The other direction.** 3,525 links with a one-word name go to a man who died long before the student (four generations or 100 years by the table). In the 70 most frequent pairs the cause is nearly always
the *student*, a wrong row or one with a wrong date («حماد» → Ḥammād b. Usāma, «جرير» → row 5145). Two pairs were wrong themselves: «هبيرة» (5, meant is Ibn Yarīm, 5994) and «أنس» → Anas b.
Ḥakīm (8 of 11). So this search finds wrong students, not wrong teachers.

**How it was done.** As in B23: rules by the men before and after, in `given_names.tsv`. The small and mixed groups were read link by link, the large ones judged as groups. I read 70 random new marks
once more: no false alarm. That is the same reader twice, not a second reader.

**Weaker likely rows.** A bare «يحيى» as Aḥmad's own teacher is taken for al-Qaṭṭān; where the next man is Sufyān (52 links) it could sometimes be Yaḥyā b. Ādam. «حماد» is decided by the student alone, by the
usual rule (al-Tabūdhakī and Ḥajjāj b. Minhāl mean Ibn Salama; Qutayba, Musaddad and Sulaymān b. Ḥarb mean Ibn Zayd). al-Dhahabī gives that rule in the *Siyar* (7:465; looked up in B32). «عكرمة» after Qatāda (49) could in a few places be Ibn Khālid after all.

**Left open: 122 links** in the whole file, among them 34 of Bukhari's «يحيى» before Wakīʿ, ʿAbd al-Razzāq and others: several teachers of his fit, perhaps even Ibn Maʿīn. **Not judged: 611** («حماد» 582, «أشعث» 29), where the student heard both men.

**Not checked.** The hand-read Bukhari drafts (development half) hold none of these links: 0 of the 133 right ones is marked, and the 80 wrong ones left there are other cases. «هشام» → Hishām b. ʿUrwa (1,077 links, 141 of them
before Qatāda) and «عائشة» → 9256 (139) were seen and not judged (queued as B32).

## Famous Companions on a wrong row (B28, 2026-12-30)

B24 made a table of 117 famous Companions and found 1,849 last links of the stored chains that go elsewhere without a mark. B28 lists and judges them, with the same names in the middle of a chain and
where the text goes on after the stored chain.

**B24 counted too few.** Its reading of names does not treat «ة» and «أ» as «ه» and «ا». So it did not see «أبو هريرة» or «عائشة» as Dārimī, the Muwaṭṭaʾ, Ibn Khuzayma and Ibn Ḥibbān write them. With every
spelling there are 2,633 such last links, not 1,849. B24's trial scores are not touched: its seven books are already spelled the simple way.

| Verdict | Last | Text goes on | Middle | All |
|---|---|---|---|---|
| the row is someone else altogether («name») | 1,736 | 67 | 218 | 2,021 |
| another man of the name is meant («namesake») | 797 | 36 | 142 | 975 |
| right | 52 | 12 | 128 | 192 |
| open | 47 | 0 | 8 | 55 |

So **2,996 links are wrong, on 2,688 hadiths, 2,463 of them scored** (one more until B39, which judges it now). 2,992 name the man who is meant. 42,214 of the 60,842 scored hadiths now rest on at least one marked link (41,803 before).

| Meant | Links | Bound to |
|---|---|---|
| Ibn ʿUmar (3482) | 1,546 | his father ʿUmar (9186: 1,056), ʿUbayd Allāh b. ʿUmar (3623: 241), ʿAbd Allāh al-ʿUmarī (2998: 215), his son Sālim (8803: 32) |
| Abū Saʿīd al-Khudrī (8826) | 664 | 7286 (604), a scrap of the Tahdhīb's list of by-names, not a man's entry; Yaḥyā al-Qaṭṭān (9637) |
| ʿĀʾisha (8417) | 135 | ʿAwf b. al-Ḥārith, her foster-brother (9256) |
| Abū Mūsā al-Ashʿarī (9722) | 85 | Isḥāq b. Mūsā, died 244 (390), and others |
| Abū Umāma al-Bāhilī (9028) | 74 | Abū Umāma b. Sahl (408) |

**Not every link off the table is wrong.** «جابر» from Isrāʾīl is al-Juʿfī, «جرير» from Abū Khaythama is Ibn ʿAbd al-Ḥamīd, «أسامة بن زيد» from Ibn al-Mubārak is al-Laythī, «عبد الله بن عمر» before Nāfiʿ is
al-ʿUmarī. Five Companions have a second row (6650, 10308, 6948, 6850, 10573); links there are right. In a few places the name means a third man: Abū Umāma b. Thaʿlaba (6575) in the ḥadīth of the false
oath, Isrāʾīl b. Mūsā (406) as Ibn ʿUyayna's «أبو موسى», Abū Saʿīd al-Shāmī (6854) before Makḥūl.

**Left open: 55.** 43 are «حذيفة» → 1075. That row is headed Ḥudhayfa b. Abī Ḥudhayfa, but holds the biography of Ibn al-Yamān (52 students, died 36), while his own row 1076 is nearly empty. The man is
right, the heading is not; this belongs to B31. Six are «أبو مالك الأشعري» → 4690 (the Tahdhīb itself says that they are two men). The rest are single cases.

**How it was done.** Pairs of name and row, judged by the men before and after; every pair below ten links was listed in full, the large ones by their list of students and a sample. 110 random new marks
were read again: no false alarm. That is the same reader twice, not a second reader. The hand-read Bukhari drafts (development half) hold none of these hadiths, so they do not test this.

```
python tools/audits/famous_links.py DIR/written_names.jsonl --write
```

Verdicts: `famous_links.tsv`; links: `famous_links_units.jsonl`; counts: `famous_links.json`. Test: `tests/test_famous_links.py`.

## Sufyān and Hishām (B32, 2026-12-31)

The one-word names that no audit had read. **2,843 more links are wrong**, on 2,739 hadiths. 2026-12-31, with all audits: 96,222 marked links on 52,300 hadiths, and
43,848 of the 60,842 scored hadiths (72%) rest on at least one of them (42,935 before).

| Written | Bound to | Meant | Links |
|---|---|---|---|
| سفيان | Ibn ʿUyayna (8883) | al-Thawrī (8880) | 2,124 |
| سفيان | al-Thawrī (8880) | Ibn ʿUyayna (8883) 103, Sufyān b. Ḥusayn (2156) 4 | 107 |
| هشام | Ibn ʿUrwa (9596) | al-Dastuwāʾī (6022) 302, Ibn Ḥassān (6013) 116, others 8 | 426 |
| هشام | Ibn Ḥassān (6013) | al-Dastuwāʾī 88, Ibn ʿUrwa 16, others 3 | 107 |
| عائشة | her brother ʿAbd al-Raḥmān (9748) 37, three other rows 10 | ʿĀʾisha (8417) | 47 |
| سعيد | Ibn al-Musayyab (8870) | al-Maqburī (2072) | 32 |

**The two Sufyāns.** al-Dhahabī gives the rule at the end of volume 7 of the *Siyar* (7:465–466, read in the Qaf library: https://qaf.ai/passages/bf4a85c8-06d5-525f-bd62-ffabb0a7d3f9): the students of al-Thawrī are old, those of Ibn ʿUyayna
young. When an old one says only «سفيان», he means al-Thawrī; he names al-Thawrī's students Wakīʿ, Ibn Mahdī, al-Firyābī and Abū Nuʿaym, and says that they name Ibn ʿUyayna in full when they mean him. The chains agree: after Muḥammad b. Yūsuf, Ibn ʿUyayna is named
in full 34 times, after Abū Nuʿaym 18 times. The other old students in the rule (Yaḥyā al-Qaṭṭān, Qabīṣa, Muḥammad b. Kathīr, ʿAbd al-Razzāq and more) are in the table. Only 442 of the 2,124 come from Wakīʿ, so it is not one student's habit.

- **Where Aḥmad's chain opens with «سفيان», the text decides.** In 437 places it reads «حدثنا سفيان»: Ibn ʿUyayna, for al-Thawrī died before Aḥmad was born. In 47 it reads «حدثنا وكيع وعبد الرحمن، قالا: حدثنا سفيان»: the name reader dropped the two students, and al-Thawrī is meant.
- **«هشام»** goes by his teacher: Qatāda, Yaḥyā b. Abī Kathīr and Abū al-Zubayr mean al-Dastuwāʾī; Ibn Sīrīn, Ḥafṣa and al-Ḥasan mean Ibn Ḥassān; «أبيه» means Ibn ʿUrwa.
- Three «هشام» in Ibn Khuzayma are probably a misprint for «هشيم» (6033).

**Why it matters.** The two Sufyāns are both trusted, but the engine gives them different values: Ibn ʿUyayna memory 0.93 and honesty 0.14, al-Thawrī 0.52 and 0.57. For Hishām, Ibn ʿUrwa has memory 1.68, al-Dastuwāʾī 0.65. I did not rescore anything.

**How sure is this.** 118 marks were read again (70 at random, the rest from the small groups): no false alarm. That is the same reader twice. Five marks fall on hand-read Bukhari chains (development half); in all five the likely man is in the chain and the stored one is not.

**`main` as a second opinion.** Its newer binder already gives al-Thawrī in 1,091 of the 1,214 «سفيان» links that can be compared, and it keeps the old row in 123. **But it has a new fault: 303 times it links the «سفيان» that opens a chain, nearly always Aḥmad's own teacher, to al-Thawrī.** For Pax: a
first link in Aḥmad's Musnad should never be al-Thawrī, unless the reader dropped a student. (B33 read all of `main`: 396 times in Aḥmad.)

**Weaker:** 181 marks after ʿAbd al-Razzāq, who heard both; where the teacher is ʿAmr b. Dīnār, Ayyūb, Ibn ʿAjlān, Ibn Abī Najīḥ or a Yaḥyā, the link is left open (16).

**Not judged: 522 links** of these pairs, among them 154 of «سفيان» that open a chain outside Aḥmad (the reader dropped the student) and most of «هشام» at the end of a chain. 23 are open.

**«عائشة» → 9256:** B28 marked 135 of the 139; the last four are in broken chains and were left.

**For the next task (B39, done below).** «علي» → 3954 before Sufyān or Warqāʾ (32) is a collector's teacher, not ʿAlī b. Abī Ṭālib; «يزيد» → 6358, «عطاء» → 9812, «حجاج» → 9825 and «عاصم» → 2635 are mixed too. Not judged here. And a correction to B31: Ḥajjāj b. Muḥammad al-Aʿwar does have a row, 10035.

## ʿAlī, Yazīd, ʿAṭāʾ, ʿĀṣim and Ḥajjāj (B39, 2027-01-01)

Five more one-word names that the engine gives to one famous man wherever they stand. I judged all 1,023 links of 24 pairs of name and row: **480 more are wrong**, on 465 hadiths; 540 are right and 3 open. In 216 of these hadiths
the wrong man was the low point of the stored score.

| Written | Bound to | Meant | Wrong links |
|---|---|---|---|
| يزيد | Yazīd b. Zurayʿ (6358) | Aḥmad's teacher Yazīd b. Hārūn (6423) 118, Yazīd b. Abī Ḥabīb after al-Layth (9661) 14, six others 10 | 142 of 196 |
| حجاج | Ḥajjāj b. Arṭāʾa (9825) | Aḥmad's teacher Ḥajjāj al-Aʿwar (10035) 102, Ibn al-Minhāl (1057) 4, al-Ṣawwāf (1054) 3, Ḥajjāj al-Bāhilī (10032) 2 | 111 of 263 |
| علي | ʿAlī b. Abī Ṭālib (3954) | a collector's teacher: Ibn al-Madīnī (3960) 42, ʿAlī b. Ḥafṣ (9160) 14, ʿAlī b. ʿĀṣim (9164) 9, others 15 | 80 of 259 |
| عطاء | ʿAṭāʾ b. al-Sāʾib (9812), and the Khurāsānī (9815) 7, Ibn Yaʿqūb (3837) 1 | ʿAṭāʾ b. Abī Rabāḥ (9811) 46, Ibn Yasār 1, no row named 3 | 50 of 82 |
| عاصم | ʿĀṣim b. Bahdala (2635) | ʿĀṣim al-Aḥwal (9064) 38, ʿĀṣim b. ʿUbayd Allāh (2646) 2 | 40 of 162 |
| علي | twelve rows of other people, such as ʿIkrima (9152) or Abū Baṭn (8085) | ʿAlī b. Abī Ṭālib (3954) 29, Ibn al-Mubārak (3983) 15, others 3 | 47 of 51 |
| يزيد, حجاج | five rows of other people | Ibn Hārūn 6, four others | 10 of 10 |

- **«علي» is a Companion at the end of a chain and a teacher at its start.** Bukhari's «علي» before Sufyān is Ibn al-Madīnī. Aḥmad's is ʿAlī b. Ḥafṣ before Warqāʾ, ʿAlī b. ʿĀṣim before Khālid and Ḥumayd, and Ibn al-Madīnī before Muʿādh b. Hishām.
  The engine scored these first links with the Companion ʿAlī.
- **«يزيد» and «حجاج» at the head of a chain in Aḥmad.** Ibn Zurayʿ died in 182 and Ibn Arṭāʾa long before; Aḥmad names Ibn Hārūn and al-Aʿwar in this way. I read the text of the unclear ones: where it has a student before him («حدثنا نصر بن باب، عن حجاج»), Ibn Arṭāʾa is right, and no mark was set (11).
- **«عطاء»** from Ibn Jurayj is Ibn Abī Rabāḥ. Three from Anas («أكرموا بيوتكم») are marked without a name. **«عاصم»** goes by his teacher: Abū ʿUthmān, al-Shaʿbī, Ḥafṣa, ʿIkrima and Anas mean al-Aḥwal; Zirr, Abū Wāʾil and Abū Ṣāliḥ mean Ibn Bahdala.
- **Three of Bukhari's «علي» name nobody**: before Isḥāq b. Saʿīd, Mālik b. Suʿayr and Marwān. They are not ʿAlī b. Abī Ṭālib, but which teacher is meant I could not settle from the data here.
- **B31's 41 marks on «حجاج» → 1057 now name al-Aʿwar** (10035). B31 thought that he has no row.

With all audits the Explorer now marks 100,075 links on 53,334 hadiths, and 44,705 of the 60,842 scored hadiths (73%) rest on at least one of them (44,566 before).

**How sure is this.** For every link that is not an obvious case I read the men beside it, and the text where the chain is cut. 60 random new marks were read again: no false alarm. That is the same reader twice. One falls on a hand-read Bukhari
chain (hadith 12, «يزيد»), and the hand-read row is the one named here. The names of the teachers rest on the neighbours and on usual practice; I looked up no commentary. Nothing was rescored.

**Open: 3** (Bukhari position 4116; «يزيد» after Ibn Wahb, Aḥmad 17100; «عطاء» from ʿAṭāʾ, al-Nasāʾī 3842).

**Not judged then, done in B44 below:** the 278 «سفيان» → 8883 and 109 «هشام» → 9596 left by B32, and the usual rows of the same names, which I did not check: «عطاء» → 10544 (775) and 9811 (56), «يزيد» → 6423 (540), «حجاج» → 10035 (298).

## The rest of Sufyān and Hishām, and the usual rows (B44, 2027-01-01)

B32 left 387 links of «سفيان» → Ibn ʿUyayna and «هشام» → Ibn ʿUrwa unread, because the chain lacks the student or ends with the name. B39 left the 1,671 links of its names on their usual rows. Every one of the 387 was read in the text, and the
1,671 by the men beside them, with the text for all unusual neighbours. **206 more links are wrong**, on 195 hadiths; 1,840 are right and 12 open. In 46 hadiths the wrong man was the low point of the stored score.

| Written | Bound to | Meant | Wrong links |
|---|---|---|---|
| سفيان | Ibn ʿUyayna (8883) | al-Thawrī (8880) 100; Sufyān b. ʿAbd al-Malik (2164), b. Ḥabīb (2155) and b. Ḥusayn (2156) once each; once a misprint for Shaqīq (8993) | 104 of 278 |
| هشام | Ibn ʿUrwa (9596) | Ibn Ḥassān (6013) 15, al-Dastuwāʾī (6022) 12, Ibn ʿĀʾidh (6021) 1, no row named 1 | 29 of 109 |
| حجاج | al-Aʿwar (10035) | Bukhari's and al-Dārimī's teacher Ibn al-Minhāl (1057) 35, Ibn Arṭāʾa (9825) 2, Abū Dāwūd's teacher Ibn Yūsuf (1059) 1 | 38 of 298 |
| عطاء | Ibn Abī Rabāḥ (10544, 9811) | Ibn Yasār (3836) 7, Ibn al-Sāʾib (9812) 5, al-Laythī (3835) 4, al-Shāmī (3840) 1, al-Kaykhārānī (3834) 1 | 18 of 831 |
| يزيد | Ibn Hārūn (6423) | Ibn Abī ʿUbayd (6394) 6, Ibn al-Hād (6379) 4, Ibn Zurayʿ (6358) 2, two others 2; a misprint for Burayd (660) 3 | 17 of 540 |
| عاصم | al-Aḥwal (9064) | | 0 of 2 |

- **The reader dropped two joined students** («حدثنا محمد بن المثنى وابن بشار، قالا: حدثنا عبد الرحمن، حدثنا سفيان»), above all in Muslim. The text has the student, and he decides by al-Dhahabī's rule (B32).
- **The usual rows are good:** 2% of «عطاء» and 3% of «يزيد» are wrong. «حجاج» is the exception, for the same reason as «علي» in B39: at the head of a chain he is the collector's own teacher, and that is another man for Bukhari and al-Dārimī than for Aḥmad.
- **Two names are misprints in our texts of Ibn Ḥibbān:** «سفيان» for Shaqīq (position 6376, al-Aʿmash from him from ʿAbd Allāh) and «يزيد» for Burayd b. ʿAbd Allāh (7393).

**Looked up in the Qaf library:**

- Bukhari position 4175, «وقال عبد الله: حدثنا سفيان»: al-Mizzī and Khalaf say al-Thawrī; Ibn Ḥajar holds Ibn ʿUyayna possible ([Fatḥ al-Bārī 8:188](https://qaf.ai/passages/fd1801b8-1d63-546e-bf05-aed38c30da9c)). Marked. Ibn al-Mulaqqin says Ibn ʿUyayna ([al-Tawḍīḥ 22:90](https://qaf.ai/passages/49284d2a-513d-54a2-be8b-fe3c1542a106)), so it is not beyond doubt.
- Bukhari 2083, «هشام» from Ibn Jurayj: Ibn Yūsuf for Ibn Ḥajar, Ibn Sulaymān for al-Mizzī ([al-Qasṭallānī 4:92](https://qaf.ai/passages/9bbc1389-a920-5369-a21c-a4cc31000c2c)). Never Ibn ʿUrwa, so it is marked without a name.
- Bukhari 6074, «عطاء» in «من عادى لي وليا»: some said Ibn Abī Rabāḥ, «والصحيح» Ibn Yasār ([Nihāyat al-sūl 7:2537](https://qaf.ai/passages/9cbfe685-8ac3-531d-8b27-5b2f96d30b8c)).
- Ibn Māja 2128: al-Thawrī ([Tahdhīb al-Kamāl 6:314](https://qaf.ai/passages/edff51e5-a115-5d67-bad6-581d3dadda43)).
- Left open because the scholars differ: Bukhari 228, Ibn Zurayʿ or Ibn Hārūn ([Fatḥ al-Bārī 1:333](https://qaf.ai/passages/7a256c7a-b979-5fc7-a1e3-5df61bbbafd1)), and al-Nasāʾī 399, where al-Ṭabarānī has heard that ʿAṭāʾ is Ibn al-Sāʾib ([al-Awsaṭ 8:141](https://qaf.ai/passages/cde45185-5d37-5a2c-8dce-a6ac76e2ee3c)).

With all audits the Explorer now marks 100,281 links on 53,390 hadiths, and 44,751 of the 60,842 scored hadiths (74%) rest on at least one of them (44,705 before).

**How sure is this.** 60 random new marks were read again with their text: no false alarm. That is the same reader twice. None falls on a hand-read Bukhari chain. `main` is a second opinion on 162 of the 206: its newer binder gives the man named here in 119 and keeps the old row in 28. Apart from the places above, the names rest on the text, the neighbours and usual practice. Nothing was rescored.

**Open: 12.** «سفيان» after Ibn Wahb, who heard both (3), in Bukhari 8 (a story from his childhood) and in Muslim 4586; «هشام» in Ibn Khuzayma 1566 and 3616 and Ibn Ḥibbān 1121, where the text breaks off; «يزيد» in Bukhari 228 and Ibn Khuzayma 4175; «عطاء» in al-Nasāʾī 399 and Aḥmad 17836.

## `main` (B33, 2026-12-31)

Which of these faults does `main` still have? Its binder is newer (commit 3adbc44, decision 139). B33 puts the verdicts of B18, B23, B27 and B32 to its stored chains.
**Points 1 and 2 and the paragraphs «Of the rest» and «Not checked» were counted again in B39, B44, B40 and B45**, with the names of B39; point 3, the first two tables and «Repaired» are as B33 left them. What B40 and B45 read stands below them.

1. **`main` has repaired two thirds of what the Explorer marks.** Of the 10,800 marks of those six tasks, it now gives the likely man in 7,061 and another right row in 272.
   It keeps the same wrong row in 1,937, takes another wrong one in 831 and a row that is open in 37. In 6 it has no row, and 656 could not be compared.
2. **6,675 of the 63,980 links behind these names still go to a wrong man**, on 5,851 hadiths; 4,846 of the 63,495 scored hadiths use one. 2,889 come from the rules of `given_names.tsv`, 184 from `by_name_links.tsv`.
   **3,602 are on rows or in places those tables did not judge**. 1,156 of B33's are pairs of name and row that this branch hardly has or does not have at all, such as «الأعرج» → 6383.
3. **2,055 of them are one case: the first man of a chain in Aḥmad's Musnad, written with one name.** That is Aḥmad's own teacher, and eight names cover 2,037 of the 2,055.
   Aḥmad has 3,549 wrong links in all (3,261 before B45, 2,957 before B40, 2,880 before B39). B39 added «يزيد» → Ibn Zurayʿ and «حجاج» → Ibn Arṭāʾa as first men, and «الحجاج» after al-Aʿmash and ʿAwf, who mean the governor al-Ḥajjāj b. Yūsuf (10039), 6 times.

| Written, first in Aḥmad | Goes on `main` to | Meant | Wrong links |
|---|---|---|---|
| يحيى | al-Anṣārī, died about 144 (6241, 10949); Ibn Maʿīn (9649) | al-Qaṭṭān, 9637 | 420 |
| حسن | ʿAbd Allāh b. Ḥasan b. Ḥasan (9094); ʿAbbād b. Manṣūr (9077) | al-Ḥasan b. Mūsā al-Ashyab, 1189 | 415 |
| سفيان | al-Thawrī (8880) | Ibn ʿUyayna, 8883 | 400 |
| يعقوب | al-Fasawī, died 277 (9680) | Yaʿqūb b. Ibrāhīm b. Saʿd, 6441 | 366 |
| إسماعيل | Ibn ʿAyyāsh (474); Ibn Umayya (432); Ibn ʿUmar al-Wāsiṭī (9926) | Ibn ʿUlayya, 423 | 288 |
| حسين | Kāmil b. Ṭalḥa al-Jaḥdarī (4657) | al-Ḥusayn b. Muḥammad b. Bahrām, 1238 | 109 |
| محمد, before Shuʿba | Abū Muʿāwiya al-Ḍarīr (9362) | Ghundar, 4807 | 24 |
| معاوية, before Abū Isḥāq | Abū Muʿāwiya al-Ḍarīr (9362) | Muʿāwiya b. ʿAmr, 5576 | 15 |

**«سفيان» was read in the text.** Where `main` binds al-Thawrī as the first man in Aḥmad (405 links), the ḥadīth opens «حدثنا سفيان» 396 times; al-Thawrī died before Aḥmad was born. In the other nine a student stands before
him and al-Thawrī may be right. B32 counted 303, because it compared only links that this branch has too.

Elsewhere, the largest groups on `main`:

| Written | Goes to | Meant | Wrong links |
|---|---|---|---|
| سفيان, not first in Aḥmad | al-Thawrī (8880) | Ibn ʿUyayna: after Ibn Abī ʿUmar, ʿAlī b. ʿAbd Allāh and other young students | 312 |
| سفيان | Ibn ʿUyayna (8883) | al-Thawrī: after Yaḥyā, Wakīʿ, ʿAbd al-Raḥmān | 198 |
| محمد | al-Zuhrī (9437) | after Ayyūb and Hishām: Ibn Sīrīn, 9380 | 251 |
| الأعرج | Yazīd b. ʿAbd Allāh b. Qusayṭ (6383) | ʿAbd al-Raḥmān b. Hurmuz, 9128 | 138 |
| إسماعيل, first in Bukhari, before Mālik, Ibn Wahb or «my brother» | Ibn ʿUlayya (423) | Ibn Abī Uways, 463 | 132 |
| يحيى, after al-Awzāʿī, Hishām, Abān | al-Anṣārī (6241) | Ibn Abī Kathīr, 9645 | 122 |
| هشام before Yaḥyā | Ibn Ḥassān (6013) | al-Dastuwāʾī, 6022 | 117 |
| محمد, between Ibn Bashshār and Shuʿba | Muḥammad b. ʿAbd Allāh al-Anṣārī (5006) | Ghundar, 4807 | 93 |
| ابن شهاب | Ṭarīf b. Shihāb (2598), Ṭāriq b. Shihāb (2591) | al-Zuhrī, 9437 | 82 |
| إبراهيم after Mughīra | Ibn Abī ʿAbla (8598) | al-Nakhaʿī, 8601 | 69 |
| محمد, between Yazīd and Abū Salama, in Aḥmad | Ibn Isḥāq (9338) | Muḥammad b. ʿAmr, 9421 | 62 |
| ابن علية | Abū Dharr al-Ghifārī (6783) | Ismāʿīl b. ʿUlayya, 423 | 50 |

**The rest of the names (B40, 2027-01-02).** B40 judged every pair of name and row with eight unread links or more: 2,954 links in 96 pairs. 2,142 are right, 26 go to a second row of the right man, **725 are wrong** (on 679 hadiths) and 61 are open.
The usual rows are mostly right: «عطاء» → Ibn Abī Rabāḥ 351 of 353, «حماد» → Ibn Salama or Ibn Zayd 593 of 655, «عاصم» → al-Aḥwal 263 of 278. The wrong ones, largest first:

| Written | Goes on `main` to | Meant | Wrong links |
|---|---|---|---|
| سفيان, after Ibn Abī ʿUmar, al-Ḥumaydī and other young students | al-Thawrī (8880) | Ibn ʿUyayna, 8883 | 57 |
| الأوزاعي | Saʿīd b. ʿAbd al-ʿAzīz (8859), a row on al-Awzāʿī's namesake Shayba (2473) | al-Awzāʿī, 9760 | 27 |
| حجاج, first in Aḥmad, or before Ibn Jurayj | Ḥajjāj b. al-Minhāl (1057) | al-Aʿwar, 10035 | 51 |
| حماد, after Abū al-Rabīʿ and in Bukhari | Ibn Salama (1376) | Ibn Zayd, 1375 | 34 |
| الزهري, ابن شهاب | Dāwūd b. ʿĀmir (1659), Ṣāliḥ b. Kathīr (2499), Qudāma b. Shihāb (4588) | al-Zuhrī, 9437 | 34 |
| محمد, first in Bukhari, before ʿAbda and Makhlad | Abū Kurayb (5133), Ibn Numayr (5014) | Muḥammad b. Salām, 4936 | 27 |
| التيمي | an entry for an unnamed man (8227), Rabīʿa (1759) | Sulaymān al-Taymī, 8922 | 25 |
| إسماعيل, first in Aḥmad, before Yūnus and Ibn ʿAwn | two rare namesakes (460, 427) | Ibn ʿUlayya, 423 | 24 |
| عاصم, before Abū Ṣāliḥ and Zirr | al-Aḥwal (9064), Ibn Kulayb (2653) | Ibn Bahdala, 2635 | 23 |
| القعنبي | his father (5487) | ʿAbd Allāh b. Maslama, 3104 | 18 |
| حسين before ʿAmr b. Shuʿayb | ʿUmar b. Saʿīd b. Abī Ḥusayn (10590) | al-Muʿallim, 1217 | 17 |
| أشعث before al-Ḥasan, after Yaḥyā, Khālid, Muʿādh | Ashʿath b. Sawwār (527) | al-Ḥumrānī, 534 | 16 |
| التميمي before Ibn ʿAbbās | Abū Ḥabīb b. Yaʿlā (6701) | Arbida, 315 | 15 |
| سعيد after al-Zuhrī | al-Ḥasan al-Baṣrī (8664) | Ibn al-Musayyab, 8870 | 13 |

*How.* For each link I compared the full names written elsewhere on `main` beside the same student and the same teacher, then looked at every link where this pointed to another man or to none, and where it was weak, for about 650 of them in the text itself. Whole groups such as «الأوزاعي» → 8859 and «عطاء» were decided by the men beside them. In Aḥmad the text
often says it itself: «حماد يعني ابن زيد». Against the verdicts given earlier, the comparison alone names the right man in about nine strong cases of ten; most of its misses are al-Zuhrī and the two Sufyāns, so it was used to choose what to read, not as a verdict on a wrong link.
Links where it agreed clearly with the row were accepted by their neighbours. A full name is mostly written where it is unusual, so for «عطاء» it points to Ibn Yasār although Ibn Abī Rabāḥ is meant; there I went by the teachers and students.
*Checks.* 90 verdicts drawn at random were read again, and all stand. Of 685 links where an earlier audit names a man, 611 agree, 3 are open and 71 differ. 70 of the 71 rest on a guess that a program made in B10 or on two rows of one man; I looked at each kind. This check and a full
read of «حماد» outside Aḥmad corrected four links and eight second rows. Ibn Ḥibbān's teacher «القطان» (11 links) and the Companion al-Agharr al-Muzanī (6) have no row of their own.

**The small pairs (B45, 2027-01-02).** B45 judged what B40 had left: 546 pairs of name and row with seven links or fewer, 1,072 links. **707 are wrong** (on 657 hadiths, 567 of them scored), 334 are right, 22 go to a second row of the right man and 9 are open.
Every link behind the names of these tables now has a verdict. In 367 of the 546 pairs every link is wrong: a rare namesake took a few links of a well-known man. The largest groups by the man who is meant:

| Written | Meant | Wrong links | Typical wrong rows |
|---|---|---|---|
| يحيى, mostly first in Aḥmad or after Ibn Bashshār | al-Qaṭṭān, 9637 | 35 | Yaḥyā b. al-ʿAlāʾ (6288), Ibn Maʿīn (9649) |
| إبراهيم and النخعي | al-Nakhaʿī, 8601 | 29 | Ibrāhīm b. ʿAbd Allāh al-Harawī (216), al-Ḥārith b. Qays (986) |
| إسماعيل | Ibn ʿUlayya, 423 | 22 | Ismāʿīl b. ʿAbd al-Malik (468), al-Tarjumānī (419) |
| الزهري and ابن شهاب | al-Zuhrī, 9437 | 21 | Ḥajjāj b. Abī Manīʿ (1058), Kulayb b. Shihāb (4703) |
| الحسن | al-Baṣrī, 8664 | 19 | al-Ḥasan b. ʿAṭiyya (1160), al-Ḥasan b. ʿAlī (1164) |
| يزيد | Yazīd b. Hārūn, 6423 | 19 | Yazīd b. Muḥammad (6408), al-Waḍḍāḥ (9608) |
| حسن, first in Aḥmad | al-Ashyab, 1189 | 18 | Abū al-Ṣalt (6935) |
| حسين, first in Aḥmad | al-Ḥusayn b. Muḥammad, 1238 | 16 | Muḥammad b. ʿAbd al-Raḥmān (5030) |
| أيوب | al-Sakhtiyānī, 9823 | 15 | ʿAṭāʾ al-Khurāsānī (9815), Ibn Anʿum (3300) |

**Two names in one link.** 223 of the 1,072 links hold two or more men joined by «و» («يحيى ومحمد بن جعفر», «حسن وعفان»), and 185 of them are wrong: the binder looks for one row that fits all the words and finds a third man. «أيوب وعبيد الله» goes to ʿAṭāʾ al-Khurāsānī,
«سعيد وعباد بن تميم» to a man called Abū Saʿīd. In these links the table names the first man of the two.

*How.* I read the text round every link where the comparison of full names (as in B40) pointed to another man, to none or only weakly (for 39 the text was not found; there I had the chain only), and the names beside the man in the 279 where it clearly agreed with the row. About 50 doubtful ones were read in the whole isnad. Forty-two of the 279 were wrong all the same:
the full name leads to the same wrong row there, as with Ismāʿīl b. Jaʿfar (459).
*Checks.* 70 verdicts drawn at random were read again, and all stand. Of 302 links where an earlier audit names a man, 286 agree. I looked at the other 16; most are guesses a program made in B10. This check first corrected seven rows named as meant (Ismāʿīl b. Jaʿfar is 439 in these tables) and gave
al-Mājishūn his own row (3010). 23 of the wrong links name nobody: Ibn Ḥibbān's teachers al-Sāmī, al-Thaqafī, al-Qaṭṭān and al-Janadī have no row, and in others the man is not clear. Where the name after the link is the only evidence, the man meant is the usual one, not a proven one (Bukhari's «محمد» before ʿAbd Allāh: Ibn Muqātil,
who stands there with his full name 54 times, Ibn Salām twice).

**Repaired on `main`:** «سفيان» 1,980 of 2,227 marks, «نافع» 660 of 670, «أيوب» 520 of 544, «الأسود» 351 of 362, «الحكم» 221 of 236. **Hardly repaired:** «يعقوب» (353 of 431 still on the same wrong row), «ابن علية» (100 of 116),
«سويد» (72 of 83), «محمد» (226 of 475), «يحيى» (455 of 1,269).

**How it was done.** Every heading in the table of `main` is the same as here, so the row numbers mean the same men. The rules of the older tables were applied to the chains of `main`; I read samples and the men before and after for every
group of twelve or more. For the rows they do not know, I judged the pairs with 20 links or more and wrote them into `namesakes_main.tsv`: large groups by the men beside them, small and mixed ones link by link. Then I read 90 of the wrong links at
random: all 90 are wrong, and in one the man named as meant was not the right one (Yaḥyā from Rishdīn is Ibn Ghaylān; corrected). That is the same reader twice, not a second reader. A mark was compared where the same name stands beside
the same man in a ḥadīth with the same printed number.

**Of the rest** 56,502 links are right, 542 go to a second row of the right man (al-Aʿmash 2296, Hāshim 10912, Yaḥyā al-Anṣārī 10949, Sharīk 10207, Zakariyyā 10130, al-Awzāʿī 8221, Yazīd b. Abī Ziyād 9826) and 261 are open. The big right groups were judged by their neighbours only.

**Not checked.** «أبيه» and other words for relatives are left out. So are 720 one-word names
that no table lists, with 64,485 links: «شعبة», «مالك», «قتادة», «جرير». Most of them have one usual man. B47 is to look at them. Nothing was rescored, so I cannot say how much a score would change.

```
python tools/chain_reader/namesakes_main.py --work DIR --here DIR2/written_names.jsonl --write
```

`DIR` comes from `tools/chain_reader/main_names.py`, `DIR2` from `tools/audits/written_names.py`. Verdicts: `namesakes_main.tsv`; links: `namesakes_main_units.jsonl` (chain, place, written name, row, likely row; positions are those of `main`);
counts: `namesakes_main.json`. `namesakes_main_marks.jsonl` has the fate of each of the 10,800 marks (chain, place, written name, fate, row and verdict on `main`; positions are those of this branch);
the Explorer shows it under the mark (A28), except where a link was not compared or not judged, and at 6 links on the same row that the check on `main` does not call wrong. Test: `tests/test_namesakes_main.py`.

## For Pax

1. **Should the binder get a list of by-names?** Ten names repair 6,886 links, and it is the safest of the four checks. The table in B18 gives more names; «الأنصاري» and «الماجشون» need the neighbour too.
2. **Rows 3482 and the like:** relink their Taqrib entries before the next fit?
3. **Should the binder split joined names** («يحيى ومحمد بن جعفر») before it looks for a row (B45)? 185 of 223 such links were wrong. The same happens in names outside these tables, which were not counted.
4. **Should the binder get a table of Aḥmad's own teachers** (B33)? Eight one-word names as the first man of a chain in the Musnad repair 2,037 links on `main`. A dropped student must be ruled out first: nine of the 405 «سفيان».

## Not checked

- How much the scores would change. That needs new chains and a rescore.
- What is still missed: 50 of the 71 wrong links in the hand-read chains, such as «سفيان» (since read in B32), «أبو اليمان» and «أبو الوليد».
- A wrong man as the collector's own teacher: only the neighbour check looks at the first link (241 found).
- Whether the 468 rows with doubtful dates each hold another man's entry. I looked at about 30.
- The likely rows outside Bukhari.

## Files

| File | Content |
|---|---|
| `namesake_bindings.tsv` | 653 pairs of written name and wrong row, with counts per book, the checks and the likely row |
| `namesake_bindings_units.jsonl` | the links of each of the 9,157 hadiths: chain, place, written name, likely row, checks. No link is also in B10's file |
| `namesake_bindings.json` | all counts |

## Reproduce

```
python tools/audits/written_names.py --work DIR --workers 12
python tools/audits/namesake_bindings.py DIR/written_names.jsonl --write --gold dev dev2 --d5 --sample 70 --seed 99
```

The first step needs numpy and scipy and takes about 4 minutes; the second takes about 30 seconds. Test: `tests/test_namesake_bindings.py`.
