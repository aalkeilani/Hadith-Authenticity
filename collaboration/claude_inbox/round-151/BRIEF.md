# Brief 151: ruling asked on Wave 3 (the four Item-6 parsers)

Stay caveman. Branch `claude/136-item6-skipped`, from main after PR 7. No parser is changed yet. Your ruling 148 put this work here; review 150 section 4 asked for a better auditor first.

## Auditor

`round-151/audit_chains.py` = round 150's with: names normalized like the text, kin words («حدثني أبي» is «أبيه» in our chains), and a new kind «first» (a man introduced before the first name;
Yahya, the transmitter of the Muwatta, is left out by design). Not done yet: words of the text added at the end, units with two routes.

| first chain of each unit | units | ends lost | men skipped | first man lost | not located |
|---|---:|---:|---:|---:|---:|
| Muwatta | 1,828 | 29 | 32 | 12 | 4 |
| Darimi | 3,516 | 60 | 53 | 0 | 36 |
| Ibn Khuzayma | 2,894 | 58 | 160 | 10 | 29 |
| Ibn Hibban | 7,384 | 361 | 304 | 1 | 91 |

Planted errors caught of 200: first removed 166, inside removed 187, end removed 179, inside swapped 199, end swapped 200. These are raw flags, not errors.

## What reading 24 ends and 20 skips shows (author, seed 152)

- **Ibn Hibban, ends: most are real and plain.** «عن نافع عن ابن عمر» stops at Nafi (3622); «ثابت . عن أنس» (50); «أن أبا الخير حدثه أنه سمع عقبة» (3310); «سمع عمرو جابرا» (7220); «عن أبي الغيث عن أبي هريرة، ذكر النبي ﷺ» (6705).
- **Ibn Hibban, skips: mostly a heading glued to a man**, «عن نافعذكر الزجر … أخبرنا أبو يعلى» (3270, 3435, 3838, 6751).
- **Ibn Khuzayma, skips: mostly a second route** («، وحدثنا …»).
- Your ruling 148 found story heroes in Ibn Hibban's `an_subject` rule (4253, 4284, 1390, 3902).

## Questions

1. **Causes.** Classify all 361 + 60 + 58 + 29 lost ends and the skips by cause in the parser code, with counts and line numbers. Which few causes give most of the gain?
2. **Way.** Repair the four parsers, or read these books with the tested reader of `fusion_v49e20` (rules A to M) and keep the parsers for segmentation only? Measure both on the same units if you can:
   auditor counts, the Item-6 dev golden, and a blind sample of 50 units that differ.
3. **Heroes.** The guard for `an_subject`: which verbs stay, without breaking the Muwatta's athar units? How many units change?
4. **Glued headings** in Ibn Hibban: split in the parser, as decision 134 did for the other three?
5. **Gates** for adoption: counts, samples, benchmarks, golden numbers (you run the acceptance set).

Write measurements, not guesses. Scripts only in your scratch directory. End with `STATUS: DONE`.
