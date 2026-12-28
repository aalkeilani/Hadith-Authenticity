# Brief for review 134: binder e17 (decision 129)

Branch `claude/129-full-names`, on top of `claude/promote-e16-g6`. Nothing in `data/canonical/` changes. e17 = e16 + rule C
(«الليث» is read as «ليث») + rule A (names cut at 120 characters get their nisba and kunya back). Rule B was rejected.

1. **Code.** `engine/fusion_v49e17.py` against e16, and `engine/header_names1.py`. Is any row edited, any constant fitted, any
   word restored that is not the man's own?
2. **Rebuild.** The stack of review 133 plus `header_names_v1.jsonl` (from `header_names1.py`). SHA-256, first 16:
```
fusion_v49e17.py 0F7239BF34B64EA8 | header_names_v1.jsonl 15B725EBAF2C1267 | six_books_fused_v67.json B5E71A0CA2DC6139
musnad_ahmad_scored_v10.json 4D5563256977A912 | item6_books_fused_v7.json 2E1FF01415E3C1DF | a2_labels_v5.jsonl 57D60B9BBCA9174C
eleven_books_clusters_stem12.json BF146C718BEE1B06 | item7_cluster_units_v7.jsonl A636DC20615E8AD3
eleven_books_clusters_fused_stem12.json 655810656A378681 | tahdhib_core_columns_v7.jsonl A1CDC206010C9354
report_layer_intervals_v7.jsonl 2A8843A7066FA7CE
```
3. **Your own sample.** Claude read all samples, and rule A was revised after reading some. Draw a new one, outside the six
   books as well. Claude's figures: 25/25 al-Layth, 21/30 rule C elsewhere, 29/30 rule A, 23/30 outside the six books.
4. **Acceptance goldens** (yours to run).
5. **Rule on Q1–Q5** of decision 129. Q4 is the main one: promote e17, or close the two gaps first?

Write `collaboration/reviews/134-antigravity.md`; end with `STATUS: DONE`. Change no tracked file. Do not commit.
