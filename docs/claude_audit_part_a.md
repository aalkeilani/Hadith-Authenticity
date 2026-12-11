# Part (a) audit: date parsers in extract13.py and the Taqrib path

Status: diagnostic report. No fixes applied; fix directions below are proposals only.
Run: Python 3.13 in my sandbox (you verified the 1004 case on 3.12.3; nothing here depends on the minor version).
Reproductions: `repro_part_a.py <project_dir>` runs every case below against your files and prints actual vs expected. It writes nothing to the project directory. All 41 cases reproduce on the supplied code.

## Severity scale (as agreed)
1. Corrupts canonical outputs now (measured in a canonical artifact you supplied).
2. Corrupts outputs for inputs present in the corpus (seen in your samples, footprint in canonical artifacts not measurable from what I have).
3. Latent, no trigger found.

## Routines that turn text into a year or a count (inventory)

| # | File | Line | Routine | Converts |
|---|---|---|---|---|
| R1 | extract13.py | 599-605 | UNITS / TENS / HUNDREDS tables | number words to integers |
| R2 | extract13.py | 612-643 | `parse_year` | year span to int or [lo, hi] |
| R3 | extract13.py | 606-610, 669-673, 701-705 | CALIPHS lookup | "في خلافة X" to a reign interval |
| R4 | extract13.py | 656-661 | DECADES branch in `death_candidates` | "بعد/قبل/حدود/نحو + decade" to an interval |
| R5 | extract13.py | 645-646, 652-708 | DEATH_RE, BIRTH_RE, `death_candidates`, `extract_dates` | selects the span that R2 reads |
| R6 | taqrib_join5.py | 16-20 | ORDINALS / TABAQA_RE | tabaqa ordinal words to 1..12 |
| R7 | taqrib_join5.py | 21, 78-91 | DEATH_T_RE + century resolver in `parse_taqrib` | Taqrib death span to a year |
| R8 | taqrib_deaths_fix.py | 31-65 | DEATH2, AGE_CUT, tabaqa override, resolver, window guard | corrected Taqrib death and tabaqa |
| R9 | taqrib_join5.py, taqrib_deaths_fix.py | 14, 19 | `parse_year` and `norm` imported from **extract9.py** | not extract13 (see I2) |

Abjad: not present. No supplied routine consumes abjad input.

## How I measured
* Enumerated every year 1 to 399 in three spellings (Bashshar's مئة, Taqrib's مائة, the ثنتين variant) through `parse_year`. With مئة spelling: 256 correct, 88 wrong values, 55 None.
* Re-read every stored death candidate in `claude_dates_table.jsonl` from its snippet with an independent reference reader, then hand-checked every disagreement. 2,622 candidates were comparable (snippet not truncated mid-span).
* Ran `taqrib_join5.parse_taqrib` + `taqrib_deaths_fix.py` on your 40 Taqrib sample pages exactly as supplied. extract9.py was not supplied, so I used extract13's `norm`/`parse_year` as a stand-in. The sandbox output matched canonical `taqrib_fixed.json` on **461 of 461** comparable entries (the last entry on each page was excluded because it continues on an unsampled page). So on these inputs the stand-in behaves like your extract9; that is evidence, not proof (I2).
* Hand-labelled the expected year for all 130 year-bearing death clauses in the Taqrib sample, using the century convention Ibn Hajar states on sample page 75 plus the edition's bracketed markers. Result: **94 correct, 17 wrong value, 19 lost (None)**.
* Ran DEATH_RE + `parse_year` over the 40 Tahdhib sample pages: 47 death clauses, **37 correct, 4 wrong, 6 lost**.

## Severity 1

### F1. "X ومئة" is read as multiplication: the 1004 mechanism and its siblings
* **File/line:** extract13.py 623-624 (conjunction strip), 630-631 (unit x hundred rule), 600 (عشر/عشرة in UNITS).
* **Mechanism:** Line 623 strips the proclitic و from every token before the loop, so "ومئة" becomes "مئة". Line 630 then treats any UNITS word followed by a bare مئة/مائة as "N hundred". Because عشر and عشرة sit in UNITS with value 10, the second word of a teen qualifies as N. For "أربع عشرة ومئة": أربع adds 4, then عشرة followed by (stripped) مئة adds 10 x 100, so the total is 1004. The و that distinguishes "ثلاث مئة" (300) from "ثلاث ومئة" (103) is erased before the decision.
* **All triggers (enumerated):**
  * 111, 113 to 117, 119 written "teen ومئة/ومائة": 1001 to 1009.
  * 101 to 109 "unit ومئة": unit x 100 with one part, so None. If any other number word follows in the span, the result is unit x 100 plus that number. Repro: "سنة ست ومئة وله ثمانون" gives None here, but "...ثلاث ومئة وله ثمانون" style spans give 380-type garbage.
  * 110 "عشر ومئة": None. "بعد سنة عشر ومائة" (Taqrib 5283): None.
  * 112 and 118: None, because اثنتي/ثماني are missing (F3), leaving عشرة x 100 as one part.
* **Measured footprint:** The x1000 values do not appear in the dates table. A downstream step repairs them (see F12), and 2 wrong values survive that repair. The None branch is not repaired. **Row 736, Bakr ibn 'Abd Allah al-Muzani** (Tahdhib: "مات سنة ست ومئة" and "مات سنة ثمان ومئة") has **no death candidate**, and its Taqrib death is also None. Tahdhib sample: 4 of 47 death clauses are this class.
* **Repro:** A1, A2.
* **Fix direction (proposal):** decide multiplication before stripping و (only an unprefixed مئة/مائة multiplies), and exclude عشر/عشرة from multiplicands.

### F2. parse_year sums every number word in the span
* **File/line:** extract13.py 626-638. Span width is set by the callers: DEATH_RE 645 (40 chars), DEATH_T_RE join5 21 and DEATH2 deaths_fix 31 (44 chars).
* **Mechanism:** The loop adds every number word it meets, so a second number in the same clause is added to the year. deaths_fix's AGE_CUT (line 32) removes only age clauses introduced by وهو/وله/وعمره/وقد بلغ.
* **Triggers seen in your data:**
  * Age: "ثلاث وخمسين ومئة وهو ابن أربع وسبعين" gives 227 (expected 153).
  * Alternatives with أو: "ثلاث أو أربع وثمانين ومئة" gives 187 (expected 183/184).
  * Alternatives with وقيل/ويقال: Taqrib 1816 "ستين وقيل خمس وستين" gives 125 (expected 160/165).
  * Birth year in the same clause: Taqrib 5032 "ثمان وثلاثين وكان مولده سنة ستين" gives 298 (expected 238).
  * Relational numbers: "إحدى وخمسين بعد أيوب بعشرين سنة" gives 71.
  * Day of month through the ل strip: "ستين ومئتين يوم الثلاثاء لأربع بقين" gives 264.
  * The word واحد: Taqrib 4283 "ثمان وستين ... موضع واحد" gives 169.
* **Measured footprint:** Dates table: **160 wrong stored candidates in 148 entities** (F2 alone, or F2 compounded with F3). Taqrib sample: 14 of the 17 wrong values.
* **Repro:** A3, C* entries 1816 and 5032.
* **Fix direction (proposal):** stop at the first complete number phrase; read أو/وقيل alternatives as an interval of alternatives with the tail shared, as in "إحدى أو اثنتين وخمسين" = [151, 152].

### F3. Missing word forms in the number tables
* **File/line:** extract13.py 599-605.
* **Missing:** ثنتين, اثنتي/ثنتي/اثني (twelve), ثماني (eighteen), عشره (ه for ة), and every fused مئة hundred (ثلاثمئة, أربعمئة, ...). The keys "ثلاث مائة" and "اربع مائة" contain a space and can never match a whitespace-split token, so they are dead entries.
* **Effect:** the missing word is silently dropped, so the value is off by its amount: 212 and 218 both give 210, 142 gives 140, "ثلاث عشره ومئتين" gives 203, and 321 in fused مئة spelling gives 21.
* **Measured footprint:** Dates table: **41 wrong candidates in 41 entities** where this is the only defect. It also compounds 72 of the F2 cases.
* **Repro:** A4.

### F4. A year written as one word returns None
* **File/line:** extract13.py 639 (`parts >= 2`).
* **Triggers:** bare tens (سنة أربعين), مئة/مائة, مئتين/مائتين, ثلاثمائة, a bare unit, and بضع/نيف with a single tens word ("بضع وعشرين").
* **Measured footprint:** Taqrib sample: **14 of the 19 lost deaths**. Examples: 468, 1576, 1817, 2284, 3302, 3312, 4525, 4776, 5785 ("ثلاثمائة" after AGE_CUT), 6527. Tahdhib sample: 3 of 6 lost.
* **Row 1447, Hanash ibn 'Abd Allah:** Tahdhib "مات سنة مئة" and Taqrib "مات سنة مائة" both fail, so the entity has no death from either source.
* **Repro:** A5, C* entries 1576 and 468.

### F5. Digit runs win over number words, including the next entry's header number
* **File/line:** extract13.py 617-619 (the same function is reached as extract9.parse_year in the Taqrib path).
* **Mechanism:** The first 2 to 3 digit run anywhere in the span is returned, before any words are read. Taqrib entry 1070 sits on the same line as 1069 ("...ومائتين ع ١٠٧٠- حبان"). The span reads ١٠٧ out of ١٠٧٠ and returns 107, which the window guard then nulls.
* **Canonical effect:** taqrib_fixed.json 1069 has death None (expected 216). A run of 4 or more digits is also truncated to its first 3 ("١٠٠٤" gives 100).
* **Repro:** A6, C* entry 1069.

### F6. Taqrib century resolver ignores the edition's explicit markers, and differs from the author's stated rule (design question flagged, not ruled)
* **File/line:** taqrib_join5.py 83-91; taqrib_deaths_fix.py 52-59.
* **Measured:** "[ومائة]" is not read (the token "[ومائة]" matches nothing), so nearest-window chooses the century. Entries **7314 and 7561** "تسع وسبعين [ومائة]" at tabaqa 9 give **279** (expected 179). In the sample, 7 entries carry [ومائة]: 2 resolve wrong because of the resolver (7314, 7561), 1 is wrong because of F2 (5787, 197), and the other 4 are right because the window happened to pick the correct century. Of the 7 entries marked "[دون المائة]"/"[قبل المائة]", the 4 whose year the regex captured resolved correctly; 2278 is lost to F7, and 5549 and 7556 carry no year.
* **Flag for a ruling:** Ibn Hajar states his convention in the introduction (sample page 75): "فإن كان من الأولى والثانية: فهم قبل المائة، وإن كان من الثالثة إلى آخر الثامنة: فهم بعد المائة، وإن كان من التاسعة إلى آخر الطبقات: فهم بعد المائتين، ومن ندر عن ذلك بينته". The code instead picks the century closest to the WINDOWS band. The two rules disagree for some inputs, for example an unmarked tabaqa-8 "تسع وخمسين": the code gives 259, the stated rule gives 159. In canonical taqrib_fixed.json, **17 rows** have a century only the window resolver could produce against the stated rule: tabaqa 1 to 2 with death ≥100 (7: 288, 406, 1953, 2133, 2233, 6517, 8226), and tabaqa 3 to 8 with death ≥200 (10: 2170, 2602, 3849, 4821, 4923, 5104, 6812, 7385, 7584, 7917). Some may be explicit full years in the text. I can't separate them without raw text, so treat this as a review list, not 17 errors. Which rule governs, and whether the edition's brackets are trusted, is your call and Gemini's.
* **Repro:** C* entry 7314.

### F7. Clause-capture regexes lose or misread years
* **File/line:** extract13.py 645 (DEATH_RE: up to 3 words between verb and سنة, 40-char span); taqrib_join5.py 21 and taqrib_deaths_fix.py 31 (up to 2 words, 44-char span).
* **Word gap too small:** Taqrib **2278 Sa'id ibn Jubayr** "قتل بين يدي الحجاج [دون المائة] سنة خمس وتسعين" has 5 words before سنة, so canonical death is None (expected 95). Entry 3065 "مات في أول دولة بني العباس سنة اثنتين وثلاثين" is also None.
* **Fixed-width span cuts a word into a different number:** Taqrib 819 "خمس وأربعين قاله الفلاس والصواب سنة أربع وستين" is cut at "...وست", which reads as 6, giving 55. Even a perfect parser would take the first year (al-Fallas's, which Ibn Hajar rejects) instead of "والصواب" 64.
* **The year span swallows the caliph phrase:** "سنة تسعين في خلافة الوليد" makes سنة the matched kind. The caliph clause is never evaluated, and تسعين alone hits F4. Result: no candidate (Tahdhib sample, row 3414 has no death).
* **No left word boundary on the verb:** "بعد مقتل عثمان سنة خمس وثلاثين" yields a death of 35 for the subject. Footprint not measurable from snippets, because a snippet starts at the matched verb.
* **Repro:** B4, B5, A7, C* entry 2278.

### F8. Tabaqa ordinals spelled with ه are not recognized, which nulls deaths
* **File/line:** taqrib_join5.py 16-20 (ORDINALS); taqrib_deaths_fix.py 58-59 (abbreviated year with no tabaqa becomes None).
* **Trigger:** "من العاشره", "من الثالثه", "من السابعه" all appear in the 40 sample pages (entries 6279, 8142, 8417). Tabaqa comes out None, and any abbreviated death for that entry is then discarded.
* **Canonical effect:** 6279 has tabaqa None (expected 10); 8142 has tabaqa None and death None. 339 canonical rows have tabaqa None; I can't tell how many are this spelling issue without raw text.
* **Related, flag only:** an entry with no tabaqa clause at all (4042, "مات سنة ثلاث وتسعين") is also nulled by design.
* **Repro:** C* entry 6279.

### F9. Caliph lookup matches substrings in dictionary order
* **File/line:** extract13.py 606-610, 669-673 (and 701-705 for births).
* **Mechanism:** The first key that appears as a substring wins. "عبد الملك" is checked before "هشام بن عبد الملك", so Hisham, Sulayman, Yazid ibn 'Abd al-Malik and al-Walid ibn 'Abd al-Malik all get [65, 86]. "معاوية" captures Yazid ibn Mu'awiya. A 30-character context window lets a nearby "عثمان" assign 'Uthman's reign to "خلافة علي". The caliph branch also discards an explicit year in the same span ("في خلافة معاوية سنة خمس وأربعين" gives [41, 60], not 45). Missing reigns (Abu Bakr, 'Umar ibn al-Khattab, Sulayman, Yazid, Marwan, al-Saffah, al-Wathiq and others) yield no candidate.
* **Measured footprint:** Dates table: **18 of 69 caliph-derived candidates carry the wrong reign** (rows 169, 555, 2664, 3080, 3222, 3347, 3399, 3798, 3885, 4040, 4521, 4756, 4801, 5114, 5119, 5539, 5948, 6787).
* **Repro:** B1.

### F10. Decade phrases assume the second century
* **File/line:** extract13.py 658 (`base = decade + 100`).
* **Measured:** Row 7111 (Taqrib tabaqa 1) "مات بعد الأربعين" gives [141, 149] (expected about 41 to 49), and its median death is 97.75, an average of two contradictory candidates. Row 4693 (tabaqa 2) "قبل الأربعين" gives [131, 139]. 2 of 19 decade candidates in the table contradict their tabaqa.
* **Flag only:** "قبل X" is mapped to the single decade before X ([X-9, X-1]). That is an interpretation, not what the phrase says.
* **Repro:** B2.

### F11. Kinship filter inspects the wrong part of the text
* **File/line:** extract13.py 664 (`after_verb = text[m.end():m.end()+18]`).
* **Mechanism:** The check reads the 18 characters after the whole match, that is after the year span, not between the verb and سنة where "مات أبوه سنة..." puts the kinship word.
* **Measured:** row 4558 "قتل أبوه قريبا من سنة ست وثلاثين" is kept as the subject's death (36).
* **Repro:** B3.

### F12. Provenance: the dates table was not produced by extract13.parse_year alone
* **Measured:** 2,607 of 2,622 comparable candidates equal extract13.parse_year's output exactly. The 15 that differ are the x1000 class from F1 (plus one "ويقال" snippet), and the table holds repaired values there: 115, 119, 113 and so on, where parse_year returns 1005, 1009, 1003. So a step that re-reads the text sits between extract13 and this table. That differs from the description that the bug is contained only by the 360 ceiling.
* **That step makes its own errors:** row 6592 "تسع  عشرة ومئة" (double space) gives 109 (expected 119), and row 6508 "أربع وعشرة ومئة" gives 104 (most likely 114, from a source typo).
* **Request:** the sanitizer/repair code, so it can be audited as a date routine.

## Severity 2

### F13. Birth regex has no left word boundary and keeps the first match
* **File/line:** extract13.py 646, 698-707.
* **Measured on Tahdhib sample page 1769230:** al-Qattan's own "ولدت سنة عشرين ومئة" fails the regex (ت after ولد). The next match is "وولد معاذ بن معاذ سنة تسع عشرة", which belongs to another person, and it is read as birth = 19 (expected 120).
* **Not measured:** birth years are not in the supplied table, so the canonical footprint is unknown.
* **Repro:** B6.

### F14. Approximations collapse to points or vanish
* **File/line:** extract13.py 640-641; taqrib_join5.py 81-82; taqrib_deaths_fix.py 50-51.
* بضع/نيف return [total, total+9]. The Taqrib path keeps only the lower bound, discarding the uncertainty.
* "بعد سنة عشرين ومائة" is stored as the point 120 (canonical 5021).
* Taqrib "بعد الثلاثين", "في حدود التسعين" and "قبل المائتين" are not parsed at all.
* Convention questions for you, not rulings: the numeric range of بضع (commonly read as 3 to 9) and of نيف; whether "after X" should become an open interval.

## Incidental findings outside part (a), found while measuring

### I1 (severity 1, unflagged missing rows). Taqrib entries 1 to 99 never exist
* **File/line:** taqrib_join5.py 26: HDR requires 3 to 4 digits.
* **Effect:** headers "٦٠-" never match, so entries 1 to 99 are dropped. canonical taqrib_fixed.json has 8,724 keys. Missing: 1 to 99, 1070 (same-line header, F5), and 623 and 7117 (cause unknown; I need their raw pages). 102 rows are missing, with no counter or log.
* extract13.py 41 and 44 (HDR_SPLIT, HDR_LINE) use the same 3-to-4-digit pattern for Tahdhib. Its effect on Tahdhib entries 1 to 99 is not measured.
* **Repro:** C2, C1.

### I2 (bug class h). Superseded generations in the Taqrib path
* Both taqrib_join5.py (line 14) and taqrib_deaths_fix.py (line 19) import `norm` and `parse_year` from **extract9.py**, not extract13. I have not seen extract9.
* taqrib_join5.main() loads **extract11.py** (line 155) and reads **tahdhib_stage1_v11_raw.jsonl** (line 153), while extract13 writes v13_raw.
* main()'s tabaqa-window filter on Tahdhib death candidates (lines 245-265) uses parse_taqrib's unpatched tabaqa, where tabaqa 12 is read as tabaqa 2, window 50 to 125.
* The dates table carries tabaqa 12 (57 rows), so the table itself uses the patched tabaqa. Question: does join5.main() still run anywhere in the canonical path?

## What I did not check
* **extract9.py** itself. Taqrib conclusions rest on the stand-in matching canonical output on 461/461 sample entries.
* **The death sanitizer and repair step** (F12) and the Taqrib vs Tahdhib precedence rule. So I don't know how these candidate errors propagate into the final death used for era gating.
* **Corpus-wide counts** of lost (None) deaths in Tahdhib, and of F5, F7 and F8 triggers in Taqrib. These need raw text for all pages; the stored snippets only show candidates that survived.
* **Birth-date footprint** (F13): not in the supplied table.
* **Raw pages for missing Taqrib entries** 623 and 7117.
* **Intra-page slicing in load_book_hybrid,** the non-date parts of extract13, and every other script in part (b).
* **The hand labels** in the 130-clause Taqrib sample are my reading under Ibn Hajar's stated convention. They are listed in the working files if you want them checked against the golden-set process.
