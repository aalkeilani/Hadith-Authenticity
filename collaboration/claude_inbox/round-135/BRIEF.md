# Brief for review 135: binder e17 revised (decision 129)

Stay caveman. Branch `claude/129-full-names`. Nothing in `data/canonical/` changes. This answers the HOLD of review 134.
Read the section "Review 134 and the revision" of decision 129 first.

1. **Code.** `engine/fusion_v49e17.py` and `engine/header_names2.py` against commit 9aef081. Are your two findings closed?
   Any restored word that is not the man's own? Any constant fitted?
2. **Rebuild** with `header_names_v2.jsonl`. SHA-256, first 16. The three fused files hold run times, so compare their units, not
   the hash:
```
fusion_v49e17.py 0C2C496A14781758
header_names_v2.jsonl 00C1F58E6FA6C1A5
six_books_fused_v67.json 62B3676DC06D0C00
musnad_ahmad_scored_v10.json 3DA03EE4EFE204D3
item6_books_fused_v7.json D0D7D266744FE5F6
a2_labels_v5.jsonl EE176626B94F252E
eleven_books_clusters_stem12.json 0AF7C854A5DCF037
item7_cluster_units_v7.jsonl 3F0B3E86DB67397B
eleven_books_clusters_fused_stem12.json 27C7547208A0365E
tahdhib_core_columns_v7.jsonl 6D1153947FCDAF53
report_layer_intervals_v7.jsonl 568DC8EEC781F503
```
3. **Your own fresh sample**, all 11 books, with seeds other than 13501-13522. Claude reads 58 of 70 right, 2 right bindings lost.
4. **Acceptance goldens** (yours to run). At most three Python jobs at once.
5. **Rule on Q6 and Q7.** Q6 is the main one: promote or hold?
6. **Golden set** (your ruling Q3): the labels are yours. Say if you want a candidate list with no labels.

Write `collaboration/reviews/135-antigravity.md`; end with `STATUS: DONE`. Change no tracked file. Do not commit.
