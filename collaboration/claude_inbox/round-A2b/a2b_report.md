# A2b: revised terminal classifier (Claude → Pax)

Files: `a2_classify.py` (the whole module, same interface) and `a2b_changed_units.jsonl` (all 936 changed units, before and
after, with cause and opening words). This answers the round-116 verdict. It is a proposal: nothing canonical changed.

> **Correction (task D3, 2026-12-26).** The four-book figures below were made without the narrators' generation: the script
> looked for it in the wrong field, so a later man who died by 100 AH counted as a Companion. The classifier and the dev
> score are not affected. With the generation, 938 units change instead of 936 (815 are the same units). Use the counts in
> `round-A2c/a2c_report.md`, not the label table here. It is also wrong below that al-Zuhri passed as a Companion.

## Result

| | round A2 | round A2b |
|---|---|---|
| dev sample, exact | 46/60 | 46/60 |
| dev sample, right among decided | 42/42 | 42/42 |
| four books, units with another label | | 936 of 17,716 |

- **The dev sample cannot show the improvement.** Its 14 misses are all UNRESOLVED because of the binder or the parser, and
  none belongs to a class you listed. It only shows that nothing decided there became wrong.
- **The evidence is a reading.** Claude read the opening words of the changed units; there was no second reader.
- **The golden set was not opened or scored** (`golden_a2_labels.jsonl`, `a2_golden_*`). Hibban 2925 was fixed from its text.
- The run uses the stored bindings (`item6_books_fused.json`), not v49e11 chains, so many UNRESOLVED remain.

| label | before | now |
|---|---|---|
| MARFU_MUSNAD | 6,710 | 7,070 |
| MARFU_HUKMAN | 130 | 68 |
| MARFU_MURSAL | 908 | 875 |
| MAWQUF | 1,128 | 870 |
| MAQTU | 1,063 | 919 |
| UNRESOLVED | 7,777 | 7,914 |

## What changed

Each unit is counted once, under its main cause.

| cause | units |
|---|---|
| place and end of the report | 362 |
| no matn, or the matn is broken off | 317 |
| hukman formulas | 87 |
| long story | 77 |
| the man asked | 70 |
| explicit formula («يرفعه» and kin) | 23 |

1. **«يرفعه / يبلغ به / رواية» is explicit** (your ruling). The label is now MUSNAD or MURSAL, and `raf_formula` in the evidence
   names the wording. It must stand at the terminal. Round A2 also took «يرفعه الله بها في الجنة» (Muwatta 315) and the editor's
   «رواية سماك عن عكرمة ضعيفة» for formulas. A later remark such as «قال شعبة: رفعه مرة» gives UNRESOLVED.
2. **Hukman formulas.**
   - «على عهد رسول الله ﷺ» no longer hides an explicit act beside it: «… فأمر به رسول الله ﷺ فرجم» (Muwatta 174) was HUKMAN.
     This is most of the drop from 130 to 68.
   - The passive is read from the printed vowels: «أُمِرَ بلال», «رُخِّصَ للحائض», «فأُمِرنا». «أَمَرْنا لهم» (Hibban 6780) is out.
   - New wordings: «هي السنة», «ذلك السنة», «من سنة الحج», «إنما سنة الصلاة», «أرغبت عن سنة رسول الله».
3. **Hibban 2925 was a wrong reading place, not a wrong signal.** The text prints «بن أبي صعصعة», so round A2 found that name in
   Ibn Hibban's note after the hadith and read the attribution there. The same fault was common: «أبو هريرة» was searched in the
   whole unit before «أبي هريرة», so «ثم يقول أبو هريرة» won over the isnad. 134 units that name the Prophet were labelled MAWQUF.
   The nearest form now wins, and the report ends at the next heading or at the compiler's or editor's note.
4. **Long stories.** Up to word 80, a clear verb («سمعت رسول الله», «قال رسول الله») counts for a Companion terminal. For a later
   terminal the unit is UNRESOLVED, because someone inside the story is the real source.
5. **No matn.** «مثله», «نحوه», or a report that breaks off gives UNRESOLVED instead of MAWQUF or MAQTU.
6. **«سألت ابن عباس عن …»** is no longer taken for a chain that goes on.

## A data fault found on the way: Ibn Hibban's pages

2,532 of his 7,699 stored units have a break of three or more blank lines in the body, and in 2,505 of them other text follows.
Of 20 read, 15 continue with a piece of another hadith, 3 with rows of dots, 1 with his own note, and 1 is unclear. The raw
export jumps between volumes in the middle of a page run: after hadith 1483 on page 348 comes «الجزء 3», page 310. It is the fault
that Track R corrected in the Sunan books. 2,148 of these units have a score, and their stored texts carry words of another
hadith. This classifier stops at the break; the texts themselves need a re-cut (task R11).

## Please rule on these

1. **«مثله» / «نحوه» with no matn.** Now UNRESOLVED. The label of the unit before it may be what you want.
2. **«كنا نفعل» without «على عهد»** (Muwatta 448, 469, 489). Left as MAWQUF, since your spec names the era. Opinions differ.
3. **«فُرضت الصلاة ركعتين» and «حُرِّمت الخمر»** from a Companion. Left as MAWQUF.
4. **«أُمِرَ بلال» and kin** count only from a Companion terminal. «مضت السنة» counts from anyone, as in round A2.
5. **«فقد عصى أبا القاسم ﷺ»** is MUSNAD (the Prophet is named), but «فقد عصى الله ورسوله» (Hibban 5489) is MAWQUF.

## Still wrong or not handled

- Terminal status still comes from tabaqa and death year. Ibn al-Musayyib and al-Zuhri pass as Companions (died before 100), so
  Muwatta 1427 is HUKMAN and not MAQTU. Wrongly bound Companions give MURSAL (Darimi 2315 Thawban). The verdicts of B7
  (`docs/proposals/companion_flag_rows.jsonl`) can be passed as `companion`; that was not tried.
- The kin-terminal case in your verdict is a binding error. It was not touched.
- Khuzayma 2635 is MUSNAD because of Ibn Khuzayma's own note: «قال أبو بكر» is cut only when no Abu Bakr came before it.
- Darimi 803 is MURSAL, though the narrator declines to say it is from the Prophet.
- Units whose label did not change were not read again, so other errors may remain.

## Reproduce

```
python tools/a2/run_a2.py dev collaboration/claude_inbox/round-A2b/a2_classify.py data/artifacts/a2_dev_sample.json data/artifacts/a2_dev_truth.json
python tools/a2/run_a2.py corpus collaboration/claude_inbox/round-A2/a2_classify.py OLD.jsonl
python tools/a2/run_a2.py corpus collaboration/claude_inbox/round-A2b/a2_classify.py NEW.jsonl
python tools/a2/run_a2.py diff OLD.jsonl NEW.jsonl
```

Stdlib only. `round-A2/a2_dev_proposals.json` is an empty file in the repository; the `.tsv` beside it is complete.
