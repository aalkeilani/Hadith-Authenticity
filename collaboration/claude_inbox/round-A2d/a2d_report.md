# A2d: is the last man of the chain the man he is bound to? (Claude → Pax)

The classifier decides whether a report goes back to the Prophet, a Companion or a later man. It takes the status of the last man
from the table row he is bound to. When the binding is wrong, so is the status. This round adds one check: can the written name be the
name of that row's man? If it cannot, the row is not used. It is a proposal: nothing canonical changed, and the golden set was not opened.

| File | Content |
|---|---|
| `a2_classify.py` | the name check, added to the A2b classifier (which it loads from `round-A2b`) |
| `a2d_changed_units.jsonl` | the 739 units whose label changes, with the written name and the bound row |
| `a2d_wrong_bindings.tsv` | the 691 pairs of written name and wrong row, with the number of chains per book |

## Result

1. **2,857 of 17,490 bound chain ends (16.3%) are bound to a man the written name cannot be.** They touch 2,508 of the 17,716 units.
2. **739 labels change, 737 of them to UNRESOLVED.** 416 were MURSAL.
3. **MURSAL is better, but still not safe.** In a random sample of 25 that stay, at least 7 are wrong for other reasons (see below).

| label | A2c (before) | A2d |
|---|---|---|
| MARFU_MUSNAD | 6,542 | 6,433 |
| MARFU_HUKMAN | 70 | 62 |
| MARFU_MURSAL | 1,464 | 1,048 |
| MAWQUF | 688 | 639 |
| MAQTU | 1,193 | 1,038 |
| UNRESOLVED | 7,759 | 8,496 |

| dev sample (60 units) | A2c | A2d |
|---|---|---|
| exact | 46 | 44 |
| right among decided | 42 of 42 | 40 of 40 |

Two dev labels that were right are now undecided: Muwatta 599 and Darimi 3045. Both rest on a wrong row and were right by luck.

## The usual mistake

The row holds the written name, but as another person's: the father, a grandfather, the patron, the sister, or the teacher he reports from.

| written | bound to | chains |
|---|---|---|
| جابر | Muḥammad b. Wāsiʿ **b. Jābir** (140), Muḥammad **b. Jābir** (90) | 230 |
| عبد الله | al-Zuhrī, whose grandfather is **ʿAbd Allāh** | 183 |
| أم سلمة | Ḥammād b. Salama, **Abū Salama** (47); **Abū Salama** b. ʿAbd al-Raḥmān (39) | 86 |
| أبو الدرداء | a row about ʿAṭāʾ b. Yasār that mentions him | 50 |
| حذيفة | Marwān b. Muʿāwiya, a distant descendant of another **Ḥudhayfa** | 48 |
| وائل بن حجر | his son ʿAlqama | 27 |
| صفية بنت حيي | her client Kināna | 4 |

**«مالك» in the Muwaṭṭaʾ is bound to Anas b. Mālik the Companion** (uid 574) in 282 units that have no other link, 190 of them balāghāt. The stored
file gives none of these units a score, so no score is affected. The classifier already treats Mālik as the book's author.

## How the check works

- The row's heading is split into the man's own names, his ancestors (after «بن») and other people (after «مولى», «أخو», «والد» and so on).
- The first written name must be one of his own names. «ابن X» must be an ancestor or a by-name.
- The written father and grandfather must occur in his line. A missing nisba is not held against him.
- «أبيه», «جده», «عمه» and unnamed men («رجل من الأنصار») are not judged.
- If the row gives no kunya, a written kunya is not held against him, unless the row names it as someone else's.
- When the written name is itself on the classifier's short list of famous Companions and the label already rested on a Companion, the label stays. This
  applies to 38 units, such as Asmāʾ bint Abī Bakr bound to her son.

## The units named in the task

- **Caught:** Ibn Hibban 5624 (ʿArfaja), Ibn Khuzayma 1043 (Wāʾil b. Ḥujr), and the four units of Ṣafiyya (Darimi 1819, Ibn Khuzayma 3332, Ibn Hibban
  3726 and 3976).
- **Not caught:** Ibn Hibban 5705 is bound to another man called al-Barāʾ. In Ibn Hibban 473 and Darimi 2907 the bound man is also called Abū Bakra.
  In Darimi 1902 the text says only «أبيها». A name check cannot see these.

## What I read

- Every pair of written name and bound row among the changed labels, and nearly all of the 691 pairs. Three men are right and only misprinted in the text:
  «سهيل بن سعد» for Sahl, «أبي عمر» for Abū ʿAmr and «ربيعة بن أبي عبد الله» for Rabīʿa b. ʿAbd Allāh. I did not loosen the rule for them, because
  one letter often separates two real men.
- The openings of 25 random changed units: all rest on a wrong row.
- The openings of 25 random MURSAL units that stay. At least seven are wrong:
  - the parser stopped before the end of the chain: Darimi 1779, Ibn Khuzayma 1608 and 1707, Ibn Hibban 38;
  - the bound man has the same name: Darimi 2701 (Ibn Masʿūd), Ibn Khuzayma 3503 (al-Ḥasan b. ʿAlī), Ibn Hibban 257 (Abū Razīn, the uncle of Wakīʿ).

There was no second reader.

## Please rule on these

1. **Should a famous name overrule a wrong row?** «جابر» bound to a later man is now UNRESOLVED. If the written name alone counted, 445 more units
   would be decided, 424 of them MUSNAD (Jābir 196, Umm Salama 68, Ḥudhayfa 35, Abū Hurayra 34). The risk is a bare «جابر» or «عمر» who is someone else.
2. **Should the binder use this check?** It would then look for a better row instead of keeping a wrong one. This matters beyond the classifier, because
   scores use the same rows.

## Not checked

- The golden set. That gate is yours.
- The links before the last man, and the Six Books and Aḥmad. The same mistake is likely there (task B10).
- «أبيه», «جده» and the like: 676 chain ends could not be compared.
- Whether a man whose name fits is the right one.
- Which row would be right for each wrong pair.
- How many scores rest on a wrong row.

## Reproduce

```
python tools/a2/run_a2.py names collaboration/claude_inbox/round-A2b/a2_classify.py collaboration/claude_inbox/round-A2d/a2_classify.py OUT.jsonl PAIRS.tsv
python tools/a2/run_a2.py dev collaboration/claude_inbox/round-A2d/a2_classify.py data/artifacts/a2_dev_sample.json data/artifacts/a2_dev_truth.json verdicts
```

Test: `tests/test_a2d_names.py`.
