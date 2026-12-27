# A2f: are the other labels as unsafe as «mursal» was? (Claude → Pax)

Round A2e found that most MURSAL labels were wrong and asked whether MUSNAD, MAWQUF and MAQTU have the same faults. This round read samples of all
three, and all 307 MURSAL. It is a proposal: nothing canonical changed, and the golden set was not opened.

| File | Content |
|---|---|
| `a2_classify.py` | a second look at A2e's labels (it loads A2e from `round-A2e`) |
| `a2f_changed_units.jsonl` | the 321 units whose label changes, with the reason |
| `docs/proposals/kin_words.json` | part (c): where the words of kinship are bound, all eleven books |

Unit numbers are `seq`, the position in the parsed file, not the printed hadith numbers.

## Result

1. **MUSNAD is sound.** None of 60 random labels is wrong. In 8 of the 60 the last man is bound to a wrong row, and the label is right all the same.
2. **MAQTU was not.** 9 of 40 were wrong, mostly because a later man tells what a Companion said or did. After this round 4 of 60 are.
3. **MAWQUF is mostly right.** 2 of 40 were wrong before, 3 of 40 after. That is no measurable change.
4. **MURSAL**: 86 more labels are given up. I read all 221 that stay: 22 are wrong, about one in ten.
5. **«عمه» is looked up as a name.** So are all words of kinship except father and grandfather: 450 links in eleven books. *Correction (B12): 450 was too
   low, it is 564; see part (c).*

| label | A2e (before) | A2f |
|---|---|---|
| MARFU_MUSNAD | 6,414 | 6,410 |
| MARFU_HUKMAN | 55 | 55 |
| MARFU_MURSAL | 307 | 221 |
| MAWQUF | 636 | 659 |
| MAQTU | 1,011 | 806 |
| UNRESOLVED | 9,293 | 9,565 |

Dev sample: unchanged, 44 of 60 exact and 40 of 40 decided labels right.

## (a) What the samples showed

| label | read | wrong | cause |
|---|---|---|---|
| MUSNAD | 60 | 0 | |
| MAWQUF | 40 | 2 | the Prophet comes in further on (Ibn Hibban 4399); the report is told elsewhere, «نحو حديث أيوب» (Ibn Khuzayma 2074) |
| MAQTU | 40 | 9 | a Companion's word or deed: 6 (Muwatta 939, Darimi 111, 647, 2951, 2971, 3125); a Companion bound wrongly beside him: 1 (Ibn Khuzayma 4280); told elsewhere: 2 (Ibn Khuzayma 1515, Ibn Hibban 2105) |

I did not count labels as wrong that can be argued: the reason a verse came down (Ibn Khuzayma 4524), «كنا نضحي» (Muwatta 469), and
«لولا أن يشق على أمته», where the Prophet is meant but not named (Muwatta 1650).

## The second look

| check | effect |
|---|---|
| **Told of a Companion.** «أن أبا بكر جعل الجد أبا», «سئل ابن عباس … فقال» | MAQTU → MAWQUF (45) when he is the subject or answers; UNRESOLVED (118) when he is only named within the first 12 words, or is just «عبد الله» |
| **Told elsewhere.** «بإسناده نحوه», «نحو حديث أيوب» | 17 to UNRESOLVED |
| **Raised further on.** The Prophet speaks later in the story, or a remark says «مرفوع» | 47 to UNRESOLVED |
| **Another ʿUmar.** A2b read «كتب عمر بن عبد العزيز» as the Companion ʿUmar's verdict | 4 MAWQUF → MAQTU |
| **Another source** (MURSAL). A Companion is named before the Prophet; the last man speaks of his own meeting with the Prophet; a Companion has the very name written; a balagh names its source | 79 to UNRESOLVED |
| **Only mentioned.** «بمد النبي», «تفسير حديث رسول الله» | 7 MURSAL and 4 MUSNAD to UNRESOLVED |

Unlike A2e, this round makes 45 new decided labels (MAWQUF). It extends A2b's own rule for «… فقال ابن عمر: …». I read all 45, most of them only at their
opening words. Two can be argued: Ibn Khuzayma 84 and 1910 hint at the Prophet without naming him.

## (b) The cases A2e left

- **A balagh that names its source** and **text that only mentions the Prophet** (Darimi 444) are now caught.
- **Companions bound to a son or descendant**: ʿUbada b. al-Samit (Darimi 2459, Ibn Hibban 4762) and Hamza b. ʿAmr (Ibn Hibban 3612) are caught.
  «حمزة» alone (Ibn Hibban 1703, 2703) is not.
- **Still wrong, 22 of 221**: Darimi 330, 456, 530, 1516, 2327; Ibn Khuzayma 2551, 2668, 3214, 3492; Ibn Hibban 47, 86, 1409, 1703, 2703, 3152, 3287, 3802,
  4969, 5231, 5765, 5921, 6222. They are damaged or wrongly cut units, one-word names, and Companions whose row does not carry their full name.

## (c) Where «عمه» → uid 8538 comes from

The binder (`fusion_v49e10.py`, `_pure_kin`) treats only the words for father and grandfather as relations. «عمه» goes on to the name lookup. There
«ة» and «ه» are levelled, so «his uncle» equals «aunt» in the heading «أم فروة عمة القاسم بن غنام», row 8538.

- 157 stored chains use row 8538: Ahmad 50, Ibn Khuzayma 32, Ibn Hibban 23, Darimi 12, Bukhari 9, Nasa'i 8, Muslim 6, Ibn Majah 6, Abu Dawud 5,
  Tirmidhi 3, Muwatta 3. In 148 of them the text says «عمه».
- All such words together: 452 links, 450 of them bound. The largest: «عمه» 156, «أمه» 141 (74 to a woman called Amat al-Wahid, 57 to al-Zuhri's row), «أخيه» 45, «عمي» 38,
  «أخي» 29, «عمته» 21. Every «أخيه» goes to Salama b. Ahmad al-Fawzi (row 2187).
- **Correction (B12, 2026-12-27).** The word list was too short. It lacked «أبيها» (15 links, 14 of them to ʿAʾisha bt. Saʿd, row 8418) and a few others, and it did not see
  that the binder knows even «ابيه» only when it stands alone: «ابيه و», «ابيه انه» and «ابيه -» are looked up as names too. The total is 564 bound links on 519 units, not 450.
  The three figures above are from the first count; «عمه» is now 162 with «عمه له» and «عمه ان», «أمه» 140. `kin_words.json` holds the new count.
- Audits B10 and B11 do not count these links: a word of kinship gives their name check nothing to compare.

Repro: `tools/audits/kin_words.py`. It runs the engine's own code; the binder gave the stored chains for every unit it checked.

## What this costs

- About 15 to 20 of the 164 MAQTU labels given up were right: the later man speaks, and a Companion is only named nearby (Muwatta 1171, Darimi 510, 2906).
- A few real mursals are lost, such as Darimi 1148 (a story about ʿUmar's wife).
- Muwatta 1342, a MUSNAD («وذلك بصاع النبي»), is given up. It could be argued to be right.

## Please rule on these

1. **May the classifier make MAWQUF out of a later man's report about a Companion?** Here it does so for 45 units, as A2b did for a quoted verdict.
2. **Should the binder leave words of kinship unbound?** I would: an empty link is honest, and today's rows are chosen by a letter.
3. **May MURSAL be used now?** About one in ten is still wrong. I would show it, but not score with it.

## Not checked

- The golden set. That gate is yours.
- There was no second reader. The MURSAL figure comes from one reading of each unit's opening words, by the same reader who wrote the checks.
- The sample of 60 MAQTU was drawn before the last fix, which moved four units into MAQTU. The 40 MAWQUF were drawn after it.
- MARFU_HUKMAN (55 units) was not sampled. The 9,565 UNRESOLVED were not read.
- The Six Books and Ahmad: the classifier runs on four books only.
- Whether any of the first 450 kinship links is right by chance (none of B12's 114 looked right), and how scores would change without them.

## Reproduce

```
python tools/a2/run_a2.py changes collaboration/claude_inbox/round-A2e/a2_classify.py collaboration/claude_inbox/round-A2f/a2_classify.py OUT.jsonl
python tools/a2/run_a2.py dev collaboration/claude_inbox/round-A2f/a2_classify.py data/artifacts/a2_dev_sample.json data/artifacts/a2_dev_truth.json links
python tools/audits/kin_words.py --work DIR --out kin_words.json
```

Test: `tests/test_a2f_second_look.py`.
