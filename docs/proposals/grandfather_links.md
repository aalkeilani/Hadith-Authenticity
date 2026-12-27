# B14: links behind «his grandfather» and «his grandmother»

Task B14, 2026-12-27. Report only: nothing in `data/` or `engine/` changed, and no hadith was rescored.

The engine has one rule for «جده», «جدي», «جدته» and «جدها»: take the father of the man named just before (`resolve_father`, `engine/fusion_v49e10.py`
line 372). In «X from his father from his grandfather» that is right, because the man just before is X's father. Everywhere else it gives the father
instead of the grandfather, and a grandmother can only become a man.

## Answer

1. **Behind anyone but «his father», every link is wrong: 14 of 14**, read one by one. That includes both grandmothers.
2. **Behind «his father», 112 of 114 links follow the lineage in the rows.** The other 2 have the wrong man at the head of the chain, so all three generations are wrong.
3. **64 of those 112 are ʿAmr b. Shuʿayb.** The engine takes his grandfather to be Muḥammad. Most critics quoted in the Tahdhīb take him to be
   ʿAbd Allāh b. ʿAmr, the Companion. That is a question for Pax, not a fault I can call.
4. **Found on the way, and larger: 455 hadiths lose the grandfather altogether.** The text says «from his father from his grandfather», but the stored chain stops at the
   father. 250 of them are ʿAmr b. Shuʿayb.

With the men before them, 23 links on 16 hadiths are wrong; 15 of these hadiths have a stored score that uses one. B10 marks one of the 23 already. I did not
measure how much any score would change.

## (a) and (b): the 14 links, all wrong

Positions are the Explorer's (`#/hadith/<book>/@<position>`).

| Hadith | Text | The row is | Meant is |
|---|---|---|---|
| muslim @1186 | ʿAbd Allāh b. ʿĪsā from his grandfather | his father ʿĪsā | ʿAbd al-Raḥmān b. Abī Laylā (3401) |
| ahmad @4468 | Abū Bakr b. ʿUbayd Allāh from his grandfather | his father ʿUbayd Allāh | Ibn ʿUmar (3482) |
| ahmad @15375 | Zayd b. Sallām from his grandfather | his father Sallām | Abū Sallām Mamṭūr (5669) |
| ibnmajah @1634, @2430, @3298 | ʿAbd Allāh b. Saʿīd from his grandfather, from Abū Hurayra | Saʿīd b. Abī Hind | Abū Saʿīd al-Maqburī (9327); ʿAbd Allāh b. Saʿīd himself should be 2891, not 2893 |
| ibn_hibban @386 | al-Ḥusayn b. Saʿīd, son of ʿAlī b. al-Ḥusayn b. Wāqid's daughter: «my grandfather» | Ḥasan b. Ḥasan b. ʿAlī | his mother's father, ʿAlī b. al-Ḥusayn b. Wāqid (3921) |
| bukhari @4889 | Ḥajjāj b. Abī Manīʿ from his grandfather, from al-Zuhrī | ʿUrwa b. al-Zubayr | ʿUbayd Allāh b. Abī Ziyād (3603). A second isnad was read as part of the first |
| ahmad @19113 | al-Rabīʿ b. Anas from his grandfather | Anas b. Mālik | Zayd or Ziyād, his two grandfathers (1961, 1914) |
| nasai @4843 | ʿAmr b. Shuʿayb «from his father. From his grandfather» | his father | see (c). The reader lost «his father» |
| ibnmajah @961 | ʿAdī b. Thābit «from his father … from his grandfather» | another Thābit | not settled: the critics give several names. The reader lost «his father» |
| ahmad @20348 | «from his grandfather, who is Jābir b. Samura» | ʿAbd al-Raḥmān b. Ṣayfī | Jābir b. Samura (834). Looked up as a name; B10 marks it |
| muwatta @398 | Ibn Bujayd from his **grandmother** | Muḥammad b. ʿAmr b. Ḥazm | Umm Bujayd (8489) |
| ibn_hibban @5496 | «from a **grandmother** of his called Kabsha» | Abū ʿAmra, a man | Kabsha; I found no row that is certainly hers |

**The two behind «his father»:** nasai @1696 and ahmad @3211, «Muḥammad b. ʿAlī from his father from his grandfather» about the Prophet's night prayer. The
engine has al-Bāqir, his father and al-Ḥusayn. The same report from the same Ḥabīb b. Abī Thābit names him in full in nasai @1697, abudawud @55 and @1325, muslim @1121 and
ibn_khuzayma @643: Muḥammad b. ʿAlī b. ʿAbd Allāh b. ʿAbbās. So the three men are rows 5099, 3961 and Ibn ʿAbbās (9106).

**Three more were set by a section heading**, not by this rule. ahmad @981: a grandmother became ʿAlī. ahmad @1432 and @1450: Saʿd b. Abī Waqqāṣ became al-Zubayr;
the corrected page order (R13) takes al-Zubayr away and leaves the link open.

## (c) Who is ʿAmr b. Shuʿayb's grandfather?

He is ʿAmr b. Shuʿayb b. Muḥammad b. ʿAbd Allāh b. ʿAmr b. al-ʿĀṣ. In «from his father from his grandfather», «his» can point to ʿAmr (then it is Muḥammad, a Successor, and the
report is broken) or to his father Shuʿayb (then it is ʿAbd Allāh, the Companion).

**What the engine does.** All 64 links go to Muḥammad (row 5001), and for 53 the chain ends there. 51 scored hadiths use the link.

**What the critics say**, as quoted in the Tahdhīb al-Kamāl and its editor's notes (`data/artifacts/tahdhib_pages.jsonl`, volume/page) and the Mīzān:

| View | Who |
|---|---|
| Shuʿayb heard from ʿAbd Allāh | al-Bukhārī, Abū Dāwūd (12/535), Ibn al-Madīnī (22/75), Aḥmad b. Saʿīd al-Dārimī, Abū Bakr al-Naysābūrī, al-Dāraquṭnī (22/73) |
| «his grandfather» **means** ʿAbd Allāh | Ibn Saʿd, in so many words (12/535). Al-Mizzī: no one says that Shuʿayb narrates from Muḥammad; the isnad is sound and connected (12/536) |
| Shuʿayb from Muḥammad is not known to be sound | al-Dhahabī in the Mīzān, who adds that ʿAbd Allāh brought Shuʿayb up |
| Not settled unless he is named | al-Dāraquṭnī: he has three grandfathers, and it is sound when he makes clear that it is ʿAbd Allāh (22/73). Ibn al-Qaṭṭān and Ibn al-Jawzī likewise (22/75-76) |
| Broken either way | Ibn Ḥibbān: Shuʿayb never met ʿAbd Allāh, and Muḥammad was no Companion (22/74). Al-Dāraquṭnī calls this a mistake (22/75) |
| Muḥammad, in one report | Ibn Ḥajar, for «I went round the Kaʿba with ʿAbd Allāh b. ʿAmr» (Ibn Mājah), where the speaker cannot be ʿAbd Allāh (25/516) |

**What the books show.**

- In 9 more links the text itself says «his grandfather ʿAbd Allāh b. ʿAmr». None goes to him: they go to Shuʿayb, to Khaythama b. ʿAbd al-Raḥmān and to others who share a word.
  In 11 others «ʿAbd Allāh b. ʿAmr» stands there without «his grandfather».
- Of the 20 links in Aḥmad, 7 are on hadiths whose section heading R13 corrected: all 7 are in the Musnad of ʿAbd Allāh b. ʿAmr. I did not check the headings of the other 13.

## The chains that stop too early

In 455 hadiths of seven books a stored chain ends at «his father», and the text goes straight on with «from his grandfather».

| Book | Hadiths | ʿAmr b. Shuʿayb | With a stored score |
|---|---|---|---|
| Bukhari | 11 | 0 | 5 |
| Muslim | 5 | 0 | 3 |
| Abū Dāwūd | 70 | 36 | 40 |
| Tirmidhī | 44 | 16 | 28 |
| Nasāʾī | 29 | 22 | 24 |
| Ibn Mājah | 74 | 37 | 49 |
| Aḥmad | 222 | 139 | 160 |
| **Total** | **455** | **250** | **309** |

- The four other books have none; another reader cut their chains.
- **206 come from one rule.** The reader stops once «رسول الله» or «ﷺ» comes within 30 characters after a name (`extract_all_chains`, line 83). In «عن أبيه، عن
  جده، قال: قال رسول الله» it therefore stops one name too soon.
- In the other 249 the word runs into the sentence («عن جده: أن رجلا أتى …»), and the reader does not see where the name ends. I did not trace each of them.
- The rule cannot know which word it cuts, so it must drop other short last names as well («عن ابن عمر، عن النبي ﷺ»). K5 saw that Bukhari's stored chains lack
  the Companion. How often this happens in all books is not measured: queued as B16.
- I read 40 of the 455: 39 are as described, and one (tirmidhi @77) is a remark about another hadith.

## For Pax

1. **Should «his grandfather» behind ʿAmr b. Shuʿayb and his father go to ʿAbd Allāh b. ʿAmr (row 9717)?** I would say yes, except where the text speaks of ʿAbd Allāh as someone
   else. Al-Mizzī, Ibn Saʿd and Aḥmad's own arrangement point there, and the engine now chooses the reading that breaks the isnad. The other way is to
   leave the link open. The answer also decides 250 hadiths, once their chains no longer stop at the father.
2. **Should the rule look two men back when the man before is not written «his father»?** It would then take the father's father. That gives the right man in at most a few of the 14, so leaving the link open is
   safer. «جدته» and «جدة» should never go to a man.
3. **Should the reader's 30-character stop go?** It should at least take the next «عن …» before it stops.

## Not checked

- How much the scores would change.
- The 112 links behind «his father» were checked by their three rows, not by reading each text. «ʿAbd Allāh b. Abī Bakr from his father from his grandfather» (2 links) goes to
  Muḥammad b. ʿAmr b. Ḥazm, which is the literal reading; the letter it quotes was sent to ʿAmr b. Ḥazm.
- 171 such words have no row at all. An open link is not wrong, and I did not look for the men.
- Words with more text behind them («جده رافع بن خديج», «جده: أن رجلا») are looked up as names. Many go wrong; those belong to B15.
- There was no second reader. The critics' words were taken from the two works above, not from their own books.

## Files

| File | Content |
|---|---|
| `grandfather_links.json` | all counts, the 14 links with the reason, the nine named grandfathers |
| `grandfather_links_units.jsonl` | the 22 wrong links that no earlier file marks, with the likely row where one is known; the Explorer marks them (A13) |

## Reproduce

```
python tools/audits/written_names.py --work DIR --workers 12
python tools/audits/grandfather_links.py DIR/written_names.jsonl --texts DIR --write
```

The first step needs numpy and scipy and takes about 5 minutes; the second takes about 10 seconds. Tests: `tests/test_grandfather_links.py`.
