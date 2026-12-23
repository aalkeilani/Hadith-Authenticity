# B6: Item-E tombstone candidates under the round-112 rule

Status: proposal table only. Nothing was merged and nothing under `data/` was
changed. Each row is for Pax and Gemini to adopt or reject.

## Summary

Eight synthesis rows pass the round-112 rule against exactly one backbone
row. On my reading of the names, four are clear duplicates, two are plausible
or unclear, and two should be rejected even though they pass the rule.

The rule (round-112 ruling 8b): tombstone only if the pair shares at least 2
graph neighbours, or at least 1 shared neighbour of degree under 20.

| Step | Synthesis rows |
|---|---:|
| Synthesis rows (uid 9831 to 11046) | 1,216 |
| Already tombstoned (`merged_into`) | 30 |
| No backbone row with a matching name | 977 |
| Name matches, but death year or ṭabaqa disagrees | 126 |
| Name and date match, neighbour rule fails | 53 |
| Name and date match, synthesis row has no graph edges (cannot be tested) | 22 |
| **Pass the rule against one backbone row** | **8** |

No row passed against more than one backbone row.

## The eight candidates

"Shared" counts common neighbours; "rare" counts those with degree under 20.
The last column is my reading of the two names, not a ruling.

| Synthesis → backbone | Synthesis name | Backbone name | Shared | Rare | Verdict groups (synth / backbone) | My reading |
|---|---|---|---:|---:|---:|---|
| 10669 → 4629 | قيس بن رافع القيسي الاشجعي المصري | قيس بن رافع القيسي الاشجعي ابو رافع | 3 | 2 | 0 / 2 | Names agree; the synthesis row adds «المصري». |
| 10019 → 1014 | حبان بن موسي بن سوار السلمي ابو محمد المروزي | حبان بن موسي بن سوار السلمي | 5 | 1 | 0 / 3 | Names agree; same death year 233. |
| 10417 → 3370 | عبد الرحمن بن عطاء بن كعب المدني | عبد الرحمن بن عطاء القرشي | 2 | 1 | 2 / 6 | Unclear. «بن كعب المدني» against «القرشي»; needs a reader. |
| 10123 → 1769 | رجاء بن ابي رجاء | رجاء بن ابي سلمه | 1 | 1 | 3 / 3 | Names differ (ابي رجاء / ابي سلمه). The one shared neighbour (uid 2195) has a broken header. Suggest reject. |
| 10187 → 2252 | سليمان بن صالح الليثي مولاهم ابو صالح المروزي | سليمان بن صالح الليثي | 1 | 1 | 0 / 0 | Names agree; same death year 210. |
| 10261 → 2795 | عبد الله بن ابي جعفر الرازي | عبد الله بن ابي بكر | 1 | 1 | 16 / 2 | Names differ (ابي جعفر الرازي / ابي بكر). Suggest reject. |
| 10347 → 3086 | عبد الله بن محمد بن يحيي الخشاب الرملي | عبد الله بن محمد بن يحيي الخشاب | 1 | 1 | 12 / 2 | Names agree; the synthesis row adds «الرملي». |
| 10508 → 3639 | عبيد الله بن موسي | عبيد الله بن موسي بن ابي المختار | 2 | 0 | 2 / 3 | Plausible. Same death year 213, but passes only on two common neighbours, none rare. |

The four clear rows (10669, 10019, 10187, 10347) carry 12 verdict groups on
the synthesis side, all on 10347. The two I suggest rejecting carry 19.

## What the rule does and does not do

- **It is strict.** 48 of the 53 held pairs share no neighbour at all; the
  other 5 share one common neighbour of degree 111 or more. Several held
  pairs look like the same man by name (for example 10169 → 2124, «سعيد بن
  المغيرة الصياد»; 10670 → 9310, «قيس بن الربيع الأسدي»).
- **It does not check names.** Two pairs pass on a single rare neighbour
  although the names differ. The name matcher (token Jaccard of 0.55 or more)
  is loose, and the neighbour rule alone does not catch that.
- **A rare neighbour can be a bad row.** Pair 10123 → 1769 passes through
  uid 2195, whose header is a fragment of running text («عالما حتى يكون
  فيك ثلاث خصال…»). The B3 audit list does not include this row.
- **22 pairs cannot be tested.** The synthesis row has no graph edges, so
  there are no neighbours to compare.

## Method

1. Name match: the matcher of `engine/dup_audit2.py`, restated. Token-set
   equal, or a shared token prefix of 8 or more, or token Jaccard of 0.55 or
   more with the same first three tokens.
2. Date gate, as in that script: median death within 10 years, or Taqrīb
   ṭabaqa within 1. The ṭabaqa is used here as an identity gate only.
3. Neighbour rule on `graph_v49g2.jsonl`. A neighbour is any teacher or
   student; degree is the number of distinct neighbours.

## Not checked

- No biography text was read. "My reading" compares the two headers only.
- The effect of any merge on scores. Nothing was rescored.
- The 126 pairs that fail the date gate, and the 977 with no name match.
  A duplicate whose name is written very differently would not be found.
- I could not find `dup_audit2.jsonl` (the round-108 list of 69 held
  short-name pairs) in the repository, so the 53 held pairs here were not
  compared with it.

## Reproduce

    python3 tools/audits/tombstone_candidates.py

Writes `docs/proposals/tombstone_candidates.json`: all 83 gated pairs with
class, shared neighbours and examples.
