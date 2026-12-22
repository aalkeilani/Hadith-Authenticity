# B3: Non-narrator rows in the narrator table (report, 2026-12-22)

This report is read-only; nothing under `data/` changed. Tool: `python3 tools/audits/front_matter_rows.py`. Full row list: `front_matter_rows_audit.json`. It measures finding F-6, which named rows 0 and 1 only.

## Summary

- **947 of the 9,831 backbone rows are not narrators**, and 17 more are real biographies under a broken header.
- **Chains do bind to them:** 915 units (982 links) across the eleven books bind a non-narrator row, and 529 units bind a broken-header row.
- **Most of these bindings are recoverable.** The largest group is alias lists: the chain says «غندر» and binds the lookup row that explains who Ghundar is, not Muḥammad b. Jaʿfar himself.
- **620 non-narrator rows have teacher–student edges in the graph, and 13 have a fitted posterior.**

## How rows were classified

The test is conservative. It uses the header text and whether the row carries any biography data (teacher or student lists, critics' verdicts). A missing `entry` number alone is not a signal: 2,106 backbone rows lack one, and most are real narrators.

| class | rows | bound by some chain | what it is |
|---|---|---|---|
| alias list | 718 | 105 | laqab and kunya lookup lists («غندر: محمد بن جعفر • الغول: …») |
| cross-reference or error note | 173 | 61 | mubhamāt pointers («X. عن: رجل …») and «ومن الأوهام» notes on names that are errors |
| front matter | 39 | 8 | the editor's introduction and al-Mizzī's preface, before the first «من اسمه» section |
| bare fragment | 17 | 5 | a header that starts mid-sentence, with no lists or verdicts |
| fragment with data | 17 | 11 | a mid-sentence header whose row does carry lists or verdicts: a real biography filed under a broken header |

## Bindings by book

| book | units | units binding a non-narrator row (links) | units binding a broken-header row (links) |
|---|---|---|---|
| Bukhari | 7,064 | 176 (180) | 10 (10) |
| Muslim | 4,638 | 54 (54) | 6 (6) |
| Abū Dāwūd | 5,131 | 91 (94) | 16 (16) |
| Tirmidhī | 4,216 | 34 (36) | 6 (6) |
| Nasāʾī | 5,702 | 112 (125) | 24 (26) |
| Ibn Mājah | 4,312 | 50 (51) | 10 (10) |
| Muwaṭṭaʾ | 1,893 | 10 (10) | 0 (0) |
| Dārimī | 3,565 | 18 (18) | 1 (1) |
| Ibn Khuzayma | 4,559 | 24 (25) | 3 (4) |
| Ibn Ḥibbān | 7,699 | 144 (185) | 362 (375) |
| Aḥmad | 27,028 | 202 (204) | 91 (91) |
| **all** | **75,807** | **915 (982)** | **529 (545)** |

## The rows that take the most bindings

| uid | class | links | header |
|---|---|---|---|
| 116 | fragment with data | 372 | أحمد الجصاص. قال أبو بكر الخطيب: كان ثقة. وقال أبو القاسم: مات سنة ثما |
| 8017 | alias list | 179 | غندر: محمد بن جعفر البصري. • الغول: عبد العزيز بن يحيى الكناني، لقب بذ |
| 8079 | alias list | 114 | وهبان: وهب بن بقية الواسطي. • وهيب بن الورد، هو: عبد الوهاب بن الورد ا |
| 2464 | fragment with data | 89 | قال عبد الله: يا أبا إسحاق عن من هذا؟ قال: قلت: هذا من حديث شهاب بن خر |
| 7989 | alias list | 46 | عارم: أبو النعمان محمد بن الفضل السدوسي. • عباد: عبد الرحمن بن إسحاق ا |
| 7812 | alias list | 38 | الأزرق: جماعة، منهم: إسحاق بن يوسف الأزرق، وغيره. • الأسود: جماعة، منه |
| 7916 | alias list | 31 | رستة: عبد الرحمن بن عمر الزهري الأصبهاني. • الرشك: يزيد بن أبي يزيد ال |
| 8578 | alias list | 30 | ابنة واثلة بن الأسقع، هي فسيلة (ق) ، وقيل: خصيلة وقيل: جميلة. تقدمت. • |
| 7965 | alias list | 26 | شباب: خليفة بن خياط. • شقران: مولى رسول الله ﷺ، قيل: اسمه صالح. • شقوص |
| 2299 | fragment with data | 25 | ويختلفون في حديثه. وقال أحمد بن عبد الله العجلي : سماك بن حرب بكري جائ |
| 8275 | cross-reference or error note | 20 | نافع مولى ابن عمر. عن: رجل من الأنصار، عن كعب بن عجرة في الحلق والفدية |
| 7804 | alias list | 19 | الأحدب: جماعة، منهم: واصل الأحدب، وغيره. • الأحرد، هو: مسلم بن عبد الل |
| 2479 | fragment with data | 18 | يماميا. قال يحيى : لم يكن زمعة بالقوي وهو أصلح من صالح بن أبي الأخضر.  |
| 8272 | cross-reference or error note | 18 | منصور بن عبد الرحمن الحجبي. عن: خاله، وعن أمه. خاله هو مسافع بن شيبة،  |

What these show:

- **Alias lists (8017, 8079, 7989, …).** Each row is a page of al-Mizzī's laqab index. A chain mention such as «غندر» or «عارم» matches the row because the laqab is its first word. The intended narrator is named in the same row («غندر: محمد بن جعفر البصري»), so each binding can be redirected by rule.
- **Row 116** has the header «أحمد الجصاص. قال أبو بكر الخطيب: كان ثقة…»: the tail of one biography, with 30 teachers, 31 students and 3 verdict groups attached. It takes 372 links, most of them from Ibn Ḥibbān, whose 375 broken-header links are the largest in the book table. The row needs to be re-split so its data sits under the right name.
- **Front matter (rows 0, 36, 26).** The editor's «قالوا في الإمام المزي» and al-Mizzī's preface are bound 7, 4 and 3 times.

## Suggested fixes for Pax

1. **Mark non-narrator rows** with a `row_kind` field (`front_matter`, `alias_list`, `cross_ref`, `fragment`) and make every binder skip them. The json lists all of them with their class.
2. **Resolve alias-list bindings to the narrator the alias names.** The 105 bound alias rows are a ready work list.
3. **Re-split the 17 broken-header rows** (116, 2464, 2299, 2479, 1924, …) so their lists and verdicts sit under the narrator's own header.
4. **Remove graph edges and posteriors that sit on non-narrator rows** at the next rebuild: 620 rows have edges and 13 «ومن الأوهام» notes have posteriors.
5. The Track K candidate binder already avoids the front-matter rows since K8. It should take the `row_kind` field once it exists.

## Not checked
- The classification is pattern-based. Each class was spot-read (about 6 rows each), not read in full. A row is only classed as non-narrator when it has no biography data, so false positives should be rare, but real non-narrator rows that match no pattern are missed.
- Which narrator each mis-bound mention meant was not resolved; v61 does not store the mention text.
- Synthesis rows (uid above 9830) were not classified.
- No Taqrib grade was used.
