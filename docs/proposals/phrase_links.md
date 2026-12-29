# B15: links behind phrases that hold a name, and behind pieces of sentences

Task B15, 2026-12-27. Report only: nothing in `data/` or `engine/` changed, and no hadith was rescored.

B13 marked links behind words that name nobody («a man»). It left out phrases that go on with a name («a man called Daysam», «one who heard Abū Hurayra
say») and pieces of sentences («wearing silk and brocade»). The engine looks these up as names too.

## Answer

1. **459 more links go to the wrong row**, on 440 hadiths. The Explorer now marks them.
2. **370 stored scores use one.** Counting B10 to B14 as well, 39,872 of 60,842 scored hadiths (66%) rest on at least one marked link, 153 more than before.
3. **In 223 of the 459 the text does name someone, and the engine has someone else.** For 138 of these I could say which row is likely meant.
4. The other 236 name nobody: «one who heard», «a man of Banū Salīṭ», or no person at all («buying food before taking possession of it»).
5. 103 of the 604 links I read are right, and 42 stay open: the row could be the one meant, or I could not tell.

I did not measure how much any score would change.

## The two groups

| Group | Read | Wrong, someone is named | Wrong, nobody is named | Right | Open |
|---|---|---|---|---|---|
| Opens like «a man» and goes on (B13's 287) | 287 | 120 | 124 | 10 | 33 |
| First word is no name («that he heard …», «he told us that, Muḥammad b. Bashshār») | 317 | 103 | 112 | 93 | 9 |

The second group is new. B13 only said that such pieces exist.

## What goes wrong

- **The man is named, and still missed.** «A man called Daysam» goes to al-Zuhrī and to a Ḥammād (`abudawud/@1563`). Daysam has his own row, 1694.
- **The verb stays on the name.** «ʿAlī, saying …» in the accusative goes 11 times to a man whose entry quotes «I heard ʿAlī», never to ʿAlī b. Abī Ṭālib (7 to row 882, 3 to
  7030, 1 to 4160). «That he heard Abū Hurayra say» goes 7 times to ʿAbd Allāh b. Muslim of Basra (row 3103).
- **An unnamed man between two known ones.** «One who heard ʿAṭāʾ» is bound to ʿAṭāʾ himself (`abudawud/@1763`), so the gap disappears.
- **The text answers the question itself.** Al-Shaʿbī says «one who passed by a grave with the Prophet told me». Asked who, he answers: Ibn ʿAbbās. This is in 7 places in five
  books; three have Ibn ʿUmar, the other four have three different rows.
- **Three men of the same name.** Tirmidhī's teacher Isḥāq b. Manṣūr is al-Kawsaj (row 388). Three links go to al-Salūlī (row 389), who died about when Tirmidhī was
  born. B11 did not find them.

## By book

| Book | Links | Hadiths | Of these scored with such a link |
|---|---|---|---|
| Bukhari | 39 | 39 | 34 |
| Muslim | 19 | 17 | 14 |
| Abū Dāwūd | 54 | 50 | 34 |
| Tirmidhī | 30 | 28 | 25 |
| Nasāʾī | 52 | 47 | 42 |
| Ibn Mājah | 21 | 20 | 17 |
| Muwaṭṭaʾ | 7 | 6 | 5 |
| Dārimī | 6 | 6 | 6 |
| Ibn Khuzayma | 4 | 3 | 3 |
| Ibn Ḥibbān | 3 | 3 | 3 |
| Aḥmad | 224 | 221 | 187 |

## How it was done, and how sure it is

- I read all 604 links with their chains, and the text of the hadith for about 50 where the chain was not enough. The verdicts are in `phrase_links.tsv`, one line each.
  The tool stops if the data hold a link that is not in the table.
- «Wrong» was given only where the row cannot be the one meant: another name, another time, another tribe, or no person at all. Where a Companion could be «one of
  the Companions», or ʿIkrima «one who heard Ibn ʿAbbās», the link stays open and has no mark.
- The likely rows come from the name in the text and the neighbours in the chain. They are proposals.
- There was no second reader.

## A correction to B13

Some rows of the biographical works are entries **for** an unnamed person: «ʿAṭāʾ b. Yasār, from a man of Egypt». Where the text says exactly that, the link is as good as it can be.
B13 had marked three such links. They are no longer marked (744 links on 706 pages, 578 scores, in `no_name.md`).

**B10 had the same mistake; B17 corrected it** (21 marks taken back, see `wrong_bindings.md`). 12 of them were on «Nāfiʿ from Ṣafiyya bt. Abī ʿUbayd», bound to row 11042, which says «Nāfiʿ from the wife of Ibn ʿUmar: she is
Ṣafiyya bt. Abī ʿUbayd». These rows often list ten unnamed people at once, so it is not simply «right» either. 17 of the 21 have a better row.

## For Pax

- **Should the reader cut «that he heard», «a man called» and «meaning» before the binder looks the name up?** That alone would let the engine find many of the 138 likely rows.
- **Should a phrase with «one who heard X» stay unbound?** The binder now takes X, or a man whose entry contains the words.

## Not checked

- How much the scores would change.
- Pieces of sentences whose first word is also somebody's name. The second group is found by its first word, so these are missed. How many there are is not known.
- By-names with «ال» («الشيباني», «المقبري», «الأوزاعي») are left out here. In passing I saw that some go to rows that look wrong (the 19 unmarked links of «الأوزاعي» all go to Nahīk b. Yarīm; B11 marks 873 others). Read in B18 (`namesake_bindings.md`).

## Files

| File | Content |
|---|---|
| `phrase_links.tsv` | every link read: place, words, row, verdict, likely row |
| `phrase_links.json` | the counts |
| `phrase_links_units.jsonl` | the 459 wrong links by hadith, as the Explorer reads them |

## Reproduce

```
python tools/audits/written_names.py --work DIR --workers 12
python tools/audits/phrase_links.py DIR/written_names.jsonl --write
```

The first step needs numpy and scipy and takes 5 to 10 minutes; the second takes a few seconds. `--list` prints every link with its chain. Tests: `tests/test_phrase_links.py`,
`tests/test_wrong_panel.py`.
