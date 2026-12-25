# R14: chapters and texts of al-Dārimī, Ibn Khuzayma and the Muwaṭṭaʾ — PROPOSAL, not canonical (2026-12-25)

Nothing under `data/` changed. This is for Pax to adopt or reject.
Tool: `tools/recut/chapter_recut.py`.

## Answer

- **Almost every stored `section` in these three books is wrong.** It names a chapter
  from another part of the book.
- **142 units carry a piece of another report** (49, 33 and 60). 79 of them are scored.
- **Scores hardly move.** Two chains change: one unit gains a score, one loses it.
  The engine does not use `section` in these books; the Explorer shows it.

| | al-Dārimī | Ibn Khuzayma | Muwaṭṭaʾ |
|---|---:|---:|---:|
| units | 3,565 | 4,559 | 1,893 |
| hadith units checked for their `section` | 3,542 | 3,096 | 1,832 |
| `section` right | 17 | 31 | 60 |
| **`section` wrong for certain** | **3,516** | **3,053** | **1,761** |
| `section` wrong if the inferred order is right | 9 | 12 | 11 |
| units that carry a piece of another report | 49 | 33 | 60 |
| of these, scored | 36 | 10 | 33 |
| units that regain a piece of their own | 37 | 42 | 66 |
| all changed texts, headings included | 1,243 | 1,971 | 167 |
| chains changed | 0 | 1 | 1 |

"Wrong for certain" means that the stored chapter is not on the hadith's page and
is not the last one before it either.

R11 expected mostly wrong headings in the text (486, 831 and 7 units). It did not look at `section`.

## The two causes

**1. Page order.** The export runs two streams at the same time: the numbered
hadiths, and the headings with the unnumbered pieces. Each is in book order, but the
headings lag behind, soon by a whole volume. The Muwaṭṭaʾ is worse: its hadiths
are sorted by number, so all the hadiths numbered 1 come first.

**2. Headings the engine does not read.** Its rule (`HDR_RE`, `SECTION_MAXLEN` in
`engine/parse_<book>.py`) wants «باب» or «بَابُ» and a space, and at most 86 characters.

| Chapter headings | al-Dārimī | Ibn Khuzayma | Muwaṭṭaʾ |
|---|---:|---:|---:|
| read | 516 | 616 | 673 |
| other spelling, such as «بَابٌ» or «باب:» | 847 | 23 | 2 |
| too long | 9 | 1,525 | 14 |

So better page order alone repairs the Muwaṭṭaʾ (1,790 of 1,832 sections right), but
only 1,433 of 3,542 in al-Dārimī and 928 of 3,096 in Ibn Khuzayma. The files
therefore give `chapter`, the full heading, next to `section_new`, the engine's value.

## The rule

1. Tell the two streams apart. The heading stream is the longest run in page order
   among the pieces without a hadith number.
2. Order each stream by volume and page.
3. Merge them page by page. Neither stream's own order inside a page changes.

**Step 3 is partly inferred.** Where a page holds both a heading and a hadith, the page
number does not say which comes first. That affects 2,007, 2,827 and 1,273 hadiths
(`chapter_sure` false). The tool then prefers the place where the heading's words fit the
hadiths after it, avoids empty chapters, and puts a loose piece after a hadith that has no
closing note. In the Muwaṭṭaʾ it also uses the formula «حدثني يحيى، عن مالك», which
opens a chapter.

The engine's own parsers cut the units and read the chains. The tool stops unless it first
reproduces every stored unit. No unit is lost or added.

## How good is the inferred part?

- **Read by eye:** 14 pages of each book at random. I then added two weights and read 14
  new pages of each: 40 of 42 looked right. The two errors were al-Dārimī 4/2142 and
  Muwaṭṭaʾ 2/942, each with one hadith under the next chapter.
- **Against the Muwaṭṭaʾ's formula:** with the formula switched off, the tool agrees with it
  for 881 of 1,233 hadiths (71%). Putting every heading at the top of its page gives 809 (66%).
  The formula is no perfect judge: some chapters open without it. Still, this says the other
  two books, which have no such formula, will hold more wrong places than 2 in 42 suggests.
- One tie was settled after that reading: a loose piece now follows a hadith of its own page.
  It moved text in about 30 units. The first eight changes in each book were looked at, and none looked worse.

This does not touch the "wrong for certain" counts, which rest on page numbers alone.

## Examples

| Unit | Stored | Proposed |
|---|---|---|
| Muwaṭṭaʾ, position 982: whoever is wounded in the way of God | chapter on the times of prayer | chapter on the martyrs |
| Muwaṭṭaʾ, position 1382: ʿumra before the ḥajj | chapter on water for ablution, and a report on joining a prayer late at its end | chapter on ʿumra in the ḥajj months; that report is gone |
| Ibn Khuzayma 410: the call to prayer | chapter on eating before the ritual bath | chapter on the call for prayers whose time has passed |
| al-Dārimī 2391: a man who swears an oath | chapter on how often the Prophet made ʿumra | chapter on swearing and then seeing something better |
| al-Dārimī 30: Ibn Masʿūd on the water | stops halfway | whole, with al-Aʿmash's closing question to Sālim |

A known miss: Muwaṭṭaʾ, position 1120, on the Prophet's ring, is stored under praying in the midday heat. The proposal puts it
under eating meat; it belongs one chapter later, under wearing a ring. An unnumbered report about meat stands after it in the export.

The two chains:

- **Muwaṭṭaʾ, position 1183** is the book title «كتاب الطهارة», stored as a hadith. It carries another
  report's isnad and scores 0.205. Without that report it has no chain and no score.
- **Ibn Khuzayma 961** stops at «فأما حديث ابن عمر». Whole, it has a chain and scores 0.310. The first
  name is read badly («فأما حديث ابن عمر فإن بندار»).

## Also found

- **1,463 of Ibn Khuzayma's 4,559 stored units are not hadiths** but the editors' gradings, such as
  «٢٧٤٥ - قال الألباني: …». They open with the hadith's number, so the parser takes them for units. None is
  scored. The Explorer lists them as hadiths.
- The Muwaṭṭaʾ's 61 book titles are stored as units too.
- The last unit of each book holds every heading left over: Ibn Khuzayma's last is 109,441 characters long, and
  181 after the re-cut.

## Files

- `docs/proposals/darimi/darimi_recut_units.jsonl`, and the same for `ibn_khuzayma` and `muwatta`. Use `canonical_pos` (from 0) or `seq`
  (from 1), not `num`. Texts are given only where they change. Editors' gradings are listed only if their text changes.
- `section_verdict`: `right`, `wrong_page_order`, `wrong_heading_not_read`, `wrong_inferred`; empty for a book title.
- `<book>_recut_stats.json`: the counts above.

## For Pax

1. Adopt the corrected texts and chapters?
2. Let the parsers read «بَابٌ», «باب:» and headings over 86 characters?
3. Drop the editors' gradings and the book titles from the unit lists? That shifts `seq`.

## Not checked

- 84 pages were read, not all. Of the units whose own text changes, 21 were read.
- Clusters and intervals were not recomputed.
- Nothing was compared with a printed edition. Whether the page numbers in the export are themselves right was not checked.

## Reproduce

    python tools/recut/chapter_recut.py --work <folder outside the repo>

Needs numpy and scipy. Each book takes a few seconds; `--book` runs one.
