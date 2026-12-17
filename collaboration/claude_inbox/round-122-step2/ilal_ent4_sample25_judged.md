# D4 (i): hand check of 25 changed ʿIlal chains, ent3 → ent4

Sample: `sample25.py`. Seed 123, 25 of the 207 chains whose binding changed and that are fully
bound in at least one of ent3 / ent4. The listing is `ilal_ent4_sample25.txt`. Judged by Claude
from the chain context and the bound rows' headers. The critic's verdict was not read.

Marks:
- ✓ the right man (identity), even on a duplicate row (synthesis twin, kunya cross-reference row).
- ✗ the wrong man, or a non-person row (list chunk, prose).
- ? undecided.
- − unbound.

Only the changed positions (`*` in the listing) are counted.

| case | positions | ent3 ✓ | ent4 ✓ | ent4 ✗ / ? / − | ent4 errors |
|---|---|---|---|---|---|
| 7 | 5 | − ×5 | 5 | | |
| 48 | 4 | − ×4 | 3 | ? 1 | «أحمد بن عبدة» → 106 al-Āmulī (al-Ḍabbī?) |
| 108 | 2 | 0 | 2 | | |
| 197 | 3 | 1 | 3 | | [0] is a synthesis twin of the ent3 row |
| 225 | 3 | 0 | 3 | | |
| 257 | 3 | − ×3 | 3 | | |
| 275 | 4 | − ×4 | 3 | ✗ 1 | «أحمد بن يونس» → his son 2767 |
| 278 | 4 | − ×4 | 4 | | |
| 426 | 6 | − ×6 | 6 | | |
| 455 | 3 | 0 | 3 | | |
| 548 | 3 | 0 | 3 | | al-Bunānī father and son; [0] stays wrong in both |
| 555 | 5 | − ×5 | 2 | ✗ 2, ? 1 | «الحسن بن الحكم» → al-Ḥasan b. al-Ḥurr; «شيخ من الأنصار» → chunk 8275 |
| 558 | 3 | 0 | 3 | | |
| 611 | 4 | 0 | 3 | ✗ 1 | «رجل» → 2599 (anonymous, should stay unbound) |
| 677 | 1 | 0 | 1 | | |
| 710 | 2 | 0 | 2 | | |
| 1123 | 2 | 0 | 1 | ✗ 1 | «عطاء» after ʿAmr b. Dīnār → ʿAṭāʾ b. Yasār |
| 1211 | 3 | 0 | 3 | | |
| 1891 | 2 | 1 | 0 | ? 1, − 1 | «ربعي بن حراش ، أنه حلف…»: the tail blocks the terminal floor |
| 2122 | 3 | 1 | 3 | | |
| 2195 | 5 | − ×5 | 4 | ✗ 1 | «أبيه» after al-Maqburī → chunk 7286 |
| 2509 | 5 | 1 | 3 | ✗ 1, − 1 | «أبي بكر بن عياش» → synthesis 11002 |
| 2578 | 3 | 0 | 2 | ✗ 1 | «الزهري، [عن] عبد الله بن…» (two names in one mention) |
| 2616 | 4 | − ×4 | 3 | ✗ 1 | «زهير بن العلاء» → «العلاء بن زهير» |
| 2697 | 2 | 1 | 1 | ✗ 1 | «أبو بكر بن عياش» → synthesis 11002 |

## Totals

Over 84 changed positions:

| | ent3 | ent4 |
|---|---|---|
| unbound | 40 | 2 |
| bound | 44 | 82 |
| correct among bound | 5 (11 %) | 69 (84 %); 72 (88 %) if all three ? are right |
| chains fully correct | 0 / 25 | 13 / 25 |

The fully correct ent4 chains count every position, changed or not.

## Residual ent4 error classes

These are e11/e12 binder limits, logged for E3 / the next binder:
- List-chunk and prose rows as bind targets: 7286 «أبي سعيد الخدري (ر م ٤)، وغيره…», 8275,
  6089.
- Anonymous mid-chain mentions («رجل», «شيخ من الأنصار») bind instead of staying unbound. The
  ANON rule covers terminals only.
- Synthesis rows that no `_backbone_swap` key reaches (11002, 10988).
- Father/son and nasab-order confusions («أحمد بن يونس», «زهير بن العلاء»).

## Before D10

The pre-D10 ent4 draw (`ilal_ent4_sample25_noD10.txt`, same seed, pool 203) scored 59/80
bound positions (74 %). D10 moved bare «الزهري» / «الأوزاعي» / «سعيد المقبري» and other
mentions onto their own rows.
