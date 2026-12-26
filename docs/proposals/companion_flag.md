# B7: is the Companion flag right?

Task B7, 2026-12-24; verdicts corrected in task B9, 2026-12-26 (see «Correction»). The narrator table marks 1,163 of its 11,047 rows as Companions of the
Prophet (`is_sahabi`), and the engine treats those rows differently when it scores a chain.
This report checks the flag in both directions, finds what set it, and counts the chains that
depend on it. Nothing in `data/` or `engine/` changed, and no hadith was rescored.

## Answer

1. **The flag is wrong for at least 412 of the 1,163 rows (35%).** 274 are later narrators and
   138 are not people at all (lists of nicknames, cross-references).
2. **At least 237 Companions do not have it.** Among them are ʿUmar, ʿUthmān, Ibn ʿUmar,
   Abū Hurayra, Anas and Ibn Masʿūd.
3. **The wrong flags touch 5,173 of the 60,842 scored hadiths (8.5%).** In almost every case they
   make a narrator look a little better than he should. The usual size is about 7% on one link.
4. **For most real Companions the flag does not do what it was designed to do.** The high starting
   value never reaches 400 of the 510 correctly flagged rows, because they have no critics' verdicts.
   Correcting the flag alone would therefore not be enough (see «What the flag does»).

## Both sides

| Judged from the biographies | Flagged | Not flagged |
|---|---|---|
| Companion | 510 | **237** |
| disputed, or lived in the Prophet's time without clearly being a Companion | 54 | 162 |
| not a Companion | **274** | 6,502 |
| not a person | **138** | 806 |
| could not be decided | 186 | 2,141 |

37 rows that were merged into others are left out (one of them is flagged).

The most used narrators with a wrong flag:

| Row | Narrator | Hadiths where the flag counts |
|---|---|---|
| 9541 | Manṣūr b. al-Muʿtamir | 1,024 |
| 61 | Aḥmad b. Ḥarb al-Ṭāʾī | 445 |
| 5607 | Muʿallā b. Rāshid | 340 |
| 1493 | Khālid b. al-Ḥārith (d. 186) | 294 |
| 3543 | ʿAbd al-Malik b. ʿUmayr | 277 |
| 5837 | Nāfiʿ, client of Ibn ʿUmar (d. 117) | 220 |

Simāk b. Ḥarb (row 2298, 543 hadiths) belongs with them. My rule left him undecided, because no
Taqrīb entry is linked to him. The phrase that set his flag stands in his list of teachers.

The 186 undecided rows are mostly wrong flags too. For 118 of them the phrase that set the flag
stands in a list of teachers or students, or later. In a hand-read sample of 40 (of the 198 rows undecided before B9), three were Companions.

## What set the flag

| Origin | Flagged rows | Of these, Companions |
|---|---|---|
| a phrase such as «له صحبة» in the biography | 820 | 334 |
| a Taqrīb link to a first-generation man, still in place | 166 | 143 |
| a Taqrīb link that was later removed or replaced | 170 | 30 |
| not traced | 6 | 3 |

**The phrase search does not ask who the phrase is about.** `engine/extract13.py` (line 396) looks
for nine phrases in the first 2,000 letters of an entry. In 460 of the 820 cases the phrase stands
after the man's own introduction, in his lists of teachers and students or later. A typical case is
Ṣāliḥ b. Khawwāt: «he related from his father Khawwāt, who was a Companion». The son got the flag.

**The flag stays when its reason goes.** A Taqrīb link to a first-generation man sets the flag
(`pipeline_finalize.py` line 65, `taqrib_join5.py` line 251). When the link is later removed as
wrong, nothing clears the flag. The same script does this within one run: it links, sets the
flag, then removes the link (lines 145–146).

**Why Companions were missed:**

| | Rows |
|---|---|
| the text was searched, but none of the nine phrases occurs | 107 |
| the row was recovered later and set to «no» without a search | 67 |
| the row was built from the Taqrīb and set to «no» (`classb_build.py` line 86) | 63 |

The nine phrases leave out «لها صحبة», so they miss many women, and «صاحب رسول الله», which is how
al-Mizzī introduces Abū Hurayra and Anas.

## What the flag does

A score reads the flag only for a narrator **as a student**, on the link to the man he heard from. The
last man of a chain has no such link. So for a Companion who ends the chain the flag changes nothing.

| | Hadiths where a flagged row is only the last man | Hadiths where it is a student and the flag changes the link |
|---|---|---|
| flagged, Companion | 3,912 | 1,139 |
| flagged wrongly | 2,922 | **5,173** |
| Companion without the flag | 8,210 | 1,844 |

So the flag matters most where it is wrong.

It works in two ways:

- **The narrator has verdicts.** The fit starts him at 1.64 instead of 0, and holds him there more firmly.
- **He has none.** The engine then judges a narrator by his number of students (+0.25 for five or
  more, −0.45 for one or none). The flag switches that rule off and leaves him at 0. **The value 1.64 is
  not used.** The design meant a Companion's memory to be 0.95 on average; he gets 0.80.

Without the flag, the 166 wrongly flagged narrators who appear as students would change as follows:

- 162 would count for less and 4 for more.
- The middle change is −6.8% on that link; the largest is −41.6%.
- By book: Aḥmad 1,309 hadiths, Ibn Ḥibbān 1,017, Nasāʾī 618, Bukhari 520, Ibn Khuzayma 335,
  Tirmidhī 288, Dārimī 286, Abū Dāwūd 275, Ibn Mājah 249, Muslim 204, Muwaṭṭaʾ 72.

For the missing Companions the result is mixed. Turning the flag on would *lower* Anas, ʿUmar and
Abū Hurayra by 4.4% on that link, because they would lose the +0.25 and gain nothing.

One more effect: in Aḥmad's Musnad the engine fills an unnamed last man with the Companion of the
section, unless the man before him already counts as a Companion. A wrong flag stands in the way in
86 hadiths. Whether each gap would then be filled was not checked.

## For Pax

Suggestions only; none has been applied.

1. Replace the flag with one judged from each man's own introduction and his current Taqrīb entry.
   `companion_flag_rows.jsonl` lists every flagged row and every missed Companion with the evidence.
2. Clear the flag whenever the link that set it is removed.
3. Give Companions without verdicts the intended starting value. Do this together with 1, not after it.
4. The flagged rows were also part of the fit that set the critics' weights, so a corrected flag
   needs a new fit, not only new hop values.

## How rows were judged

Two texts were read, in this order: the Taqrīb entry, if it really is the same man (name and
generation), and the opening of his own entry in Tahdhīb al-Kamāl. A statement about a father, grandfather or
patron does not count. A death after 120 AH decides only when both texts are silent. Fifteen rows were
decided by hand: 13 Companions whose entries use no telling word (such as the first three caliphs) or were not matched to
their own entry, one later man (Kināna) and one disputed man (Kharasha b. al-Ḥurr).

Taqrīb *grades* were used only to tell a later narrator from a Companion, never to tune the engine.

I read 40 random rows from each of four groups in B7, before its last corrections to the rules and before B9:

| Group | Wrong of 40 |
|---|---|
| flagged, judged Companion | 0 |
| flagged, judged not a Companion | 1 (ʿUtba b. Ghazwān, linked to a namesake) |
| not flagged, judged Companion | 4 |
| flagged, undecided | 3 turned out to be Companions |

The rules were then corrected for ʿUtba and for three of the four in the third group.

## Correction (B9, 2026-12-26)

Task D3 found that some verdicts were wrong. The rules were repaired and 60 verdicts changed; all 60 were read.

| Before → now | Rows | Examples |
|---|---|---|
| not → Companion | 10 | ʿAbd al-Raḥmān b. Abī Bakr, ʿAbd Allāh b. Unays, Hishām b. Ḥakīm, Maʿqil b. Sinān, al-Nuʿmān b. Muqarrin |
| undecided → Companion | 4 | Abū Umāma al-Bāhilī, Ḥuwayṭib b. ʿAbd al-ʿUzzā |
| Companion → not | 3 | ʿAbd Allāh b. ʿUbayd b. ʿUmayr, Kināna, Mālik b. Mālik b. Juʿshum |
| Companion → disputed | 4 | Wāsiʿ b. Ḥabbān, Ḥuṣayn b. Miḥṣan, Kabsha bint Kaʿb, Kharasha b. al-Ḥurr |
| undecided → not | 36 | nearly all of them named ʿUbayd or sons of an ʿUbayd |
| other | 3 | |

What was wrong with the rules:

- «He erred who said ...» always counted as a denial. Now it counts only if the error is about Companionship, not about a date or a place.
- A row can hold entries of several men. Only the entry that carries his own name is read now.
- «ʿUbayd b. X» was read as one word, so these men were not found in the Taqrīb.
- A stored death year after 120 AH overruled a plain «he was a Companion». Some of these years are wrong.
- «Ibn Ḥibbān says he was a Companion» counted as the Taqrīb's own view. It now counts only if the Tahdhīb agrees.
- «Brother of Surāqa the Companion», and «client of Ṣafiyya, wife of the Prophet», counted for the wrong person.

## Relation to C4

C4 counted 279 flagged rows with an ordinary Taqrīb grade. That count trusted every link. ʿAlī was one
of the 279, because his row is linked to his son ʿUmar's entry. This report checks the link first.

## Run it again

```bash
python tools/audits/companion_flag.py --write
python tools/audits/companion_effect.py --write
```

Both need only Python and take seconds. The second one recomputes each narrator's value from the stored
parameters of the fit; for 5,663 of 5,664 narrators it returns the stored value to within 0.01. The
exception was not looked into. Numbers: `companion_flag.json`,
`companion_effect.json`. Test: `tests/test_companion_flag.py`.

## Not checked

- The rows were judged by rules, not read one by one. The 408 and the 237 are «at least»; a few
  single entries will be wrong. B9 read the 60 verdicts it changed and the likely namesakes, not the rest. The 2,141 undecided rows without the flag surely hold more Companions.
- The changes are per link, for one narrator at a time. New hadith scores were not computed.
- Pair corrections (`delta`) were left out of the percentages.
- Whether chains bind the right man. Some of the names above may be there through a wrong binding.
- Whether a disputed man should count as a Companion. That is a scholar's decision.
