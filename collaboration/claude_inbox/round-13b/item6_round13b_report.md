# Item 6 — round 13b proposal: non-name chain terminals (Claude → Pax)

The fix is built into the four parser files behind one flag, `TERMINAL_GUARD`. It defaults to **False**, so chains stay frozen until you verify.

These files replace the round-13 files that did not arrive. They contain round 13 plus this proposal. With the flag off, their output is byte-identical to round 13. The per-book output hashes are unchanged:

| book | hash |
|---|---|
| Muwatta | a7eb3725d9e4 |
| Darimi | e6e8336c11d5 |
| Ibn Khuzayma | 931c7bbdfb8b |
| Ibn Hibban | d253e4767e80 |

To test the fix, set `TERMINAL_GUARD = True` (one line in each file).

## Verification with the flag on

- **Stability:** output is the same on every run and with CR or LF line endings.
- **Golden checks:**
  - Dev scores 100/100.
  - No unit in either dev gold changes: neither my working copy nor the original `golden_item6_dev.jsonl`.
  - None of the 11 acceptance patch units changes.
  - I don't have your acceptance set, so that check is yours.
- **Coverage of the round-13 list:**
  - 77 of the 78 listed units are fixed.
  - The remaining one, IH5779, is kept on purpose. In «عن نافع عن سائبة، مولاة لفاكه بن المغيرة» the word سائبة is a person's name.
  - A rescan finds no listed non-name terminal left.
- **Beyond the list:** 31 more units change. They belong to the same defect classes, and my lexicon scan had missed them; they are listed in the before/after file.

## What changes, by cause (108 units)

| class | fix | listed | also changed |
|---|---|---|---|
| C1 أنّ subject is not a named person | Rule (a) and the second-أنّ path no longer append anonymous, collective or non-person subjects («أن مكاتبا»، «أن الشمس كسفت»، «أن تلبية رسول الله ﷺ»، «أن رجلا يقال له قتادة»). Relational subjects (زوجها، امرأته، عمة له، عمومة له، أباها) are blocked like kin terms. | 43 | 11 |
| C2 bare verb | The verb guard is extended: شهد، تشهد، طيبت، قرأته، وصف | 5 | 0 |
| C3 question construction | «وسألته/وسألناه عن …» means "asked about": it is not a frame, and the aside is skipped («… فقال: حدثنا عطاء» now continues). In «سمع رجلا يسأل X» the link is X. | 5 | 4 |
| C4 unnamed-narrator phrase | Kept as one link: غير واحد (من …)، بعض أصحاب رسول الله، بعض علمائنا، بعض ولد ابن الحنفية (the chain now continues to علي)، بعض آل سالم بن عبد الله | 10 | 0 |
| C5 source-text defect | «ع مه» → عمه; a heading glued to a name («زرذكر الإخبار» → زر); truncated «حدثنا عبد / ابن»; stray «ها» | 8 | 1 |
| C6 transmission-mode note | «نا إملاء وقراءة»، «وكتبته من أصله»، «وقرأته على/عليه» are no longer read as names. **Seven chains used to start with the bogus link «كتبته من أصله», and five chains had stopped after only 1–2 links (IK1428, IK2065, IH1947, IH2886, IH4204); all of these now parse in full.** | 1 | 14 |
| C7 «عن حديث X» | X becomes the link (four Ibn Hibban routes in IH4296 now end at عائشة) | 3 | 1 |
| C8 encounter object | A place («أتيت الحيرة») or a kin participant («لقيت عمي ومعه راية») is no longer taken as a link | 2 | 0 |
| **total** | | **77** | **31** |

## Rulings needed

1. **Gold form for unnamed narrators (C4).** I propose the whole phrase as one link, parallel to the existing «رجل من الأنصار»: «غير واحد», «غير واحد من علمائهم», «بعض أصحاب رسول الله». The alternative is to cut the phrase to its head word. Ten units depend on this.
2. **Relational subjects as kin (C1).**
   - زوجها، امرأته، عمة له، عمومة له، أباها are blocked under the round-12 kin rule, with kind `kin_anon`.
   - The same rule now blocks Darimi 2293 «أن عمها أخا أبي القعيس جاء يستأذن»: a kin term followed by a description, not a name. Before this patch it appended «أخا أبو القعيس».
3. **Anonymous participants on the second-أنّ path (C1, the 11 extra units).** The round-10 behaviour used to append, for example, «أن أبا هريرة أخبره أن أعرابيا بال في المسجد» as «… > أبو هريرة > أعرابي». It no longer does. One exception is kept: an anonymous subject who goes on to tell the report, even after an aside, is still a link. In D1618 «أن رجلا من الشام وكانت له صحبة … أخبره» the chain is unchanged.
4. **«سمع رجلا يسأل X» → X (C3).** The link is the person who answered. This affects M781, M873, M1466, M1541 and IH6096.

## Still incomplete (the chain is now short rather than wrong)

- **IK1031:** the true chain continues past ابن إسحاق to عبد الرحمن بن الأسود → أبيه → ابن مسعود. The name comes after the topic in «وحدثني عن تشهد رسول الله … عبد الرحمن بن الأسود».
- **IK3318:** the chain ends at عروة. The ابن المسيب → أبو هريرة route is not yet recovered.
- **IH481 and IH6096:** the chain stops at منصور / الأسود بن يزيد. It could continue to أبو عثمان → أبو هريرة and to ابن مسعود.

## Effect on `an_subject` with the flag on

| kind | round 13 | 13b on |
|---|---|---|
| athar_source ✓ | 842 | 800 |
| kin_named ✓ | 17 | 16 |
| kin_anon ✗ | 18 | 27 |
| participant ✗ | 10 | 10 |
| reattributed ✗ | 3 | 3 |

✓ = appended, ✗ = blocked.

- Most of the 42 subjects that leave `athar_source` are anonymous or non-person. They now get `null`, which bears on your provisional reading 2.
- The relational subjects move to `kin_anon`.
- IK4351 («أن أباه شهد») moves from `kin_named` to `kin_anon`.

## Files

`item6_round13b_changes.jsonl` has one row per changed unit (108 rows). Each row gives:
- book and seq;
- class;
- whether the unit was on the round-13 list;
- the round-13 and 13b chains;
- the round-13 and 13b `an_subject`;
- an isnad excerpt.
