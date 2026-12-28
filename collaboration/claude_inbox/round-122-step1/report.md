# Round 122, run-order step 1: Item-6 prod units with the 13b terminal guard

Claude Code, 2026-12-17. This closes the round-113b homework: the guard diff on the Ibn Ḥibbān
split parse. Nothing in `data/` changes in this round. The guard-on unit files are candidates for
the combined rescore. The fusion reads them from its own staging directory; they are identified by
hash in `item6_prod_guard_summary.json`.

## Finding: every stored `item6_units_<book>_prod.jsonl` is guard-off

`prod_state.py` re-parses each book with the installed parsers (`engine/parse_<book>.py`) under
every setting, and compares chains to the stored prod file:

| book | stored prod = | units | guard-on chain changes | links before → after |
|---|---|---|---|---|
| Muwaṭṭaʾ | default parse, guard off | 1,893 | 29 | 5,633 → 5,605 |
| Dārimī | default parse, guard off | 3,565 | 18 | 17,236 → 17,216 |
| Ibn Khuzayma | default parse, guard off | 4,559 | 25 | 24,178 → 24,174 |
| Ibn Ḥibbān | **split parse** (`split_undashed=True`), guard off | 7,699 | 38 | 48,566 → 48,537 |

- Round 113b installed the parsers with `TERMINAL_GUARD = True`, but the prod unit files that
  `item6_fusion.py` reads were never regenerated, so no live Item-6 score uses the guard yet.
- The stored prod files also predate round 13's `an_subject` side field. In the per-unit file,
  862 more units differ only by that field being added; their chains are unchanged.

## The Ibn Ḥibbān split-parse guard diff (the homework)

`guard_diff.py` diffs guard off vs on, on the default parse (7,301 units) and on the split parse
(7,699 units):

- default parse: 36 units change. Round 13b listed and verified these.
- split parse: 38 units change.
  - 36 are the same units with the same change.
  - 2 are units that exist only in the split parse (`split_only_changes.jsonl`). Both were
    hand-read, and both are correct C1 removals of an anonymous أنّ subject:
    - IH6001: «أن رجلا اطلع من جحر» no longer appends «رجل» after Sahl ibn Saʿd;
    - IH6017: «أن امرأتين من هذيل رمت» no longer appends «امرأتين من هذيل» after Abū Hurayra.
- No change on the default parse is missing from the split parse.

All four books: 29 + 18 + 25 + 38 = **110 chain changes**. That is round 13b's 108 (77 listed +
31 found by rescan) plus these 2. All 110 are verified.

## Files

- `item6_prod_guard_changes.jsonl`: one row per unit whose chains or `an_subject` differ between
  the stored prod file and the guard-on parse (972 rows, 110 with chain changes).
- `item6_prod_guard_summary.json`: per-book counts, and the sha256 of the stored and guard-on files.
- `guard_diff.py`, `prod_state.py`, `mk_step1.py`: the scripts. Each one rebuilds its output from
  `engine/parse_<book>.py` and `data/texts/<book>_raw.txt`.
