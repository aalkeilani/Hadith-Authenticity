# Part (a), round 4: death_fix.py (the fourth parser), and the census data request

Status: diagnostic report; proposals only. Severity scale as agreed.
Reproduction: `repro_death_fix.py <project_dir>`: 9 reproduce, 1 control passes.

## 1. Provenance: confirmed, with two corrections to the diagnosis

I ran death_fix.parse_ar_num on the exact stored snippets of all 15 teen-plus-hundred candidates in the dates table. **All 15 stored values equal parse_ar_num's output**, so death_fix.py is the producer.

Two corrections to your round-3 diagnosis:
* **Row 6508 (104):** TEENS **does** contain "اربع عشره". The input is "اربع وعشره" with a و, which matches no key. The code then falls through to the first unit in dictionary order, giving 100 + 4.
* **Row 6592 (109):** the stored snippet is "توفي سنة تسع  عشرة ومئة" with a **double space**. You tested the single-space form, which gives 119; the stored form gives 109. This is a separate defect (D1), not the و case.

## 2. Findings

| ID | Severity | File/line | Defect | Measured / reproduced |
|---|---|---|---|---|
| D1 | 1 | death_fix.py 25-28 | TEENS matched as literal substrings with one space; any double space defeats the key, and the code falls through to the first unit word | Row 6592: 109 (expected 119). In the enumeration, every double-space teen input that reached death_fix was repaired wrong |
| D2 | 1 | 25-39 | A و before the second teen word ("أربع وعشرة") matches no TEENS key, so the ten is dropped | Row 6508: 104 (most likely 114; the source wording is irregular, so check the edition) |
| D3 | 2 | 31-39 | Outside the teen path, it adds the first hundreds word + the first TENS word + the first UNITS word found **anywhere** in the 50-character snippet. An age clause or a second year gets summed. The 30-400 gate lets the result through | "ست ومئة وهو ابن ثمانين" (stage-1 gives 680) is repaired to 186; "أربع ومئة وله سبع وسبعون سنة" to 174. These are exactly the inputs stage-1 pushes above 400 |
| D4 | 3 | 25-39 | The key chosen follows dictionary order, not position in the text; alternatives collapse to one value | "لإحدى عشرة ليلة خلت سنة ثلاث عشرة ومئة" gives 111; "ست عشرة أو سبع عشرة ومئة" gives 116, and the alternative is lost. No corpus trigger seen |
| D5 | 3 | 16, 21-24 | The hundreds regex lacks the مائة-spelled fused forms (ثلاثمائة) and reads split "ثلاث مئة" as مئة + unit | "...وثلاثمائة" gives 120 for 321; "ثلاث مئة" gives 103. Latent: these inputs don't exceed 400 at stage-1 |
| D6 | 3 | 14 | The genitive "اثنتي عشرة" (the form after سنة) is missing; only the nominative "اثنتا" is listed | Gives 110 for 112. Latent unless an age clause pushes stage-1 above 400 |
| D7 | 2 (provenance) | 49-53 | The value is overwritten in place with no marker (no original value, no "repaired_by"); the only record is stdout. Failures (None, or outside 30-400) are not logged, stay above 400 and are later dropped silently by the sanitizer's 360 ceiling | That is why the producer of 113 to 119 took a round to find. The 17-candidate count is from the docstring; I can't list the 17 |
| D8 | 2 | whole design | The fix patches one data generation (v33 to v33f), not the parser. extract13 still emits x1000 (stage-1 v13 stores 1004/1009). Any candidate harvested after v33 isn't repaired: the sanitizer's zone re-harvest produces 1003 to 1009, which the ceiling discards. A stage-1 re-run without death_fix in the chain brings every x1000 back | This is the "silent no-op patch" class from your doctrines, in data form |

**Net:** when the stage-1 output is a clean teen-plus-hundred phrase with single spaces, death_fix repairs it correctly (7 of 7 forms enumerated). D1 to D3 are where it writes a wrong value, and that value then passes its own gate.

## 3. Two notes on your contamination readings
Neither changes the census; both show why the census needs context and not just snippets.
* **Row 1592, Khalaf ibn Khalid:** 271 and 181 are not two foreign deaths. The 271 snippet is "مات ببغداد سنة إحدى وثمانين ومئة وهو ا[بن تسعين]", that is 181 plus an age of 90 (F2). So the row holds one year (181), twice, one copy inflated. Whether 181 is this Khalaf's or the other Khalaf's in the tamyiz pair needs the surrounding text.
* **Rows 8826 / 2022, Abu Sa'id al-Khudri:** 138 is 64 + an age of 74 (F2). If the clause is about Abu Sa'id, 64 is a known alternative report for his death, and this is a summing artifact on his own clause, not contamination. That too needs context.

## 4. Census: yes, please send the rebuilt table

**Fields I need, per KEPT candidate in tahdhib_merged_v49e4s.jsonl:**
1. row index, row header, entry number, member_rows;
2. value, plus the **full untruncated** DEATH_RE match;
3. `source` (the speaker extracted by death_candidates);
4. origin: zone re-harvest or old candidate; if old, which generation produced it, and whether death_fix rewrote it;
5. the member chunk index it came from, and the chunk's TOC title;
6. character offset of the match inside the chunk text, and the zone start offset (the روى عنه position, or -1);
7. **context:** 300 characters before the match and 150 after, from the chunk text.

**Also, per chunk:** the character offsets of any numbered header line found inside the chunk text after its own header. That is what separates slicer bleed from in-entry mentions.

**Why each field matters:**
* Comparison passages and teacher/student notices are told apart by what precedes the verb ("قال: مات أيوب... ومات منصور" vs "روى عنه فلان ومات قبله").
* Slicer bleed is told apart by a foreign entry header between the subject's header and the clause.
* Age artifacts can be identified from the value alone.

**Classes I'll use:**
* your four: comparison passage, teacher-student notice, age-summation artifact, slicer bleed;
* three more, because the screen already shows them: kin notice (أبوه / ابنه, F11), event-dated clause about another person (قتل الوليد / مات يزيد), and a duplicate clause harvested twice;
* "subject's own" as the control class.

Every row gets one line: row, mechanism, the candidate values behind med_death, and the snippet evidence. Rows that can't be decided go in their own list, not into a guessed class.

**Format:** the tool will run on your export as-is and emit a proposal table only. Patch sketches will be confined to the harvest boundary (which clauses enter the zone) and labelled as sketches.
