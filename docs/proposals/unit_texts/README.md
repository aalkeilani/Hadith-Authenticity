# R8: the right text for each unit, and what the wrong ones did to the clusters

PROPOSAL and report, 2026-12-24. Nothing under `data/` or `engine/` changed.

## Answer

- **4,214 of Muslim's 4,638 stored texts were taken from another hadith** with the
  same printed number (Abū Dāwūd 21, Ibn Mājah 4, Bukhari 2, Nasāʾī 2, Tirmidhī 0).
- **Cause:** `engine/matn_extract.py` looks a text up by printed number and keeps
  the first (`raw.setdefault(num, body)`). Muslim's numbers restart in each kitāb.
  Repeating that lookup gives back all 31,063 stored texts exactly.
- **The Explorer now shows each unit's own text**, from `unit_texts.jsonl` here.
- **The cross-book clusters have the same defect.** Of the 345 stored clusters with
  a Muslim unit, **295 (86%) certainly hold a Muslim unit matched on another
  hadith's text**; in 273 that is true of every Muslim unit.

R1 counted 4,147 repeated texts. The number here is higher because it compares the
source of each text, not only its wording.

## The new texts

Each body is taken by position: the engine's cut, minus the units it stores no chain
for. The engine's matn step is then applied unchanged. Muslim needs one more thing.
The engine's cut runs on into other hadiths, and in 1,330 units the matn step then
picks a passage that starts in one of them. So a Muslim body ends where its own
record ends (R6).

| Book | Units | Text replaced | was another hadith | ran on |
|---|---:|---:|---:|---:|
| Muslim | 4,638 | 4,321 | 4,214 | 107 |
| Abū Dāwūd | 5,131 | 21 | 21 | 0 |
| Ibn Mājah | 4,312 | 4 | 4 | 0 |
| Bukhari | 7,064 | 2 | 2 | 0 |
| Nasāʾī | 5,702 | 2 | 2 | 0 |
| Tirmidhī | 4,216 | 0 | 0 | 0 |

Check: every one of the 4,638 Muslim texts now lies inside the unit's own record.
Before, 4,188 did not. (A few of the 4,214 have the same wording as their own.)
In two units the matn step leaves nothing, so the opening of the hadith is shown.

## The clusters

`engine/cluster_stem6.py` takes texts by printed number (first one wins).
`engine/cluster_fuse14.py` takes chains by printed number too, but there the last one
wins, so text and chains can come from two different hadiths.

| Stored clusters with a Muslim unit | |
|---|---:|
| all | 345 |
| a Muslim unit certainly has another hadith's text | 295 |
| a Muslim unit certainly has another unit's chains (affects the cluster score) | 322 |
| Muslim units only, no other book | 290 |

"Certainly": a stored member is (book, number, Companion), which can fit several
units. It is counted only if no choice of unit makes it right.

Repeating the clustering with texts taken by position:

| | as stored (repeated) | by position |
|---|---:|---:|
| clusters | 3,744 | 3,856 |
| clusters with a Muslim unit | 351 | 655 |
| clusters with both Bukhari and Muslim | **16** | **125** |

Only 49 of the 351 stay as they are. This is an estimate, not a new cluster file: the
repeat gives 3,584 of the 3,666 stored clusters identically. The rest differ mainly
because the engine breaks ties between equally rare stems in an arbitrary order. 22 of
the 31,063 signatures (in the Sunan books) are not reproduced; I did not find out why.
(R9 found it, a spelling rule, and rebuilt the clusters: `docs/proposals/clusters/README.md`.)

## For Pax

1. Key `matn_extract.py`, `cluster_stem6.py` and `cluster_fuse14.py` by position,
   not by printed number, and run them again.
2. Until then, do not rely on corroboration scores of clusters that include Muslim.
   The Explorer says so on those cards.
3. Other scripts read `matn_units.jsonl` by (book, number) as well
   (`daraqutni_eval*.py`). Their results were not checked.

Unit scores do not use these texts and are not affected.

## Not checked

- 12 random Muslim texts and the 29 in other books were read against their
  source or by opening words. The rest rests on the containment check.
- The matn step itself is the engine's. It can start late or show only one quoted
  phrase of a long hadith.
- Outside Muslim, a text can still contain misplaced pages (R2–R5) or editor's text
  (Bukhari position 123 does).
- Cluster scores were not computed again.

## Files and reproduction

`unit_texts.jsonl` (`book`, `pos`, `num`, `why`, `text`), `unit_texts_stats.json`,
`cluster_texts_stats.json`. With the six raw texts in TEXT_DIR:

    TEXT_DIR=/tmp/texts python3 tools/recut/unit_texts.py
    TEXT_DIR=/tmp/texts python3 tools/audits/cluster_texts.py
