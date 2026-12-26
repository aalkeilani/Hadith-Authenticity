# A2c: the terminal classifier with better Companion status (Claude → Pax)

The classifier decides whether a report goes back to the Prophet, a Companion or a later man. For that it must know whether
the last man of the chain was a Companion. This round leaves the A2b classifier unchanged and gives it better information about
that man. It is a proposal: nothing canonical changed, and the golden set was not opened.

Files: `a2c_changed_units.jsonl` holds every unit whose label depends on this information, with its three labels. The script is
`tools/a2/run_a2.py`.

**Update 2026-12-26 (task B9): B7's verdicts are corrected, and this report and the unit file now use them.** 30 labels differ from the
first version. The nine labels that had become wrong through B7 are right again. B9 also corrected Companions this report did not list, such as
ʿAbd al-Raḥmān b. Abī Bakr. The verdicts are now ready for your decision.

## Result

1. **Round A2b's four-book counts were made with a fault, now fixed.** The script looked for a narrator's generation
   (Taqrīb ṭabaqa) in the wrong field and never found it, so only the death year counted. Repairing this changes 2,546 of
   17,716 labels. The classifier itself and the dev sample were not affected.
2. **B7's Companion verdicts change 665 more labels.** 490 fewer units stay undecided.
3. **B7's first verdicts were wrong for at least eight of these men.** Reading the changed units showed it: Hishām b. Ḥakīm and
   ʿAbd Allāh b. Unays, both Companions, were judged «not». Task B9 has corrected this.

| label | A2b as reported (death year only) | with the generation | with B7's verdicts too |
|---|---|---|---|
| MARFU_MUSNAD | 7,070 | 6,042 | 6,542 |
| MARFU_HUKMAN | 68 | 67 | 70 |
| MARFU_MURSAL | 875 | 1,549 | 1,464 |
| MAWQUF | 870 | 617 | 688 |
| MAQTU | 919 | 1,192 | 1,193 |
| UNRESOLVED | 7,914 | 8,249 | 7,759 |

| dev sample (60 units) | death year only | with the generation | with B7's verdicts too |
|---|---|---|---|
| exact | 43 | 46 | 46 |
| right among decided | 39 of 41 | 42 of 42 | 42 of 42 |

The dev sample shows the fault, but it cannot show what the verdicts add.

## The fault in round A2b

Without a generation, the classifier takes anyone who died by 100 AH for a Companion.

- **Ibn al-Musayyib** (d. 93): 97 of his 119 reports were labelled as a Companion's. With the generation, 63 are MAQTU and 27 MURSAL. Muwatta
  1427, named in the A2b report, is now MAQTU. The generation does this, not B7: B7 has no verdict on him.
- **ʿUrwa b. al-Zubayr** and **Abū Salama** (both d. 94) are corrected in the same way.
- **al-Zuhrī** (d. 124) never passed as a Companion. The A2b report and task D3 were wrong about that.

The comparison of round A2 with A2b hardly moves: 938 units change, not 936, and 815 are the same units.

## What the verdicts change

| from → to | units |
|---|---|
| UNRESOLVED → MUSNAD | 424 |
| MURSAL → MUSNAD | 98 |
| UNRESOLVED → MAWQUF | 77 |
| MUSNAD → UNRESOLVED | 20 |
| MAWQUF → UNRESOLVED | 13 |
| UNRESOLVED → MURSAL | 12 |
| other | 21 |

Most of the gain is five Companions whose row is linked to another man's Taqrīb entry or has a wrong or missing date: ʿAlī (173 units),
Ibn ʿUmar (91), ʿImrān b. Ḥuṣayn (62), al-Nuʿmān b. Bashīr (44) and Abū Ḥumayd (29).

How each verdict is used:

| B7 verdict | what the classifier is told |
|---|---|
| companion / not | exactly that |
| disputed | only the generation; an early death proves nothing |
| unknown | generation, then death year, as before |
| no narrator | nothing, because the row is not a person |

`docs/proposals/companion_flag_rows.jsonl` is not enough as the source. It leaves out men judged «not» who have no flag. The
script computes the verdict for every row.

## What I read

The counts in this section belong to the first version. For the update I read the last man's name and the opening of all 30 changed units.

- All 67 changed units where the verdict is «not» or «disputed» (the words around the last man's name).
- For «companion» (620 units): the name in the text against the bound row for every group, and the text of the units where the two
  differ or the text says only «his father» or «his uncle». Also the 95 units that say only «علي»: all are ʿAlī.
- 40 random units of the 2,546, 12 of them from UNRESOLVED → MURSAL.

There was no second reader.

**Rows where B7 was wrong (all corrected in B9):**

| Row | Man | B7 | Should be | Why |
|---|---|---|---|---|
| 6014 | Hishām b. Ḥakīm | not | Companion | «ووهم من زعم أنه استشهد بأجنادين» was read as a denial |
| 9087 | ʿAbd Allāh b. Unays | not | Companion | the same: «ووهم من قال سنة ثمانين» |
| 6334 | Yazīd b. al-Aswad | not | Companion | the same (no changed unit) |
| 10903 | al-Nuʿmān b. Muqarrin | not | Companion | the same (no changed unit) |
| 586 | Aws b. Aws | not | Companion | judged from another Aws |
| 9566 | Nājiya al-Aslamī | not | Companion | judged from a namesake |
| 2881 | ʿAbd Allāh b. ʿUbayd b. ʿUmayr (d. 113) | Companion | not | needs tracing |
| 4710 | Kināna, client of Ṣafiyya | Companion | not | the words describe his patroness |

Wāsiʿ b. Ḥabbān (9606), Ḥuṣayn b. Miḥṣan (10067) and Kabsha bint Kaʿb (8450) were judged Companions, but the Taqrīb only reports the
claim. B9 made them «disputed».

**Labels that became wrong, among those read:**

- Through B7, nine (right again since B9): Darimi 1613, 716 and 3007, Ibn Khuzayma 2610 and 2627, Muwatta 239 and 540, Ibn Hibban 724 and 5727.
- Through a wrong binding, four more since B9: Darimi 1819, Ibn Khuzayma 3332, Ibn Hibban 3726 and 3976. The text names Ṣafiyya, but she is
  bound to her client Kināna, who is now rightly «not».
- Through a wrong binding, twelve: Muwatta 161, 511 and 713 (ʿAlī b. al-Ḥusayn is bound to ʿAlī); Muwatta 712 (Abū
  al-Zinād); Darimi 132 and 2907; Ibn Khuzayma 2853; Ibn Hibban 2959, 4213, 5082, 6011 and 6291. In some of these the parser also
  stopped one man too early.

## A larger problem: MURSAL through a wrong binding

Of the 12 random units that moved from UNRESOLVED to MURSAL, five name a Companion in the text and are bound to a later man:
al-Barāʾ (Ibn Hibban 5705), ʿArfaja (5624), Abū Bakra (473), Wāʾil b. Ḥujr (Ibn Khuzayma 1043) and ʿAbd al-Raḥmān b. Abī Bakr
(Darimi 1902). The classifier notices such a conflict only for a short list of famous names. So a MURSAL label should not be trusted yet.
Checking the written name against the bound row would catch these cases (task D4).

## Please rule on these

1. **Men who saw the Prophet or lived in his time** (Ṭāriq b. Shihāb, Qabīṣa b. Dhuʾayb, Mālik b. Aws): 23 units are now UNRESOLVED,
   because an early death no longer makes a man a Companion. Should their reports count as a Companion's or as MURSAL?
2. **Undecided men who died by 100 AH.** 97 units still rest on the death year alone. Zurāra b. Awfā (12 units) is a
   Successor. Should such units be UNRESOLVED?

## Not checked

- The golden set. That gate is yours.
- The other 2,500 or so units that the generation changed; I read 40.
- Units whose label did not change.
- B7's verdicts on narrators who do not end a chain here.
- Texts and bindings are the stored ones. R11's corrected Ibn Hibban texts were not used.

## Reproduce

```
python tools/a2/run_a2.py status collaboration/claude_inbox/round-A2b/a2_classify.py OUT.jsonl
python tools/a2/run_a2.py dev collaboration/claude_inbox/round-A2b/a2_classify.py data/artifacts/a2_dev_sample.json data/artifacts/a2_dev_truth.json verdicts
```

`death` in place of `verdicts` gives round A2b's old counts, `generation` the repaired ones. Test: `tests/test_a2c_status.py`.
