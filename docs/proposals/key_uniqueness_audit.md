# B1: Key-uniqueness audit of the canonical stack (report, 2026-12-22)

This report is read-only; nothing under `data/` changed. Tool: `python3 tools/audits/key_uniqueness.py`. Numbers: `key_uniqueness_audit.json`. It measures findings F-1 to F-4 of `docs/IMPROVEMENT_PLAN.md` and adds new ones.

## Summary

- **No printed number is a safe unit key.** 7 of the 11 books repeat printed numbers. In Muslim, 4,494 of 4,638 units share their number with another unit.
- **Three key conventions are in use** for the same `key` field: printed number as a string, `seq` as an integer, and `seq` as a string.
- **Position is the only key that always works.** Every sidecar that was checked lines up with the fused unit list by position, with no mismatch.
- **Narrators:** the row index (uid) is unique and consistent across chains, graph and Layer-3. The posterior file's `entry|header[:20]` key is not: 79 posteriors hit more than one row, and 4 rows stay ambiguous.

## 1. Unit keys in the fused files (F-1)

| book | units | repeated numbers | units under a repeated number | `seq` unique? | repeated (num, score) pairs among scored units |
|---|---|---|---|---|---|
| Bukhari | 7,064 | 2 | 4 | no seq field | 2 |
| Muslim | 4,638 | 347 | 4,494 | no seq field | 28 |
| Abū Dāwūd | 5,131 | 21 | 42 | no seq field | 0 |
| Tirmidhī | 4,216 | 0 | 0 | no seq field | 0 |
| Nasāʾī | 5,702 | 1 | 3 | no seq field | 0 |
| Ibn Mājah | 4,312 | 4 | 8 | no seq field | 0 |
| Muwaṭṭaʾ | 1,893 | 115 | 1,753 | yes | 122 |
| Dārimī | 3,565 | 30 | 60 | yes | 0 |
| Ibn Khuzayma | 4,559 | 1,491 | 2,983 | yes | 0 |
| Ibn Ḥibbān | 7,699 | 65 | 390 | yes | 7 |
| Aḥmad | 27,028 | 0 | 0 | no seq field | 0 |

F-1 counted 4,147 duplicate values in Muslim; that is 4,494 units minus 347 distinct repeated numbers. New here: Ibn Khuzayma (1,491 repeated numbers), the Muwaṭṭaʾ (115) and Ibn Ḥibbān (65) repeat too, because one printed number covers several units. Their `seq` is unique. Adding the score to the key does not rescue it: Muslim still has 28 repeated (number, score) pairs and the Muwaṭṭaʾ 122.

## 2. Sidecar keys (F-2, F-3)

| artifact | Six Books and Aḥmad | Item-6 books | rows whose key is ambiguous in the fused file | positional check |
|---|---|---|---|---|
| Item D `tahdhib_core_columns.jsonl` | printed number (str) | `seq` (int) | 3,582 of 60,842 (Muslim 3,535) | 60,842 of 60,842 rows match the scored units by position (key and score) |
| Item G `report_layer_intervals.jsonl` | printed number (str) | `seq` (str) | 221 of 7,235 (Muslim 214) | a sample, so not positional; joined on (key, score): 2 rows still ambiguous |
| `matn_units.jsonl` | printed number + `idx` | not present | 4,551 of 31,063 by number | `idx` equals the position for 31,063 of 31,063 |
| `item7_cluster_units.jsonl` | printed number (str) | `seq` (str) | 4,551 of 75,669 | row order = fused order for the Six Books (A2: 31,063 of 31,063) |
| cluster members (`eleven_books_clusters_stem6.json`) | printed number (str) | `seq` (str) | 690 of 8,534 (Muslim 684 of 710) | none: members carry no position |

A join of Item D to Muslim by key would be ambiguous for 3,535 of its 3,649 rows (F-3). By position, all 60,842 Item D rows match. The cluster file is the weakest: its members carry only (book, number, Companion), so 684 of Muslim's 710 member references cannot be tied to a unit by key alone. The Explorer resolves most through the cluster root and marks the rest ambiguous (A2).

**Effect on the Explorer today.** It joins Item G on (book, key, score). In Muslim, 2 interval rows match two units each, so each of those intervals is shown on both units of its pair. The index's own `interval_ambiguous` counter (0) only checks the reverse case, several interval rows for one unit. A `pos` field would remove this.

## 3. Narrator keys (F-4)

- **uid (row index)** of `tahdhib_merged_v49ks.jsonl`: 11,047 rows. It is used by every chain, by the 88,405 graph edges and the 88,697 Layer-3 edges. No edge is repeated, and no uid is out of range.
- **`entry`** is not a key: 3,278 rows have an empty entry number, and 564 entry values repeat.
- **`entry|header[:20]`**, the posterior key: 128 keys cover 388 rows. Even `entry|full header` repeats for 28 keys (71 rows).
- **Posteriors** (`fit_pass1_ent19_posteriors.json`, 6,529 rows): every posterior matches at least one row. 79 hit several rows. An exact-header tiebreak resolves all but 4 rows: uids 94, 95, 525, 526.

## 4. Recommended keys

- **Units: `(book, pos)`**, where `pos` is the 0-based index in the book's fused list. It is unique by construction, and it is what the Explorer's permalinks already use. Keep the printed number and `seq` as display fields only.
- **Narrators: `uid`**, the row index, written explicitly into every file that refers to a narrator, including the posteriors.

## 5. Migration note for Pax

1. **Write `pos` into every unit row** of the three fused files at the next rebuild, and into each sidecar row (Item D, Item G, `matn_units`, `item7_cluster_units`, cluster members). One pass over the existing files can add it, since positions are already implicit in row order.
2. **Give cluster members a `pos`.** This is the only artifact where the unit cannot be recovered at all for some rows. `engine/cluster_stem6.py` has the unit index when it writes each member.
3. **Use one type per field.** `key` is a string in Item G and an integer in Item D for the same books. Prefer explicit `num` (str), `seq` (int) and `pos` (int) fields over an overloaded `key`.
4. **Write `uid` into the posterior rows** when the fit is written. The 4 ambiguous rows (94, 95, 525, 526) then need no tiebreak.
5. **Freeze the unit order.** `pos` is only stable if the fused lists are not re-cut. The K4 text re-cut removes Bukhari's two duplicate bullets (28 and 62), which shifts later positions. Any re-cut should ship a `pos` map from the old order to the new one.

## Not checked
- `pass2_delta_pair_rank5b.jsonl` and `pass2_bt_rank5.json` were not audited. They carry uids, and the delta file also has an empty `entry` on its first row.
- The dev and held-out goldens under `golden/` were not opened.
- The positional check covers the artifacts listed above. Others built from the same order may differ.
