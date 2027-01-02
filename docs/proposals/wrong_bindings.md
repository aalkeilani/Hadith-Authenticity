# B10: links that go to the wrong man

Task B10, 2026-12-26. Report only: nothing in `data/` or `engine/` changed, and no hadith was rescored.

A chain is a list of names in the text. The engine links each name to a row of the narrator table, and the score uses that row. This audit asks
of every link in all eleven books: can the written name be the name of that row's man?

## Answer

1. **One link in five goes to a man the written name cannot be:** 65,207 of 325,394 (20.0%).
2. **59% of the scores rest on at least one such link:** 36,063 of 60,842 scored hadiths.
3. **The true number is higher.** The check sees only names that do not fit. In 119 Bukhari hadiths read by hand, it found 81 of 177 wrong links.
4. **A few rows cause much of it.** 15 rows take 23,166 of the wrong links (36%).
5. **Mālik is never linked to himself in the Muwaṭṭaʾ.** He is linked to Yaḥyā b. Saʿīd in 1,108 chains and to Anas b. Mālik in 759 (and to a third man in 5). This touches
   1,398 of its 1,403 scores.

I did not measure how much any score would change.

## By book

| Book | Links | Wrong | First link | Middle | Last | Scored hadiths with a wrong link |
|---|---|---|---|---|---|---|
| Bukhari | 29,147 | 22.3% | 10.6% | 26.7% | 24.0% | 3,733 of 5,834 (64%) |
| Muslim | 14,797 | 24.5% | 29.9% | 22.2% | 22.2% | 2,009 of 3,649 (55%) |
| Abū Dāwūd | 22,450 | 18.3% | 14.9% | 18.4% | 21.9% | 2,251 of 4,045 (56%) |
| Tirmidhī | 20,323 | 13.9% | 7.7% | 14.5% | 18.7% | 1,696 of 3,603 (47%) |
| Nasāʾī | 29,487 | 19.4% | 5.7% | 21.8% | 27.3% | 2,904 of 4,588 (63%) |
| Ibn Mājah | 19,324 | 11.5% | 6.4% | 11.8% | 16.5% | 1,501 of 3,758 (40%) |
| Muwaṭṭaʾ | 5,525 | 44.6% | 99.7% | 20.7% | 10.0% | 1,398 of 1,403 (99.6%) |
| Dārimī | 16,851 | 15.0% | 6.3% | 17.7% | 16.9% | 1,662 of 3,196 (52%) |
| Ibn Khuzayma | 23,409 | 14.0% | 7.8% | 15.9% | 13.9% | 1,374 of 2,455 (56%) |
| Ibn Ḥibbān | 47,046 | 24.8% | 78.3% | 14.4% | 14.1% | 5,550 of 6,312 (88%) |
| Aḥmad | 97,035 | 20.9% | 18.5% | 20.9% | 23.3% | 11,985 of 21,999 (54%) |

«First» is the collector's own teacher, «last» the man nearest the Prophet. Ibn Ḥibbān's first links fail because most of his teachers lived too late
to be in the table. His teacher al-Ḥasan b. Sufyān, for example, is linked to ʿImrān b. ʿUyayna 808 times.

## How it goes wrong

| The written name in the wrong row | Links | Example |
|---|---|---|
| is an ancestor's | 37,667 | «شعبة» → Ibrāhīm b. Ṭahmān **b. Shuʿba** |
| is not there | 12,245 | «الحسن بن سفيان» → ʿImrān b. ʿUyayna, Abū **l-Ḥasan**, brother of **Sufyān** |
| fits, but the father does not | 6,735 | «أحمد بن علي بن المثنى» → Aḥmad **b. Ḥarb** |
| is another person's (brother, patron, son) | 4,910 | «سفيان» → Muḥammad b. ʿUyayna, **brother of Sufyān** |
| comes later in the entry | 3,650 | «الأعمش» → al-Firyābī, whose entry says he met him |

The rows that take the most wrong links:

| Row | Man | Wrong links | Mostly written |
|---|---|---|---|
| 212 | Ibrāhīm b. Ṭahmān b. Shuʿba | 4,249 | شعبة |
| 6241 | Yaḥyā b. Saʿīd al-Anṣārī (**Mālik** is a distant ancestor) | 3,552 | مالك |
| 2573 | ʿAbd Allāh, Abū Mūsā al-Hamdānī (no father given) | 2,110 | any «عبد الله بن …» |
| 8871 | Saʿīd b. Manṣūr b. Shuʿba | 1,682 | شعبة |
| 9437 | al-Zuhrī | 1,571 | عبيد الله، عبد الله |
| 407 | Isrāʾīl b. Yūnus | 1,569 | يونس |
| 8990 | Shuʿayb b. al-Layth | 1,557 | الليث |
| 574 | Anas b. Mālik | 1,205 | مالك |

## Which row would be right

For 18,577 wrong links (28%) exactly one row can be meant, either by the name alone (6,531) or because only one such man is a known teacher or student of
his neighbours in the chain (12,046). For 35,084 several men fit, and for 11,546 no row fits. The column `likely_uid` in the table gives the proposal.
**It is a proposal, not a correction:** against the hand-read chains 29 of 34 were right.

## How sure is this

- **The written names are exact.** The stored files keep only row numbers. I ran the engine's own binder again on every hadith of the eleven books. It gave
  the stored rows every time, so each name is paired with the row it was really given.
- **Against the hand-read Bukhari chains** (Claude's drafts, not checked by a person): 45 links were flagged in the development half and 36 in the held-out
  half, and all 81 are wrong. I tuned on the development half only. No right link was flagged, out of 266.
- **What it misses:** 93 links in the same chains go to another row whose name also fits, such as «سفيان» (al-Thawrī or Ibn ʿUyayna). Some of these are a second
  row for the same man, such as Ādam b. Abī Iyās.
- **60 random flagged links, read one by one:** none of the rows is the man written. In two of the 60 the words name nobody («two brothers from the Anṣār»).
- D4 counted 2,857 wrong last links in four books. Here the same books give 2,435. The 282 chains that hold only Mālik now count as first links. The rest
  comes from cleaner names: «الليث» and «ليث» are one name here, and two men joined by «و» are wrong only if neither fits.

## Files

| File | Content |
|---|---|
| `wrong_bindings.tsv` | 9,528 pairs of written name and wrong row, the most frequent first, with counts per book and the likely row |
| `wrong_bindings_units.jsonl` | the wrong links of each of the 43,047 hadiths: chain, place, written name, likely row |
| `wrong_bindings.json` | all counts |
| `unnamed_entries.tsv` | the 43 links read for the correction below, with a verdict and a reason for each |

## Correction (B17, 2026-12-28): entries for people who are not named

The biographies end with entries for people a narrator leaves unnamed, such as «Nāfiʿ, from the wife of Ibn ʿUmar: she is Ṣafiyya bt. Abī ʿUbayd». They are rows 8140–8330
and 11008–11046, and one row often holds ten of them. This audit compared the written name with the man the row opens with, so it called «Nāfiʿ from Ṣafiyya bt. Abī ʿUbayd»
wrong, although the row has an entry for her.

579 links to these rows carried a mark. In 43 of them a part of the row opens with a name of the man before. I read all 43. **21 marks were false and are taken back**
(20 hadiths); the other 22 stay. The numbers above are corrected. 6 hadiths have no wrong link in their score any more by this audit.

| Text | Links | Row | Own entry |
|---|---|---|---|
| Nāfiʿ, from Ṣafiyya bt. Abī ʿUbayd | 12 | 11042 | 8407 |
| al-Walīd b. Jumayʿ, from Laylā bt. Mālik | 2 | 11044 | none but this one |
| Sulaymān b. ʿAmr b. al-Aḥwaṣ, from Umm Jundab | 1 | 8187 | 8495 |
| Yaḥyā b. al-Ḥuṣayn, from his grandmother Umm al-Ḥuṣayn | 1 | 8286 | 8503 |
| Ḥumayd b. ʿAbd al-Raḥmān, from Umm Kulthūm bt. ʿUqba | 1 | 11011 | 8543 |
| Ḥumayd b. ʿAbd al-Raḥmān al-Ḥimyarī, from three sons of Saʿd | 1 | 11011 | none: they are not named |
| Abū l-Muthannā, from the nephew of ʿUbāda | 1 | 8307 | probably 6538 |
| al-Nuʿmān b. Sālim, from Aws | 1 | 8276 | 583 to 586; they do not agree which Aws he is |
| Saʿīd b. Abī ʿArūba, from Qatāda | 1 | 11014 | 2398 |

**«Not false» does not mean «good».** For 17 of the 21 links the person has an entry of their own (for one of these it is only probable), and that would be the better row: the shared row mixes up
to ten people. For Umm Kulthūm and Qatāda the shared row also speaks of another report.

Marks that stay on purpose:

- The man himself, whom a part of the row opens with (Manṣūr b. Ṣafiyya, Nāfiʿ, Ḥumayd b. ʿAbd al-Raḥmān b. ʿAwf): the row stands for the people he does not name, not for him.
- A person the row does name, but as the unnamed teacher of someone else: Abū Thumāma (row 8179, 2 links), Jābir al-Juʿfī (3) and Qatāda (6) in row 11014.

**Found on the way, not corrected:** the check misses the opposite mistake. 1,215 links to these rows carry no mark, and 828 of them go to row 11018, which opens with
ʿAṭāʾ b. Yasār: about 400 are written «ʿAṭāʾ b. Yasār» and about as many «Abū Hurayra». Both have their own rows. 976 scored hadiths use one of the 1,215. B22 read them: see below.

## Follow-up (B22, 2026-12-29): the opposite mistake

B17 left open 1,215 links that go to such an entry and carry no mark. All pairs of name and row are now judged (1,193 links; the other 22 are B17's 21 and one that B18 marked).

| Verdict | Links | Example |
|---|---|---|
| The row opens with this person, but is about the people he does not name | 602 | «ʿAṭāʾ b. Yasār» → row 11018; his own row is 3836 |
| The row is someone else | 503 | «Abū Hurayra» → row 11018; his own row is 7302 |
| Another person of that name | 31 | «Yaḥyā b. Saʿīd» al-Qaṭṭān → row 8285, which opens with al-Anṣārī |
| The words name nobody, or a relative | 13 | «a man from Kināna» |
| **Wrong, now marked** | **1,149** | on 1,068 hadiths; 1,129 with the row that is likely meant |
| The row is the entry for this person | 16 | «a man of Egypt» behind ʿAṭāʾ b. Yasār |
| The row opens with this person, and the table has no row of his own for him | 25 | Ḥumayd b. ʿAbd al-Raḥmān b. ʿAwf (16), Hunayda b. Khālid (7), Ḥarb b. ʿUbayd Allāh (2) |
| Not clear | 3 | «a client of Asmāʾ» |

**930 stored scores use one of the 1,149.** With the earlier audits, 40,439 of 60,842 scored hadiths rest on at least one marked link (before 40,178).

| Row | Wrong links | Mostly |
|---|---|---|
| 11018 | 825 | ʿAṭāʾ b. Yasār (414), Abū Hurayra (405) |
| 8211 | 68 | ʿAbd Allāh b. Shaqīq (66) |
| 8285 | 55 | four men called Yaḥyā (50) |
| 11040 | 42 | ʿUbayd Allāh b. ʿAbd Allāh b. ʿUtba |

**These rows have verdicts and values of their own.** Rows 8285 and 11040 both hold al-Bukhārī's «munkar al-ḥadīth», which cannot be meant for Yaḥyā b. Saʿīd or ʿUbayd Allāh b. ʿAbd Allāh. Row 11018 has
memory 0.42, ʿAṭāʾ's own row 1.37. I did not work out what the scores would be with the right rows.

How it was read: each group of up to 65 links was read link by link. For the three biggest groups the name leaves no choice; there I read a sample of 14 and the men who stand before.
The verdicts are one reader's (Claude's). Where one man has two rows, the choice between them is a convention: Yaḥyā b. Saʿīd al-Anṣārī 6241 (not 10949), ʿAṭāʾ b. Abī Rabāḥ 10544 (not 9811).

The Explorer marks the 1,149 links. The other 44, and B17's 21, get a note instead: the row is a shared entry, with the person's own row where there is one.

Files: `unnamed_rows.tsv` (the verdicts), `unnamed_rows.json`, `unnamed_rows_units.jsonl` (marks), `unnamed_rows_notes.jsonl` (notes). Tool: `tools/audits/unnamed_rows.py`.

## Names that fit only through the grandfather (B38, 2027-01-01)

The check above lets «أحمد بن منيع» pass for Aḥmad b. al-Azhar **b. Manīʿ**, because people are often called after a grandfather: Aḥmad b. Ḥanbal is Aḥmad b. Muḥammad b. Ḥanbal.
This follow-up asks how often that is what happened, and how often another man is meant whose father really is Manīʿ.

**Nearly always another man is meant.** 4,576 links without a mark fit their row only through a later ancestor. For 3,174 of them another row opens with the same name and has that
father (511 pairs of name and row). I judged the 241 pairs with two links or more, 2,904 links:

| Verdict | Links |
|---|---|
| another man («namesake») | 2,612 |
| the row's man, called after his grandfather («right») | 286 |
| open | 6 |

The 2,612 stand on 2,422 hadiths, 2,018 of them scored. 2,480 name the man who is meant. 44,751 of the 60,842 scored hadiths now rest on at least one marked link (44,173 without B38; counted again in B44). Since B42 (2027-01-02) seven of these marks stand in B42's table, so 2,605 on 2,417 hadiths are left here, and 44,858 scored hadiths rest on a marked link.
B43 (below) judged the rest: 2,964 wrong links on 2,751 hadiths in all.
In 1,159 of the 2,018 the wrong man was the chain's low point, the link the score depends on most.

| Written | Bound to | Meant | Links |
|---|---|---|---|
| علي بن محمد | 3909, ʿAlī b. Ḥarb b. Muḥammad | Ibn Māja's teacher al-Ṭanāfisī (3987) | 269 |
| أحمد بن منيع | 44, Aḥmad b. al-Azhar b. Manīʿ | al-Tirmidhī's teacher al-Baghawī (143) | 234 |
| محمد بن المثنى | 5006 and 10684 | al-ʿAnazī (5168) | 199 |
| عبد الله بن محمد | 9085, Aḥmad b. Ḥanbal's son, d. 290 | Bukhari's teacher al-Musnadī (3076), others | 105 |
| عبيد الله بن عمر | 3631, ʿUbayd Allāh b. Muḥammad b. Ḥafṣ b. ʿUmar | al-ʿUmarī (3623), from Nāfiʿ | 104 |
| إسماعيل بن جعفر | 459, grandson of Jaʿfar b. Abī Ṭālib | Ibn Abī Kathīr (9913) | 75 |
| عبد العزيز بن عبد الله | 3478, ʿAbd al-ʿAzīz b. Abān | Bukhari's teacher al-Uwaysī (9768) | 39 |
| سعيد بن جبير | 2096, his great-grandson's line | Saʿīd b. Jubayr himself (8832) | 38 |

**Row 3478 matters most for the scores:** ʿAbd al-ʿAzīz b. Abān has honesty −2.06 and memory −0.68, al-Uwaysī 0.25 and 0.33. 36 links to al-Uwaysī carry the values of a man accused of lying. I did not rescore anything.

**What is right.** Aḥmad b. Ḥanbal (218 links), Muḥammad b. Abī Yaʿqūb, Abū Bakr b. Ḥazm and a few more. Bukhari's own «محمد بن عبد الله» and «محمد بن خالد» are al-Dhuhlī (9452) in seven
places: al-Mizzī says so in the entries of both names. The same words mean al-Anṣārī (5006) where the chain goes on with his father.

### How sure is this

- The verdicts are one reader's (Claude's), from the names before and after. The common pairs were judged by their neighbours as a group, the mixed ones link by link. 60 random verdicts were read again; all stand.
- A test that had no part in the judging: every proposed row opens with the written name and has the written father (two are spelled otherwise). Of the 2,480, the stored row is two generations too late, or
  six too early, for a neighbour in 165 cases, the proposed row in 92. I went through the 45 commonest kinds of the 92: what does not fit there is the neighbour, mostly two chains read as one.
- «علي بن محمد» from Wakīʿ could in a few places be Ibn Māja's other teacher of that name, Ibn Abī al-Khaṣīb (3988), who heard Wakīʿ too. Bare, the name is given to al-Ṭanāfisī throughout.
- 132 marks name nobody: Ibn Ḥibbān's and Ibn Khuzayma's own teachers have no row, and Aḥmad b. Sinān al-Qaṭṭān (25 links) has none that opens with his name; his biography stands in row 80 behind another heading.
- Left then: 232 pairs with one link each, and the 1,386 links for which no other row has that father. They follow in the next section.
- `main` was not checked for these links.

### The rest (B43, 2027-01-02)

**Every name that fits only through a later ancestor is now judged.** That is 1,618 more links:

| Verdict | One link each, another row has the father (232) | No other row has the father (1,386) |
|---|---|---|
| another man («namesake», or «name» where the row's man has another first name) | 199 | 160 |
| the row's man, called after his grandfather | 28 | 1,214 |
| open | 5 | 12 |

So 359 more links are wrong, and 223 of these marks name the man who is meant. With B38: 2,964 wrong links on 2,751 hadiths, 2,286 of them scored; 44,926 of the 60,842 scored hadiths rest on a marked link (44,858 before).

- **Where no other row has the father, the row is right seven times in eight.** Yaḥyā b. Bukayr (181), Yazīd b. Mawhib (114), ʿĀṣim b. Abī al-Najūd, Bukayr b. al-Ashajj, Saʿīd b. ʿUfayr and Yazīd b. al-Hād are simply known by these names.
  The rule for the binder («prefer the row whose father is the written one») would do them no harm, since there is no such row.
- **The wrong ones there are mostly people without a row**, whom the binder gave to a stranger: al-Dārimī's teacher Yaḥyā b. Bisṭām went to Yaḥyā b. Maʿīn (12 links), Ibn Ḥibbān's teacher Muḥammad b. al-Musayyab al-Arghiyānī to Muḥammad b. Isḥāq al-Musayyabī (12),
  Aḥmad b. Asad to Aḥmad b. Ḥanbal (4).
- **«His father X», «my brother X»** and the like went to the son or a descendant of X 25 times: «أبيه سعد بن إبراهيم» to his son Ibrāhīm (200), «أبي عثمان بن عفان» to a great-grandson (2052).
- **Slips of the printed text:** «عمر بن مرة» (Muslim, position 980) is ʿAmr b. Murra, «عمر بن الحارث» is ʿAmr b. al-Ḥārith, «مسلم بن سعيد» (Ibn Māja, position 655) is Mustalim, «محمد بن بشير» (Abū Dāwūd, position 3098) is Ibn Bishr.
- **Ibn Khuzayma settles one himself** (position 858): «عبد الله بن يزيد الأزدي» is «ابن إدريس بن يزيد, traced to his grandfather», that is ʿAbd Allāh b. Idrīs (9086).

Open, 17 links: ʿAbd Allāh b. Wadīʿa (8; row 10373 reads «b. Yazīd b. Wadīʿa», and the man al-Mizzī describes has no row that opens with his name), Bukhari's «علي بن إبراهيم» (position 4669: al-Mizzī names three men, one of them the row's), Bukhari's «محمد بن عبد الله»
from Muḥammad b. Sābiq (position 6454), and seven more.

How sure: all 232 pairs of the first group and all 325 of the second were seen with their neighbours and the row; the text or al-Mizzī's entry was read for about 110 of them. In the large pairs of the second group two sample chains and the count of neighbours known to
the biographies were read, not each link. 60 random links judged right were read again; all stand. It is the same reader both times. Every verdict was then held against the death years and generations of the neighbours: nothing there speaks against one.
136 of the new marks name nobody. Aḥmad b. Sinān al-Qaṭṭān still has no row of his own: that waits for Pax's word on row 80.

### The draft chains of Bukhari

`bukhari_gold_dev.jsonl` gave row 3315 for «عثمان بن عمر» in hadith 876 (position 827). K2 had doubted it. It is now 3771. The marks of all audits were compared with both development files: no other row
there is called wrong. The **held-out** file has the same slip in hadith 4464; I left it alone, since that file is not to be tuned on. It is Pax's or the owner's to correct.

Files: `skipped_father.tsv` (the verdicts), `skipped_father.json`, `skipped_father_units.jsonl` (marks). Tool: `tools/audits/skipped_father.py`. Test: `tests/test_skipped_father.py`.

## For Pax

0. **Should the binder leave rows 8141–8316, 11010–11020 and 11029–11046 out?** They are no person's own entry, and the wrong links to them outnumber the right ones by far (B17, B22). Why the table lacks Ḥumayd b. ʿAbd al-Raḥmān b. ʿAwf, a main teacher of al-Zuhrī, should be looked at as well.
1. **Should the binder use this check?** It would refuse a row whose own name does not fit. The binder now gives points for any word found in a heading, and
   that is why descendants win.
   It should also prefer a row whose father is the written one to a row whose grandfather is: 2,804 of 3,129 such links are wrong where another row has that father (B38, B43).
2. **Ten or so rows are worth fixing first:** the table above, and Mālik as the first link of the Muwaṭṭaʾ (row 9459, as `item6_fusion.py` says it intends).

## Not checked

- How much the scores would change. That needs new chains and a rescore.
- Links whose name fits but whose man is wrong, beyond the 119 Bukhari hadiths.
- 10,769 links that cannot be compared («أبيه», unnamed men, rows without a kunya, broken headings), 15,400 names the engine left unlinked, and 160 of
  Aḥmad's that were taken from the section heading.
- The likely rows outside Bukhari. There was no second reader.

## Reproduce

```
python tools/audits/written_names.py --work DIR --workers 12
python tools/audits/wrong_bindings.py DIR/written_names.jsonl --write --gold dev dev2 --sample 60
python tools/audits/unnamed_entries.py DIR/written_names.jsonl
python tools/audits/unnamed_rows.py DIR/written_names.jsonl --write
python tools/audits/skipped_father.py DIR/written_names.jsonl --write
```

The first step needs numpy and scipy and takes about 4 minutes; the second takes about 20 seconds. The third checks the table of the correction. Tests: `tests/test_wrong_bindings.py`, `tests/test_unnamed_entries.py`.
