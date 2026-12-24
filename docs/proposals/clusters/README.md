# R9: cross-book clusters rebuilt by position

PROPOSAL, 2026-12-24. Not canonical: Pax adopts or rejects. Nothing under `data/` or
`engine/` changed. The Explorer shows these clusters beside the stored ones (R10).

**Corrected in R10:** `pos` was wrong for 4,923 of 6,931 Ahmad members of
`clusters_candidate.jsonl` and 3,331 of 4,647 of `clusters_engine_rule.jsonl`, because
Ahmad's continuation rows were not counted. If you took an earlier copy, take this one.
Members, clusters and scores are the same.

## Answer

- With each hadith's own text and own chains, **164 clusters join Bukhari and Muslim.
  The stored file has 15.** This needs only a lookup by position.
- **The engine also misses many matches for a second reason.** In a large group it
  compares two hadiths only if they share the same rarest word stem. Comparing every
  pair gives **388** Bukhari–Muslim clusters and 5,947 clusters in all.
- 20 pairs were read by eye. All 20 are the same hadith.

## The two versions

Both use the engine's signatures, referral step, threshold (Jaccard 0.55, same
Companion) and `fuse_unit`.

| | stored file | `clusters_engine_rule` | `clusters_candidate` |
|---|---:|---:|---:|
| texts and chains taken by | printed number | position | position |
| pairs compared | same rarest stem | same rarest stem | every pair |
| clusters | 3,666 | 3,926 | 5,947 |
| Bukhari and Muslim | 15 | 164 | 388 |
| a Muslim unit | 345 | 799 | 1,388 |
| Muslim units only | 290 | 34 | 38 |
| scored | 2,898 | 3,266 | 5,078 |
| largest cluster | 12 | 13 | 19 |

The number of clusters depends on the shortcut far more than on the texts: comparing
every pair on the **old** texts already gives 5,537 clusters, but only 42 with both
Bukhari and Muslim.

The shortcut has another problem. When stems are equally rare it takes whichever
Python's set gives first, which can change from run to run. Repeating it on the stored
texts gives 3,744 clusters, not 3,666. Comparing every pair has no such choice; two runs
gave identical files.

## Against the stored clusters

| Stored clusters | without Muslim | with Muslim |
|---|---:|---:|
| all | 3,321 | 345 |
| same members in the candidate | 2,427 | 41 |
| all members inside one candidate cluster | 3,316 | 194 |

So outside Muslim the candidate almost only adds. Of 1,975 clusters with the same members
and a score on both sides, 20 change score: 19 contain Muslim.

A stored member is (book, number, Companion), which can fit several Muslim units, so the
Muslim column is an upper limit. New members carry `pos`, which is unique in a book.

## Checks before anything was written

- **All 31,063 stored signatures are reproduced**, including the 22 that R8 could not
  explain. `cluster_stem6.py` imports `fusion_v49e9.py`; R8 used the normaliser of
  `fusion_v49e11.py`, which also turns «طاووس» into «طاوس».
- **All 2,898 stored cluster scores are reproduced** from the engine's own lookup.

## Pairs read by eye

`pairs_sample.json`, fixed seed. The first 10 are drawn from the 353 Bukhari–Muslim
clusters that the stored texts do not give even when every pair is compared:

| Bukhari | Muslim (position) | Subject |
|---|---|---|
| 379 | 3164 | the silk garment he took off after prayer |
| 6336 | 558 | the tashahhud |
| 7177 | 4599 | the two-faced man |
| 6979 | 3353 | ʿUmar turns back from the plague at Sargh |
| 4863 | 4157 | the tent of hollowed pearl |
| 1113 | 1013 | joining maghrib and ʿishāʾ on a journey |
| 4866 | 4405 | Ibn ʿAbbās on sūrat al-Tawba |
| 1908 | 3476 | the gates of Paradise and Abū Bakr's question |
| 1489 | 212 | Saʿd: «or a Muslim» |
| 7129 | 4286 | the Dajjāl's water and fire |

The Bukhari text of 1489 also holds pages of another hadith (the men in the cave). The
match is still right.

The other 10 are drawn from the 2,118 Six Books pairs that only the full comparison
joins. All 10 are the same hadith, for example Bukhari position 2634 and Muslim 2883
(two men who kill each other and both enter Paradise).

## For Pax

1. Key `cluster_stem6.py` and `cluster_fuse14.py` by position.
2. Decide whether to drop the rarest-stem shortcut. I recommend dropping it: comparing
   every pair takes 2 seconds with an index of stems.
3. 101 candidate clusters hold a Muslim unit whose stored chains the engine drew partly
   from another hadith's text (R6). They are marked `chains_suspect`; do not rely on
   their scores before those chains are bound again.

## Not checked

- 20 pairs show few false matches, not their exact rate. No pair outside the Six Books
  was read, and the large clusters were not read.
- True matches that still fall under the threshold, or whose Companion is bound to
  someone else, were not counted.
- Texts outside Muslim are the engine's cut. Misplaced pages (R2–R5) are not corrected.
- Chains are the stored v61 chains, not the Bukhari candidates (K3).

## Files and reproduction

`clusters_candidate.jsonl`, `clusters_engine_rule.jsonl` (one cluster per line: members
with `book`, `pos`, `num`, `companion`, and the fields of the engine's cluster scores),
`clusters_stats.json`, `pairs_sample.json`.

    TEXT_DIR=/tmp/texts WORK=/tmp/k5 python3 tools/clusters/rebuild.py

`tools/recut/unit_texts.py` and `tools/bukhari/rescore.py` say what the two folders hold.
