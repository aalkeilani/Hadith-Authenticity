# R1: Muslim's repeated page numbers, and a safe re-cut rule (report, 2026-12-23)

Report only. Nothing under `data/` changed and no re-cut text was produced
(that is R6). Tool: `tools/recut/muslim_records.py`; numbers:
`muslim_records_stats.json`.

**R6 is done:** see `RECUT.md`. It corrects three points here: `ordered()` moved
90 sister routes away from their hadith at a page turn, 47 repeat routes stand
inside other records, and «N - م-2 - (S)» was read with the wrong serial.

## Answer

- **There is no second page-numbering system.** In this export a page marker
  opens one *record*, usually one hadith, not one page. Four hadiths on page
  322 give four markers «صفحة 322». 7,495 records cover 2,200 pages. The
  four Sunan books have about one marker per page, so this applies to Muslim only.
- **The present re-cut is not safe for Muslim.** It treats extra records on a
  page as an editor's introduction and drops 493 of them, 413 of which are
  numbered hadith records. Do not use `pages.recut` on this book.
- **The 45.6% was mostly a counting artefact.** B2 matched units by "k-th
  occurrence of number n". Numbers restart in each kitāb, so one moved unit
  shifts the match for others. Matched by the record they start in, 419 of
  5,749 units (7.3%) change, and those changes include the wrongly dropped records.
- **Page order is not Muslim's main defect. Missed units are.** 1,114 of the
  5,752 engine units (19.4%) hold more than one record: their own hadith plus
  records the engine's pattern does not recognise.
- **Found while checking the demo: the stored Muslim texts are mostly the wrong
  hadith.** See the next section.

## New finding: `matn_units.jsonl` repeats one text per printed number

In `data/units/matn_units.jsonl`, every group of Muslim units that shares a
printed number carries the same `matn`: 347 of 347 groups. 4,638 units have at
most 491 different texts, so **at least 4,147 Muslim units (89%) show a text
that belongs to another hadith** (or to one with the same wording). Positions
58, 367 and 463 are all «٦٤»: three different chains, one text. The likely cause is a lookup by
printed number when the file was written; I did not trace the script.

| Book | Units whose text repeats an earlier unit with the same number |
|---|---:|
| Muslim | 4,147 of 4,638 |
| Abū Dāwūd | 21 |
| Ibn Mājah | 4 |
| Bukhari, Nasāʾī | 2 each |
| Tirmidhī | 0 |

The chains and scores come from another file and are not affected by this. The
Explorer shows these texts, so its Muslim pages and text search are wrong in the
same way. 691 of the affected Muslim-group units are in cross-book clusters, so
Muslim's clusters may rest on wrong texts; that was not measured. B1 reported
that the file's positions line up. They do, but it did not compare the texts.
A corrected Explorer display is queued as R8.

## The records

| Form in the text | Records | What it is | Seen by the engine as a unit? |
|---|---:|---|---|
| «٢٥ - (٦٩٨) حدثنا …» | 5,777 | hadith 25 of its kitāb, serial 698 | yes, except 30 with a typo or an unusual opening |
| «(٦٩٩) - وحدثنيه …» | 1,045 | a further route under serial 699, with no number of its own | no |
| «١٩ - م - (٢٥٥٦) …» | 463 | a repeat (mukarrar) of hadith 19 | no |
| «٢ م - (١٥٣٤) …» | 94 | the 2nd unnumbered route under serial 1534; the 2 is not a hadith number | no |
| no marker | 116 | Muslim's own introduction (pages 3–35), headings, 11 hadiths without a number | no |

Every record the engine does not recognise is glued to the unit before it:
1,632 numbered-form records and 113 unmarked ones. Most follow their parent
hadith, so the extra text is a sister route. In 188 units past the
introduction at least one glued record comes from a page more than one away. The export emits most «م» records
in a late second pass, so they sit together, far from their hadith.

## The rule for R6

1. **Drop no records.** The only editorial text is the preface on pages 1–2.
2. **Order the records:** by volume and page, then by hadith number within the
   kitāb; «N - م» after N; a record without its own number stays after the
   record it follows, or after the last record with its serial on that page.
3. **Cut at records, not at the engine's pattern.** A unit's text is its own
   record. A record that opens without an isnad and continues a story (for
   example «(٣٠١٠) - سرنا مع رسول الله …») joins the record before it.
4. **Headings and Muslim's introduction** are kept as separate segments, never
   appended to a hadith.
5. **Match old and new units by record,** never by printed number, and ship a
   position map (B1).

### Is the order right?

| Order | number steps back | same or next number | serial steps back |
|---|---:|---:|---:|
| as emitted | 339 | 5,091 of 6,239 | 239 |
| pages sorted only | 493 | 5,146 | 452 |
| proposed | **64** | **6,139** | **197** |

Of the 64 backward steps left, 52 are kitābs starting again at 1. The other
12 were listed: some look like misprinted numbers (329, then 32), others like
the edition's own numbering. Within a page the order uses the hadith number, so
the first two columns are partly circular there. The serial column and the
steps between pages are not. Serials also go back legitimately, because the
edition reuses a serial when a hadith recurs.

## Ten examples read by eye

Drawn with seed 2026 inside each group. In all ten the record is whole and the
rule puts it where its number belongs.

| # | Record | What happens today | Under the rule |
|---|---|---|---|
| 1 | «(2574) - حدثنا قتيبة … من يعمل سوءا يجز به», p. 1993 | dropped by the present re-cut | between 52 (2573) and 53 |
| 2 | «2 - م - (2261) وحدثناه قتيبة ومحمد بن رمح», p. 1772 | dropped | after 2 (2261), before 3 |
| 3 | «19 - م - (2556) حدثنا محمد بن رافع وعبد بن حميد», p. 1982 | dropped | after 19 (2556), before 20 |
| 4 | «25 - م - (2560) حدثنا قتيبة …», p. 1984 | dropped | after 25 (2560), before 26 |
| 5 | unit 107 (2144), Abū Ṭalḥa's son, p. 1909 | also holds six other records, from p. 1910 onward (Abū Mūsā, Ibn Masʿūd's rank, …) | seven separate records |
| 6 | unit 64 (40), «أي المسلمين خير», p. 65 | ends with a passage of Muslim's introduction from p. 23 (Shuʿba on Abū Shayba) | the passage returns to p. 23 |
| 7 | unit 312 (682), p. 474 | swallows a second route from p. 476 | two records |
| 8 | unit 75 (1857), p. 1485 | swallows «(1857) - وحدثنا ابن المثنى» | two records |
| 9 | unit 136 (1895), Zayd b. Khālid, p. 1507 | swallows (1896), a report of **Abū Saʿīd al-Khudrī** | two records |
| 10 | «(3010) - سرنا مع رسول الله …», p. 2305 | a continuation of Jābir's long story, no isnad | joined to the record before it |

## Decision for Pax

Cutting at records gives about 7,300 Muslim units that open with their own
isnad, against 5,752 now. Many of the new ones are short routes («بهذا
الإسناد») whose chain is only complete together with the hadith before them.
R6 can therefore deliver two things: the cleaned text of the existing units,
and a separate list of the new units. Whether the new ones become scored units
is Pax's call.

## A side answer: the 1,506 units that C2 could not explain

`engine/fusion_v49e11.py` skips a unit when it extracts no chain from it
(`if not chains: continue`), but still counts it in the summary. Running the
engine's own extractor gives exactly the missing count in all six books: 256,
1,114, 75, 33, 16 and 12. Repro: `tools/audits/no_chain_units.py`. (Muslim's
1,114 here and the 1,114 units with several records above are different sets
that happen to be the same size; I checked.)

## Not checked

- Only ten records, plus samples of each form, were read. The rest rests on the
  counts above.
- The effect on chains and scores was not measured.
- The 11 hadiths with no number, and the 12 odd backward steps, were listed
  but not compared with a printed copy.
- The other four books' "introduction" drops (B2) were not re-read. Each book's
  run (R2–R5) should read its dropped chunks before trusting them.

## Reproduce

    git show HEAD:data/artifacts/muslim.txt > /tmp/muslim.txt
    MUSLIM_TEXT=/tmp/muslim.txt python3 tools/recut/muslim_records.py
