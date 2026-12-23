# R6: Muslim re-cut by record — PROPOSAL, not canonical (2026-12-23)

Nothing under `data/` changed. This folder holds candidate texts for Pax to
adopt or reject. Tool: `tools/recut/muslim_recut.py`, which follows the R1 rule
(`README.md` here) with the corrections listed below.

## Answer

- **2,098 of Muslim's 5,752 engine units (36.5%) get a different text.** 1,787
  of them are among the 4,638 units in the canonical list. Half of the changes
  (1,011) only remove a chapter heading from the end.
- **1,021 units held other hadiths besides their own.** Those are now separate.
- **1,646 hadith records were never cut as units.** They are in a list of their own.
- **The engine extracts a different chain for 670 units.** For 129 of them, all
  in the canonical list, it finds no chain at all in the unit's own text: the
  chain it had read depended on the text glued on after it. (Such a hadith has
  an isnad; the engine's extractor does not recognise its form, for example
  «قال سمعت …» where it needs «عن».)
- **No text is lost.** Every letter of the export is in exactly one output file,
  apart from the «م» that is part of a marker.

## What changed in the 2,098 units

| | units |
|---|---:|
| chapter or book heading removed | 1,341 |
| other hadiths removed | 1,021 |
| passages of Muslim's introduction or the preface removed | 51 |
| another hadith's continuation removed | 14 |
| its own continuation restored | 13 |

A unit can be in several rows. Characters in all 5,752 units went from
2,405,356 to 1,994,451.

## The 1,646 new records

| Marker | records |
|---|---:|
| «(٦٩٩) - وحدثنيه …», no hadith number | 1,009 |
| «١٩ - م - (٢٥٥٦) …», repeat of hadith 19 | 460 |
| «٢ م - (١٥٣٤) …» | 93 |
| «م (١٥٠) وحدثنا …», inside another record | 47 |
| numbered, but with an opening the engine does not know | 37 |

- 1,344 of them refer back («بهذا الإسناد», «مثله», «نحوه»), so their text or
  chain is only complete with the hadith before them. `follows` names it.
- The engine's extractor finds a chain in 746 of the 1,646.
- 8 have their own number but start in the middle of the chain before them
  («قال الزهري: فأخبرني عروة …»). They are marked `starts_in_previous`.

Whether any of them become scored units is Pax's decision.

## Corrections to R1

1. **Sister routes at the top of a page.** `ordered()` moved an unnumbered route
   that comes right after its hadith, but on the next page, below other hadiths
   of that page. This happened to 90 routes. They now stay with their hadith.
2. **47 repeat routes stand inside another record** («م (150) وحدثنا …»). R1
   did not see them. They are cut out here.
3. **«N - م-2 - (S)»** was read with serial 2 instead of S.
4. **Continuations follow what they continue.** 44 records carry on the hadith
   before them. All 44 joins were read. 21 records (continuations and routes)
   were placed by hand, because neither page nor number shows where they
   belong; `HAND` in the tool lists them.

`tools/recut/muslim_records.py` and its numbers are unchanged; the corrections
are in the new tool.

## Is the order right?

| | emitted | re-cut |
|---|---:|---:|
| hadith number steps back | 341 | 64 |
| same or next number (of 6,248 steps) | 5,099 | 6,158 |
| serial steps back | 228 | 165 |

Of the 64 backward steps, 52 are a book (kitāb) starting again at 1. The other
12 are the ones R1 listed. The order inside a page uses the hadith number, so
the first two rows are partly circular there.

The position map was checked against the canonical list: the 4,638 units whose
text yields a chain have the same printed numbers, in the same order, as the
4,638 stored units. All 4,638 match.

## Examples read by eye

Random draw (seed 2026) from each kind of change, plus the largest one.

| Hadith | Before | After |
|---|---|---|
| 121 (267), the largest change | its own text and 24 other segments (6,291 characters) | its own text (144) |
| 14 (843), Jābir's campaign toward Najd | 19 other segments, up to the hadiths of the Ḥawḍ | its own text |
| 86 (287), Umm Qays's infant son | ten other records inside; «قال عبيد الله: وأخبرتني أن ابنها …» follows | those are gone; the continuation stays |
| 26 (2290), «أنا فرطكم على الحوض» | stops before Abū Saʿīd's addition | «… سحقا سحقا لمن بدل بعدي» is back |
| 47 (1532), «البيعان بالخيار» | another route, another hadith and a heading inside | its own text |
| 64 (1768), Saʿd's judgment on Qurayẓa | a second route inside | its own text |
| 4 (8), Jibrīl's questions, further route | a passage of Muslim's introduction inside | that passage is gone |
| 266 (511), what breaks the prayer | ends with the next chapter's heading | heading gone |

Eight new records were drawn the same way. All eight are whole, and all follow
the hadith whose serial they carry.

## Files

- `muslim_recut_units.jsonl`: all 5,752 units with their clean text
  (`body_new`, devocalised). Changed ones have a non-empty `change` and also
  carry the old text, the removed segments and both chains. All units are
  included because the stored Muslim texts are mostly wrong (R1), so the
  unchanged ones cannot be taken from there.
- `muslim_new_records.jsonl`: the 1,646 records.
- `muslim_other_text.jsonl`: 1,366 headings, the 50 passages of Muslim's
  introduction, and the 2 preface pages.
- `muslim_position_map.tsv`: all 7,398 hadiths in book order. `engine_pos` is the
  position among the 5,752 units, `canonical_pos` the one in the canonical list
  (empty if it has none). Use positions, not `num`: numbers restart in each kitāb.
- `muslim_recut_stats.json`: the counts above.

## Not checked

- Eight changed units, eight new records and the 44 joins were read, not all
  2,098 or 1,646.
- Chains were extracted, not bound or scored, so the effect on scores is unknown.
  That includes the 129 units whose chain depended on other text.
- No comparison with a printed copy. The hand placements rest on the sense of
  the text and the serial numbers.
- A heading that has its own record is kept apart, but its exact place between
  two hadiths is approximate.

## Reproduce

    git show HEAD:data/artifacts/muslim.txt > /tmp/texts/muslim.txt
    TEXT_DIR=/tmp/texts python3 tools/recut/muslim_recut.py
