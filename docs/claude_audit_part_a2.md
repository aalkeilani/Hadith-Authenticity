# Part (a), round 2: extract9.parse_year, death_sanitize.py, Taqrib gap entries

Status: diagnostic report; fix directions are proposals only. Severity scale as agreed (1 = corrupts canonical outputs now; 2 = corrupts for inputs present in the corpus, canonical footprint not measured; 3 = latent).
Reproductions: `repro_sanitize.py <project_dir>` runs your death_sanitize.py unmodified on six synthetic rows in a temp directory: 5 reproduce, and the control row passes. `repro_part_a.py` from round 1 already covers extract9 (see section 1).

## 1. extract9.py: same date code as extract13

I compared every date-related definition between the two files at the syntax-tree level. `norm`, `DIAC`, `FOOT`, `AR2EN`, `HDR_LINE`, `HDR_SPLIT`, `UNITS`, `TENS`, `HUNDREDS`, `CALIPHS`, `parse_year`, `DEATH_RE`, `BIRTH_RE`, `death_candidates`, `extract_dates` and `load_book_hybrid` are **identical**. The differences are only in non-date code (`PHRASES`, `SEMANTIC_OVERRIDE`, `semantic_tokens`, `extract_entry`, `main`). That's why the stand-in matched 461/461.

So round-1 findings F1 to F11, F13 and F14 apply unchanged to the Taqrib path. Line mapping in extract9.py:

| Item | Line(s) in extract9.py |
|---|---|
| UNITS / TENS / HUNDREDS | 500-506 |
| CALIPHS | 507-511 |
| parse_year: digits branch | 518 |
| parse_year: proclitic strip | 524 |
| parse_year: x100 rule | 531 |
| parse_year: parts ≥ 2 | 540 |
| parse_year: بضع/نيف | 541-542 |
| DEATH_RE / BIRTH_RE | 546 / 547 |
| DECADES +100 | 559 |
| Kinship offset | 565 |
| Caliph lookup | 571-574 |
| Birth first match | 599 |
| HDR_LINE (3 to 4 digits) | 44 |

Round-1 finding F12 is replaced by S3 below.

## 2. death_sanitize.py

### S1 (severity 1). Taqrib conflict override writes Taqrib parse errors into med_death and rejects correct Tahdhib dates
* **File/line:** death_sanitize.py 157-176.
* **Mechanism:** If no Tahdhib candidate is within ±2 of `taqrib.death`, every Tahdhib candidate is rejected (`taqrib_conflict`) and the Taqrib value becomes the only candidate. The Taqrib value comes from parse_year with all the round-1 defects; on the Taqrib sample, 17 of 111 non-null deaths were wrong values. So a Taqrib parse error replaces a correct Tahdhib date.
* **Measured in the dates table (164 rows are decided by conflict override).** Eight of them carry a Taqrib value I had already shown wrong from the raw text in round 1:

| Row | Narrator | Canonical med_death (Taqrib) | Expected | Taqrib cause |
|---|---|---|---|---|
| 1679 | Dawud ibn Nusayr al-Ta'i | 125 | 160 or 165 | F2: 60+5+60 |
| 3596 | 'Ubayd Allah ibn Abi Ja'far | 147 | 132 to 136 | F2 |
| 4807 | Muhammad ibn Ja'far (Ghundar) | 197 | 193 or 194 | F2 |
| 6243 | Yahya ibn Salama ibn Kuhayl | 279 | 179 | F6: [ومائة] ignored |
| 8634 | Thabit ibn al-Dahhak | 55 | 64 | F7: span cut |
| 8765 | Zuhra ibn Ma'bad | 162 | 127 or 135 | F2 |
| 8831 | Sa'id ibn Bashir | 177 | 168 or 169 | F2 |
| 9215 | 'Amr ibn Zurara | 298 | 238 | F2: birth year added |

* **Not classified:** the other 156 overrides. Your death_audit.json already holds the span candidates beside each Taqrib value; with it I can classify all 164 by which side carries the parse error.
* **Also exposed:** 432 rows whose only death is a "Taqrib gain". The sample error rate is one estimate of how many are wrong, not a measurement.
* **Repro:** S1 row in repro_sanitize.py.
* **Fix direction (proposal):** don't let a single-source value override a disagreeing source until the parsers are fixed; or send conflicts to review instead of auto-resolving them. Which side should win is a design call.

### S2 (severity 2). "Zone is primary" lets extract13 parse errors evict correct old candidates
* **File/line:** death_sanitize.py 143-153, 114.
* **Mechanism:** Zone candidates come from extract13.death_candidates (all round-1 defects). An old candidate survives only if it is within ±10 of the zone median. If the zone value is a parse error that passes the ceiling and era filters, the correct old value is rejected as `superseded_by_zone`.
* **Repro:** "...ثلاث وخمسين ومئة وهو ابن أربع وسبعين" at tabaqa 6. The zone gives 227, the old 153 is rejected, and med_death becomes 227. At tabaqa 5 the era window happens to catch 227.
* **Canonical footprint:** not measurable. The table carries only kept candidates; rejected ones with reasons are in v49e4s.
* **Related observation:** row 199 (Ibrahim ibn Salim) holds 227 from exactly this text. Its linked Taqrib tabaqa is 10, which would era-reject a correct 153 (lower bound 175). That suggests the relink may have attached the wrong Taqrib entry; relink is outside this audit.

### S3 (severity 1, provenance). The x1000 "repair" is not done by the sanitizer
* **File/line:** death_sanitize.py 114, 128-131, 143-155.
* **Mechanism:** The re-harvest calls extract13.death_candidates, which returns 1005 for "خمس عشرة ومئة". The ceiling rejects it (`ceiling_san`). The zone is then empty, so `base = old_cands` (line 155) and the old candidates from **tahdhib_merged_v49e4_clean.jsonl** pass through untouched.
* **Who produced 115:** a parser that is neither extract9 nor extract13 (both return 1005). That parser generated v49e4's candidates. The sanitizer would pass a wrong old value through just the same: in the repro, an old 109 survives unchanged.
* **The two errors you assigned to me trace to that parser, not the sanitizer:**
  * Row 6508, Yusuf ibn Mahak: "أربع وعشرة ومئة" stored 104 (expected 114).
  * Row 6592, Abu al-Baddah: "تسع  عشرة ومئة" (double space) stored 109 (expected 119).

  In both rows the zone values (1003/1004 and 1007/1009) were all ceiling-rejected, so the zone was empty and the old values stood. That parser evidently handles teens but breaks on a stray و and on a double space.
* **Request:** the script that wrote `death_candidates` into tahdhib_merged_v49e4_clean.jsonl. Its parser is still behind every row where the zone came up empty.
* **Repro:** S3 row.

### S4 (severity 3). Nasab guard: compound names cut to their first word, and the guard switches off silently
* **File/line:** death_sanitize.py 56-69 (nasab2), 51-52 (أبي/أبا → أبو), 104.
* **Compound fathers:** nasab2 takes one token after بن. So "محمد بن عبد الله بن عمرو" and "محمد بن عبد الرحمن بن عمرو" both have father "عبد" and match. The same happens for every "بن أبي X", since أبي becomes "أبو". Repro: the second man's death is pooled into the first man's row.
* **Guard off:** if the row header yields no father (no بن within the first two tokens after the ism, as in kunya or nisba-led headers), line 104 admits every member chunk unchecked.
* **Footprint:** not measured; it needs member_rows on merged rows. This is the doctrine-2 class (identity by partial match).
* **Repro:** both S4 rows.

### S5 (severity 3). member_rows index chunks by position; the keyed cross-check is loaded but never used
* **File/line:** death_sanitize.py 28-30, 94, 103, 109.
* `chunks[m]` is selected by list position from a fresh `load_book_hybrid` run. `s13` is loaded and used only for a length assert (10456), never to check that `s13[m]['entry'] == chunks[m][0]`. Any change to pages, the TOC or the slicer that keeps the count but reorders entries would silently attach another narrator's zone. No trigger was found; I can't run the slicer on the full book.

### S6 (severity 3). "Flagged" conditions are only global counters
* **File/line:** death_sanitize.py 107, 110-113, 116.
* The docstring says a whole-text harvest is "flagged". In fact `no_zone_marker`, `no_matching_chunk` and `no_text` only increment counters in death_sanitize_stats.json. Nothing is written on the row, so downstream code can't tell a closing-zone harvest from a whole-entry harvest (which includes the header and specimen text).

### Design flags (no severity, for a ruling)
* **Three tolerances on the same WINDOWS table:** taqrib_join5 ±20, taqrib_deaths_fix ±60, death_sanitize ±40.
* **Two median definitions:** the merge decision uses an upper median (`med_of`, line 39); the stored med_death uses statistics.median.
* **Dedup by value (line 149):** two independent critics giving the same year count as one candidate, which changes the ≥3-point outlier filter and loses corroboration.
* **Taqrib confirmation at ±2 with a ±10 cluster:** a legitimate "وقيل" alternative more than 10 years from Taqrib is rejected as `taqrib_unconfirmed`.

## 3. Taqrib gap entries

* **1070: confirmed.** Same-line header ("...ومائتين ع ١٠٧٠- حبان"). HDR needs a line start, and the digits also leak into 1069's span (F5).
* **7117: a different failure.** The entry is wrapped in square brackets ("[٧١١٧- نصر بن عبد الرحمن المكي، ...]"), which marks it as an editorial addition. "[" before the digits defeats HDR's `\s*` anchor. Whether bracketed, editor-supplied entries belong in the backbone is a provenance question for you.
* **623: the window supplied is entry 1623, not 623.** The text reads "١٦٢٣-", in sequence 1619 → 1624; the "١" is 1623's own first digit, not a cross-reference numeral. 1623 is present in taqrib_fixed.json with the correct values (224, tabaqa 10). The real 623 lies between 622 (tabaqa 7) and 624 (tabaqa 10), which both exist, and I don't have its raw page. A search for `(?<![٠-٩])٦٢٣-` in taqrib_pages.jsonl should find it.
* **Bonus from the same window:** entry 1619 "مات سنة ست وثمانين ومولده سنة عشرين" (tabaqa 8) parses to 6+80+20 = 106, which the window guard nulls. Canonical death is None; expected 186. This is the F2 birth-year trigger again.

## What I did not check
* **The parser behind v49e4's old candidates** (S3). Not supplied.
* **death_sanitize.py on real inputs.** I don't have tahdhib_merged_v49e4_clean.jsonl, taqrib_relink_map.json, member_rows, tahdhib_pages.jsonl or tahdhib_toc.jsonl. Every sanitizer finding is shown on synthetic rows through your unmodified script, plus what the dates table shows.
* **The 156 unclassified conflict overrides and the 432 Taqrib-only gains.** death_audit.json would let me classify the overrides.
* **The S2 footprint:** needs the `death_rejected` lists (reason `superseded_by_zone`) from tahdhib_merged_v49e4s.jsonl.
* **The relink** (taqrib_relink_map.json), including row 199's tabaqa-10 link.
* **The raw page for Taqrib 623.**
