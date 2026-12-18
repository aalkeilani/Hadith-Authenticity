# K9: Shuʿba b. al-Ḥajjāj has no posterior, and v61 stores his name as other men (report for Pax, 2026-12-18)

This report is read-only. Nothing under `data/` or `engine/` changed. Pax decides the fix. Tool: `tools/bukhari/shuba_report.py`; data: `shuba_bindings.json`.

## 1. Shuʿba's row is empty, so he has no posterior

Shuʿba's Tahdhib row (uid 2432, entry 2739, «ع») has no critics' verdict groups, `teachers_n = 0` and `students_n = 0`. Its only death year (160) comes from Taqrib. The graph still has 681 edges for him, so his teacher and student lists were parsed elsewhere, but his verdict groups were not. With no groups, entry 2739 is absent from `fit_pass1_ent19_posteriors.json` (keyed `entry|header[:20]`). He is scored on priors alone.

Repro: `python3 -c "import json;r=[json.loads(l) for l in open('data/canonical/tahdhib_merged_v49ks.jsonl')][2432];print(r['groups'],r['teachers_n'],r['students_n'])"` prints `[] 0 0`.

485 book-coded backbone rows have an empty parse like this: no groups, 0 teachers and 0 students. 39 of them are used by the candidate Bukhari chains, across 1,741 unit-uses, and Shuʿba alone accounts for 745. ʿĀʾisha (741) and most of the others are Companions (many of them women), for whom the model needs no verdicts. **Shuʿba is the one major narrator among the empty rows.**

## 2. His verdict exists but was never linked

* **al-Jarḥ wa al-Taʿdīl**, entry idx 6620 (printed no. 1609), «شعبة بن الحجاج … أبو بسطام». `jarh_verdicts.jsonl` holds its verdict: Abū Ḥātim, «ثقة». But `jarh_links_strict.jsonl` marks entry 6620 **UNMATCHED**, so the verdict never reached row 2432. The row's own `cross_book_refs` already cite «الجرح والتعديل ٤ / الترجمة ١٦٠٩», which is this entry.

* **al-Tārīkh al-Kabīr**, entry idx 5539 (no. 5527), «شعبة بن الحجاج بن الورد، الواسطي، أبو بسطام». It has no strict link, and it carries Sufyān's «شعبة أمير المؤمنين في الحديث». Its body also shows the K4 page-order defect: text from «الجزء 9» and «الجزء 5» is interleaved inside the entry. `tarikh_kabir.txt` has the same Shamela export problem as `bukhari.txt`.

Suggested fix: link Jarḥ idx 6620 → uid 2432 (and Tārīkh idx 5539) under the strict rules, re-merge the verdicts and refit. Re-parse the Tahdhib entry 2739 for its critics' groups.

## 3. What v61's stored chains hold where the text says «شعبة»

Method: v61's own extractor (`engine/fusion_v49e11.py`, imported read-only) re-reads each unit's first chain. Where it has the same length as the unit's first stored v61 chain, the stored row is read at each «شعبة» / «شعبة بن الحجاج…» position. **2,101** aligned mentions are read this way across the Six Books.

| stored row | header | mentions |
|---|---|---|
| 212 | ١٨٦- ع: إبراهيم بن طهمان بن شعبة الخراساني، أبو سعيد الهروي . ولد بهراة، وسكن ني | 1,479 |
| 8871 | ٢٣٦١ - ع: سعيد بن منصور بن شعبة الخراساني أبو عثمان المروزي ، ويقال: الطالقاني،  | 389 |
| 528 | أشعث بن شعبة المصيصي، أبو أحمد، أصله خراساني، سكن الثغور. | 90 |
| 1872 | ٢٠١٦ - ق: زهير بن محمد بن قمير بن شعبة المروزي ، نزيل بغداد، كنيته أبو محمد، ويق | 47 |
| None | (unbound) | 11 |
| 3164 | ٣٦٤٥ - ع: - عبد الله بن وهب بن مسلم القرشي، الفهري ، أبو محمد المصري الفقيه، مول | 4 |

| book | units aligned / with a stored chain | «شعبة» mentions read | → 2432 Shuʿba | → 212 Ibn Ṭahmān | → 8871 Saʿīd b. Manṣūr | → 528 Ashʿath b. Shuʿba | → 1872 Zuhayr b. Muḥammad |
|---|---|---|---|---|---|---|---|
| Bukhari | 7,064 / 7,064 | 782 | 2 | 551 | 161 | 39 | 29 |
| Muslim | 1,617 / 4,638 | 127 | 0 | 28 | 6 | 0 | 0 |
| Abu Dawud | 5,116 / 5,131 | 247 | 0 | 191 | 33 | 15 | 7 |
| Tirmidhi | 4,216 / 4,216 | 243 | 0 | 200 | 34 | 9 | 0 |
| Nasa'i | 5,701 / 5,702 | 529 | 0 | 395 | 100 | 24 | 10 |
| Ibn Majah | 4,309 / 4,312 | 173 | 0 | 114 | 55 | 3 | 1 |

Every one of those rows carries «شعبة» in its nasab: Ibrāhīm b. Ṭahmān **b. Shuʿba**, Saʿīd b. Manṣūr **b. Shuʿba**, Ashʿath **b. Shuʿba**, and Zuhayr b. Muḥammad b. Qumayr **b. Shuʿba**. This is a substring bind, and its effect is that chains in which Shuʿba narrates are scored with another man's reliability. Only 2 of the aligned mentions land on Shuʿba's own row.

**The binder in today's engine file does not reproduce this.** Replayed on today's inputs, `fusion_v49e11.bind_chain` binds «شعبة» to 2432 in 754 of 797 Bukhari mentions. But it reproduces only 93 of 387 stored Bukhari chains among the first 400 units, so v61's stored chains came from an earlier binder state or earlier inputs. (K5's exact match was for scoring, not binding.) Consequence for Pax: a rebuild with the current binder would route Shuʿba to row 2432, and his missing posterior would then hit roughly 750 Bukhari units at once. Fix §1–2 before rebuilding.

## Not checked
- Muslim aligns only 1,617 of 4,638 units, because its printed numbers repeat per kitāb and the stored-by-number lookup picks the first. Its counts are partial.
- Only each unit's first chain is read; ح routes are not.
- No Taqrib grade is used or shown.
- The other 484 empty rows were not inspected one by one.
