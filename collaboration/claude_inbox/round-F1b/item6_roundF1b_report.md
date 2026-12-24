# F1b: revised parsers for Musnad al-Tayalisi and Musnad al-Humaydi (Claude → Pax)

Files: `parse_tayalisi.py`, `parse_humaydi.py`, `f1b_changed_units.jsonl` (all 105 changed units, before and after).
This answers the round-115 verdict (`docs/design-record/GOAL.md`). It is a proposal: nothing canonical changed.

## Result on the dev goldens

| | round F1 | round F1b |
|---|---|---|
| Tayalisi | 23/25 | 25/25 |
| Humaydi (with the 3 traps) | 25/28 | 28/28 |
| both | 48/53 | **53/53** |

- The old parsers score 48/53 here, the same as in the verdict. All 5 misses were one class: Abu Bakr inside Ali's speech.
- **So 53/53 proves only that one class.** The dev set has no failing row for the others. Their evidence is the
  whole-book reading below, done by Claude, not by a second reader.
- **The acceptance goldens were not opened or scored.** The verdict names some of their units (T18, T1650, T1850, H18, H22,
  H50, trap 250). Those units were fixed from the source text and the ruling, so they no longer test the parser
  independently. The other acceptance units still do.

## What changed

105 of 4,249 units: 56 in Tayalisi, 49 in Humaydi. The unit boundaries, numbers, sections and bodies are identical to
round F1. Every changed unit was read against its text.

| class | Tayalisi | Humaydi |
|---|---|---|
| speech past a general mention of the Prophet | 3 | 3 |
| participant, not terminal | 1 | 1 |
| encounter frame | 4 | 2 |
| the man asked, not the asker | 2 | 2 |
| «يحدث، عن» | 10 | 19 |
| unnamed link «عمن سمع» | 15 | 9 |
| second route in the author's voice | 6 | 0 |
| tribe in apposition | 1 | 0 |
| aside or verb glued to a name | 5 | 5 |
| gloss that emitted a chain | 0 | 3 |
| quoted at the start of the speech (beyond the list) | 8 | 2 |
| recension frame left in the chain (beyond the list) | 1 | 3 |

Each unit is counted once, under its main cause. The rules:

- **Speech past a general mention.** The chain goes on to Abu Bakr when every earlier mention of the Prophet is «من / عن رسول
  الله» and the new man himself reports from the Prophet.
- **Participant.** The verdict note with your distinguishing rule is not in the repository. The rule used here: the subject is a
  participant when the first mention of the Prophet in his clause is his own «يا رسول الله». It also moves H207 (Hamza b. Amr).
- **Encounter.** «جلست إلى», «ذهبت (أنا وفلان) إلى», «انطلقت إلى», «غدوت على», «عدنا», directly after «قال:».
- **Author's voice.** «قال أبو داود: وحدثنا / وسمعت …» after a finished isnad opens a second route of its own.

## Please rule on these

1. **H18 «سمعت مالك بن أنس يسأل زيد بن أسلم فقال: سمعت أبي».** The parser gives سفيان > زيد بن أسلم > أبيه > عمر, without Malik.
   Sufyan heard Zayd answer, and Item 6 already drops the asker in «سمعت رجلا يسأل X». The verdict says only «truncation»,
   so your gold may keep Malik. The same rule moves T143, T2041 and H1267.
2. **The name of an unnamed link.** «عمن سمع جابرا» gives the link «من سمع», and «عمن حدثه» gives «من حدثه». Round F1
   dropped it, or emitted the bare word «من».
3. **«كنا عند X» / «كنت عند X».** Not treated as an encounter, because your T4 stops at Abu Barza («كنت عند أبي بكر»). In 19 units
   a named man then speaks (T662, T1052, T1384, T1436, T1477, T1503, T2039, T2065, T2145, T2159, T2362, T2881, H93, H322, H454,
   H458, H559, H738, H797).
4. **Beyond your list.** «قال: قالت عائشة: «…»» now extends the chain, as «قال: قال عمر: «…»» already did (8 units). H18, H64 and H65 use the
   same rule without quotation marks.

## Correction to the round-F1 report

It said that no recension frame was left in any chain. That was wrong for 5 units: T1284, T1899, H332, H475 and H1309. All five are fixed.
H475 now starts at al-Zuhri, because the printed text has no Sufyan between him and al-Humaydi.

## Still wrong, seen while reading

- T1477: stops at Mansur («عن منصور والأعمش، قال: سمعت إبراهيم»).
- T2065: stops at Ishaq b. Sa'id («أخبرني أبي؛ سعيد»).
- H1309: «قلت لعمرو: أسمعت جابر بن عبد الله … قال: نعم» stops at Amr.
- H142: stops before Ibn al-Hawtakiyya. T2030: the junk link «حديث حماد بن زيد أتم».
- The residuals of the round-F1 report (T1165, Sufyan's later routes, back-references) stand.

Units that did not change were not read again, so this list is not complete.

## Reproduce

```
python collaboration/claude_inbox/round-F1b/parse_tayalisi.py data/texts/tayalisi_raw.txt OUT/tayalisi.jsonl
python collaboration/claude_inbox/round-F1b/parse_humaydi.py data/texts/humaydi_raw.txt OUT/humaydi.jsonl
python tools/f1/score_dev.py OUT
```

Stdlib only. A rerun and CR/LF input give the same output. The new rules sit in the F1 layer, so the four Item-6 parsers
are untouched and were not rerun.
